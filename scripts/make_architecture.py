"""生成项目总体架构图（真实组件与数据流，对应 docs/总体设计.md）。"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "architecture.png"
OUT.parent.mkdir(exist_ok=True)


def box(ax, x, y, w, h, title, body, color):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                       linewidth=1.2, edgecolor=color, facecolor=color + "18")
    ax.add_patch(p)
    ax.text(x + w / 2, y + h - 0.055, title, ha="center", va="top", fontsize=11, weight="bold", color="#12263f")
    ax.text(x + w / 2, y + h / 2 - 0.02, body, ha="center", va="center", fontsize=9, color="#33475f", linespacing=1.5)


def arrow(ax, p1, p2):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=12,
                                 linewidth=1.2, color="#4a6b93", shrinkA=6, shrinkB=6))


fig, ax = plt.subplots(figsize=(12, 6.4))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

box(ax, 0.03, 0.67, 0.25, 0.23, "浏览器前端", "Canvas 手写/样例\n结果面板 · 概率条\n误判样本画廊", "#2b7cd3")
box(ax, 0.37, 0.67, 0.28, 0.23, "FastAPI 服务层", "GET /api/metrics\nGET /api/sample\nPOST /api/predict", "#1f9d8a")
box(ax, 0.73, 0.67, 0.24, 0.23, "PyTorch CNN", "2 个卷积块 + 2 个全连接\nMNIST 28×28 灰度\nmnist_cnn.pth", "#7c5cff")
box(ax, 0.05, 0.26, 0.25, 0.22, "数据层", "MNIST 60k/10k\nmnist.npz\n训练/测试划分", "#fa8c16")
box(ax, 0.38, 0.26, 0.27, 0.22, "训练与评估", "CrossEntropy\nAdam · 3 epochs\nmetrics.json", "#d9534f")
box(ax, 0.72, 0.26, 0.25, 0.22, "产物与证据", "混淆矩阵 · 误判清单\n测试记录 · Git 提交\n截图与报告", "#2f8f5b")

box(ax, 0.03, 0.04, 0.94, 0.15, "工程保障",
    "预处理一致性（背景反色 → 前景裁剪 → 20×20 缩放 → 28×28 居中）  |  pytest 回归  |  Git 版本管理  |  AI 协作决策记录",
    "#607d8b")

arrow(ax, (0.28, 0.78), (0.37, 0.78))
arrow(ax, (0.65, 0.78), (0.73, 0.78))
arrow(ax, (0.85, 0.67), (0.55, 0.48))
arrow(ax, (0.30, 0.37), (0.38, 0.37))
arrow(ax, (0.52, 0.48), (0.50, 0.48))
arrow(ax, (0.85, 0.48), (0.85, 0.48))

ax.text(0.5, 0.955, "手写数字识别与误判分析系统 · 总体架构", ha="center", va="center", fontsize=15, weight="bold", color="#0f2a4a")
fig.tight_layout()
fig.savefig(OUT, dpi=170, bbox_inches="tight")
print("saved", OUT)
