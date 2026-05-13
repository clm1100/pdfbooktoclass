# Dog Man 英文教学课件制作工作流

> 项目根目录: `C:\Users\15787\Desktop\book1`

---

## 📌 核心结论

1. **PDF类型**: Dog Man是漫画书(图片型PDF), 内嵌文本层乱码无用, 必须用OCR提取
2. **OCR选择**: **百度 PaddleOCR-VL-1.5 在线API** >> Tesseract本地OCR
   - PaddleOCR识别漫画对话气泡中的文本效果极好
   - Tesseract对漫画体/手写体识别率很低
3. **基本流程**: PDF→百度OCR→分割章节→人工整理素材JSON→生成HTML课件
4. **目录结构**: 多书结构, 每本书放在 courseware/dogmanX/ 子目录下

---

## 📁 目录结构

```
book1/
├── courseware/                    # 课件HTML
│   ├── index.html                # 首页：多书选择入口
│   ├── style.css                 # 全局漫画风格CSS（所有书共用）
│   ├── dogman4/                  # Dog Man 4
│   │   ├── index.html            # 章节目录页
│   │   ├── foreword/index.html
│   │   ├── chapter01/index.html
│   │   └── ...
│   └── dogman6/                  # Dog Man 6
│       ├── index.html
│       ├── foreword/index.html
│       ├── appendix/index.html
│       └── ...
```

> **规则**: 每本书一个 `courseware/dogmanX/` 子目录，章节页深度为3层，CSS引用路径为 `../../style.css`；章节目录页深度为2层，CSS引用路径为 `../style.css`。
│
├── analysis_dogman4/             # Dog Man 4 素材JSON
├── analysis_dogman6/             # Dog Man 6 素材JSON
│
├── baidu/                        # 百度OCR原始结果
│   └── Dog_Man_X_by_PaddleOCR-VL-1.5.json
│
├── ocr_split_dogman4/            # 按章分割的文本
├── ocr_split/                    # Dog Man 6 OCR文本
│
├── *.pdf                         # PDF源文件 (被gitignore忽略)
├── chapter_screenshots/          # 页截图 (被gitignore忽略)
├── extracted_text/               # Tesseract旧结果 (被gitignore忽略)
│
├── 工具脚本:                     # 见下方说明
└── agents.md                     # 本文件
```

---

## 🚀 完整工作流

### Step 1: PDF → OCR (百度PaddleOCR在线API)

**脚本**: `baidu_ocr_pipeline.py`
```bash
python baidu_ocr_pipeline.py Dog_Man_X.pdf
```

**手动轮询**: `poll_ocr.py`
```bash
python poll_ocr.py <jobId> Dog_Man_X
```

**注意事项**:
- 上传24MB PDF约需30-60秒
- OCR处理261页约需5-10分钟
- 结果保存为 `baidu/Dog_Man_X_by_PaddleOCR-VL-1.5.json`
- **JSONL格式**: 每行一个JSON对象, 对应一个batch(5页)
- 每个JSON对象中: `result.layoutParsingResults[0].markdown.text` 是Markdown文本

### Step 2: 分析章节结构

**脚本**: `analyze_chapters.py`
```bash
python analyze_chapters.py Dog_Man_X.pdf
```

这个方法不行, PDF自带文本层是乱码的。正确做法:

**方法A**: 从百度OCR结果中找目录页
- OCR结果的第5页(p5)通常是目录页
- 用 `baidu/Dog_Man_X_by_PaddleOCR-VL-1.5.json` 找到第5个batch的第5个layout的 `markdown.text`

**方法B**: 渲染关键页为截图查看
```python
page = doc[p]
pix = page.get_pixmap(dpi=200)
pix.save(f'page_{p+1}.png')
```

**已知章节页范围**:
| 书籍 | 章节 | 页范围 |
|------|------|--------|
| Dog Man 4 | Foreword: Behind the Scenes | p5-12 |
| | Ch1: The Kitty Sitter | p13-28 |
| | Ch2: Hollywood Hero | p29-44 |
| | Ch3: The Talk | p45-54 |
| | Ch4: An Aching Kind of Growing | p55-74 |
| | Ch5: The Dog-Man | p75-88 |
| | Ch6: The Bark Knight Rises | p89-112 |
| | Ch7: A Buncha Stuff That Happened Next | p113-146 |
| | Ch8: Destroy All Weenies | p147-170 |
| | Ch9: Cannery Grow | p171-182 |
| | Ch10: Beast of Eden | p183-220 |
| | Ch11: Of Rice and Yen | p221-225 |
| Dog Man 6 | Fore-Foreword + Foreword | p5-12 |
| | Ch1: Two Messages | p13-28 |
| | Ch2: The Sad Guys | p29-51 |
| | Ch3: Things Get Worse! | p52-66 |
| | Ch4: A Buncha Stuff That Happened Next | p67-82 |
| | Ch5: Dog Jail Blues | p83-92 |
| | Ch6: Even More Stuff Happens! | p93-112 |
| | Ch7: Girl Power! | p113-121 |
| | Ch8: Help Is on the Way | p122-146 |
| | Ch9: Dog Man: The Major Motion Picture | p147-170 |
| | Ch10: The Great Cat's Bee | p171-200 |
| | Ch11: March of the Misfits | p201-209 |
| | Appendix: Sarah Hatoff Blog + How to Draw | p210-225 |

### Step 3: 按章分割

**脚本**: `split_baidu_dogmanX.py`
```bash
python split_baidu_dogman4.py
```

**JSONL 解析要点**:
```python
# JSONL每行对应一个batch(5页)
# dataInfo.numPages 指示该batch有几页
# 每个layoutParsingResults[i] 对应一页
for entry in entries:
    layouts = entry['result']['layoutParsingResults']
    for layout in layouts:
        md = layout['markdown']
        text = md['text'] if isinstance(md, dict) else str(md)
