---
name: book-to-courseware
description: "将PDF英文儿童漫画书通过百度PaddleOCR提取文字 → AI辅助整理词汇/短语/例句/对白 → 生成漫画风格HTML英文教学课件。适用场景：OCR提取、英文教学课件制作、漫画书文字提取、词汇表生成。依赖：百度PaddleOCR API + mmx CLI + Python工具链。"
---

# Book to Courseware · 英文教学课件生成

> 将任意 PDF 英文书籍（漫画/绘本/章节书）转化为结构化英文教学 HTML 课件。

## 前置条件

### 1. 配置文件

```bash
cp config.example.json config.json
```

编辑 `config.json`，填入百度 OCR API token：

```json
{
  "baidu_ocr": {
    "token": "你的百度API token"
  }
}
```

### 2. AI 素材生成（可选）

如果需要 AI 辅助生成教学素材：

```bash
npm install -g mmx-cli
mmx auth login
```

### 3. Python 环境

```bash
pip install requests
```

---

## 工作流程

```
PDF 输入
    │
    ▼
Step 1: 百度 PaddleOCR 提取  ──→  baidu/xxx.json
    │
    ▼
Step 2: 确认章节页码          ──→  章节页码范围
    │
    ▼
Step 3: 按章分割 OCR 文本      ──→  ocr_split_baiduX/chapter*.txt
    │
    ▼
Step 4: 制作教学素材           ──→  analysis_dogmanX/chapter*_data.json
    │                              (手动 or AI辅助: ai_draft_materials.py)
    ▼
Step 5: 生成 HTML 课件         ──→  courseware/dogmanX/
    │
    ▼
Step 6: 更新首页入口           ──→  courseware/index.html
```

---

## Step 1: PDF → OCR

**脚本**: `baidu_ocr_pipeline.py`

```bash
python baidu_ocr_pipeline.py Dog_Man_X.pdf
```

- 上传 PDF 至百度 PaddleOCR-VL-1.5 在线 API
- 自动轮询等待完成（约 5-10 分钟 / 200+ 页）
- 输出：`baidu/Dog_Man_X_by_PaddleOCR-VL-1.5.json`（JSONL 格式，每 5 页一个 batch）
- 输出：`baidu/Dog_Man_X_by_PaddleOCR-VL-1.5.md`（Markdown 格式）

**已有结果跳过**：脚本自动检测已有结果并跳过。使用 `--force` 强制重新提交。

---

## Step 2: 确认章节结构

漫画书是图片型 PDF，内嵌文本层为乱码。章节页码需人工确认。

**方法 A**：渲染关键页为截图，目视检查章节标题页

```python
import fitz
doc = fitz.open('Dog_Man_X.pdf')
page = doc[8]   # 0-based index
pix = page.get_pixmap(dpi=200)
pix.save(f'page_{9}.png')
```

**方法 B**：查看 OCR 结果前 10 页，搜索 "Chapter" / "Contents" 关键词

**已有书籍章节配置**：见 `split_baidu.py` 中的 `BOOKS` 字典，以及 `agents.md` 中的完整页码表。

---

## Step 3: 按章分割

**统一脚本**: `split_baidu.py`

```bash
python split_baidu.py dogmanX
```

新增一本书只需在 `split_baidu.py` 的 `BOOKS` 字典中添加章节页码范围：

```python
'dogmanX': {
    'json_file': 'Dog_Man_X_by_PaddleOCR-VL-1.5.json',
    'pages': [
        ('foreword',   5, 12),
        ('chapter01', 13, 28),
        ...
    ],
},
```

输出：`ocr_split_baiduX/chapter*.txt`（每章一个纯文本文件）

---

## Step 4: 制作教学素材

在 `analysis_dogmanX/` 中创建每章的 JSON 数据文件。

### JSON 格式

```json
{
  "chapter01": {
    "title": "Chapter 1: Title",
    "pages": "13-28",
    "vocabulary": [
      {"word": "sitter", "meaning": "n. 临时照顾者", "example": "\"The Kitty Sitter\""}
    ],
    "phrases": [
      {"phrase": "special delivery", "meaning": "专递", "example": "\"Special Delivery!\""}
    ],
    "sentences": [
      {"english": "Original sentence.", "chinese": "中文翻译"}
    ],
    "dialogues": [
      {"english": "Dialogue text", "chinese": "中文翻译"}
    ]
  }
}
```

### 质量底线

| 类型 | 每章最低数量 |
|------|:----------:|
| vocabulary | ≥ 8 |
| phrases | ≥ 4 |
| sentences | ≥ 4 |
| dialogues | ≥ 5 |

### AI 辅助生成

**脚本**: `ai_draft_materials.py`，调用本地 mmx CLI（MiniMax M2.7）自动提取初稿，人工只需校对修改。

