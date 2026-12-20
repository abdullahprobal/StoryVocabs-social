"""Create native scheduled Facebook posts. Safe to run twice: captions already scheduled or published are skipped."""
import json, sys, time
from datetime import datetime
from pathlib import Path
import requests
H=Path(__file__).parent; sys.path[:0]=[str(H),str(H.parent.parent)]
from engine import settings
from engine.publishers import meta
from posts import POSTS
page=settings.META_PAGE_ID; norm=lambda s:"".join((s or "").split())
def scheduled(): return meta._call("GET",f"/{page}/scheduled_posts",fields="id,message,scheduled_publish_time",limit=100).get("data",[])
recent=meta._call("GET",f"/{page}/posts",fields="id,message",limit=50).get("data",[])
seen={norm(x.get("message")) for x in scheduled()+recent}
failed=0
for x in POSTS:
    if norm(x["caption"]) in seen: print("SKIP",x["id"]); continue
    when=int(datetime.fromisoformat(x["at"]).timestamp())
    if when<time.time()+660: print("TOO LATE",x["id"]); failed+=1; continue
    try:
        with open(H/"img"/f"{x['id']}.jpg","rb") as f:
            r=requests.post(f"{meta.BASE}/{page}/photos",data=dict(published="false",temporary="true",access_token=settings.META_PAGE_TOKEN),files=dict(source=f),timeout=120).json()
        if "id" not in r: raise meta.MetaError(str(r.get("error",{}).get("message")))
        meta._call("POST",f"/{page}/feed",message=x["caption"],published="false",scheduled_publish_time=when,unpublished_content_type="SCHEDULED",**{"attached_media[0]":json.dumps({"media_fbid":r["id"]})})
    except meta.MetaError as e: print("FAILED",x["id"],e); failed+=1; break
now={norm(s.get("message")):s for s in scheduled()}
for x in POSTS:
    s=now.get(norm(x["caption"])); ok=bool(s) and int(datetime.fromisoformat(x["at"]).timestamp())==int(s["scheduled_publish_time"])
    print("CONFIRMED" if ok else "NOT SCHEDULED",x["id"],x["at"],s["id"] if s else "")
sys.exit(1 if failed else 0)
