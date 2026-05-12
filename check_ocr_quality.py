"""
OCR 质量检测器 —— 判断 Tesseract 识别的结果是否可靠
==============================================

用法:
    python check_ocr_quality.py 某张截图.png

输出质量分（0~100）和建议（继续OCR / 建议换mmx vision）
"""

import re
import sys
from pathlib import Path


def check_quality(image_path_or_text, verbose=True):
    """
    输入：图片路径 或 已识别的文本
    返回：{
        "quality_score": 0~100,
        "verdict": "good" | "poor" | "garbage",
        "details": {...}
    }
    """
    # ─── 如果输入是图片，先跑OCR ───
    if isinstance(image_path_or_text, (str, Path)) and Path(image_path_or_text).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        try:
            import pytesseract
            from pytesseract import Output
            from PIL import Image

            img = Image.open(image_path_or_text)
            text = pytesseract.image_to_string(img, lang="eng")
            data = pytesseract.image_to_data(img, lang="eng", output_type=Output.DICT)
            conf_values = [c for c in data['conf'] if c > -1]
            avg_conf = sum(conf_values) / len(conf_values) if conf_values else 0
        except ImportError:
            print("需要安装: pip install pytesseract Pillow")
            return None
    else:
        text = str(image_path_or_text)
        avg_conf = 0  # 纯文本传入时无法算置信度

    if not text.strip():
        return {
            "quality_score": 0,
            "verdict": "garbage",
            "details": {"reason": "空文本，完全未识别出任何文字", "avg_confidence": 0},
        }

    # ─── 指标1：词典命中率 ───
    words = re.findall(r"[a-zA-Z']+", text)
    total_words = len(words)

    # 方法1：用 pyenchant 检查英语单词
    dict_hits = 0
    try:
        import enchant
        d = enchant.Dict("en_US")
        for w in words:
            if d.check(w):
                dict_hits += 1
        dict_rate = dict_hits / total_words * 100 if total_words else 0
        dict_method = "enchant"
    except ImportError:
        # 简化版：含元音且长度>1的算"像单词"
        vowels = set("aeiou")
        for w in words:
            w = w.lower()
            if len(w) > 1 and any(v in w for v in vowels):
                dict_hits += 1
        dict_rate = dict_hits / total_words * 100 if total_words else 0
        dict_method = "simple_vowel_check"

    # ─── 指标2：垃圾符号率 ───
    garbage_chars = re.findall(r'[^a-zA-Z\s\.\,\!\?\'\";:\-\(\)\[\]0-9]', text)
    garbage_rate = len(garbage_chars) / len(text) * 100 if text else 0

    # ─── 指标3：平均词长异常检测 ───
    avg_word_len = sum(len(w) for w in words) / total_words if total_words else 0
    # 英语平均词长约5，如果过短或过长都说明有问题
    word_len_anomaly = 0
    if avg_word_len < 2.5 or avg_word_len > 12:
        word_len_anomaly = 1

    # ─── 指标4：大写字母占比异常 ───
    uppercase_ratio = sum(1 for c in text if c.isupper()) / len(text) * 100 if text else 0
    # 正常英文大写占比约5-20%，过高可能是有大量误识别

    # ─── 指标5：连续不可读字符 ───
    # 匹配长度≥4的连续非字母非空格序列
    gibberish_runs = re.findall(r'[^a-zA-Z\s]{4,}', text)
    gibberish_penalty = len(gibberish_runs) * 5

    # ─── 综合评分 ───
    # 各指标 0~100 分制
    score_conf = min(avg_conf, 100) if avg_conf > 0 else 50  # 没置信度数据不惩罚
    score_dict = max(0, dict_rate)  # 词典命中率越高越好
    score_garbage = max(0, 100 - garbage_rate * 3)  # 垃圾率越低越好
    score_len = 100 if not word_len_anomaly else 30
    score_upper = 100 if uppercase_ratio < 40 else max(0, 100 - (uppercase_ratio - 40) * 2)
    score_gibberish = max(0, 100 - gibberish_penalty)

    # 加权总分
    quality_score = (
        score_conf * 0.25 +
        score_dict * 0.30 +
        score_garbage * 0.20 +
        score_len * 0.10 +
        score_upper * 0.05 +
        score_gibberish * 0.10
    )
    quality_score = round(max(0, min(100, quality_score)))

    # ─── 判定 ───
    if quality_score >= 70:
        verdict = "good"
        suggestion = "✅ Tesseract 结果可用，无需降级"
    elif quality_score >= 40:
        verdict = "poor"
        suggestion = "⚠️ Tesseract 部分可用，建议 mmx vision 作为补充"
    else:
        verdict = "garbage"
        suggestion = "❌ Tesseract 结果不可用，强烈建议改用 mmx vision"

    # ─── 输出───
    if verbose:
        print("\n" + "=" * 55)
        print("      OCR 质量检测报告")
        print("=" * 55)
        print(f"  原始文本预览: {text[:120].strip()}...")
        print("-" * 55)
        print(f"  总词数        : {total_words}")
        print(f"  平均置信度    : {avg_conf:.1f}/100" if avg_conf > 0 else "  平均置信度    : N/A（纯文本检测）")
        print(f"  词典命中率    : {dict_rate:.1f}%（方法: {dict_method}）")
        print(f"  垃圾符号率    : {garbage_rate:.1f}%")
        print(f"  平均词长      : {avg_word_len:.1f}")
        print(f"  大写比例      : {uppercase_ratio:.1f}%")
        print(f"  乱码片段数   : {len(gibberish_runs)}")
        print("-" * 55)
        print(f"  综合质量分    : {quality_score}/100")
        print(f"  判定结果      : {suggestion}")
        print("=" * 55)

    return {
        "quality_score": quality_score,
        "verdict": verdict,
        "suggestion": suggestion,
        "details": {
            "total_words": total_words,
            "avg_confidence": round(avg_conf, 1),
            "dict_hit_rate": round(dict_rate, 1),
            "garbage_rate": round(garbage_rate, 1),
            "avg_word_length": round(avg_word_len, 1),
            "gibberish_runs": len(gibberish_runs),
        }
    }


