# 决策记录 2：空白画布的低置信度保护

- 记录时间：2026-12-27
- 参与者：本人（验收） / DeepSeek Harness Agent（deepseek-flash，工具调用）
- 环节：实现与测试

## 提示词（本人）

> 在实现测试时增加空白画布/低置信度保护，并验证空白输入不会被当成可信预测。

## AI 回复要点

1. 空白画布调用 `/api/predict` 仍可能给出数字 8，置信度 0.7647；这不是“识别正确”，而是输入分布外的错误自信。
2. 建议在 API 返回 `low_confidence` 和 `top2_gap`，条件：confidence < 0.90 或 top1-top2 < 0.05；前端提示“请重画”。
3. 测试用例应验证低置信度标志，而不是修改模型准确率结论。

## 采纳与验证

- 修改 `app/app.py` 与 `app/static/index.html`；
- 新增 `test_low_confidence_guard_flags_blank_canvas`；
- 第一次运行失败：测试误断言 top2_gap<0.05，实际为 0.6845；分析后改为断言 confidence<0.90；
- 重跑结果：6 passed in 2.82s；
- Git：`feature/confidence-guard` 分支提交 `05a4683`，合并提交 `16bac5a`；差异可用 `git show 05a4683` 查看。
