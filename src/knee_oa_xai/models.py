import torch, torch.nn as nn, timm
from config import BACKBONES, HEAD_OF_LOSS
from losses import class_probs


class Net(nn.Module):
    def __init__(self, backbone, loss, K, pretrained=True):
        super().__init__()
        self.backbone_name, self.K = backbone, K
        self.head_type = HEAD_OF_LOSS[loss]
        self.backbone = timm.create_model(BACKBONES[backbone], pretrained=pretrained, num_classes=0)
        nf = self.backbone.num_features
        if self.head_type == "softmax":
            self.head = nn.Linear(nf, K)
        elif self.head_type == "corn":
            self.head = nn.Linear(nf, K - 1)
        else:  # coral: shared weight, K-1 biases
            self.head = nn.Linear(nf, 1, bias=False)
            self.coral_bias = nn.Parameter(torch.linspace(1.0, -3.0, K - 1))

    def forward(self, x):
        f = self.backbone(x)
        out = self.head(f)
        if self.head_type == "coral":
            out = out + self.coral_bias
        return out


class ProbNet(nn.Module):
    """Wraps Net so the output is (B, K) class probabilities (used by the XAI code)."""
    def __init__(self, net):
        super().__init__()
        self.net = net

    def forward(self, x):
        return class_probs(self.net(x), self.net.head_type, self.net.K)


def target_layer(net, backbone):
    b = net.backbone
    if backbone == "resnet50":
        return b.layer4[-1]
    if backbone == "densenet121":
        return b.features.norm5
    if backbone == "efficientnet_b3":
        return b.conv_head
    if backbone == "convnext_tiny":
        return b.stages[-1]
    if backbone == "swin_t":
        return b.layers[-1].blocks[-1].norm1
    raise ValueError(backbone)


def reshape_transform(backbone):
    if backbone != "swin_t":
        return None
    def rt(t):
        if t.dim() == 4:                       # (B, H, W, C) in recent timm
            return t.permute(0, 3, 1, 2)
        n = int(t.shape[1] ** 0.5)             # (B, L, C)
        return t.reshape(t.shape[0], n, n, t.shape[2]).permute(0, 3, 1, 2)
    return rt
