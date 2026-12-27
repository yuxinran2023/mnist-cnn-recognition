"""训练并评估 MNIST 手写数字 CNN。

运行： python src/train.py --epochs 3
产物：
  artifacts/mnist_cnn.pth
  artifacts/metrics.json
  artifacts/test_predictions.npy
  artifacts/misclassified.json
  artifacts/training_curve.csv
  artifacts/confusion_matrix.png
  artifacts/misclassified.png
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from torch.utils.data import DataLoader, TensorDataset

from model import DigitCNN, to_tensor

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "mnist.npz"
ART = ROOT / "artifacts"
ART.mkdir(exist_ok=True)

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    torch.manual_seed(a.seed)
    np.random.seed(a.seed)

    d = np.load(DATA)
    x_train, y_train = d["x_train"], d["y_train"]
    x_test, y_test = d["x_test"], d["y_test"]
    print(f"train={x_train.shape}, test={x_test.shape}")

    train_loader = DataLoader(
        TensorDataset(to_tensor(x_train), torch.from_numpy(y_train).long()),
        batch_size=a.batch_size, shuffle=True)

    model = DigitCNN()
    criterion = nn.CrossEntropyLoss()
    opt = torch.optim.Adam(model.parameters(), lr=a.lr)
    history, t0 = [], time.time()

    for epoch in range(1, a.epochs + 1):
        model.train()
        total, correct, loss_sum = 0, 0, 0.0
        for xb, yb in train_loader:
            opt.zero_grad()
            out = model(xb)
            loss = criterion(out, yb)
            loss.backward()
            opt.step()
            loss_sum += loss.item() * len(xb)
            correct += (out.argmax(1) == yb).sum().item()
            total += len(xb)
        train_acc = correct / total
        model.eval()
        with torch.no_grad():
            test_pred = model(to_tensor(x_test)).argmax(1).numpy()
        test_acc = float((test_pred == y_test).mean())
        history.append({"epoch": epoch, "loss": round(loss_sum / total, 4),
                        "train_acc": round(train_acc, 4), "test_acc": round(test_acc, 4)})
        print(f"epoch {epoch}: loss={loss_sum/total:.4f} train_acc={train_acc:.4f} test_acc={test_acc:.4f}")

    # 最终评估
    model.eval()
    with torch.no_grad():
        logits = model(to_tensor(x_test))
        prob = torch.softmax(logits, dim=1)
        conf, pred = torch.max(prob, dim=1)
    pred = pred.numpy(); conf = conf.numpy()
    metrics = {
        "dataset": "MNIST", "train_samples": int(len(x_train)), "test_samples": int(len(x_test)),
        "test_accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "macro_f1": round(float(f1_score(y_test, pred, average="macro")), 4),
        "correct": int((pred == y_test).sum()), "wrong": int((pred != y_test).sum()),
        "epochs": a.epochs, "batch_size": a.batch_size, "lr": a.lr,
        "train_seconds": round(time.time() - t0, 1),
        "history": history,
    }
    (ART / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    np.save(ART / "test_predictions.npy", pred)
    (ART / "classification_report.txt").write_text(
        classification_report(y_test, pred, digits=4, target_names=[str(i) for i in range(10)]), encoding="utf-8")

    # 混淆矩阵
    cm = confusion_matrix(y_test, pred)
    np.save(ART / "confusion_matrix.npy", cm)
    fig, ax = plt.subplots(figsize=(7, 5.5))
    im = ax.imshow(cm, cmap="Blues")
    fig.colorbar(im, ax=ax)
    ax.set_xticks(range(10)); ax.set_yticks(range(10))
    ax.set_xlabel("预测类别"); ax.set_ylabel("真实类别")
    ax.set_title("MNIST 测试集混淆矩阵（10,000 张）")
    for i in range(10):
        for j in range(10):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center", fontsize=8,
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    fig.tight_layout(); fig.savefig(ART / "confusion_matrix.png", dpi=160); plt.close(fig)

    # 误判样本清单（置信度最高的 12 个错误）
    wrong_idx = np.where(pred != y_test)[0]
    order = wrong_idx[np.argsort(-conf[wrong_idx])][:12]
    mis = []
    for i in order:
        mis.append({"index": int(i), "true": int(y_test[i]), "pred": int(pred[i]),
                    "confidence": round(float(conf[i]), 4)})
    (ART / "misclassified.json").write_text(json.dumps(mis, ensure_ascii=False, indent=2), encoding="utf-8")

    fig, axes = plt.subplots(3, 4, figsize=(8, 6))
    for ax, m in zip(axes.ravel(), mis[:12]):
        ax.imshow(x_test[m["index"]], cmap="gray")
        ax.set_title(f"真实 {m['true']} → 预测 {m['pred']}\n置信度 {m['confidence']:.2f}", fontsize=9)
        ax.axis("off")
    fig.tight_layout(); fig.savefig(ART / "misclassified.png", dpi=160); plt.close(fig)

    # 训练曲线
    epochs = [h["epoch"] for h in history]
    fig, ax1 = plt.subplots(figsize=(7, 4))
    ax1.plot(epochs, [h["loss"] for h in history], "o-", label="训练损失")
    ax1.set_xlabel("epoch"); ax1.set_ylabel("loss"); ax1.grid(alpha=.3)
    ax2 = ax1.twinx(); ax2.plot(epochs, [h["test_acc"] for h in history], "s--", color="orange", label="测试准确率")
    ax2.set_ylabel("accuracy")
    fig.suptitle("训练损失与测试准确率")
    fig.tight_layout(); fig.savefig(ART / "training_curve.png", dpi=160); plt.close(fig)

    torch.save({"state_dict": model.state_dict(), "metrics": metrics}, ART / "mnist_cnn.pth")
    print(json.dumps({k: v for k, v in metrics.items() if k != "history"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