# ─── 批量检测模式 ───
def batch_check(image_dir):
    """对目录中所有图片进行质量检测"""
    from pathlib import Path
    imgs = sorted(Path(image_dir).glob("*.[pP][nN][gG]")) + \
           sorted(Path(image_dir).glob("*.[jJ][pP][gG]")) + \
           sorted(Path(image_dir).glob("*.[jJ][pP][eE][gG]"))

    if not imgs:
        print(f"目录中未找到图片: {image_dir}")
        return

    results = []
    for img in imgs:
        r = check_quality(str(img), verbose=False)
        if r:
            results.append({"image": img.name, **r})

    # 打印汇总
    print(f"\n{'='*60}")
    print(f"  📊 批量质量检测汇总 ({len(results)} 张)")
    print(f"{'='*60}")
    print(f"{'图片':<20} {'质量分':>7} {'判定':>10} {'词数':>6}")
    print(f"{'-'*60}")
    mmx_recommend = 0
    for r in results:
        marker = ""
        if r["verdict"] == "garbage":
            marker = " ← mmx"
            mmx_recommend += 1
        elif r["verdict"] == "poor":
            marker = " ← 建议mmx"
            mmx_recommend += 1
        print(f"{r['image']:<20} {r['quality_score']:>7} {r['verdict']:>10} {r['details']['total_words']:>6}{marker}")
    print(f"{'='*60}")
    print(f"  建议使用 mmx vision 的: {mmx_recommend}/{len(results)} 页 ({mmx_recommend/len(results)*100:.0f}%)")
    print(f"{'='*60}")

    return results


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法:")
        print("  单图检测: python check_ocr_quality.py 某张截图.png")
        print("  批量检测: python check_ocr_quality.py --batch 图片目录/")
        sys.exit(1)

    if sys.argv[1] == "--batch" and len(sys.argv) > 2:
        batch_check(sys.argv[2])
    else:
        check_quality(sys.argv[1])
