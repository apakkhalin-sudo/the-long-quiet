"""Replace ledger dates with the real YouTube publish date (Laos time); report the rest."""
import json,re,importlib.util,requests,datetime as dt
s=importlib.util.spec_from_file_location("g","/root/scripts/google-api.py");g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
H={"Authorization":"Bearer "+g.access_token()};d=json.load(open("data.json"))
ids={}
for i in d:
    m=re.search(r"(?:shorts/|v=)([\w-]{11})",i["url"]) if i["kind"]=="clip" else None
    if m: ids[m[1]]=i
r=requests.get("https://www.googleapis.com/youtube/v3/videos",params={"part":"snippet,status","id":",".join(ids)},headers=H,timeout=30).json()["items"]
ch=0
for v in r:
    x=dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z","+00:00"))+dt.timedelta(hours=7);n=x.date().isoformat()
    ch+=n!=ids[v["id"]]["date"];ids[v["id"]].update(date=n,title=v["snippet"]["title"])
print("youtube",len(ids),"found",len(r),"public",sum(v["status"]["privacyStatus"]=="public" for v in r),"dates changed",ch)
print("other platforms",[(i["date"],i["url"][:50]) for i in d if i["kind"]=="clip" and i not in ids.values()])
print("outside 2026",[i["date"] for i in d if i["date"][:4]!="2026"])
json.dump(d,open("data.json","w"),indent=1,ensure_ascii=False)
