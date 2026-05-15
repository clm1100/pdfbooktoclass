# Pipeline Reference · 管线参考

> 从 PDF 到 HTML 课件的完整技术细节、已知陷阱和配置速查。

## 脚本目录

| 脚本 | 位置 | 功能 |
|------|------|------|
| `baidu_ocr_pipeline.py` | 项目根 | PDF → 百度 PaddleOCR-VL-1.5 |
| `split_baidu.py` | 项目根 | 按章节切割 OCR 文本 |
| `ai_draft_materials.py` | 项目根 | AI 辅助素材生成（调用 mmx CLI） |
| `courseware_engine.py` | 项目根 | 统一 HTML 渲染引擎 |
| `generate_html_dogmanX.py` | 项目根 | 单书 HTML 生成入口 |
| `scripts/render_html.py` | skill | 独立 HTML 渲染器（可脱离项目使用） |

## 百度 OCR API

### JSONL 格式

百度返回的是 **JSONL**（每行一个 JSON 对象），每行对应一个 5 页的 batch：

```python
for line in content.split('\n'):
    if line.strip():
        batch = json.loads(line)
```

### 提取 Markdown 文本

每个 batch 的结构：
```
batch["result"]["layoutParsingResults"][0]["markdown"]
```

markdown 字段可能是：
- `str` — 直接的 Markdown 文本
- `{"text": "...", "images": {...}}` — dict 格式

```python
md = batch["result"]["layoutParsingResults"][0]["markdown"]
if isinstance(md, dict):
    text = md.get("text", "")
else:
    text = md
```

### 页索引

- PDF 页索引是 **0-based**（p1 = 索引 0）
- `split_baidu.py` 的 `BOOKS` 配置使用 **1-based** 页码
- 脚本内部会自动 -1 转换

## 已知陷阱

### OCR 特点
- 漫画对话气泡中的文本独立成段，识别效果好
- 拟声词（CLANK! ZOOOOOO! BONK!）会被识别为正文
- Flip-E-Rama 翻页动画的说明文字会混入正文
- 跨页的对话气泡可能被识别为独立的两段

### 文件路径
- 章节详情页 CSS：`../../style.css`（3 层目录深度）
- 章节目录页 CSS：`../style.css`（2 层目录深度）
- 从详情页返回目录：`../index.html`
- 从目录页返回首页：`../../index.html`

### Windows 编码
- 所有文件读写使用 `encoding='utf-8'`
- PowerShell 中 Python 字符串需要双引号转义

### SSL 错误
- 百度 API 轮询时偶尔遇到 SSL 错误，重试即可

## 已知章节页码

### Dog Man 1
| 章节 | 页码范围 (1-based) |
|------|-------------------|
| Foreword | 10-21 |
| Ch1: A Hero is Unleashed (1) | 22-71 |
| Ch2: A Hero is Unleashed (2) | 72-97 |
| Ch3: Robo Chief and the Mayor | 98-157 |
| Ch4: Invisible Petey | 158-225 |
| Ch5: Bonus Comic (1) | 226-291 |
| Ch6: Bonus Comic (2) | 292-357 |
| Ch7: Bonus Comic (3) | 358-425 |
| Ch8: How to Draw | 426-459 |
| Ch9: End Matter | 460-491 |

### Dog Man 2
| 章节 | 页码范围 (1-based) |
|------|-------------------|
| Foreword | 5-14 |
| Ch1: The Secret Meeting | 15-26 |
| Ch2: Penelope's Pets | 27-44 |
| Ch3: Happy Birthday, Chief | 45-52 |
| Ch4: The Big Robbery | 53-64 |
| Ch5: Petey's Big Escape | 65-82 |
| Ch6: A Buncha Stuff | 83-96 |
| Ch7: Big Fight | 97-118 |
| Ch8: Flat Cat Fever | 119-140 |
| Ch9: Mysterious Stranger | 141-166 |
| Ch10: An Ice Ending | 167-196 |
| Epilogue | 197-207 |
| Bonus Comic | 208-226 |

### Dog Man 4
| 章节 | 页码范围 (1-based) |
|------|-------------------|
| Foreword: Behind the Scenes | 5-12 |
| Ch1: The Kitty Sitter | 13-28 |
| Ch2: Hollywood Hero | 29-44 |
| Ch3: The Talk | 45-54 |
| Ch4: An Aching Kind of Growing | 55-74 |
| Ch5: The Dog-Man | 75-88 |
| Ch6: The Bark Knight Rises | 89-112 |
| Ch7: A Buncha Stuff | 113-146 |
| Ch8: Destroy All Weenies | 147-170 |
| Ch9: Cannery Grow | 171-182 |
| Ch10: Beast of Eden | 183-220 |
| Ch11: Of Rice and Yen | 221-225 |

### Dog Man 6
| 章节 | 页码范围 (1-based) |
|------|-------------------|
| Fore-Foreword + Foreword | 5-12 |
| Ch1: Two Messages | 13-28 |
| Ch2: The Sad Guys | 29-51 |
| Ch3: Things Get Worse! | 52-66 |
| Ch4: A Buncha Stuff | 67-82 |
| Ch5: Dog Jail Blues | 83-92 |
| Ch6: Even More Stuff Happens! | 93-112 |
| Ch7: Girl Power! | 113-121 |
| Ch8: Help Is on the Way | 122-146 |
| Ch9: The Major Motion Picture | 147-170 |
| Ch10: The Great Cat's Bee | 171-200 |
| Ch11: March of the Misfits | 201-209 |
| Appendix: Blog + How to Draw | 210-225 |

## 质量检查清单

- [ ] OCR JSONL 文件存在且可解析
- [ ] 每个章节的 txt 文件非空
- [ ] 每章 JSON 包含 4 个模块（vocabulary/phrases/sentences/dialogues）
- [ ] vocabulary ≥ 8, phrases ≥ 4, sentences ≥ 4, dialogues ≥ 5
- [ ] 词汇无跨章重复
- [ ] 例句均为书中原文（非编造）
- [ ] CSS 路径正确（2 层 vs 3 层）
- [ ] 首页已添加新书入口
