"""data.json + notes.json -> dist/index.html (one self-contained file)."""
import json,html,os
items=json.load(open("data.json"))
for i in items: i["title"]=html.unescape(i["title"])
items+=json.load(open("notes.json"))
items.sort(key=lambda x:x["date"])
assert all(i["date"].startswith("2026-") and i.get("url","https://").startswith("https://") for i in items)
blob=json.dumps(items,ensure_ascii=False).replace("<","\\u003c")
os.makedirs("dist",exist_ok=True)
open("dist/index.html","w").write(open("template.html").read().replace("/*DATA*/",blob))
print(len(items),"items")
