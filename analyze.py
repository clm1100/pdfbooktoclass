"""
analyze.py - Analyze Dog Man extracted text for teaching guide generation.
Outputs analysis_data.json with word frequencies, sight words, characters, and sample sentences.
"""
import json
import re
import os
from collections import Counter
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

INPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "doc.md")
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "analysis_data.json")

# ── Dolch sight words (first grade) ──
DOLCH_WORDS = {
    'a', 'about', 'after', 'again', 'all', 'always', 'am', 'an', 'and',
    'any', 'are', 'around', 'as', 'ask', 'at', 'ate', 'away', 'be',
    'because', 'been', 'before', 'best', 'better', 'big', 'black', 'blue',
    'both', 'bring', 'brown', 'but', 'buy', 'by', 'call', 'came', 'can',
    'carry', 'clean', 'cold', 'come', 'could', 'cut', 'did', 'do', 'does',
    'done', 'don\'t', 'down', 'draw', 'drink', 'eat', 'eight', 'every',
    'fall', 'far', 'fast', 'find', 'first', 'five', 'fly', 'for', 'found',
    'four', 'from', 'full', 'funny', 'gave', 'get', 'give', 'go', 'goes',
    'going', 'good', 'got', 'green', 'grow', 'had', 'has', 'have', 'he',
    'help', 'her', 'here', 'him', 'his', 'hold', 'hot', 'how', 'hurt',
    'i', 'if', 'in', 'into', 'is', 'it', 'its', 'jump', 'just', 'keep',
    'kind', 'know', 'laugh', 'let', 'light', 'like', 'little', 'live',
    'long', 'look', 'made', 'make', 'many', 'may', 'me', 'much', 'must',
    'my', 'myself', 'never', 'new', 'no', 'not', 'now', 'of', 'old',
    'on', 'once', 'one', 'only', 'open', 'or', 'our', 'out', 'over',
    'own', 'pick', 'play', 'please', 'pretty', 'pull', 'put', 'ran',
    'read', 'red', 'ride', 'right', 'round', 'run', 'said', 'saw', 'say',
    'see', 'seven', 'shall', 'she', 'show', 'sing', 'sit', 'six', 'sleep',
    'small', 'so', 'some', 'soon', 'start', 'stop', 'take', 'tell', 'ten',
    'thank', 'that', 'the', 'their', 'them', 'then', 'there', 'these',
    'they', 'think', 'this', 'those', 'three', 'to', 'today', 'together',
    'too', 'try', 'two', 'under', 'up', 'upon', 'us', 'use', 'very',
    'walk', 'want', 'warm', 'was', 'wash', 'we', 'well', 'went', 'were',
    'what', 'when', 'where', 'which', 'white', 'who', 'why', 'will',
    'wish', 'with', 'work', 'would', 'write', 'yes', 'you', 'your'
}

# ── Known Dog Man characters ──
KNOWN_CHARACTERS = {
    'dog', 'man', 'petey', 'chief', 'sarah', 'zuzu', 'harold',
    'george', 'cat', 'kid', 'piggy', 'crunky', 'bub', 'fleas',
    'big', 'jim', 'yolay', 'yolanda', 'caprese', 'phil',
    'hatoff', 'molly', 'hatch', 'dav', 'pilkey', 'jose',
    'garibaldi', 'ken', 'geist', 'david', 'saylor'
}

# ── Sections to filter from text ──
SKIP_PATTERNS = [
    r"^Copyright",
    r"^All rights reserved",
    r"^This book is a work of fiction",
    r"^Library of Congress",
    r"^e-ISBN",
    r"^first edition",
    r"^edited by",
    r"^book design by",
    r"^color by",
    r"^color flatting by",
    r"^creative director",
    r"^Published by",
    r"^The publisher does not",
    r"^www\.",
    r"^OPTION \d",
    r"^Flip-O-Rama works best",
    r"^ABOUT THE",
    r"^GET READING WITH",
    r"^“A fun introduction",
    r"^SCHOLASTIC",
]


def load_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def clean_text(text):
    """Remove boilerplate and keep story content."""
    lines = text.split('\n')
    kept = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        skip = False
        for pat in SKIP_PATTERNS:
            if re.search(pat, line):
                skip = True
                break
        if skip:
            continue
        # Remove page numbers and chapter markers
        line = re.sub(r'^[\-–]\d+[\-–]$', '', line)
        # Remove leading numbering
        line = re.sub(r'^\d+\t+', '', line)
        # Remove section labels
        line = re.sub(r'^(目录文字|前言及故事正文文字|附录及后记文字)[：:]\s*', '', line)
        if line.strip():
            kept.append(line.strip())
    return '\n'.join(kept)


CONTRACTION_MERGE = {
    "'s": "is", "n't": "not", "'re": "are", "'ve": "have",
    "'m": "am", "'ll": "will", "'d": "would",
}

# Fragments that form informal contractions
INFORMAL_MERGE = {"gon": "gonna", "wan": "wanna"}


def tokenize(text):
    tokens = word_tokenize(text)
    # Lowercase and keep only alphabetic or alphanumeric tokens
    cleaned = [t.lower() for t in tokens if re.search(r'[a-z0-9]', t.lower())]
    # Merge contraction fragments
    result = []
    for t in cleaned:
        if t in CONTRACTION_MERGE:
            result.append(CONTRACTION_MERGE[t])
        elif t.startswith("'") or len(t) <= 1:
            continue
        else:
            result.append(t)
    # Second pass: merge "gon"+"na" → "gonna", "wan"+"na" → "wanna"
    merged = []
    i = 0
    while i < len(result):
        if result[i] in INFORMAL_MERGE and i + 1 < len(result) and result[i + 1] == "na":
            merged.append(INFORMAL_MERGE[result[i]])
            i += 2
        else:
            merged.append(result[i])
            i += 1
    return merged


