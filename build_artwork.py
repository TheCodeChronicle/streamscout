#!/usr/bin/env python3
"""Build-time artwork enrichment. Never writes credentials to public files."""
import json, os, re, time, unicodedata, urllib.request, urllib.parse, urllib.error
from pathlib import Path
p=Path("releases.json")
db=json.loads(p.read_text())
token=os.environ.get("TMDB_API_TOKEN","").strip()
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s or "").casefold() if c.isalnum() and not unicodedata.combining(c))
def api(path,params=None):
    url="https://api.themoviedb.org/3/"+path+"?"+urllib.parse.urlencode(params or {})
    req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=12) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (401,403): raise PermissionError("TMDB authentication rejected")
            if e.code!=429 and e.code<500: return {}
            time.sleep(min(8,2**attempt))
        except (OSError,ValueError): time.sleep(2**attempt)
    return {}
def image(path):
    return "https://image.tmdb.org/t/p/w500"+path if isinstance(path,str) and re.fullmatch(r"/[a-zA-Z0-9_.-]+",path) else None
def main():
    if not token:
        print("Artwork skipped: TMDB_API_TOKEN is not configured."); return
    try:
        if not api("configuration"): print("Artwork skipped: TMDB unavailable."); return
    except PermissionError: print("Artwork skipped: TMDB authentication rejected."); return
    count=0
    for x in db["titles"]:
        if x.get("poster"): continue
        typ=x.get("type")
        if typ not in ("Movie","Series","Documentary","Special"): continue
        modes=["tv"] if typ=="Series" else ["movie"] if typ=="Movie" else ["movie","tv"]
        matches=[]
        for m in modes:
            try:
                data=api("search/"+m,{"query":x["t"],"include_adult":"false","language":"en-US","page":1})
            except PermissionError: print("Artwork stopped: authorization rejected."); break
            for y in data.get("results",[]):
                if y.get("adult") or norm(y.get("title") or y.get("name"))!=norm(x["t"]): continue
                if not y.get("poster_path"): continue
                first=y.get("release_date") or y.get("first_air_date") or ""
                if m=="movie" and x.get("d") and first and abs(int(first[:4])-int(x["d"][:4]))>1: continue
                if m=="tv" and x.get("kind")=="New" and x.get("d") and first and abs(int(first[:4])-int(x["d"][:4]))>1: continue
                matches.append((m,y))
            time.sleep(.15)
        if len(matches)!=1: continue
        m,y=matches[0]
        poster=image(y.get("poster_path"))
        if not poster: continue
        scope="title"
        if m=="tv":
            n=re.search(r"Season\s+(\d+)",x.get("season",""),re.I)
            if n:
                try: season=api("tv/"+str(y["id"])+"/season/"+n.group(1))
                except PermissionError: season={}
                specific=image(season.get("poster_path"))
                if specific: poster=specific; scope="season"
        x.update(poster=poster,artworkSource="TMDB",artworkScope=scope,tmdbId=y["id"],tmdbType=m)
        backdrop=image(y.get("backdrop_path"))
        if backdrop: x["backdrop"]=backdrop
        count+=1
    temp=p.with_suffix(".tmp")
    temp.write_text(json.dumps(db,ensure_ascii=False,indent=2))
    temp.replace(p)
    print("Artwork matched:",count,"of",len(db["titles"]))
if __name__=="__main__": main()
