"""Central configuration."""
import os

KL_NAMES = ["KL0", "KL1", "KL2", "KL3", "KL4"]
BACKBONES = {
    "resnet50": "resnet50",
    "densenet121": "densenet121",
    "efficientnet_b3": "efficientnet_b3",
    "convnext_tiny": "convnext_tiny",
    "swin_t": "swin_tiny_patch4_window7_224",
}
LOSSES = ["ce", "wce", "chen", "coral", "soft"]          # + "corn" optional
HEAD_OF_LOSS = {"ce": "softmax", "wce": "softmax", "chen": "softmax", "soft": "softmax",
                "coral": "coral", "corn": "corn"}
# PD-2 penalty matrix of Chen et al.: w(m, i) = 2|m - i| + 1
TASKS = {
    # task -> (list of original grades kept, mapping grade->new label)
    "5class": {0: 0, 1: 1, 2: 2, 3: 3, 4: 4},
    "4class": {0: 0, 2: 1, 3: 2, 4: 3},            # KL1 removed
    "3class": {2: 0, 3: 1, 4: 2},                   # KL2, KL3, KL4
    "binary": {0: 0, 1: 0, 2: 1, 3: 1, 4: 1},       # KL0+1 vs KL2+3+4
}
IMG = 224
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)
LR = {"swin_t": 5e-5}
DEFAULT_LR = 1e-4
WD = 1e-4
BATCH = 32
EPOCHS = 50
PATIENCE = 10
SEEDS = [42, 1337, 2026]
SIGMA = 0.5


def num_classes(task):
    return len(set(TASKS[task].values()))