def compute_frequencies(tokens, remove_stops=True):
    stops = set(stopwords.words('english')) if remove_stops else set()
    filtered = [t for t in tokens if t not in stops]
    return Counter(filtered).most_common()


def find_sight_words(tokens):
    """Find Dolch sight words present in text with counts."""
    token_counter = Counter(tokens)
    found = {}
    for word in DOLCH_WORDS:
        if word in token_counter:
            found[word] = token_counter[word]
    return dict(sorted(found.items(), key=lambda x: x[1], reverse=True))


def extract_character_names(tokens):
    """Extract proper nouns likely to be character names."""
    token_counter = Counter(tokens)
    characters = {}
    for word, count in token_counter.most_common(500):
        if word in KNOWN_CHARACTERS or (
            word[0].isupper() and len(word) > 1 and word.lower() not in token_counter
        ):
            pass
    # Use known characters that appear in text
    for word in KNOWN_CHARACTERS:
        if word in token_counter:
            characters[word] = token_counter[word]
    return dict(sorted(characters.items(), key=lambda x: x[1], reverse=True))


def extract_sentences(text, words, n=8):
    """Extract sample sentences containing top vocabulary words."""
    # Split by sentence boundaries AND by newlines
    raw_sentences = []
    for line in text.split('\n'):
        line = line.strip()
        if line:
            raw_sentences.extend([s.strip() for s in re.split(r'(?<=[.!?])\s+', line) if s.strip()])
    sentences = []
    seen = set()
    for word, _ in words:
        for s in raw_sentences:
            s = s.strip()
            if len(s) < 20:
                continue
            # Skip all-caps, numeric, chapter headers, metadata, TOC
            if s.upper() == s:
                continue
            if re.search(r'^\d+$', s):
                continue
            if re.match(r'^(Chapter|Foreword|Fore-Foreword|Two Messages|The Sad Guy)', s, re.IGNORECASE):
                continue
            if word.lower() in s.lower() and s not in seen:
                sentences.append({"word": word, "sentence": s})
                seen.add(s)
                break
        if len(sentences) >= n:
            break
    return sentences


def classify_word(word):
    """Simple word classification for teaching purposes."""
    nouns = {'tion', 'ment', 'ness', 'ity', 'er', 'or', 'ing'}
    verbs = {'ed', 'ing', 'en', 'ize'}
    adj = {'ous', 'ful', 'less', 'able', 'y', 'al'}
    if word[0].isupper():
        return "Proper Noun"
    for suffix in nouns:
        if word.lower().endswith(suffix):
            return "Noun"
    for suffix in verbs:
        if word.lower().endswith(suffix):
            return "Verb"
    for suffix in adj:
        if word.lower().endswith(suffix):
            return "Adjective"
    return "Common Word"


def main():
    print("Loading text...")
    raw = load_text(INPUT)

    print("Cleaning text...")
    cleaned = clean_text(raw)

    print("Tokenizing...")
    all_tokens = tokenize(cleaned)

    print(f"Total tokens: {len(all_tokens)}")
    print(f"Unique tokens: {len(set(all_tokens))}")

    print("Computing frequencies (no stopwords)...")
    top_words = compute_frequencies(all_tokens, remove_stops=True)

    print("Computing frequencies (with stopwords)...")
    all_freq = compute_frequencies(all_tokens, remove_stops=False)

    print("Finding sight words...")
    sight_words = find_sight_words(all_tokens)

    print("Extracting character names...")
    characters = extract_character_names(all_tokens)

    print("Extracting sample sentences...")
    sample_sentences = extract_sentences(cleaned, top_words[:20], n=8)

    # Build output data
    data = {
        "book_title": "Dog Man: Brawl of the Wild",
        "author": "Dav Pilkey",
        "reading_level": "Grade 1 (Ages 6-7)",
        "stats": {
            "total_words": len(all_tokens),
            "unique_words": len(set(all_tokens)),
            "avg_word_length": round(sum(len(w) for w in all_tokens) / len(all_tokens), 1) if all_tokens else 0
        },
        "top_vocabulary": [
            {"rank": i+1, "word": word, "count": count, "type": classify_word(word)}
            for i, (word, count) in enumerate(top_words[:100])
        ],
        "sight_words_found": [
            {"word": word, "count": count}
            for word, count in list(sight_words.items())[:50]
        ],
        "characters": [
            {"name": word.title(), "count": count}
            for word, count in list(characters.items())[:20]
        ],
        "sample_sentences": sample_sentences,
        # All words sorted by frequency (with stopwords, for reference)
        "all_word_frequencies": [
            {"word": word, "count": count}
            for word, count in all_freq[:200]
        ]
    }

    print(f"Writing output to {OUTPUT}...")
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # Print summary
    print("\n=== SUMMARY ===")
    print(f"Total words: {data['stats']['total_words']}")
    print(f"Unique words: {data['stats']['unique_words']}")
    print(f"Top 10 words: {[w for w, _ in top_words[:10]]}")
    print(f"Sight words found: {len(sight_words)}")
    print(f"Characters found: {len(characters)}")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
