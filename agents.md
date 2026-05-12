# Dog Man 6 英文教学课件制作指南

> 项目: 《Dog Man: Brawl of the Wild》英文教学课件
> 源文件: `C:\Users\15787\Desktop\book1\Dog_Man_6.pdf`
> 全书: 225页, 11个正文章节 + 前言 + 附录

---

## 完整工作流程

```
Step 1: 准备环境
  → 安装依赖 (PyMuPDF, Pillow, pytesseract + Tesseract OCR引擎)
  → 确认PDF存在, 测试OCR可用性
  
Step 2: 提取目录
  → OCR提取前15页找到目录页 (第5页为目录)
  → 确认各章节起始页码
  
Step 3: 批量OCR提取全文
  → 按章节分批提取 (每批OCR识别)
  → 保存到 extracted_text/ 目录
  
Step 4: 整理教学素材
  → 逐章阅读OCR文本
  → 提取词汇 (8-15个/章)、短语 (5-8个/章)、例句 (5-8个/章)
  → 保存为 analysis/*.json
  
Step 5: 生成HTML课件
  → 批量生成所有章节的HTML页面
  → 更新首页导航链接
  → 生成 style.css 全局样式
  
Step 6: Git提交
  → 配置 .gitignore (忽略 *.pdf, extracted_text/, 临时截图等)
  → 提交 courseware/ + analysis/ + 脚本
```

---

## 目录结构 (已确认)

| 页码 | 内容 |
|:---:|------|
| 5 | Fore-Foreword: Dog Man: Behind the Profundity |
| 8 | Foreword: George and Harold's Recap |
| **13** | **第1章: Two Messages** |
| 29 | 第2章: The Sad Guys |
| 52 | 第3章: Things Get Worse! |
| 67 | 第4章: A Buncha Stuff That Happened Next |
| 83 | 第5章: Dog Jail Blues |
| **93** | 第6章: Even More Stuff Happens! |
| 113 | 第7章: Girl Power! |
| 122 | 第8章: Help Is on the Way |
| 147 | 第9章: Dog Man: The Major Motion Picture |
| **171** | 第10章: The Great Cat's Bee |
| 201 | 第11章: March of the Misfits |
| 210 | Sarah Hatoff News Blog + How to Draw |

---

## 可用脚本

### 环境准备
```bash
# Tesseract OCR引擎 (Windows)
winget install --id UB-Mannheim.TesseractOCR -e

# Python依赖 (已安装)
pip install PyMuPDF Pillow pytesseract
```

### 工具脚本 (按执行顺序)

| 脚本 | 功能 | 输出 |
|------|------|------|
| `check_chapters.py` | 提取指定页快速查看内容 | 终端输出 |
| `extract_foreword_ch1.py` | 提取前言+第1章(示例) | `extracted_text/foreword_raw.txt` |
| `extract_all_chapters.py` | 批量提取全部11章+附录 | `extracted_text/chapter*_raw.txt` |
| `save_chapter_pages.py` | 保存章节标题页截图 | `chapter_screenshots/` |
| `generate_html.py` | 从JSON数据批量生成HTML课件 | `courseware/*/index.html` |

### 关键参数
- **Tesseract路径**: `C:\Program Files\Tesseract-OCR\tesseract.exe`
- **OCR DPI**: 300 (平衡速度与精度)
- **OCR语言**: `eng` (英文)
- **PDF总页数**: 225页 (0-based索引: 0-224)

---

## 课件结构 (最终产出)

```
courseware/
├── index.html              ← 首页 (全部章节导航)
├── style.css               ← 全局样式
├── foreword/               ← 前言 (p.5-12)
├── chapter01/ ~ chapter11/ ← 第1-11章
└── appendix/               ← 附录 (新闻+绘画教程)
```

### 每章课件包含
- **Vocabulary** (8-15个核心单词: 英文 + 中文释义 + 书中例句)
- **Phrases** (5-8个常用短语: 短语 + 释义 + 例句)
- **Sentences** (5-8个经典例句: 英中对照)
- **章节小结** (内容概括 + 数量统计)

### 词汇选取标准
- 优先常用词汇 (名词/动词/形容词)
- 优先重复出现的词汇
- 标注难度适中的词汇
- 适合小学生/初学者水平

---

## 已知问题 & 注意事项

1. **OCR局限**: 《Dog Man》是漫画书, 文字在气泡中, 艺术字体可能导致少量识别错误
2. **Tesseract依赖**: 需先在系统安装Tesseract OCR引擎 (winget安装后路径在 `C:\Program Files\Tesseract-OCR\`)
3. **PDF类型**: 图片型PDF (非文本型), 必须通过OCR处理, 不能直接提取文字
4. **漫画特殊页面**: Flip-E-Rama动画页、全页插画等OCR结果为空白, 属于正常现象
5. **Python编码**: Windows下运行脚本时注意文件编码 (使用 `encoding='utf-8'`)

---

## 其他信息

- **Git仓库**: 已初始化, 已提交42个文件
- **.gitignore**: 忽略 *.pdf, extracted_text/, chapter_screenshots/, __pycache__/, .minimax/
- **旧文件保留**: `teaching_guide.html`, `analysis_data.json`, `analyze.py`, `doc.md` 为之前版本遗留, 暂未删除

---

## Skill 集成

已创建 `pdf-english-courseware` skill，用于从PDF漫画书通过OCR制作英文教学课件。

### 位置
- **VS Code Copilot agent**: `.agents/skills/pdf-english-courseware/SKILL.md`
- **Claude Code / OpenCode / Hermes**: `.claude/skills/pdf-english-courseware/SKILL.md`

### 触发关键词
> OCR提取、英文教学、课件制作、漫画书文字提取、词汇表生成

### 调用方式
支持该格式的agent在遇到上述关键词时会自动加载 skill 指令。
也可手动引用: 读取 `.claude/skills/pdf-english-courseware/SKILL.md` 获取完整流程。
