# Config Guide · 配置指南

## config.json 格式

```json
{
  "baidu_ocr": {
    "token": "your-baidu-api-token-here",
    "api_url": "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs",
    "model": "PaddleOCR-VL-1.5"
  },
  "mmx": {
    "cli_path": "mmx"
  },
  "project": {
    "base_dir": "."
  }
}
```

### baidu_ocr

| 字段 | 说明 | 默认值 |
|------|------|--------|
| `token` | 百度 AI Studio API token | **必需** |
| `api_url` | PaddleOCR API 地址 | `https://paddleocr.aistudio-app.com/api/v2/ocr/jobs` |
| `model` | OCR 模型 | `PaddleOCR-VL-1.5` |

### mmx

| 字段 | 说明 | 默认值 |
|------|------|--------|
| `cli_path` | mmx 可执行文件路径 | `mmx`（从 PATH 查找） |

### project

| 字段 | 说明 | 默认值 |
|------|------|--------|
| `base_dir` | 项目根目录 | `.`（当前目录） |

## 获取百度 OCR API Token

1. 访问 [百度 AI Studio](https://aistudio.baidu.com/)
2. 注册/登录账号
3. 进入 PaddleOCR 在线服务页面
4. 获取 API token
5. 将 token 填入 `config.json` 的 `baidu_ocr.token` 字段

Token 也支持通过环境变量传入：
```bash
export BAIDU_OCR_TOKEN="your-token-here"
```

## 安装 mmx CLI

```bash
npm install -g mmx-cli
mmx auth login
```

按提示完成 MiniMax 账号登录。验证安装：
```bash
mmx --version
```

## 安全提示

- `config.json` 已在 `.gitignore` 中，不会被 git 追踪
- 请勿将含有真实 token 的 `config.json` 分享给他人
- 如果 token 泄露，在 AI Studio 后台重置即可
