"""批量修正各章数据中的OCR文本错误"""
import json

FIXES = {
    'english': [
        ('Waz2up', 'Wazzup'),
        ("can't C U", "can't see you"),
        ('B good', 'be good'),
        ('U will B', "you'll be"),
        ('4 seven-teen', 'for seventeen'),
    ]
}

for ch_name in ['foreword', 'chapter01', 'chapter02', 'chapter03', 'chapter04',
                'chapter05', 'chapter06', 'chapter07', 'chapter08', 'chapter09',
                'chapter10', 'chapter11', 'appendix']:
    path = f'analysis/{ch_name}_data.json'
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    modified = False
    ch_data = data[ch_name]

    for section_name in ['sentences', 'dialogues']:
        if section_name in ch_data:
            for item in ch_data[section_name]:
                for field in ['english']:
                    val = item[field]
                    for old, new in FIXES['english']:
                        if old in val:
                            item[field] = val.replace(old, new)
                            modified = True

    if modified:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f'{ch_name}: fixed')
    else:
        print(f'{ch_name}: no changes')
