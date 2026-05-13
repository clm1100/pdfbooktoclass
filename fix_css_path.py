"""修复courseware子目录下章节页的CSS路径"""
import glob, os

base = r'C:\Users\15787\Desktop\book1'
fixed = 0
files = (glob.glob(os.path.join(base, 'courseware/dogman*/chapter*/index.html')) +
         glob.glob(os.path.join(base, 'courseware/dogman*/foreword/index.html')) +
         glob.glob(os.path.join(base, 'courseware/dogman*/appendix/index.html')))

for path in files:
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    old = 'href="../style.css"'
    new = 'href="../../style.css"'
    if old in content:
        content = content.replace(old, new)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        fixed += 1
        print(f'✅ 修正: {os.path.relpath(path, base)}')

print(f'\n共修正 {fixed} 个文件')
