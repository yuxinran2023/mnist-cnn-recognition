# 手写数字识别与误判分析系统（MNIST + CNN）

GitHub 仓库： <https://github.com/yuxinran2023/mnist-cnn-recognition>

本项目是“大数据综合实训”选题 **06：基于卷积神经网络的手写数字识别系统** 的独立实现。
目标不是只做一个能“猜数字”的网页，而是交付一套**可运行、可复核、可解释误判**的工程。

## 1. 快速运行

```bash
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
python data/download_data.py
python src/train.py --epochs 3
python -m uvicorn app.app:app --host 127.0.0.1 --port 8000
```

浏览器打开 <http://127.0.0.1:8000>。
首次训练约 40 秒（CPU），测试集准确率 **98.76%**（9,876/10,000），宏 F1 **0.9875**，误判 124 张。

Windows 可直接双击 `run_app.bat`：自动装依赖 → 下载数据 → 训练 → 启动服务 → 打开浏览器。

## 2. 目录

```
mnist_cnn_project/
├─ data/                    原始 MNIST 与下载脚本（data/mnist.npz 不纳入 Git）
├─ src/model.py             DigitCNN 模型、标准化
├─ src/train.py             训练/评估/混淆矩阵/误判样本
├─ app/app.py               FastAPI 推理接口
├─ app/static/index.html    前端：画布、概率条、混淆矩阵、误判画廊
├─ artifacts/               模型、metrics.json、混淆矩阵、误判列表、测试记录
├─ tests/                   5 个 pytest 回归测试
├─ docs/                    总体设计、详细设计、里程碑、AI 记录、测试记录
├─ screenshots/             运行截图、看板、测试与 Git 证据
├─ .github/workflows/ci.yml 远端/本机等效 CI 配置
└─ run_app.bat              一键启动
```

## 3. 数据与严格性

数据来自公开 MNIST（TensorFlow/Keras 镜像 `mnist.npz`，原始 60,000 训练 / 10,000 测试）。
- 模型只使用 `x_train/y_train` 训练；
- 测试集只在评估时使用，未参与训练或调参；
- 所有指标来自 `src/train.py` 的实际运行，记录在 `artifacts/metrics.json`；
- 误判样本是测试集上真实预测错误的记录，不是手写/伪造。

## 4. 关键工程点

1. **训练/推理同源预处理**：输入统一做灰度、背景反色、前景裁剪、20×20 缩放、居中到 28×28、MNIST 标准化。
2. **可复核指标**：准确率、宏 F1、混淆矩阵、误判样本、每类报告全部落地到 artifacts。
3. **真实 API 闭环**：前端 `fetch('/api/predict')` → FastAPI → PyTorch 模型 → 概率向量 → 页面渲染。
4. **真实测试**：`pytest` 覆盖模型、指标、上传预处理、预测接口与误判清单。

## 5. 复现说明

- 随机种子固定为 42；CPU 约 39 秒；
- 数据集须通过 `python data/download_data.py` 获取（首次运行自动下载）；
- 测试：`python -m pytest -q`；
- 训练产物目录 `artifacts/`。

## 6. 复用代码声明

模型与数据处理围绕本项目任务独立编写，参考 PyTorch 官方 CNN 结构的通用写法；
未直接复制任何第三方仓库代码。参考来源见 `docs/总体设计.md` 与报告参考文献。
