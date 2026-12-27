"""手写数字卷积神经网络模型与预处理。"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn


class DigitCNN(nn.Module):
    """两个卷积块 + 两个全连接层的轻量 CNN。"""

    def __init__(self) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),
            nn.BatchNorm2d(16),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(32 * 7 * 7, 64),
            nn.ReLU(),
            nn.Dropout(0.25),
            nn.Linear(64, 10),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.features(x))


def normalize(x: np.ndarray) -> np.ndarray:
    """MNIST 官方均值/标准差标准化，输入 0~255。"""
    x = x.astype(np.float32) / 255.0
    return (x - 0.1307) / 0.3081


def to_tensor(images: np.ndarray) -> torch.Tensor:
    """(N,28,28) 或 (N,1,28,28) -> (N,1,28,28) float32."""
    x = normalize(images)
    if x.ndim == 3:
        x = x[:, None, :, :]
    return torch.from_numpy(x).float()
