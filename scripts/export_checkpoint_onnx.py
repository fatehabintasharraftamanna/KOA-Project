"""Export the selected PyTorch checkpoint to a low-memory ONNX inference graph.

The export includes class probabilities and an analytically equivalent Grad-CAM
map for the current ConvNeXt-Tiny softmax head. PyTorch is only needed to run
this one-time conversion; the hosted runtime uses ONNX Runtime.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "knee_oa_xai"))
from models import Net  # noqa: E402


class ExportModel(nn.Module):
    def __init__(self, model: Net):
        super().__init__()
        self.model = model

    def forward(self, image: torch.Tensor):
        backbone = self.model.backbone
        activation = backbone.stem(image)
        for stage in backbone.stages:
            activation = stage(activation)
        activation = backbone.norm_pre(activation)

        features = backbone.head(activation, pre_logits=True)
        logits = self.model.head(features)
        probabilities = torch.softmax(logits, dim=1)

        # GradCAM for a softmax class probability. The final ConvNeXt head
        # applies channel LayerNorm after global average pooling, then a linear
        # classifier, so its gradient can be computed exactly with tensor ops.
        predicted = torch.argmax(probabilities, dim=1)
        class_weight = self.model.head.weight.index_select(0, predicted)
        expected_weight = probabilities @ self.model.head.weight
        target_probability = probabilities.gather(1, predicted[:, None])
        grad_normalized = target_probability * (class_weight - expected_weight)

        norm = backbone.head.norm
        pooled = activation.mean(dim=(2, 3), keepdim=True)
        centered = pooled - pooled.mean(dim=1, keepdim=True)
        inv_std = torch.rsqrt(centered.square().mean(dim=1, keepdim=True) + norm.eps)
        normalized = centered * inv_std
        grad = grad_normalized[:, :, None, None] * norm.weight[None, :, None, None]
        grad = inv_std * (
            grad
            - grad.mean(dim=1, keepdim=True)
            - normalized * (grad * normalized).mean(dim=1, keepdim=True)
        )
        height, width = activation.shape[2], activation.shape[3]
        weights = grad / (height * width)
        cam = torch.relu((weights * activation).sum(dim=1))
        return probabilities, cam


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, default=ROOT / "app/weights/best.pt")
    parser.add_argument("--output", type=Path, default=ROOT / "app/weights/best.onnx")
    args = parser.parse_args()

    model = Net("convnext_tiny", "soft", 5, pretrained=False)
    state = torch.load(args.checkpoint, map_location="cpu", weights_only=True)
    model.load_state_dict(state)
    model.eval()
    if not isinstance(model.backbone.norm_pre, nn.Identity):
        raise RuntimeError("Unexpected ConvNeXt pre-normalization; review GradCAM export.")
    if not hasattr(model.backbone.head.norm, "weight"):
        raise RuntimeError("Expected the ConvNeXt LayerNorm head.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        ExportModel(model).eval(),
        torch.zeros(1, 3, 224, 224, dtype=torch.float32),
        args.output,
        input_names=["image"],
        output_names=["probabilities", "gradcam"],
        opset_version=17,
        do_constant_folding=True,
        dynamo=False,
    )
    print(f"Exported {args.output} ({args.output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
