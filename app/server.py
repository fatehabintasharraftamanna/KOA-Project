"""Local Flask service for the authenticated Knee OA research interface."""
from datetime import timedelta
from functools import wraps
import os
import time

from flask import Flask, jsonify, request, send_from_directory, session
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

import inference
import database

HERE = os.path.dirname(os.path.abspath(__file__))
APP_USERNAME = os.environ.get("KOA_APP_USERNAME", "researcher")
APP_PASSWORD_HASH = os.environ.get("KOA_APP_PASSWORD_HASH", "")
SESSION_SECRET = os.environ.get("KOA_SESSION_SECRET", "")
AUTH_CONFIGURED = bool(APP_PASSWORD_HASH and SESSION_SECRET)
ROLE_PERMISSIONS = {"researcher": frozenset({"analyze"})}
MAX_IMAGE_BYTES = 20 * 1024 * 1024
LOGIN_WINDOW_SECONDS = 15 * 60
LOGIN_MAX_ATTEMPTS = 5

app = Flask(__name__, static_folder=os.path.join(HERE, "static"))
app.config.update(
    SECRET_KEY=SESSION_SECRET or None,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    # The development server is loopback-only HTTP. Use HTTPS and secure cookies
    # if a separately reviewed hosted deployment is ever introduced.
    SESSION_COOKIE_SECURE=False,
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
    MAX_CONTENT_LENGTH=MAX_IMAGE_BYTES,
)
database.apply_migrations()

_login_attempts = {}


def _json_error(message, code, status):
    return jsonify(error=message, code=code), status


def _is_authenticated():
    return (
        AUTH_CONFIGURED
        and session.get("username") == APP_USERNAME
        and bool(session.get("role"))
    )


