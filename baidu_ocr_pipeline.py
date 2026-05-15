"""
百度 PaddleOCR 在线 API 管道
============================
功能: 上传PDF → 轮询等待 → 下载JSON+Markdown结果
用法:
    python baidu_ocr_pipeline.py Dog_Man_4.pdf
    python baidu_ocr_pipeline.py Dog_Man_6.pdf --force

输出:
    baidu/<书名>_by_PaddleOCR-VL-1.5.json
    baidu/<书名>_by_PaddleOCR-VL-1.5.md
"""

import json
import os
import requests
import sys
import time
import argparse
from pathlib import Path

# ─── 配置 ───────────────────────────────────────────

BASE_DIR = Path(__file__).parent
BAIDU_DIR = BASE_DIR / "baidu"


def _load_config():
    config_path = BASE_DIR / "config.json"
    if config_path.exists():
        with open(config_path, encoding="utf-8") as f:
            return json.load(f)
    return {}


_config = _load_config()
_baidu = _config.get("baidu_ocr", {})

API_URL = _baidu.get("api_url", "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs")
TOKEN = _baidu.get("token") or os.environ.get("BAIDU_OCR_TOKEN", "")
MODEL = _baidu.get("model", "PaddleOCR-VL-1.5")


def _check_token():
    if not TOKEN:
        print("[ERROR] 未找到百度OCR API Token！请按以下步骤配置：")
        print("  1. cp config.example.json config.json")
        print("  2. 编辑 config.json，将 baidu_ocr.token 替换为你的 API key")
        print("  或设置环境变量: BAIDU_OCR_TOKEN=你的key")
        sys.exit(1)


def ocr_submit(pdf_path: str) -> str:
    """上传PDF并返回jobId"""
    headers = {"Authorization": f"bearer {TOKEN}"}

    optional_payload = {
        "useDocOrientationClassify": False,
        "useDocUnwarping": False,
        "useChartRecognition": False,
    }

    print(f"[upload] 上传文件: {pdf_path}")

    data = {
        "model": MODEL,
        "optionalPayload": json.dumps(optional_payload),
    }

    with open(pdf_path, "rb") as f:
        files = {"file": f}
        resp = requests.post(API_URL, headers=headers, data=data, files=files)

    print(f"   状态码: {resp.status_code}")
    if resp.status_code != 200:
        print(f"   错误: {resp.text}")
        sys.exit(1)

    job_id = resp.json()["data"]["jobId"]
    print(f"[OK] 提交成功! jobId: {job_id}")
    return job_id


def ocr_poll(job_id: str, pdf_name: str):
    """轮询直到任务完成, 下载结果"""
    headers = {"Authorization": f"bearer {TOKEN}"}
    jsonl_url = None
    md_url = None
    json_path = BAIDU_DIR / f"{pdf_name}_by_PaddleOCR-VL-1.5.json"
    md_path = BAIDU_DIR / f"{pdf_name}_by_PaddleOCR-VL-1.5.md"

    print(f"[poll] 开始轮询 jobId: {job_id}")

    while True:
        resp = requests.get(f"{API_URL}/{job_id}", headers=headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        state = data["state"]

        if state == "pending":
            print("   状态: pending (排队中)...")
        elif state == "running":
            prog = data.get("extractProgress", {})
            total = prog.get("totalPages", "?")
            done = prog.get("extractedPages", "?")
            print(f"   状态: running (进行中) — {done}/{total} 页")
        elif state == "done":
            prog = data.get("extractProgress", {})
            print(f"[OK] 任务完成! 共提取 {prog.get('extractedPages')} 页")
            print(f"   开始时间: {prog.get('startTime')}")
            print(f"   结束时间: {prog.get('endTime')}")
            result_urls = data.get("resultUrl", {})
            jsonl_url = result_urls.get("jsonUrl")
            md_url = result_urls.get("markdownUrl")
            break
        elif state == "failed":
            print(f"[ERROR] 任务失败: {data.get('errorMsg', '未知错误')}")
            sys.exit(1)

        time.sleep(5)

    # 下载 JSONL 结果
    if jsonl_url:
        print(f"\n[download] 下载 JSONL 结果...")
        resp = requests.get(jsonl_url)
        resp.raise_for_status()
        lines = resp.text.strip().split("\n")

        # 解析 JSONL 并整理为结构化 JSON
        all_results = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            all_results.append(json.loads(line))

        BAIDU_DIR.mkdir(parents=True, exist_ok=True)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(all_results, f, ensure_ascii=False, indent=2)
        print(f"[OK] JSON 已保存: {json_path} ({len(all_results)} 页)")

    # 下载 Markdown 结果
    if md_url:
        print(f"[download] 下载 Markdown 结果...")
        resp = requests.get(md_url)
        resp.raise_for_status()
        BAIDU_DIR.mkdir(parents=True, exist_ok=True)
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(resp.text)
        print(f"[OK] Markdown 已保存: {md_path}")

    return json_path, md_path


def main():
    parser = argparse.ArgumentParser(description="百度PaddleOCR PDF提取管道")
    parser.add_argument("pdf", nargs="?", default="Dog_Man_4.pdf", help="PDF文件名 (默认: Dog_Man_4.pdf)")
    parser.add_argument("--force", action="store_true", help="强制重新提交 (即使已有结果)")
    args = parser.parse_args()

    _check_token()

    pdf_path = BASE_DIR / args.pdf
    if not pdf_path.exists():
        print(f"[ERROR] 找不到文件: {pdf_path}")
        sys.exit(1)

    # 提取文件名(不含扩展名)用于输出命名
    pdf_name = pdf_path.stem  # e.g. Dog_Man_4
    md_path = BAIDU_DIR / f"{pdf_name}_by_PaddleOCR-VL-1.5.md"

    # 检查是否已有结果
    if md_path.exists() and not args.force:
        print(f"[INFO]  已有结果: {md_path}")
        print(f"   跳过OCR (使用 --force 强制重新提交)")
        return

    BAIDU_DIR.mkdir(parents=True, exist_ok=True)

    print(f"{'='*60}")
    print(f"  [FILE] {pdf_name}.pdf → PaddleOCR-VL-1.5")
    print(f"{'='*60}\n")

    job_id = ocr_submit(str(pdf_path))
    json_path, md_path = ocr_poll(job_id, pdf_name)

    print(f"\n{'='*60}")
    print(f"  [OK] 全部完成!")
    print(f"  [JSON] JSON: {json_path}")
    print(f"  [MD] MD:   {md_path}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
