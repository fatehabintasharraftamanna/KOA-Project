"""Model side of the app: loads best.pt once, returns KL probabilities and a Grad-CAM overlay."""
import os, sys, base64, numpy as np, cv2, torch
from dotenv import load_dotenv
from PIL import Image, UnidentifiedImageError
HERE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(HERE, "..", ".env"))
sys.path.insert(0, os.path.join(HERE, "..", "src", "knee_oa_xai"))
WEIGHTS = os.environ.get("KOA_WEIGHTS", os.path.join(HERE, "weights", "best.pt"))
_s = {}
M = torch.tensor([.485, .456, .406]).view(1, 3, 1, 1); S = torch.tensor([.229, .224, .225]).view(1, 3, 1, 1)

class InvalidImageError(ValueError):
    """Raised when an uploaded file is not a supported, bounded raster image."""

def _validate_image(path):
    try:
        with Image.open(path) as image:
            if image.format not in {"JPEG", "PNG"}:
                raise InvalidImageError("Upload a readable JPG or PNG image.")
            width, height = image.size
            if width < 32 or height < 32:
                raise InvalidImageError("The image is too small to analyze. Use an image at least 32 × 32 pixels.")
            if width > 12000 or height > 12000 or width * height > 40_000_000:
                raise InvalidImageError("The image dimensions are too large to analyze. Use an image under 40 megapixels.")
            image.verify()
    except InvalidImageError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError) as exc:
        raise InvalidImageError("This file is not a readable JPG or PNG image.") from exc

def available():
    return os.path.exists(WEIGHTS)

def _load():
    if _s: return
    from models import Net, ProbNet, target_layer
    net = Net("convnext_tiny", "soft", 5, pretrained=False)
    net.load_state_dict(torch.load(WEIGHTS, map_location="cpu")); net.eval()
    _s.update(net=net, pm=ProbNet(net).eval(), layer=target_layer(net, "convnext_tiny"))

def _inverted(img):  # same rule as the integrity check: border brighter than centre
    h, w = img.shape; b = max(2, h // 20); f = img.astype(np.float32)
    border = np.concatenate([f[:b].ravel(), f[-b:].ravel(), f[:, :b].ravel(), f[:, -b:].ravel()]).mean()
    return bool(border > f[h // 4:3 * h // 4, w // 4:3 * w // 4].mean())

def predict(path):
    _validate_image(path)
    _load()
    from data import preprocess
    from pytorch_grad_cam import GradCAM
    from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
    raw = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if raw is None: raise InvalidImageError("This file is not a readable JPG or PNG image.")
    inv = _inverted(raw); g = preprocess(path, invert=inv)
    x = (torch.from_numpy(g).float()[None, None].repeat(1, 3, 1, 1) / 255.0 - M) / S
    with torch.no_grad(): p = _s["pm"](x)[0].numpy()
    with GradCAM(model=_s["pm"], target_layers=[_s["layer"]]) as cam:
        m = cam(input_tensor=x, targets=[ClassifierOutputTarget(int(p.argmax()))])[0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-8)
    heat = cv2.applyColorMap((255 * m).astype(np.uint8), cv2.COLORMAP_JET)[:, :, ::-1]
    enc = lambda a: base64.b64encode(cv2.imencode(".png", a)[1]).decode()
    return {"probs": [float(v) for v in p], "inverted": inv, "original": enc(g), "heatmap": enc(heat[:, :, ::-1])}
