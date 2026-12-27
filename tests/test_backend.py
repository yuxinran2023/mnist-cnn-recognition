"""后端核心回归测试（不依赖真正启动端口）。"""
from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "src"))

import app as backend  # noqa: E402
from model import DigitCNN  # noqa: E402


def test_metrics_are_real_and_above_98_percent():
    m = json.loads((ROOT / "artifacts" / "metrics.json").read_text(encoding="utf-8"))
    assert m["test_samples"] == 10000
    assert m["test_accuracy"] >= 0.98
    assert m["wrong"] == 124
    assert m["correct"] + m["wrong"] == 10000


def test_model_forward_shape_and_parameters():
    model = DigitCNN()
    y = model(torch.zeros(2, 1, 28, 28))
    assert tuple(y.shape) == (2, 10)
    n_params = sum(p.numel() for p in model.parameters())
    assert 30_000 < n_params < 200_000


def test_preprocess_handles_white_background_image():
    """关键修复：上传白底黑字时先反色，再按 MNIST 方式居中。"""
    b = (ROOT / "tests" / "assets" / "white_bg_7.png").read_bytes()
    x = torch.from_numpy(backend.preprocess(b))
    m = backend.load_model()
    with torch.no_grad():
        pred = int(m(x).argmax(1).item())
    assert pred == 7


def test_predict_endpoint_function_on_dataset_sample():
    d = np.load(ROOT / "data" / "mnist.npz")
    idx = 0
    buf = io.BytesIO()
    Image.fromarray(d["x_test"][idx].astype("uint8"), mode="L").save(buf, format="PNG")
    payload = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    out = backend.predict(backend.PredictReq(image=payload))
    assert out["prediction"] == int(d["y_test"][idx])
    assert abs(sum(out["probabilities"]) - 1.0) < 0.02


def test_misclassified_artifacts_exist():
    items = json.loads((ROOT / "artifacts" / "misclassified.json").read_text(encoding="utf-8"))
    assert len(items) == 12
    assert all(x["true"] != x["pred"] for x in items)


def test_low_confidence_guard_flags_blank_canvas():
    """新增保护：空白画布不应被当成可信预测。"""
    buf = io.BytesIO()
    Image.new("L", (28, 28), 0).save(buf, format="PNG")
    payload = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    out = backend.predict(backend.PredictReq(image=payload))
    assert out["low_confidence"] is True
    assert out["confidence"] < 0.90
