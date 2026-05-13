---
name: pdf-english-courseware
description: "从PDF儿童英文漫画书（图片型PDF）中通过OCR提取文字，整理词汇/短语/例句，生成HTML英文教学课件。使用场景：OCR提取、英文教学、课件制作、漫画书文字提取、词汇表生成。包含完整的Python工具链：OCR提取→素材分析→HTML生成。依赖：Tesseract OCR + PyMuPDF + pytesseract。"
---

# PDF英文教学课件制作 Skill

> 适用于：图片型PDF（漫画/扫描版）→ OCR提取 → 英文教学课件（HTML）

---

## 工作流程概览

```
Step 1: 准备环境
Step 2: 提取目录（找章节结构）
Step 3: 批量OCR提取全文
Step 4: 整理教学素材
Step 5: 生成HTML课件
Step 6: Git提交
```

---

## Step 1: 准备环境

### 安装依赖

```bash
# Tesseract OCR引擎 (Windows)
winget install --id UB-Mannheim.TesseractOCR -e

# Python库
pip install PyMuPDF Pillow pytesseract
```

### 环境检查

```python
import pytesseract
from PIL import Image
import fitz

# Tesseract路径
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 检查PDF
doc = fitz.open('path/to/book.pdf')
print(f'总页数: {doc.page_count}')

# 测试OCR效果
page = doc[0]
pix = page.get_pixmap(dpi=300)
img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
text = pytesseract.image_to_string(img, lang='eng')
print(text[:500])
doc.close()
```

### 判断PDF类型
- **文本型PDF** → 直接 `doc[i].get_text()` 提取
- **图片型PDF（漫画书）** → OCR处理（本skill默认场景）

---

## Step 2: 提取目录

OCR提取前15页，找到目录页，确认章节起始页码。

```python
for i in range(min(15, doc.page_count)):
    page = doc[i]
    pix = page.get_pixmap(dpi=200)
    img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
    text = pytesseract.image_to_string(img, lang='eng')
    print(f'===== 第{i+1}页 =====')
    print(text.strip()[:500])
```

### 章节划分参考（Dog Man 6 示例）
```
p.5   Fore-Foreword
p.8   Foreword
p.13  Chapter 1: Two Messages
p.29  Chapter 2: The Sad Guys
p.52  Chapter 3: Things Get Worse!
p.67  Chapter 4: A Buncha Stuff That Happened Next
p.83  Chapter 5: Dog Jail Blues
p.93  Chapter 6: Even More Stuff Happens!
p.113 Chapter 7: Girl Power!
p.122 Chapter 8: Help Is on the Way
p.147 Chapter 9: Dog Man: The Major Motion Picture
p.171 Chapter 10: The Great Cat's Bee
p.201 Chapter 11: March of the Misfits
p.210 Sarah Hatoff News Blog + How to Draw
```

---

## Step 3: 批量OCR提取全文

按章节分批OCR，每批20-30页，保存到 `extracted_text/` 目录。

### 关键参数
| 参数 | 值 |
|------|-----|
| OCR DPI | 300（平衡速度与精度） |
| OCR语言 | `eng`（英文） |
| Tesseract路径 | `C:\Program Files\Tesseract-OCR\tesseract.exe` |
| PDF页索引 | 0-based（第1页=索引0） |

### 核心提取代码
```python
def extract_chapter(doc, start_idx, end_idx, output_path):
    """按页索引范围提取章节文本"""
    chapter_text = []
    for i in range(start_idx, end_idx):
        page = doc[i]
        pix = page.get_pixmap(dpi=300)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img, lang='eng')
        chapter_text.append(f'===== 第{i+1}页 =====\n{text.strip()}\n')
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(''.join(chapter_text))
```

---

## Step 4: 整理教学素材

逐章阅读OCR文本，提取教学素材，保存为JSON。

### 每章素材要求
| 类型 | 数量 | 说明 |
|------|:----:|------|
| **Vocabulary** | 8-15个 | 英文 + 中文释义 + 书中原句 |
| **Phrases** | 5-8个 | 短语 + 释义 + 例句 |
| **Sentences** | 5-8个 | 英中对照经典例句 |
| **Dialogues** | 8-15段 | 角色对话 + 中文翻译 |

### 词汇选取原则
- 优先常用词汇（名词/动词/形容词）
- 优先重复出现的词汇
- 难度适中，适合小学生/初学者

### JSON数据格式
```json
{
  "chapterXX": {
    "title": "Chapter X: Title",
    "pages": "起始页-结束页",
    "vocabulary": [
      {"word": "example", "meaning": "释义", "example": "书中原句"}
    ],
    "phrases": [
      {"phrase": "phrase", "meaning": "释义", "example": "例句"}
    ],
    "sentences": [
      {"english": "原文", "chinese": "翻译"}
    ],
    "dialogues": [
      {"english": "对话原文", "chinese": "中文翻译"}
    ]
  }
}
```

---

## Step 5: 生成HTML课件

从JSON数据生成美观的HTML课件页面。

### 文件结构
```
courseware/
├── index.html              ← 首页（全部章节导航）
├── style.css               ← 全局样式
├── foreword/               ← 前言
├── chapter01/ ~ chapter11/ ← 各章节
└── appendix/               ← 附录
```

### 每章HTML包含
- 📝 **Vocabulary** — 词汇卡片网格
- 🔤 **Phrases** — 短语列表
- 💬 **Sentences** — 例句表格
- 🌟 **章节小结** — 内容概括 + 统计

### 首页导航
- 每章节显示：编号、标题、页码范围、简短描述
- 已完成状态标识 ✅
- 待制作状态标识 ⏳

---

## Step 6: Git提交

### .gitignore 配置
```
*.pdf                    # PDF源文件（大文件）
extracted_text/          # OCR原始文本（可重新生成）
chapter_screenshots/     # 临时截图
__pycache__/             # Python缓存
.minimax/                # 工具目录
toc_*.png                # 临时图片
.vscode/                 # 编辑器配置
.idea/
```

### 提交内容
- `courseware/` — HTML课件（核心产出）
- `analysis/` — JSON数据
- Python脚本工具
- `agents.md` + 项目文档

---

## 注意事项

1. **漫画书OCR局限**：文字在气泡中，艺术字体可能导致少量识别错误
2. **Flip-E-Rama页**：动画页OCR结果为空白，正常现象
3. **全页插画**：无文字页OCR结果为空白，跳过即可
4. **文件编码**：Windows下使用 `encoding='utf-8'`
5. **Tesseract需预装**：`winget install --id UB-Mannheim.TesseractOCR -e`

## 参考脚本

项目中的现有脚本（可按需复用）：
- `extract_foreword_ch1.py` — 示例：提取前2个章节
- `extract_all_chapters.py` — 批量提取全部章节
- `check_chapters.py` — 查看指定页内容
- `save_chapter_pages.py` — 保存章节标题页截图
- `generate_html.py` — 从JSON批量生成HTML