def permission_required(permission):
    """Require the configured local account and a role with this permission."""
    def decorate(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not AUTH_CONFIGURED:
                return _json_error(
                    "Local authentication is not configured. Set KOA_APP_PASSWORD_HASH and KOA_SESSION_SECRET in .env.",
                    "AUTH_NOT_CONFIGURED",
                    503,
                )
            if not _is_authenticated():
                return _json_error("Sign in to use this endpoint.", "AUTH_REQUIRED", 401)
            role = session.get("role")
            if permission not in ROLE_PERMISSIONS.get(role, frozenset()):
                return _json_error("Your account cannot perform this action.", "FORBIDDEN", 403)
            return view(*args, **kwargs)
        return wrapped
    return decorate


def _login_lock_state(key):
    now = time.monotonic()
    record = _login_attempts.get(key)
    if record is None:
        return 0
    started, count, locked_until = record
    if now - started >= LOGIN_WINDOW_SECONDS:
        _login_attempts.pop(key, None)
        return 0
    if locked_until > now:
        return max(1, int(locked_until - now))
    return 0 if count < LOGIN_MAX_ATTEMPTS else max(1, int(started + LOGIN_WINDOW_SECONDS - now))


def _record_failed_login(key):
    now = time.monotonic()
    started, count, _ = _login_attempts.get(key, (now, 0, 0))
    if now - started >= LOGIN_WINDOW_SECONDS:
        started, count = now, 0
    count += 1
    locked_until = now + LOGIN_WINDOW_SECONDS if count >= LOGIN_MAX_ATTEMPTS else 0
    _login_attempts[key] = (started, count, locked_until)


@app.get("/")
def home():
    # The shell contains the login form; all protected data/API routes are gated.
    return send_from_directory(app.static_folder, "index.html")


@app.get("/auth/status")
def auth_status():
    authenticated = _is_authenticated()
    return jsonify(
        configured=AUTH_CONFIGURED,
        authenticated=authenticated,
        role=session.get("role") if authenticated else None,
    )


@app.post("/login")
def login():
    if not AUTH_CONFIGURED:
        return _json_error(
            "Local authentication is not configured. Complete the .env setup before signing in.",
            "AUTH_NOT_CONFIGURED",
            503,
        )

    key = request.remote_addr or "local"
    retry_after = _login_lock_state(key)
    if retry_after:
        response = _json_error("Too many sign-in attempts. Wait before trying again.", "LOGIN_RATE_LIMITED", 429)
        response[0].headers["Retry-After"] = str(retry_after)
        return response

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _json_error("Enter your username and password.", "CREDENTIALS_REQUIRED", 400)
    username = payload.get("username", "")
    password = payload.get("password", "")
    if not isinstance(username, str) or not isinstance(password, str) or not username or not password:
        return _json_error("Enter your username and password.", "CREDENTIALS_REQUIRED", 400)

    try:
        valid = username == APP_USERNAME and check_password_hash(APP_PASSWORD_HASH, password)
    except (TypeError, ValueError):
        app.logger.exception("Local authentication hash is invalid")
        return _json_error("Local authentication is misconfigured. Review .env.", "AUTH_MISCONFIGURED", 503)

    if not valid:
        _record_failed_login(key)
        return _json_error("Username or password is incorrect.", "INVALID_CREDENTIALS", 401)

    _login_attempts.pop(key, None)
    session.clear()
    session.permanent = True
    session["username"] = APP_USERNAME
    session["role"] = "researcher"
    return jsonify(authenticated=True, role="researcher")


@app.post("/logout")
def logout():
    session.clear()
    return jsonify(authenticated=False)


@app.get("/status")
@permission_required("analyze")
def status():
    return jsonify(ready=inference.available(), history_enabled=True)


def _model_identity():
    return os.environ.get("KOA_MODEL_NAME", "ConvNeXt-Tiny"), os.environ.get("KOA_MODEL_VERSION", "unversioned")


@app.post("/analysis-batches")
@permission_required("analyze")
def create_analysis_batch():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _json_error("Send the expected image count as JSON.", "INVALID_BATCH", 400)
    try:
        model_name, version_label = _model_identity()
        batch_id = database.create_batch(session["username"], payload.get("expected_count"), model_name, version_label)
    except ValueError as exc:
        return _json_error(str(exc), "INVALID_BATCH", 400)
    except Exception:
        app.logger.exception("Could not create an analysis batch")
        return _json_error("Local history storage is unavailable.", "DATABASE_UNAVAILABLE", 503)
    return jsonify(batch_id=batch_id, status="running"), 201


@app.post("/analysis-batches/<batch_id>/complete")
@permission_required("analyze")
def finish_analysis_batch(batch_id):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _json_error("Send a failure count as JSON.", "INVALID_BATCH", 400)
    try:
        updated = database.complete_batch(batch_id, session["username"], payload.get("failure_count"))
    except ValueError as exc:
        return _json_error(str(exc), "INVALID_BATCH", 400)
    except Exception:
        app.logger.exception("Could not complete an analysis batch")
        return _json_error("Local history storage is unavailable.", "DATABASE_UNAVAILABLE", 503)
    if not updated:
        return _json_error("Analysis batch was not found or is already complete.", "BATCH_NOT_FOUND", 404)
    return jsonify(batch_id=batch_id, status=updated)


@app.get("/history")
@permission_required("analyze")
def history():
    try:
        limit = request.args.get("limit", 20, type=int) or 20
        items = database.list_history(session["username"], limit)
    except Exception:
        app.logger.exception("Could not read local analysis history")
        return _json_error("Local history storage is unavailable.", "DATABASE_UNAVAILABLE", 503)
    return jsonify(items=items)


@app.delete("/history/<batch_id>")
@permission_required("analyze")
def delete_history(batch_id):
    try:
        deleted = database.delete_batch(batch_id, session["username"])
    except Exception:
        app.logger.exception("Could not delete local analysis history")
        return _json_error("Local history storage is unavailable.", "DATABASE_UNAVAILABLE", 503)
    if not deleted:
        return _json_error("Analysis batch was not found.", "BATCH_NOT_FOUND", 404)
    return jsonify(deleted=True)


@app.get("/history/summary")
@permission_required("analyze")
def history_summary():
    try:
        return jsonify(database.history_summary(session["username"]))
    except Exception:
        app.logger.exception("Could not summarize local analysis history")
        return _json_error("Local history storage is unavailable.", "DATABASE_UNAVAILABLE", 503)


@app.post("/predict")
@permission_required("analyze")
def predict():
    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        return _json_error("Choose an image to analyze.", "IMAGE_REQUIRED", 400)

    filename = secure_filename(uploaded.filename)
    extension = os.path.splitext(filename)[1].lower()
    accepted = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}
    if extension not in accepted or uploaded.mimetype != accepted.get(extension):
        return _json_error("Upload a JPG or PNG image.", "UNSUPPORTED_MEDIA_TYPE", 415)

    batch_id = request.form.get("batch_id")
    auto_batch = not batch_id
    item_index = 1
    if not auto_batch:
        try:
            item_index = int(request.form.get("item_index", ""))
        except ValueError:
            return _json_error("A valid batch item index is required.", "INVALID_BATCH", 400)
        try:
            running = database.batch_is_running(batch_id, session["username"])
        except Exception:
            app.logger.exception("Could not check local analysis batch")
            return _json_error("Local history storage is unavailable.", "DATABASE_UNAVAILABLE", 503)
        if not running:
            return _json_error("Analysis batch was not found or is already complete.", "BATCH_NOT_FOUND", 404)

    temp_path = None
    try:
        import tempfile
        fd, temp_path = tempfile.mkstemp(suffix=extension)
        os.close(fd)
        uploaded.save(temp_path)
        result = inference.predict(temp_path)
    except getattr(inference, "InvalidImageError", ValueError) as exc:
        return _json_error(str(exc), "INVALID_IMAGE", 422)
    except Exception:
        app.logger.exception("Inference failed for a local image request")
        return _json_error("Could not analyze this image. Check the local model setup and try again.", "INFERENCE_FAILED", 500)
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                app.logger.exception("Could not remove a temporary uploaded image")

    probs = result["probs"]
    oa_probability = sum(probs[2:])
    grade = max(range(5), key=lambda index: probs[index])
    try:
        if auto_batch:
            model_name, version_label = _model_identity()
            batch_id = database.create_batch(session["username"], 1, model_name, version_label)
        database.save_prediction(batch_id, item_index, {**result, "grade": grade, "oa_probability": oa_probability})
        if auto_batch:
            database.complete_batch(batch_id, session["username"], 0)
    except ValueError as exc:
        return _json_error(str(exc), "INVALID_PREDICTION_RECORD", 500)
    except Exception:
        app.logger.exception("Could not save local prediction history")
        return _json_error("Prediction completed but local history could not be saved.", "DATABASE_UNAVAILABLE", 503)

    return jsonify(
        probs=probs,
        oa_probability=oa_probability,
        grade=grade,
        batch_id=batch_id,
        inverted=result["inverted"],
        original=result["original"],
        heatmap=result["heatmap"],
    )


@app.errorhandler(RequestEntityTooLarge)
def upload_too_large(_error):
    return _json_error("Image is too large. The maximum upload size is 20 MB per image.", "UPLOAD_TOO_LARGE", 413)


if __name__ == "__main__":
    if not AUTH_CONFIGURED:
        print("Authentication is not configured. Copy .env.example to .env and set a password hash and session secret.")
    print("Open http://127.0.0.1:5000 in your browser")
    app.run(host="127.0.0.1", port=5000)
