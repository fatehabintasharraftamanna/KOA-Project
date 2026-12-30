"""Run:  python app/server.py   then open http://127.0.0.1:5000"""
import os, json, tempfile
from flask import Flask, request, jsonify, send_from_directory
import inference
app = Flask(__name__, static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "static"))

@app.get("/")
def home(): return send_from_directory(app.static_folder, "index.html")

@app.get("/status")
def status(): return jsonify(ready=inference.available())

@app.get("/metrics")
def metrics():
    f = os.path.join(app.root_path, "..", "results", "runs", "5class", "convnext_tiny__soft__s42", "test_metrics.json")
    with open(f) as h: return jsonify(json.load(h)["test"])

@app.post("/predict")
def predict():
    f = request.files.get("image")
    if f is None: return jsonify(error="No image received."), 400
    if not inference.available(): return jsonify(error="Model file missing: put best.pt into app/weights/."), 503
    fd, path = tempfile.mkstemp(suffix=os.path.splitext(f.filename or "")[1] or ".png"); os.close(fd)
    try:
        f.save(path); r = inference.predict(path)
    except Exception as e:
        return jsonify(error=f"Could not analyse this image: {e}"), 500
    finally:
        os.remove(path)
    p = r["probs"]
    return jsonify(probs=p, oa_probability=sum(p[2:]), grade=max(range(5), key=lambda i: p[i]), inverted=r["inverted"], original=r["original"], heatmap=r["heatmap"])

if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 in your browser"); app.run(host="127.0.0.1", port=5000)
