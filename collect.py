"""Collect AP's public, dated 2026 output into data.json. Public sources only."""
import re,json,subprocess,csv,urllib.request
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"Mozilla/5.0"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read().decode("utf-8","ignore")
def post(u,src):
    try:
        h=get(u)
        d=re.search(r'article:published_time" content="(2026-\d\d-\d\d)|"datePublished"\s*:\s*"(2026-\d\d-\d\d)|<time[^>]*datetime="(2026-\d\d-\d\d)',h)
        t=re.search(r'<title>(.*?)</title>',h,re.S)
        return dict(date=next(x for x in d.groups() if x),title=re.sub(r'\s+',' ',t.group(1)).strip(),url=u,kind=src) if d and t else ("nodate",u)
    except Exception as e: return ("err",u,str(e)[:60])
jobs=[(u,"review") for u in re.findall(r"<loc>(https://reviews[^<]+)</loc>",get("https://reviews.akkhalin.tech/sitemap-posts.xml")) if not re.search(r"\.(png|jpe?g|webp)",u)]
for sm in ("https://akkhalin.tech/blog/sitemap.xml","https://akkhalin.tech/blog/sitemap-posts.xml"):
    try: jobs+=[(u,"blog") for u in re.findall(r"<loc>([^<]+)</loc>",get(sm)) if re.search(r"/blog/[^/]+",u) and not re.search(r"\.(xml|png|jpe?g|webp)$",u)]
    except Exception as e: print(sm,e)
jobs=list(dict.fromkeys(jobs))
with ThreadPoolExecutor(6) as ex: res=list(ex.map(lambda j:post(*j),jobs))
items=[r for r in res if isinstance(r,dict)]; bad=[r for r in res if not isinstance(r,dict)]
for r in csv.DictReader(open("/root/src/replaylab-gta6/clips-ledger.csv")):
    items.append(dict(date=r["date"],title=r["campaign"]+" short",url=r["url"],kind="clip"))
json.dump(sorted(items,key=lambda x:x["date"]),open("data.json","w"),indent=1,ensure_ascii=False)
from collections import Counter
print(Counter(i["kind"] for i in items),Counter(i["date"][:7] for i in items),"skipped",len(bad),bad[:4])