```bash
# 单章
python ai_draft_materials.py dogman2 chapter05

# 全书批量
python ai_draft_materials.py dogman2 --all
```

**原理**：读取 `ocr_split_baiduX/chapter*.txt` → 构造 prompt → `mmx text chat` → 解析 JSON → 存入 `analysis_dogmanX/chapter*_data.json`

**效率**：从零创作 → 校对修改，提升约 3-5 倍。

**注意**：每章必须 `Read` OCR 全文后再生成，禁止跳过文本直接套用固定模板。

### 章节标题映射

新增一本书需在 `ai_draft_materials.py` 的 `TITLES` 字典中添加章节标题。

---

## Step 5: 生成 HTML 课件

### 使用统一引擎

**引擎**: `courseware_engine.py`，提供 `BookConfig` 类和 `render_book()` 函数。

**模板**: `resources/book-config-template.py` — 复制到项目根目录，修改 `BookConfig` 和 `CHAPTERS` 即可。

```bash
# 1. 复制模板
cp book-to-courseware-skill/resources/book-config-template.py generate_html_dogmanX.py
# 2. 编辑 generate_html_dogmanX.py，修改 BookConfig + CHAPTERS
# 3. 运行
python generate_html_dogmanX.py
```

**独立渲染器**: `scripts/render_html.py` — 可脱离项目使用的自包含 HTML 渲染引擎。

### 素材 JSON 模板

见 `resources/chapter-schema.json` — 包含完整示例的章节数据模板。

### 输出结构

```
courseware/dogmanX/
├── index.html              # 章节目录页（CSS: ../style.css）
├── foreword/
│   └── index.html          # 章节详情页（CSS: ../../style.css）
├── chapter01/
│   └── index.html
└── ...
```

### UI 特性

- 漫画风格设计（Google Fonts: Bangers + Fredoka + Nunito）
- 词汇卡片 + 短语列表 + 例句/对白表格
- 🔊 Web Speech API 语音朗读
- 章节前后导航
- 响应式布局

---

## Step 6: 更新首页

编辑 `courseware/index.html`，添加新书的卡片入口链接 `dogmanX/index.html`。

---

## 脚本速查

| 脚本 | 功能 | 何时用 |
|------|------|--------|
| `baidu_ocr_pipeline.py` | PDF → 百度 OCR | 新书首次 OCR |
| `split_baidu.py` | 按章节分割 OCR 文本 | OCR 完成后 |
| `ai_draft_materials.py` | AI 辅助生成素材 JSON | 加速 Step 4 |
| `courseware_engine.py` | 统一 HTML 渲染引擎 | 被 generate 脚本调用 |
| `generate_html_dogmanX.py` | 单书 HTML 生成入口 | 素材就绪后 |
| `check_ocr_quality.py` | OCR 质量评估 | 怀疑 OCR 不准时 |
| `fix_css_path.py` | 修复 CSS 路径错误 | 路径 bug 时 |

## 配置点汇总

新增一本书需要修改的位置：

| 文件 | 位置 | 内容 |
|------|------|------|
| `split_baidu.py` | `BOOKS` 字典 | 章节页码范围 |
| `ai_draft_materials.py` | `TITLES` 字典 | 章节英文标题 |
| `generate_html_dogmanX.py` | `BookConfig` + `CHAPTERS` | 书名/颜色/章节列表 |

## 注意事项

1. 百度 OCR 返回 **JSONL**（每行一个 JSON），不是 JSON 数组 — 用 `for line in content.split('\n')` 解析
2. PDF 页索引是 **0-based**（p1 = 索引 0），`split_baidu.py` 的 `BOOKS` 使用 **1-based** 页码
3. markdown 字段可能是 `str` 或 `{"text": "...", "images": {...}}` dict
4. 漫画 OCR 特点：对话气泡独立成段，拟声词（CLANK、ZOOOOOO）会被识别，Flip-E-Rama 说明文字会混入正文
5. 章节详情页 CSS 路径：`../../style.css`（3 层深度）；章节目录页：`../style.css`（2 层深度）
6. `config.json` 已在 `.gitignore` 中，不会被提交

## 参考文档

- `references/config-guide.md` — config.json 配置详解、获取 API token、安装 mmx
- `references/pipeline-guide.md` — 管线技术细节、已知陷阱、已知章节页码、质量检查清单

## Skill 目录结构

```
book-to-courseware-skill/
├── SKILL.md                        # 核心技能定义
├── README.md                       # 用户文档
├── scripts/
│   └── render_html.py              # 独立 HTML 渲染器
├── references/
│   ├── config-guide.md             # 配置指南
│   └── pipeline-guide.md           # 管线参考 + 已知章节页码
└── resources/
    ├── chapter-schema.json         # 章节素材 JSON 模板
    └── book-config-template.py     # generate_html 脚本模板
```
