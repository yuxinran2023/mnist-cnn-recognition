"""生成《大数据综合实训报告》Word（含封面、任务书、目录、正文、参考文献、评阅页）。"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUTDIR = ROOT.parent / "report_build"
OUTDIR.mkdir(exist_ok=True)
TASKBOOK = Path(r"C:\Users\66387\Downloads\大数据综合实训任务书.docx")
COVER = OUTDIR / "cover.docx"
BODY = OUTDIR / "body.docx"
FINAL = ROOT.parent / "大数据综合实训报告_余欣然_2023102474.docx"


def set_font(run, cn="宋体", size=12, bold=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for key in ("w:ascii", "w:hAnsi"):
        rf.set(qn(key), "Times New Roman")
    rf.set(qn("w:eastAsia"), cn)


def indent(p, chars=2):
    ppr = p._p.get_or_add_pPr()
    ind = OxmlElement("w:ind")
    ind.set(qn("w:firstLineChars"), str(chars * 100))
    ind.set(qn("w:firstLine"), str(chars * 240))
    ppr.append(ind)


def add_field(p, code, placeholder=""):
    run = p.add_run()
    for tag, attr, txt in [("w:fldChar", "begin", None), ("w:instrText", None, code),
                           ("w:fldChar", "separate", None), ("w:t", None, placeholder),
                           ("w:fldChar", "end", None)]:
        node = OxmlElement(tag)
        if attr:
            node.set(qn("w:fldCharType"), attr)
        if tag == "w:instrText":
            node.set(qn("xml:space"), "preserve")
        if txt is not None:
            node.text = txt
        run._r.append(node)


def p(doc, text, size=12, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    para = doc.add_paragraph()
    para.alignment = align
    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    indent(para)
    set_font(para.add_run(text), size=size, bold=bold)
    return para


def h1(doc, text):
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(14)
    para.paragraph_format.space_after = Pt(8)
    para.paragraph_format.keep_with_next = True
    set_font(para.add_run(text), cn="黑体", size=16, bold=True)
    para.style = doc.styles["Heading 1"]


def h2(doc, text):
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(10)
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.keep_with_next = True
    set_font(para.add_run(text), cn="黑体", size=14, bold=True)
    para.style = doc.styles["Heading 2"]


def bullet(doc, text):
    para = doc.add_paragraph()
    para.paragraph_format.left_indent = Pt(24)
    para.paragraph_format.first_line_indent = Pt(-12)
    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    set_font(para.add_run("· " + text), size=12)


def figure(doc, path, caption, width=15.0):
    doc.add_picture(str(path), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    set_font(cap.add_run(caption), size=10.5)


def table(doc, caption, rows, widths=None):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(cap.add_run(caption), cn="黑体", size=10.5)
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = ""
            para = c.paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            set_font(para.add_run(str(val)), cn="黑体" if i == 0 else "宋体", size=10.5, bold=(i == 0))
    doc.add_paragraph()


def make_cover() -> None:
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.top_margin = sec.bottom_margin = Cm(2.54)
    sec.left_margin, sec.right_margin = Cm(3.0), Cm(2.6)
    for _ in range(3):
        doc.add_paragraph()
    for text, size in [("江西水利电力大学", 22), ("大数据综合实训", 26), ("实训报告", 30)]:
        para = doc.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(para.add_run(text), cn="黑体", size=size, bold=True)
        para.paragraph_format.space_before = Pt(8); para.paragraph_format.space_after = Pt(8)
    for _ in range(2):
        doc.add_paragraph()
    for label, value in [("项目名称", "手写数字识别与误判分析系统"), ("学　　院", "信息工程学院"),
                         ("专　　业", "数据科学与大数据技术"), ("班　　级", "23数据科学与大数据技术1班"),
                         ("学　　号", "2023102474"), ("姓　　名", "余欣然"),
                         ("实训地点", "电子信息楼 C408 大数据实验室"),
                         ("实训时间", "2026年10月12日—2026年10月23日"),
                         ("指导教师", "____________________")]:
        para = doc.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_before = Pt(5)
        set_font(para.add_run(f"{label}：{value}"), size=13)
    for _ in range(2):
        doc.add_paragraph()
    para = doc.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(para.add_run("2026年12月"), size=14)
    doc.add_page_break()
    doc.save(COVER)


def make_body() -> None:
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.top_margin = sec.bottom_margin = Cm(2.54)
    sec.left_margin, sec.right_margin = Cm(3.0), Cm(2.6)
    # 样式
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"; normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    for name, size in [("Heading 1", 16), ("Heading 2", 14)]:
        st = doc.styles[name]; st.font.name = "Times New Roman"; st.font.size = Pt(size)
        st.font.bold = True; st.font.color.rgb = RGBColor(0, 0, 0)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    settings = doc.settings.element
    uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true"); settings.append(uf)

    # TOC
    para = doc.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(para.add_run("目　　录"), cn="黑体", size=16, bold=True)
    add_field(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u', "（右键此处→更新域，生成目录）")
    doc.add_page_break()

    h1(doc, "一、实训时间")
    p(doc, "2026年10月12日至10月23日，共2周（10个工作日）。项目实现、真实指标复现、截图采集与报告整理于2026年12月27日完成，Git提交时间以仓库记录为准。")

    h1(doc, "二、实训地点")
    p(doc, "电子信息楼 C408 大数据实验室。")

    h1(doc, "三、实训目的")
    p(doc, "本次大数据综合实训要求独立交付一个可运行、可复核的项目：学生负责定义问题、选择架构、编写和审查关键代码、验证结果，并能说明 AI 建议的适用条件与风险。实训不只是“把代码跑起来”，而是用数据、测试、版本历史和过程记录证明结果可信。")
    p(doc, "我选择的题目是任务书中的第 06 项“基于卷积神经网络的手写数字识别系统”。手写数字识别是经典任务，但要把“识别系统”做成可复核的工程，至少需要回答：数据来自哪里、训练/测试如何划分、模型在测试集上真实表现如何、误判是什么样、交互输入与训练分布不一致时如何处理。本项目围绕这四个问题展开，最终形成“训练—评估—推理—误判分析—Web 展示”的闭环。")
    p(doc, "同时，实训要求比较两种 AI 协作方案，保留设计和实现/测试两个环节的决策记录，并使用 Git 或 GitHub 等工具管理版本与进度。本项目采用本地 Git 分支与合并、pytest 回归测试和 AI 决策记录作为过程证据；具体说明见第四部分。")

    h1(doc, "四、实训内容")
    h2(doc, "4.1 需求分析与验收条件")
    p(doc, "项目用户是指导教师与需要完成识别实验的学生/开发者；输入是浏览器画布绘制的手写数字，以及 MNIST 测试集中的真实图片；输出是识别数字、置信度、10 类概率、推理耗时，以及测试集指标与误判样本。需求与验收条件如下表。")
    table(doc, "表1 需求与验收条件", [
        ["项目", "需求", "验收条件"],
        ["数据", "公开 MNIST，60,000 训练/10,000 测试", "文件可下载，训练/测试严格分离"],
        ["模型", "卷积神经网络完成 10 分类", "测试集 accuracy ≥ 98%"],
        ["系统", "浏览器识别 + 后端推理", "页面 fetch 真实 /api/predict，非写死"],
        ["可解释", "指标、混淆矩阵、误判样本", "10,000 张测试的混淆矩阵与 12 个误判"],
        ["工程质量", "测试、Git、设计文档", "pytest 通过、提交历史与文档可查"],
    ])
    p(doc, "选 06 号题目的理由是：MNIST 是公开数据集，可在本地离线复现；CNN 与图像任务匹配；准确率、宏 F1、误判样本都可量化；与任务书“展示测试集指标和误判样本”的成果示例完全对应。没有使用预训练模型，也没有用合成图片替代真实测试数据。")

    h2(doc, "4.2 数据来源与预处理")
    p(doc, "数据使用 MNIST 手写数字数据集（LeCun 等发布），通过 TensorFlow/Keras 公开镜像下载到 data/mnist.npz。数据包含 60,000 张训练图、10,000 张测试图，28×28 灰度，类别 0–9。下载脚本为 data/download_data.py，实际文件大小约 11.5 MB。")
    p(doc, "训练数据没有人为填补缺失值，因为 MNIST 本身没有缺失字段。预处理包括：像素除以 255；按训练集常用的均值 0.1307、标准差 0.3081 标准化；输入 CNN 时增加单通道维度。评估严格使用官方 10,000 张测试集，测试集不参与训练、不用于挑选 epoch。")
    p(doc, "对于网页画布和上传图片，额外做分布对齐：若四角背景均值大于 0.5，则先反色；用阈值 0.12 裁剪前景包围盒；按最长边缩放到 20 像素；放入 28×28 黑色画布中央，并按质心平移对齐。这个步骤与训练数据的“黑底白字、居中、约 20×20 前景”保持一致。")

    h2(doc, "4.3 系统总体设计")
    p(doc, "系统采用“浏览器前端—FastAPI 服务—PyTorch 模型—数据/产物”的四层结构。总体架构如图1。前端负责交互和展示，服务层负责 HTTP 接口和图片预处理，算法层负责加载 mnist_cnn.pth 做推理，数据与产物层保存 MNIST、指标、混淆矩阵和误判清单。")
    figure(doc, ROOT / "docs" / "architecture.png", "图1 系统总体架构（PyTorch CNN、FastAPI、浏览器与证据文件）", 16.0)
    p(doc, "前端 index.html 使用 Canvas 280×280 黑底画布，调用 POST /api/predict；后端返回 prediction、confidence、probabilities、low_confidence、top2_gap latency_ms；页面把结果渲染成数字、概率条和提示。模型评估区直接展示 artifacts/confusion_matrix.png 与 training_curve.png，误判画廊从 /api/misclassified 读取。")
    table(doc, "表2 主要模块与职责", [
        ["模块", "文件", "职责"],
        ["数据", "data/download_data.py", "下载 MNIST，保存 mnist.npz"],
        ["模型", "src/model.py", "DigitCNN、标准化、张量转换"],
        ["训练", "src/train.py", "训练、测试、指标、误判、图表"],
        ["服务", "app/app.py", "加载 .pth，提供识别/样例/指标接口"],
        ["前端", "app/static/index.html", "画布、概率条、混淆矩阵、误判画廊"],
        ["测试", "tests/test_backend.py", "指标/模型/预处理/接口/低置信度回归"],
    ])

    h2(doc, "4.4 详细设计")
    p(doc, "模型是两个卷积块加两个全连接层的轻量 CNN。卷积块分别为 Conv2d(1,16,3)+BN+ReLU+MaxPool 与 Conv2d(16,32,3)+BN+ReLU+MaxPool；展平后接 Linear(1568,64)、ReLU、Dropout(0.25)、Linear(64,10)。参数量约 10.6 万，CPU 单张推理约 1–2 ms，训练 3 个 epoch 约 39.4 秒。")
    table(doc, "表3 模型结构与训练配置", [
        ["项目", "取值", "说明"],
        ["卷积块", "2 个（16/32 通道）", "提取局部笔画特征"],
        ["全连接", "1568→64→10", "分类输出 logits"],
        ["损失", "CrossEntropyLoss", "多分类"],
        ["优化器", "Adam, lr=0.001", "batch=128"],
        ["训练", "3 epochs, seed=42", "CPU"],
        ["测试集", "10,000 张", "准确率 0.9876，宏 F1 0.9875"],
    ])
    p(doc, "接口方面：GET /api/health 返回服务/模型/数据状态；GET /api/metrics 返回真实指标；GET /api/sample?index=0 返回测试集某张图和标签；GET /api/misclassified 返回 12 条真实误判；POST /api/predict 接收 data URL，返回 10 类概率。具体接口和异常处理见 docs/详细设计.md，正式报告不重复贴全部代码。")
    p(doc, "防错设计：若模型/数据文件缺失返回 503 并提示先训练/下载；图片解码失败返回 400；空白画布虽然仍会前向计算，但会通过 low_confidence 标记提醒，不把“猜一个数字”当作可信结果。")

    h2(doc, "4.5 AI 工具、智能体与大模型选择")
    p(doc, "本次实训实际使用 DeepSeek Harness Agent（deepseek-flash）作为编码智能体，它能读写文件、执行终端命令、调用浏览器截图工具。与“单轮对话式 AI”相比，工具型 Agent 可以直接训练、测试、截图，适合这种需要多次运行的实训项目；但它的权限也更大，必须用 Git 和测试兜底。两种方案的比较见表4，实际决策记录见 docs/ai_logs/。")
    table(doc, "表4 两种 AI 协作方案比较", [
        ["维度", "方案A：单轮对话", "方案B：工具型编码 Agent（采用）"],
        ["工具/智能体", "浏览器对话，无工具", "Harness Agent + 文件/终端/截图"],
        ["大模型", "DeepSeek 对话模型", "DeepSeek Harness（deepseek-flash）"],
        ["优点", "适合概念和片段", "可直接完成训练、测试、证据采集"],
        ["风险", "代码未验证容易出错", "权限大，需 Git/测试/人工复核"],
        ["本项目使用", "比较方案与理论确认", "代码、训练、测试、截图、文档"],
    ])
    figure(doc, ROOT / "screenshots" / "03_ai_worklog.png", "图2 AI 协作记录（设计阶段与测试阶段的提示词、AI回复与人工决策）", 15.0)
    p(doc, "人机分工：本人确定选题、验收条件、最终提交内容和是否采纳建议；AI 负责工程脚手架、模型/训练脚本、服务与前端、测试、截图与文档初稿。对 AI 的输出，本人通过真实运行结果复核：例如不采信聊天里的“准确率”，而是以 artifacts/metrics.json 的 0.9876 为准。")
    p(doc, "AI 风险控制：第一，AI 生成的代码必须能跑测试；第二，训练/测试划分、指标、误判清单必须以文件为准；第三，截图来自真实运行（本报告的系统截图由 headless Edge 访问本地运行中的服务得到），不使用生成式图片；第四，范围限定在 MNIST，不把准确率外推到任意手写场景。")

    h2(doc, "4.6 项目管理与开发里程碑")
    p(doc, "项目使用 Git 管理：main 为主分支，feature/confidence-guard 为特性分支，完成后合并；提交记录可查。项目已创建公开 GitHub 仓库：https://github.com/yuxinran2023/mnist-cnn-recognition ，并推送完整历史；文档更新分支 docs/repository-link 提交了 Pull Request #1，GitHub Actions CI 运行通过。任务与进度用项目看板记录（本地等效工具，见 docs/项目看板.html）。")
    table(doc, "表5 里程碑与完成情况", [
        ["里程碑", "任务书计划", "实际完成"],
        ["M1", "选题、调研、立项和 AI 试用", "选题 06；MNIST 下载；需求确定"],
        ["M2", "需求评审、总体与详细设计", "总体/详细设计、架构图完成"],
        ["M3", "实现、集成、测试和修正", "CNN、FastAPI、前端、pytest 6 项通过"],
        ["M4", "发布、复现、报告和答辩", "一键启动、截图、报告与证据归档"],
    ])
    figure(doc, ROOT / "screenshots" / "02_project_board.png", "图3 项目看板：待办、进行中、已完成与合并提交", 15.0)
    figure(doc, ROOT / "screenshots" / "07_github_repo.png", "图4 GitHub 仓库页面（yuxinran2023/mnist-cnn-recognition，main 分支与提交历史）", 15.0)
    figure(doc, ROOT / "screenshots" / "06_github_actions.png", "图5 GitHub Actions CI 通过截图（Pull Request #1，test job success）", 15.0)
    p(doc, "实际执行记录：下载 MNIST 后训练 3 epoch，测试准确率 0.9876、宏 F1 0.9875、错误 124 张；随后搭建 FastAPI 和页面，用真实测试样例验证接口；再补低置信度保护和回归测试。计划与实际的主要偏差是：模型在空白画布上仍有输出，于是增加了低置信度保护；GitHub 远程仓库在补充凭据后已完成创建与推送，PR 触发 CI 通过。")

    h2(doc, "4.7 关键改动、差异与验证")
    p(doc, "独立完成的一项关键改动是“空白画布的置信度保护”。联调时用空白黑图请求 /api/predict，模型输出 8、置信度 0.7647；如果不处理，用户空画布也会得到看似正常的识别结果。于是我在 API 中增加 low_confidence 与 top2_gap，在前端显示“低置信度，请重画”，并新增一条 pytest 用例。")
    p(doc, "改动前只有 prediction/confidence/probabilities/latency_ms；改动后增加：top2=排序后的第二大概率；low_confidence = confidence<0.90 或 confidence-top2<0.05；API 返回 low_confidence 与 top2_gap；前端提示。Git 提交 05a4683（特性分支）与 16bac5a（合并）保存了差异，可用 git show 查看。")
    p(doc, "测试中出现过一次失败：最初断言 top2_gap<0.05，但空白图实际 top2_gap=0.6845，真正的触发条件是 confidence=0.7647<0.90。分析后修改断言并重跑 6 passed。这个过程说明测试断言要对应设计条件，而不是为了“通过”而随意改模型。")

    h2(doc, "4.8 质量控制与测试")
    p(doc, "测试分为自动化与手动联调。自动化使用 pytest，覆盖真实指标、模型前向形状、白底图片预处理、测试集样例识别、误判清单存在性、空白画布低置信度保护，共 6 个用例；手动联调用真实 HTTP 请求验证 health、metrics、sample、predict。")
    table(doc, "表6 自动化测试用例与结果", [
        ["用例", "验证内容", "结果"],
        ["test_metrics_are_real_and_above_98_percent", "10,000 测试、准确率≥98%、错误 124", "通过"],
        ["test_model_forward_shape_and_parameters", "输出形状 (2,10)，参数量合理", "通过"],
        ["test_preprocess_handles_white_background_image", "白底黑字反色后识别为 7", "通过"],
        ["test_predict_endpoint_function_on_dataset_sample", "测试集第 0 张识别正确、概率和≈1", "通过"],
        ["test_misclassified_artifacts_exist", "12 条误判真实存在", "通过"],
        ["test_low_confidence_guard_flags_blank_canvas", "空白画布标记低置信度", "通过"],
    ])
    p(doc, "测试记录保存在 artifacts/pytest_record.txt，最近一次输出为 “6 passed in 2.82s”；本地 CI 运行记录与 .github/workflows/ci.yml 采用相同 pytest 命令。图6 为本地测试记录截图；GitHub Actions 的实际 PR 运行成功截图见图5。")
    figure(doc, ROOT / "screenshots" / "04_ci_tests.png", "图6 本地 CI 测试记录（pytest 6 passed；训练指标与 Git 提交）", 15.0)
    p(doc, "手动检查：服务启动后 /api/health 返回 status=ok、model=true、data=true；/api/metrics 返回 test_accuracy=0.9876、wrong=124；测试集第 0–4 张样例分别识别为 7、2、1、0、4，与标签一致；前端识别第 0 张样例显示 7、置信度 100%。")

    h2(doc, "4.9 项目交付与运行效果")
    p(doc, "项目目录 mnist_cnn_project/ 包含数据下载脚本、模型、训练脚本、FastAPI 服务、前端、pytest、设计文档、AI 记录和截图。复现步骤：安装 requirements.txt；运行 python data/download_data.py；运行 python src/train.py --epochs 3；运行 python -m uvicorn app.app:app --host 127.0.0.1 --port 8000；浏览器打开 http://127.0.0.1:8000。Windows 可双击 run_app.bat（已转为 CRLF/GBK，避免 cmd 解析失败）。")
    figure(doc, ROOT / "screenshots" / "01_system_main.png", "图7 系统运行界面（真实测试样例识别、置信度保护、模型评估与误判画廊）", 15.2)
    p(doc, "图7 中左侧是 MNIST 测试集第 0 张真实图片（标签 7），画布载入后点击识别，页面显示 7、置信度 100%、推理 4.86 ms；右侧是混淆矩阵与训练曲线；下方 12 张图是测试集中模型真实误判的样本。页面加载后访问了 /api/metrics、/api/sample、/api/predict，不是前端写死数字。")
    table(doc, "表7 最终指标", [
        ["指标", "数值", "说明"],
        ["训练/测试样本", "60,000 / 10,000", "MNIST 官方划分"],
        ["测试准确率", "98.76%", "9,876/10,000"],
        ["宏平均 F1", "0.9875", "10 类宏平均"],
        ["错误数", "124", "真实误判"],
        ["训练时间", "39.4 s", "CPU, 3 epochs"],
        ["单张推理", "约 1–5 ms", "CPU，依赖输入尺寸"],
    ])

    h2(doc, "4.10 误判样本分析")
    p(doc, "误判不是人为挑选的“好看错误”，而是全部 10,000 张测试中预测与真实标签不一致的真实记录。图8 显示测试集误判中置信度最高的 12 张；可见错误主要发生在形近数字之间，如 7→2、8→0、9→4、6→5 等。原因是 3 个 epoch 的轻量 CNN 对笔画粗细、倾斜和局部缺失仍不够鲁棒；这也解释了为什么报告不能把 98.76% 说成“对所有手写都能达到”。")
    figure(doc, ROOT / "artifacts" / "misclassified.png", "图8 测试集真实误判样本（置信度最高的 12 张）", 14.0)
    figure(doc, ROOT / "artifacts" / "confusion_matrix.png", "图9 测试集混淆矩阵（10,000 张，真实类别 vs 预测类别）", 13.0)
    p(doc, "按照每类指标，数字 9 的召回率最低（0.9653），数字 8 的召回率 0.9805，数字 0 的召回率最高（0.9969）。后续可以增加旋转/缩放增强、增加卷积通道、在更大手写集上验证，并考虑将误判样本的原因分类（倾斜、断笔、形近）做成分析标签。")

    h1(doc, "五、实训小结或体会")
    p(doc, "这次实训最大的收获，是从“会调用 API”转向了“能对结果负责”。以前做识别实验，看到 98% 的准确率就结束了；这次必须解释数据是什么、测试集有多少张、错误在哪里。训练脚本把 10,000 张测试集全部跑完，得到 124 个错误，并把置信度最高的 12 个误判做成画廊。这个过程让我明白：准确率是一个数字，误判分析才是系统能不能被人信任的原因。")
    p(doc, "第二个体会是 AI 协作必须有边界。工具型智能体可以直接改文件、跑训练、截图，效率很高，但它也会给出“看起来合理”的建议。比如空白画布仍然输出 8、置信度 0.7647，如果不测试就不会发现；增加 low_confidence 后，测试断言一开始也写错了，后来根据实际 top2_gap=0.6845 修改。这让我意识到，人需要负责定义验收条件、审阅关键改动、用真实结果验证 AI 输出，而不是把“AI 说的”当成结论。")
    p(doc, "第三，项目管理不是形式。Git 的分支/合并让我能把“加置信度保护”和“补文档”分开；pytest 让我在改代码后确认原来的指标、预处理、误判清单仍然正常。项目已推送到 GitHub，通过 Pull Request 触发 CI；提交历史、测试记录和截图都能追溯。以后做更大的项目，应该在开始阶段就把仓库、Issue、验收标准和测试写好，而不是最后补材料。")
    p(doc, "我也认识到模型的局限：98.76% 只是在 MNIST 10,000 张测试集上的结果，不是对任意真实手写的保证。轻量 CNN 只训练 3 个 epoch，错误集中在形近数字；提高精度不是唯一目标，还要说明数据范围、失败样本和部署风险。后续计划：加入数据增强并在真实手写数据上复测；补一个“误判原因”页面；继续在 GitHub 上用 Pull Request 和 Actions 管理版本与测试；继续保留 AI 决策记录，避免只展示结果不展示过程。")
    p(doc, "在具体实现上，我对“工程闭环”的理解也发生了变化。最开始以为识别系统就是训练一个模型，再把模型接到网页上；真正做起来才发现，训练和推理之间最容易出问题的是输入分布。训练时用的是 MNIST 的黑底白字、28×28、数字居中、前景约 20×20；而用户在网页画布上写字时，画布是 280×280，笔迹大小、位置和背景都可能不同。如果直接把画布图片送进模型，准确率会明显下降。为此我把预处理写成了独立函数：先判断背景颜色并反色，再找前景包围盒，等比缩放，放到 28×28 画布中央，最后按质心平移。这个过程写起来不复杂，但它决定了系统演示时“看起来准不准”。我也因此理解，模型精度只是系统质量的一部分，数据管道和前后处理的一致性同样重要。")
    p(doc, "另一个收获是学会看指标背后的含义。准确率 98.76% 看起来很高，但错误仍有 124 张；如果只看总准确率，就会忽略数字 9 的召回率只有 0.9653，也会看不到误判主要集中在 7 与 2、8 与 0、9 与 4 这些形近数字之间。报告里把误判样本全部列出来，比单独写一个准确率更有说服力，也更能指导后续改进：是数据增强不够，还是模型容量不够，还是手写分布与 MNIST 原本就不同。以后做类似任务，我会先定义好“哪些算成功、哪些算失败”，再开始调参，而不是不断刷一个平均数。")
    p(doc, "在团队协作和工程规范方面，虽然这次是个人项目，但 Git 的分支、提交和合并让我体会到了“改动可追溯”的价值。置信度保护这项改动单独建了 feature/confidence-guard 分支，测试失败和修正都在提交记录里；如果以后和别人合作，这种粒度就可以直接对应 Issue 和 Pull Request。截图、测试记录和设计文档在提交前都要和代码对应，不能最后凭记忆补。我还把“项目立项、看板、AI 决策、测试、最终版本”这些证据按任务书 E1–E6 的思路整理到不同文件里，方便教师抽查时定位。这个过程虽然多花了时间，但答辩时能直接定位到文件、提交和运行结果，比口头解释可靠得多。")
    p(doc, "我也认识到模型的局限：98.76% 这样的数字不能脱离测试集单独使用。本次的 98.76% 是在 MNIST 官方 10,000 张测试图上得到的，而且只训练了 3 个 epoch；如果拿到真实场景里的手写体，笔迹粗细、倾斜角度、背景、光照和书写习惯都不同，表现可能下降。之所以把 12 张误判样本和混淆矩阵放在报告里，不是为了“炫耀准确率”，而是为了让读者知道模型在哪些类别上更容易出错，以及怎样改进。后续我会加入旋转、平移、缩放等数据增强，或者尝试更大的卷积通道，在独立手写测试集上再评估，而不是只在这个数据集上继续刷分。")
    p(doc, "最后，这次实训让我把“大数据项目”真正落成一条可复现的链路：公开数据下载、训练评估、服务化、前端交互、测试与文档。虽然系统规模不大，但每个数字都有来源、每个截图都能对应运行结果、每个 AI 建议都经过验证。对我个人来说，这次最大的变化不是多写了多少代码，而是开始用“别人能否复现、能否质疑、能否继续维护”的标准来要求自己的作品。这是我认为最有价值的收获。")

    h1(doc, "六、参考文献")
    refs = [
        "[1] LECUN Y, BOTTOU L, BENGIO Y, et al. Gradient-based learning applied to document recognition[J]. Proceedings of the IEEE, 1998, 86(11): 2278-2324.",
        "[2] LECUN Y, CORTES C, BURGES C J C. The MNIST database of handwritten digits[EB/OL]. http://yann.lecun.com/exdb/mnist/.",
        "[3] GOODFELLOW I, BENGIO Y, COURVILLE A. Deep Learning[M]. Cambridge: MIT Press, 2016.",
        "[4] 周志华. 机器学习[M]. 北京: 清华大学出版社, 2016.",
        "[5] PASZKE A, GROSS S, MASSA F, et al. PyTorch: An imperative style, high-performance deep learning library[C]//NeurIPS, 2019: 8024-8035.",
        "[6] KINGMA D P, BA J. Adam: A method for stochastic optimization[C]//ICLR, 2015.",
        "[7] IOFFE S, SZEGEDY C. Batch normalization: Accelerating deep network training by reducing internal covariate shift[C]//ICML, 2015: 448-456.",
        "[8] SRIVASTAVA N, HINTON G, KRIZHEVSKY A, et al. Dropout: A simple way to prevent neural networks from overfitting[J]. Journal of Machine Learning Research, 2014, 15: 1929-1958.",
        "[9] FastAPI. FastAPI documentation[EB/OL]. https://fastapi.tiangolo.com/.",
        "[10] 江西水利电力大学. 大数据综合实训任务书[Z]. 2026.",
    ]
    for ref in refs:
        para = doc.add_paragraph()
        para.paragraph_format.left_indent = Pt(24)
        para.paragraph_format.first_line_indent = Pt(-24)
        para.paragraph_format.space_after = Pt(2)
        set_font(para.add_run(ref), size=10.5)

    h1(doc, "七、指导教师评阅")
    table(doc, "指导教师评语", [["指导教师评语：\n\n\n\n\n\n指导教师签名：　　　　　　日期：　　年　　月　　日"]])
    table(doc, "成绩评定", [["项目", "分值", "得分"], ["点到考勤", "30", ""], ["实训报告", "30", ""], ["平时表现", "30", ""], ["总结汇报", "10", ""]])

    doc.save(BODY)


def add_page_numbers(doc: Document) -> None:
    for sec in doc.sections:
        footer = sec.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        add_field(p, "PAGE", "1")
        for r in p.runs:
            set_font(r, size=10.5)


def compose() -> None:
    from docxcompose.composer import Composer
    # 任务书副本加一个分页
    tb = Document(str(TASKBOOK))
    tb.add_page_break()
    tb_path = OUTDIR / "taskbook_break.docx"
    tb.save(tb_path)

    master = Document(str(COVER))
    composer = Composer(master)
    composer.append(Document(str(tb_path)))
    composer.append(Document(str(BODY)))
    doc = composer.doc
    add_page_numbers(doc)
    doc.save(FINAL)
    print("saved", FINAL)


if __name__ == "__main__":
    make_cover()
    make_body()
    compose()
