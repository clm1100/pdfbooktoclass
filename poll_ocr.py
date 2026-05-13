"""轮询百度OCR并下载结果"""
import requests, json, time, os, sys

API_URL = "https://paddleocr.aistudio-app.com/api/v2/ocr/jobs"
TOKEN = "bd1f932f223ef0d26024f601e2fdcc9fa7c70d6e"
headers = {"Authorization": f"bearer {TOKEN}"}

job_id = sys.argv[1] if len(sys.argv) > 1 else "47887057566351360"
pdf_name = sys.argv[2] if len(sys.argv) > 2 else "Dog_Man_4"

print(f"[poll] 轮询 jobId: {job_id}")

while True:
    resp = requests.get(f"{API_URL}/{job_id}", headers=headers, timeout=30)
    data = resp.json()["data"]
    state = data["state"]

    if state == "pending":
        print("   pending...")
    elif state == "running":
        prog = data.get("extractProgress", {})
        done = prog.get("extractedPages", "?")
        total = prog.get("totalPages", "?")
        print(f"   running: {done}/{total}")
    elif state == "done":
        print("[OK] 任务完成!")
        urls = data.get("resultUrl", {})
        json_url = urls.get("jsonUrl")
        md_url = urls.get("markdownUrl")

        os.makedirs("baidu", exist_ok=True)
        if json_url:
            print(f"[download] 下载 JSON...")
            r = requests.get(json_url, timeout=120)
            with open(f"baidu/{pdf_name}_by_PaddleOCR-VL-1.5.json", "w", encoding="utf-8") as f:
                f.write(r.text)
            print(f"[OK] JSON saved")
        if md_url:
            print(f"[download] 下载 Markdown...")
            r = requests.get(md_url, timeout=120)
            with open(f"baidu/{pdf_name}_by_PaddleOCR-VL-1.5.md", "w", encoding="utf-8") as f:
                f.write(r.text)
            print(f"[OK] MD saved")
        break
    elif state == "failed":
        print(f"[ERROR] 失败: {data.get('errorMsg', '?')}")
        break
    time.sleep(10)
