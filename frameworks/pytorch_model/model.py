"""Experimental PyTorch ResNet18 transfer learning architecture."""

from __future__ import annotations

import torch.nn as nn
from torchvision import models


class CropDiseaseResNet18(nn.Module):
    """Transfer learning classifier built on ResNet18 for crop leaf disease detection."""

    def __init__(self, num_classes: int, pretrained: bool = True) -> None:
        super().__init__()
        weights = models.ResNet18_Weights.DEFAULT if pretrained else None
        self.backbone = models.resnet18(weights=weights)
        in_features = self.backbone.fc.in_features
        self.backbone.fc = nn.Sequential(
            nn.Dropout(p=0.3),
            nn.Linear(in_features, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(p=0.2),
            nn.Linear(256, num_classes),
        )

    def forward(self, x):
        return self.backbone(x)
