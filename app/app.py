"""FastAPI 后端：加载训练好的 CNN，提供识别、样例和误判分析接口。"""
from __future__ import annotations

import base64
import io
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np
import torch
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel

from model import DigitCNN, normalize

APP = ROOT / "app"
ART = ROOT / "artifacts"
DATA = ROOT / "data" / "mnist.npz"

app = FastAPI(title="手写数字识别与误判分析系统", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(APP / "static")), name="static")
app.mount("/artifacts", StaticFiles(directory=str(ART)), name="artifacts")

_model: DigitCNN | None = None
_x_test: np.ndarray | None = None
_y_test: np.ndarray | None = None

IMAGE_SIZE = 28
MEAN, STD = 0.1307, 0.3081


def load_model() -> DigitCNN:
    global _model
    if _model is None:
        ckpt = ART / "mnist_cnn.pth"
        if not ckpt.exists():
            raise HTTPException(503, "模型未就绪，请先运行 python src/train.py")
        _model = DigitCNN()
        _model.load_state_dict(torch.load(ckpt, map_location="cpu", weights_only=True)["state_dict"])
        _model.eval()
    return _model


def load_test() -> tuple[np.ndarray, np.ndarray]:
    global _x_test, _y_test
    if _x_test is None:
        if not DATA.exists():
            raise HTTPException(503, "MNIST 数据未就绪，请先运行 data/download_data.py")
        d = np.load(DATA)
        _x_test, _y_test = d["x_test"], d["y_test"]
    return _x_test, _y_test


def png_b64(arr: np.ndarray) -> str:
    img = Image.fromarray(arr.astype(np.uint8), mode="L")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def preprocess(image_bytes: bytes) -> np.ndarray:
    """把画布/上传图片转为 MNIST 风格 28×28，并做居中归一化。"""
    img = Image.open(io.BytesIO(image_bytes)).convert("L")
    arr = np.asarray(img, dtype=np.float32) / 255.0
    if arr.ndim != 2:
        raise ValueError("图片需为灰度或 RGB 图片")
    # 若背景是白色（四角均值高），先反色为黑底白字
    corners = np.concatenate([arr[:4, :4].ravel(), arr[:4, -4:].ravel(),
                              arr[-4:, :4].ravel(), arr[-4:, -4:].ravel()])
    if corners.mean() > 0.5:
        arr = 1.0 - arr
    # 裁剪前景
    ys, xs = np.where(arr > 0.12)
    if len(xs) == 0:
        return np.zeros((1, 1, IMAGE_SIZE, IMAGE_SIZE), dtype=np.float32)
    arr = arr[ys.min(): ys.max() + 1, xs.min(): xs.max() + 1]
    h, w = arr.shape
    scale = 20.0 / max(h, w)
    new_h, new_w = max(1, int(round(h * scale))), max(1, int(round(w * scale)))
    small = np.asarray(Image.fromarray((arr * 255).astype(np.uint8)).resize(
        (new_w, new_h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
    canvas = np.zeros((IMAGE_SIZE, IMAGE_SIZE), dtype=np.float32)
    y0, x0 = (IMAGE_SIZE - new_h) // 2, (IMAGE_SIZE - new_w) // 2
    canvas[y0:y0 + new_h, x0:x0 + new_w] = small
    # 按质心再居中（MNIST 的 20x20 框位于 28x28 中心）
    ys, xs = np.where(canvas > 0.1)
    if len(xs):
        cy, cx = ys.mean(), xs.mean()
        shift_y, shift_x = int(round(14 - cy)), int(round(14 - cx))
        canvas = np.roll(canvas, shift_y, axis=0)
        canvas = np.roll(canvas, shift_x, axis=1)
    norm = (canvas - MEAN) / STD
    return norm[None, None, :, :].astype(np.float32)


class PredictReq(BaseModel):
    image: str


@app.get("/")
def index() -> FileResponse:
    return FileResponse(APP / "static" / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "model": (ART / "mnist_cnn.pth").exists(),
            "data": DATA.exists(), "device": "cpu"}


@app.get("/api/metrics")
def metrics() -> dict:
    p = ART / "metrics.json"
    if not p.exists():
        raise HTTPException(404, "尚未训练")
    return json.loads(p.read_text(encoding="utf-8"))


@app.get("/api/sample")
def sample(index: int = 0) -> dict:
    x_test, y_test = load_test()
    if not 0 <= index < len(x_test):
        raise HTTPException(400, "index 越界")
    return {"index": index, "label": int(y_test[index]), "image": "data:image/png;base64," + png_b64(x_test[index])}


@app.get("/api/misclassified")
def misclassified(limit: int = 12) -> list[dict]:
    p = ART / "misclassified.json"
    if not p.exists():
        raise HTTPException(404, "误判清单不存在")
    items = json.loads(p.read_text(encoding="utf-8"))[:limit]
    x_test, _ = load_test()
    return [{**m, "image": "data:image/png;base64," + png_b64(x_test[m["index"]])} for m in items]


@app.get("/api/confusion")
def confusion() -> dict:
    p = ART / "confusion_matrix.npy"
    if not p.exists():
        raise HTTPException(404, "混淆矩阵不存在")
    return {"matrix": np.load(p).tolist()}


@app.post("/api/predict")
def predict(req: PredictReq) -> dict:
    raw = req.image.split(",", 1)[-1]
    try:
        image_bytes = base64.b64decode(raw, validate=True)
        x = torch.from_numpy(preprocess(image_bytes))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(400, f"图片解析失败：{exc}") from exc
    model = load_model()
    t0 = time.perf_counter()
    with torch.no_grad():
        logits = model(x)
        probs = torch.softmax(logits, dim=1)[0].numpy()
    latency = (time.perf_counter() - t0) * 1000
    digit = int(probs.argmax())
    top2 = sorted(probs)[-2] if len(probs) > 1 else 0.0
    confidence = float(probs[digit])
    # 置信度保护：空白画布或过细笔迹会让模型给出低置信度预测，前端需要提示复核
    low_confidence = confidence < 0.90 or (confidence - float(top2)) < 0.05
    return {
        "prediction": digit,
        "confidence": round(confidence, 4),
        "probabilities": [round(float(v), 4) for v in probs],
        "low_confidence": bool(low_confidence),
        "top2_gap": round(confidence - float(top2), 4),
        "latency_ms": round(latency, 2),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