```
- 输出: `ocr_split_dogmanX/chapter*.txt`

### Step 4: 制作素材JSON

在 `analysis_dogmanX/chapterXX_data.json` 中创建结构化数据:

```json
{
  "chapter01": {
    "title": "Chapter 1: ...",
    "pages": "13-28",
    "vocabulary": [
      {"word": "sitter", "meaning": "n. 临时照顾者", "example": "\"The Kitty Sitter\""}
    ],
    "phrases": [
      {"phrase": "special delivery", "meaning": "专递", "example": "\"Special Delivery for Chief!\""}
    ],
    "sentences": [
      {"english": "Example sentence.", "chinese": "例句翻译。"}
    ],
    "dialogues": [
      {"english": "\"Special Delivery for Chief!\"", "chinese": "「局长有专递！」"}
    ]
  }
}
```

**素材提取技巧**:
- **词汇**: 从OCR文本中提取有教学价值的单词(中级难度), 每个章节10词左右
- **短语**: 2-3个词的固定搭配/俚语, 5个左右
- **例句**: 引用书中原文, 确保准确(OCR可能有误, 需要人工校对)
- **对白**: 从对话气泡中提取角色对话交换, 8-15段, 确保中英对照准确
- **翻译**: 中文翻译要准确自然, 符合学生理解水平

### Step 5: 生成HTML课件

**脚本**: `generate_html_dogmanX.py`
```bash
python generate_html_dogmanX.py
```

**模板要点**:
- 漫画风格UI (Bangers + Fredoka + Nunito Google Fonts)
- 语音朗读功能 (Web Speech API)
- 章节导航 (上/下一章)
- 统计标签 (词/短语/句数)

### Step 6: 更新首页

编辑 `courseware/index.html`，添加新书的卡片入口，链接指向 `dogmanX/index.html`。

### 新增一本书的标准目录模板

```
courseware/dogmanX/
├── index.html          # 章节目录页 (引用 ../style.css)
├── foreword/
│   └── index.html      # (引用 ../../style.css)
├── chapter01/ ~ chapter11/
│   └── index.html      # (引用 ../../style.css)
└── appendix/           # 可选
    └── index.html
```

---

## 🛠 可用工具脚本一览

| 脚本 | 功能 | 适用场景 |
|------|------|----------|
| `baidu_ocr_pipeline.py` | 上传PDF+轮询+下载结果 | 首次OCR提取 |
| `poll_ocr.py` | 手动轮询并下载结果 | 已知jobId时 |
| `analyze_chapters.py` | 分析PDF页内容 | 了解PDF结构(效果有限) |
| `split_baidu_dogman4.py` | 从JSONL按章分割 | 得到纯文本 |
| `split_baidu.py` | Dog Man 6 分割(从markdown) | 旧版分割 |
| `generate_html_dogman4.py` | Dog Man 4 课件生成 | 生成所有章节HTML |
| `generate_html.py` | Dog Man 6 课件生成 | 生成所有章节HTML |
| `extract_all_chapters.py` | Tesseract OCR | 旧版, 质量差 |
| `pipeline.py` | 完整管道(Tesseract) | 旧版, 不推荐 |

---

## ⚠️ 坑/注意事项

1. **JSONL不是标准JSON**: 百度OCR返回的是JSONL(每行一个JSON), 不是JSON数组
   - 用 `for line in content.split('\\n')` 逐行解析
   
2. **页索引是0-based**: 页码p1对应索引0

3. **markdown可能为dict或str**: 早期版本markdown是字符串, 新版是 `{"text": "...", "images": {...}}`

4. **OCR忽略布局标记**: 配置中的 `markdown_ignore_labels` 会跳过页眉/页脚/页码

5. **SSL错误**: 轮询时可能遇到SSL错误, 重试即可

6. **PowerShell转义**: PowerShell中Python字符串要用双引号+转义, 复杂脚本建议写成.py文件执行

7. **漫画OCR特点**:
   - 对话气泡文本通常独立成段
   - 拟声词(CLANK, ZOOOOOO等)会被OCR识别但难以定位
   - Flip-E-Rama的说明文字会被OCR识别为正文内容
   - 有些页面横竖排版混排可能乱

---

## 📝 工作流速查

```bash
# 新书完整流程
python baidu_ocr_pipeline.py Dog_Man_X.pdf        # 1. OCR
python analyze_chapters.py Dog_Man_X.pdf --save-imgs # 2. 看目录
# 编辑 split_baidu_dogmanX.py 设置页范围           # 3. 分割
python split_baidu_dogmanX.py                       # 4. 执行分割
# 手动编辑 analysis_dogmanX/chapter*_data.json      # 5. 做素材
# 编辑(或新建) generate_html_dogmanX.py             # 6. 生成脚本
python generate_html_dogmanX.py                     # 7. 生成HTML
# 更新 courseware/index.html 添加新书入口           # 8. 更新首页
```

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
