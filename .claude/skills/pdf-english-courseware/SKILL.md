---
name: pdf-english-courseware
description: "从PDF儿童英文漫画书（图片型PDF）中通过百度PaddleOCR提取文字，AI辅助整理词汇/短语/例句/对白，生成HTML英文教学课件。使用场景：OCR提取、英文教学、课件制作、漫画书文字提取、词汇表生成。包含完整的Python工具链：OCR提取→素材分析→HTML生成。依赖：百度PaddleOCR API + mmx CLI + Python。"
---

# PDF英文教学课件制作 Skill

> 适用于：图片型PDF（漫画/扫描版）→ 百度PaddleOCR提取 → AI辅助素材 → HTML课件

---

## 首次使用：检查环境

### 1. 配置文件

```bash
ls config.json || cp config.example.json config.json
```

确认 `config.json` 中已填入百度 OCR API token。没有？去 [PaddleOCR](https://aistudio.baidu.com/) 申请。

### 2. AI 素材工具（可选）

```bash
mmx --version || npm install -g mmx-cli
mmx auth login
```

---

## 完整工作流

### Step 1: OCR 提取

```bash
python baidu_ocr_pipeline.py Dog_Man_X.pdf
```

- 上传 PDF → 百度 PaddleOCR-VL-1.5 → 下载 JSON + Markdown
- 输出：`baidu/Dog_Man_X_by_PaddleOCR-VL-1.5.json`
- 已有结果自动跳过，加 `--force` 强制重来

### Step 2: 确认章节页码

用 Read 工具查看 OCR 结果前几页，或渲染 PDF 页面截图目视确认。

已知章节配置见 `split_baidu.py` 的 `BOOKS` 字典和 `agents.md`。

### Step 3: 按章分割

先在 `split_baidu.py` 的 `BOOKS` 字典中添加新书章节页码范围，然后：

```bash
python split_baidu.py dogmanX
```

输出：`ocr_split_baiduX/chapter*.txt`

### Step 4: 制作教学素材

**AI 辅助（推荐）**：

```bash
# 先用 Read 工具读一遍 OCR 原文以确认质量
# 然后单章生成：
python ai_draft_materials.py dogmanX chapter01
# 或全书批量：
python ai_draft_materials.py dogmanX --all
```

**手动编辑**：在 `analysis_dogmanX/chapterXX_data.json` 中创建 JSON。

**JSON 格式和质量底线**参见 `book-to-courseware-skill/SKILL.md`。

### Step 5: 生成 HTML

复制一份 `generate_html_dogman2.py` → `generate_html_dogmanX.py`，修改 `BookConfig` 和 `CHAPTERS` 配置：

```bash
python generate_html_dogmanX.py
```

引擎：`courseware_engine.py`（统一渲染引擎）。

### Step 6: 更新首页

编辑 `courseware/index.html`，添加新书卡片入口。

---

## 速查

```bash
# 新书完整流程
python baidu_ocr_pipeline.py Dog_Man_X.pdf          # 1. OCR
# 编辑 split_baidu.py BOOKS 字典                      # 2. 配置章节页码
python split_baidu.py dogmanX                         # 3. 分割
python ai_draft_materials.py dogmanX --all            # 4. AI素材
# 创建 generate_html_dogmanX.py 配置 BookConfig       # 5. 配置生成器
python generate_html_dogmanX.py                       # 6. 生成HTML
# 编辑 courseware/index.html                          # 7. 更新首页
```

## 关键脚本

| 脚本 | 功能 |
|------|------|
| `baidu_ocr_pipeline.py` | PDF → 百度OCR |
| `split_baidu.py` | 按章分割 |
| `ai_draft_materials.py` | AI 辅助素材生成 |
| `courseware_engine.py` | HTML 渲染引擎 |
| `generate_html_dogmanX.py` | 单书生成入口 |

## 常见坑

- 百度 OCR 返回 **JSONL**（每行一个 JSON），不是 JSON 数组
- PDF 页索引 0-based，`BOOKS` 配置用 1-based 页码
- 章节详情页 CSS 路径 `../../style.css`（3层深度），目录页 `../style.css`（2层）
- `config.json` 已 gitignore，不会泄露
- AI 素材生成后需人工校对，OCR 可能有误
