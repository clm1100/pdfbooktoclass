import json

with open(r'C:\Users\15787\Desktop\book1\analysis\foreword_data.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

ex = d['foreword']['vocabulary'][0]['example']
print(f"JSON value: {repr(ex)}")

# 模板会输出: <div class="example">"{ex}"</div>
# 所以如果ex是 "Some text" (带引号), 结果会是 ""Some text""
print(f"Template output: \"{ex}\"")
