# Book to Courseware Skill

将 PDF 英文儿童漫画书转化为结构化 HTML 英文教学课件。

## 快速开始

### 1. 配置凭证

```bash
cp config.example.json config.json
# 编辑 config.json，填入百度 OCR API token
```

（可选）AI 辅助素材生成：

```bash
npm install -g mmx-cli && mmx auth login
```

### 2. 处理一本书

```bash
# Step 1: OCR 提取
python baidu_ocr_pipeline.py Dog_Man_1.pdf

# Step 2: 确认章节页码（参见 agents.md 中的已知章节表）

# Step 3: 按章分割
# 先在 split_baidu.py 的 BOOKS 字典中添加新书配置
python split_baidu.py dogman1

# Step 4: AI 辅助生成素材（或手动编辑 JSON）
python ai_draft_materials.py dogman1 --all

# Step 5: 生成 HTML
# 先创建 generate_html_dogman1.py 配置 BookConfig + CHAPTERS
python generate_html_dogman1.py

# Step 6: 更新 courseware/index.html 添加新书入口
```

## 功能

- **百度 PaddleOCR-VL-1.5** — 漫画对话气泡识别
- **AI 辅助素材提取** — mmx CLI 自动提取词汇/短语/例句/对白
- **漫画风格 HTML** — 响应式、Bangers+Fredoka+Nunito 字体
- **语音朗读** — Web Speech API 点击发音
- **多书支持** — 统一引擎，新增一本书只需配置

## 输出结构

```
courseware/
├── index.html              # 多书首页
├── style.css               # 全局漫画风格
├── dogman1/
│   ├── index.html          # 章节目录
│   ├── chapter01/
│   │   └── index.html      # 词汇+短语+例句+对白
│   └── ...
└── dogman2/
    └── ...
```

## 适用书籍

| 类型 | 适合度 | 说明 |
|------|--------|------|
| 儿童绘本/漫画 | 最佳 | 对话丰富，图文并茂 |
| 分级读物 | 很好 | 词汇受控，适合教学 |
| 章节小说 | 良好 | 需选择性提取 |
| 教材 | 良好 | 已有结构，提取补充内容 |

## Skill 目录

```
book-to-courseware-skill/
├── SKILL.md                     # 核心技能定义（完整工作流）
├── README.md                    # 本文件
├── scripts/
│   └── render_html.py           # 独立 HTML 渲染器（可脱离项目使用）
├── references/
│   ├── config-guide.md          # config.json 配置详解
│   └── pipeline-guide.md        # 管线技术细节 + 已知章节页码 + 陷阱
└── resources/
    ├── chapter-schema.json      # 章节素材 JSON 模板（含完整示例）
    └── book-config-template.py  # generate_html_dogmanX.py 脚本模板
```

## 局限

- 依赖百度 PaddleOCR 在线 API（需网络 + token）
- 非英文书籍暂不支持
- 超过 300 页建议分批处理
- AI 素材生成需人工校对（OCR 可能有误）
