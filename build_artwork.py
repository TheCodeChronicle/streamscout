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
    season_count=0
    unmatched=[]
    # Explicit aliases refer to the same work; never infer a sequel from its predecessor.
    aliases={
        "One Piece (live-action)":["ONE PIECE"],
        "Dan Da Dan":["DAN DA DAN","Dandadan"],
        "The Dangers in My Heart":["Boku no Kokoro no Yabai Yatsu"],
        "Hirayasumi":["ひらやすみ"],
        "MASHLE: MAGIC AND MUSCLES":["Mashle"],
        "Harry Potter (HBO series)":["Harry Potter"],
        "Maxton Hall – The World Between Us":["Maxton Hall - The World Between Us"],
    }
    def year(value):
        return int(value[:4]) if isinstance(value,str) and re.match(r"^\d{4}",value) else None
    def date_ok(x,m,y):
        a=year(x.get("d")); b=year(y.get("release_date") or y.get("first_air_date"))
        if a and b and (m=="movie" or x.get("kind")=="New") and abs(a-b)>1: return False
        return True
    def get_candidates(x,m):
        titles=[x["t"]]+aliases.get(x["t"],[])
        clean=re.sub(r"\s*\((?:live.action|HBO series|TV series|\d{4})\)\s*$","",x["t"],flags=re.I)
        if clean!=x["t"] and clean not in titles: titles.append(clean)
        accepted={norm(t) for t in titles}
        found={}
        for title in titles:
            data=api("search/"+m,{"query":title,"include_adult":"false","language":"en-US","page":1})
            for y in data.get("results",[]):
                if y.get("adult") or not date_ok(x,m,y): continue
                names=[y.get("title"),y.get("name"),y.get("original_title"),y.get("original_name")]
                if not accepted.intersection(norm(z) for z in names if z): continue
                found[y["id"]]=y
            if found: break
            time.sleep(.12)
        return [(m,y) for y in found.values()]
    def choose(x,matches):
        if len(matches)==1: return matches[0]
        # Disambiguate only when an independent strong signal exists.
        known={norm(c) for c in x.get("cast",[]) if isinstance(c,str)} if isinstance(x.get("cast"),list) else set()
        if not known or len(matches)>5: return None
        scored=[]
        for m,y in matches:
            credits=api(m+"/"+str(y["id"])+"/credits")
            overlap=known.intersection(norm(c.get("name")) for c in credits.get("cast",[]))
            if overlap: scored.append((len(overlap),m,y))
        scored.sort(key=lambda v:v[0],reverse=True)
        if scored and (len(scored)==1 or scored[0][0]>scored[1][0]): return scored[0][1:]
        return None
    for x in db["titles"]:
        if x.get("poster"): continue
        typ=x.get("type")
        if typ not in ("Movie","Series","Documentary","Special"): continue
        modes=["tv"] if typ=="Series" else ["movie"] if typ=="Movie" else ["movie","tv"]
        try:
            matches=[]
            for m in modes:
                matches.extend(get_candidates(x,m))
                time.sleep(.12)
            selected=choose(x,matches)
            if not selected:
                unmatched.append({"id":x["id"],"title":x["t"],"reason":"ambiguous" if matches else "no exact title match"})
                continue
            m,y=selected
            poster=image(y.get("poster_path"))
            scope="title"
            if m=="tv":
                n=re.search(r"Season\s+(\d+)",x.get("season",""),re.I)
                if n:
                    season=api("tv/"+str(y["id"])+"/season/"+n.group(1))
                    specific=image(season.get("poster_path"))
                    if specific: poster=specific; scope="season"
            if not poster:
                detail=api(m+"/"+str(y["id"])+"/images",{"include_image_language":"en,null"})
                posters=detail.get("posters",[])
                if posters:
                    poster=image(posters[0].get("file_path"))
            if not poster:
                unmatched.append({"id":x["id"],"title":x["t"],"reason":"no poster available"})
                continue
            x.update(poster=poster,artworkSource="TMDB",artworkScope=scope,tmdbId=y["id"],tmdbType=m)
            backdrop=image(y.get("backdrop_path"))
            if backdrop: x["backdrop"]=backdrop
            # Search results already contain vote data; suppress tiny samples.
            if y.get("vote_count",0)>=10 and isinstance(y.get("vote_average"),(int,float)):
                x["tmdbRating"]=round(y["vote_average"],1)
                x["tmdbVotes"]=y["vote_count"]
            detail=api(m+"/"+str(y["id"]),{"append_to_response":"credits,videos"})
            cast=[c.get("name") for c in detail.get("credits",{}).get("cast",[])[:8] if c.get("name")]
            if cast: x["tmdbCast"]=cast
            videos=detail.get("videos",{}).get("results",[])
            # Only attach explicitly official trailers for new titles; returning seasons
            # require season-level video metadata to avoid advertising an old trailer.
            if m=="tv" and x.get("season"):
                sn=re.search(r"Season\s+(\d+)",x["season"],re.I)
                if sn:
                    videos=api("tv/"+str(y["id"])+"/season/"+sn.group(1)+"/videos").get("results",[])
                else: videos=[]
            elif m=="tv" and x.get("kind")!="New": videos=[]
            trailers=[v for v in videos if v.get("site")=="YouTube" and v.get("type")=="Trailer" and v.get("official") is True and re.fullmatch(r"[A-Za-z0-9_-]{11}",v.get("key",""))]
            if trailers:
                trailers.sort(key=lambda v:v.get("published_at",""),reverse=True)
                x["tmdbTrailerKey"]=trailers[0]["key"]
            count+=1
            season_count+=int(scope=="season")
        except PermissionError:
            print("Artwork stopped: authorization rejected.")
            break
    report={"total":len(db["titles"]),"matched":sum(bool(x.get("poster")) for x in db["titles"]),"season_specific":season_count,"unmatched":unmatched}
    Path("artwork-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    temp=p.with_suffix(".tmp")
    temp.write_text(json.dumps(db,ensure_ascii=False,indent=2))
    temp.replace(p)
    print("Artwork matched:",count,"of",len(db["titles"]),"; season-specific:",season_count,"; unmatched:",len(unmatched))
if __name__=="__main__": main()
