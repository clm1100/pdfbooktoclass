"""
Dog Man 漫画图文提取管道
=========================
1. PDF切图（pymupdf）
2. Tesseract OCR + 质量评估
3. 质量不佳时自动降级到 mmx vision
4. 输出结构化文本

用法:
    python pipeline.py --pdf "Dog Man.pdf" --output extracted
    python pipeline.py --pdf "Dog Man.pdf" --output extracted --force-mmx   # 强制只用mmx
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# ─── 配置 ───────────────────────────────────────────
QUALITY_CONF_THRESHOLD = 55       # 置信度阈值（0-100）
QUALITY_DICT_THRESHOLD = 50       # 词典命中率阈值（%）
QUALITY_GARBAGE_THRESHOLD = 12    # 垃圾符号率阈值（%）
TESS_LANG = "eng"                 # Tesseract 语言
OUTPUT_DIR = Path("output")


def pdf_to_images(pdf_path, dpi=300):
    """Step 1: PDF → 逐页PNG"""
    import fitz  # pymupdf

    pdf_path = Path(pdf_path)
    img_dir = OUTPUT_DIR / "pages"
    img_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(str(pdf_path))
    total = len(doc)
    print(f"📄 PDF共 {total} 页，开始切图...")

    image_paths = []
    for i in range(total):
        page = doc[i]
        # high DPI for better OCR
        pix = page.get_pixmap(matrix=fitz.Matrix(dpi / 72, dpi / 72))
        out = img_dir / f"page_{i + 1:03d}.png"
        pix.save(str(out))
        image_paths.append(out)
        if (i + 1) % 10 == 0:
            print(f"   已切 {i + 1}/{total} 页")

    doc.close()
    print(f"✅ 切图完成，共 {total} 页 → {img_dir}")
    return image_paths


def tesseract_ocr(image_path):
    """Tesseract OCR + 质量评估"""
    try:
        import pytesseract
        from pytesseract import Output
        from PIL import Image
    except ImportError:
        print("❌ 需要安装: pip install pytesseract Pillow")
        print("   另需安装 Tesseract 引擎: https://github.com/tesseract-ocr/tesseract")
        sys.exit(1)

    img = Image.open(image_path)

    # 获取详细识别数据（含置信度）
    data = pytesseract.image_to_data(img, lang=TESS_LANG, output_type=Output.DICT)
    text = pytesseract.image_to_string(img, lang=TESS_LANG)

    # ─── 计算质量指标 ───

    # 1. 置信度评分
    conf_values = [c for c in data['conf'] if c > -1]
    avg_conf = sum(conf_values) / len(conf_values) if conf_values else 0

    # 2. 词典命中率
    words = re.findall(r"[a-zA-Z']+", text)
    try:
        import enchant
        d = enchant.Dict("en_US")
        dict_hits = sum(1 for w in words if d.check(w))
        dict_rate = dict_hits / len(words) * 100 if words else 0
    except ImportError:
        # 无 enchant 时用简单方法：含元音的单词比例
        vowels = set('aeiou')
        dict_hits = sum(1 for w in words if any(v in w.lower() for v in vowels) and len(w) > 1)
        dict_rate = dict_hits / len(words) * 100 if words else 0

    # 3. 垃圾符号率
    garbage = re.findall(r'[^a-zA-Z\s\.\,\!\?\'\";:\-\(\)\[\]]', text)
    garbage_rate = len(garbage) / len(text) * 100 if text else 0

    # 综合质量分（加权）
    quality = {
        "confidence": round(avg_conf, 1),
        "dict_hit_rate": round(dict_rate, 1),
        "garbage_rate": round(garbage_rate, 1),
        "word_count": len(words),
    }

    # 判断是否合格
    passed = (
        avg_conf >= QUALITY_CONF_THRESHOLD
        and dict_rate >= QUALITY_DICT_THRESHOLD
        and garbage_rate <= QUALITY_GARBAGE_THRESHOLD
    )

    return text.strip(), quality, passed


def mmx_vision(image_path):
    """Step 3 fallback: mmx vision 识图"""
    print(f"   ↳ mmx vision 识别中...")
    try:
        result = subprocess.run(
            ["mmx", "vision", str(image_path), "--output", "json"],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode != 0:
            print(f"      ⚠️ mmx 返回错误: {result.stderr.strip()}")
            return ""
        data = json.loads(result.stdout)
        # mmx vision 返回格式多样，尝试提取文字
        if isinstance(data, dict):
            return data.get("text", data.get("content", str(data)))
        return str(data)
    except FileNotFoundError:
        print("      ❌ mmx 未安装或不在 PATH 中")
        return ""
    except subprocess.TimeoutExpired:
        print("      ⚠️ mmx 超时")
        return ""
    except json.JSONDecodeError:
        print(f"      ⚠️ mmx 返回格式异常，尝试直接取输出")
        return result.stdout.strip()


def detect_chapters(images):
    """Step 2: 识别目录页，获取章节结构"""
    print("\n📑 检测目录结构...")
    # 用前 N 页来识别目录
    toc_pages = images[:5]
    all_toc_text = []
    for img in toc_pages:
        text, _, _ = tesseract_ocr(img)
        all_toc_text.append(text)

    combined = "\n".join(all_toc_text)

    # 用 mmx 来提取结构化目录（也可手动填）
    print("   尝试用 mmx 解析目录结构...")
    prompt = f"Parse this comic table of contents into a JSON array: [{{\"title\": \"Chapter Name\", \"start_page\": N}}]. Only output the JSON array.\n\n{combined[:2000]}"
    try:
        result = subprocess.run(
            ["mmx", "text", "chat", "--system", "You output only JSON.", "--message", prompt],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            chapters = json.loads(result.stdout.strip())
            print(f"   ✅ 检测到 {len(chapters)} 个章节")
            return chapters
    except:
        pass

    # 如果自动识别失败，让用户手动填写
    print("   ⚠️ 自动目录识别失败")
    return None


def save_text(text, chapter_idx, output_dir):
    """保存识别的文字到文件"""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"chapter_{chapter_idx:02d}.txt"
    path.write_text(text, encoding="utf-8")
    return path


def print_report(results):
    """打印质量报告"""
    print("\n📊 识别质量报告")
    print("=" * 60)
    print(f"{'页':>4} | {'置信度':>6} | {'词典率':>6} | {'垃圾率':>6} | {'分词数':>6} | {'来源'}")
    print("-" * 60)
    mmx_count = 0
    for r in results:
        marker = "⬇ mmx" if r["source"] == "mmx" else "ocr "
        if r["source"] == "mmx":
            mmx_count += 1
        print(f"{r['page']:>4} | {r['confidence']:>6.1f} | {r['dict_rate']:>6.1f} | {r['garbage_rate']:>6.1f} | {r['word_count']:>6} | {marker}")
    print("-" * 60)
    total = len(results)
    print(f"总计 {total} 页，其中 {mmx_count} 页降级到 mmx ({mmx_count/total*100:.1f}%)")


def main():
    parser = argparse.ArgumentParser(description="Dog Man PDF 图文提取管道")
    parser.add_argument("--pdf", required=True, help="PDF 文件路径")
    parser.add_argument("--output", default="extracted", help="输出目录")
    parser.add_argument("--dpi", type=int, default=300, help="切图 DPI（默认300）")
    parser.add_argument("--force-mmx", action="store_true", help="强制全部使用 mmx vision（跳过 Tesseract）")
    parser.add_argument("--skip-ocr", action="store_true", help="只切图，不识别")
    parser.add_argument("--toc-only", action="store_true", help="只识别目录")
    args = parser.parse_args()

    global OUTPUT_DIR
    OUTPUT_DIR = Path(args.output)

    if not os.path.exists(args.pdf):
        print(f"❌ 文件不存在: {args.pdf}")
        sys.exit(1)

    # Step 1: PDF → 图片
    images = pdf_to_images(args.pdf, dpi=args.dpi)

    if args.skip_ocr:
        print("✅ 切图完成（--skip-ocr 跳过识别）")
        return

    # Step 2: 识别目录结构
    chapters = detect_chapters(images)
    if args.toc_only:
        if chapters:
            print(json.dumps(chapters, indent=2, ensure_ascii=False))
        print("✅ 目录识别完成")
        return

    # Step 3: 逐页识别
    print(f"\n🔍 开始识别 {len(images)} 页...")

    results = []
    texts_by_page = []
    text_output_dir = OUTPUT_DIR / "text"
    text_output_dir.mkdir(parents=True, exist_ok=True)

    for i, img in enumerate(images):
        page_num = i + 1
        sys.stdout.write(f"\r   第 {page_num}/{len(images)} 页...")
        sys.stdout.flush()

        if args.force_mmx:
            text = mmx_vision(img)
            quality = {"confidence": 0, "dict_hit_rate": 0, "garbage_rate": 0, "word_count": len(text.split())}
            source = "mmx"
        else:
            # 先 Tesseract
            text, quality, passed = tesseract_ocr(img)
            source = "ocr"

            # 质量不合格 → 降级到 mmx
            if not passed:
                print(f"\n    ⚠️ 第 {page_num} 页质量不佳 (置信度:{quality['confidence']:.1f}% 词典率:{quality['dict_hit_rate']:.1f}% 垃圾率:{quality['garbage_rate']:.1f}%)")
                mmx_text = mmx_vision(img)
                if mmx_text and len(mmx_text) > len(text) * 0.5:
                    text = mmx_text
                    source = "mmx"

        results.append({
            "page": page_num,
            "confidence": quality["confidence"],
            "dict_rate": quality["dict_hit_rate"],
            "garbage_rate": quality["garbage_rate"],
            "word_count": quality["word_count"],
            "source": source,
        })
        texts_by_page.append({"page": page_num, "text": text, "source": source})

        # 保存每页文本
        page_file = text_output_dir / f"page_{page_num:03d}.txt"
        page_file.write_text(text, encoding="utf-8")

        # 稍微延时避免 mmx API 限流
        if source == "mmx":
            time.sleep(0.5)

    print()

    # 保存完整文本
    full_text = "\n\n".join(
        f"=== Page {p['page']} (source: {p['source']}) ===\n{p['text']}"
        for p in texts_by_page
    )
    (OUTPUT_DIR / "full_text.txt").write_text(full_text, encoding="utf-8")

    # 保存报告
    report_path = OUTPUT_DIR / "quality_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump({
            "total_pages": len(results),
            "mmx_pages": sum(1 for r in results if r["source"] == "mmx"),
            "ocr_pages": sum(1 for r in results if r["source"] == "ocr"),
            "details": results
        }, f, indent=2, ensure_ascii=False)

    print_report(results)
    print(f"\n✅ 全部完成")
    print(f"   逐页文本: {text_output_dir}/")
    print(f"   完整文本: {OUTPUT_DIR / 'full_text.txt'}")
    print(f"   质量报告: {report_path}")


if __name__ == "__main__":
    main()
