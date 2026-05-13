"""
Check existing dialogue data in analysis files
"""
import json, glob, os

for path in sorted(glob.glob('analysis_dogman6/*.json')):
    name = os.path.basename(path)
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    key = list(data.keys())[0]
    ch = data[key]
    d = ch.get('dialogues', [])
    if d:
        print(f'\n=== {name}: {len(d)} dialogues ===')
        for i, dd in enumerate(d[:3]):
            en = dd.get('english', '')[:80]
            cn = dd.get('chinese', '')[:40]
            print(f'  {i+1}. EN: {en}')
            print(f'     CN: {cn}')
    else:
        print(f'{name}: 0 dialogues')
