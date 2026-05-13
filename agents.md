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
├── ocr_split_baidu4/             # 按章分割的OCR文本
├── ocr_split_baidu6/             # 按章分割的OCR文本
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

**统一脚本**: `split_baidu.py`（自动识别 JSONL / JSON数组格式）
```bash
python split_baidu.py dogman4
python split_baidu.py dogman6
```

新增一本书只需在脚本的 `BOOKS` 字典中添加章节页码范围配置。

- 输出: `ocr_split_baiduX/chapter*.txt`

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

> **质量底线**: 每章素材必须逐章阅读完整OCR文本后提取，不得批量模板化生成。
> 最低标准：vocabulary ≥ 8个，phrases ≥ 4个，sentences ≥ 4个，dialogues ≥ 5段。
> AI辅助时先 `Read` OCR全文再生成JSON，禁止跳过文本直接套用固定模板。

**素材提取技巧**:
- **词汇**: 从OCR文本中提取有教学价值的单词(中级难度), 每个章节10词左右
- **短语**: 2-3个词的固定搭配/俚语, 5个左右
- **例句**: 引用书中原文, 确保准确(OCR可能有误, 需要人工校对)
- **对白**: 从对话气泡中提取角色对话交换, 8-15段, 确保中英对照准确
- **翻译**: 中文翻译要准确自然, 符合学生理解水平

**AI 辅助**: 可用 LLM 自动生成初稿，人工只需校对修改
```bash
# 方式1: 直接在 Claude Code 对话中说
#   "读取 ocr_split_baidu4/chapter01.txt，按标准格式生成分析 JSON"

# 方式2: 用辅助脚本生成 prompt 喂给其他 LLM
python ai_draft_materials.py dogman4 chapter01
# → 输出 temp_prompt_*.txt，复制内容给 LLM → JSON → 保存为 chapterXX_data_ai_draft.json
# → 人工校对后 rename 为 chapterXX_data.json
```
效率提升约 3-5 倍（从零创作 → 校对修改）。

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
| `split_baidu.py` | **统一分割脚本**，支持多书配置 | 按章得到纯文本 |
| `courseware_engine.py` | **统一HTML生成引擎** | 模板函数+渲染 |
| `generate_html.py` | Dog Man 6 课件生成（纯配置） | 生成所有章节HTML |
| `generate_html_dogman4.py` | Dog Man 4 课件生成（纯配置） | 生成所有章节HTML |
| `inject_dialogues_dogman4.py` | Dog Man 4 对白注入工具 | 对白数据写入JSON |
| `extract_all_dialogues.py` | 从OCR提取对白候选 | 辅助Step 4 |
| `ai_draft_materials.py` | **AI辅助素材生成**，生成prompt | 加速Step 4 |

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
python analyze_chapters.py Dog_Man_X.pdf --save-imgs # 2. 确认章节页码
# 编辑 split_baidu.py BOOKS 字典添加新书配置       # 3. 分割
python split_baidu.py dogmanX                       # 4. 执行分割
# 手动编辑 analysis_dogmanX/chapter*_data.json      # 5. 做素材
# 复制 generate_html.py → generate_html_dogmanX.py  # 6. 新建生成脚本
#   改 BookConfig + CHAPTERS 配置
python generate_html_dogmanX.py                     # 7. 生成HTML
# 更新 courseware/index.html 添加新书入口           # 8. 更新首页
```
