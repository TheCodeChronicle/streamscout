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
    tmdb_ready=False
    if token:
        try: tmdb_ready=bool(api("configuration"))
        except PermissionError: print("TMDB authentication rejected; using independent fallback.")
    if not tmdb_ready: print("TMDB unavailable; using independent fallback.")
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
        a=x.get("originalYear") or year(x.get("d")); b=year(y.get("release_date") or y.get("first_air_date"))
        if x.get("originalYear") and (not b or a!=b): return False
        if a and b and (m=="movie" or x.get("kind")=="New") and abs(a-b)>1: return False
        return True
    def get_candidates(x,m):
        titles=[x["t"]]+aliases.get(x["t"],[])
        # Explicit alternative titles recorded by research, never fuzzy matches.
        if isinstance(x.get("altTitles"),list):
            titles.extend(t for t in x["altTitles"] if isinstance(t,str) and t.strip())
        titles=list(dict.fromkeys(titles))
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
            # Search every recorded alias: the first result may be a different work.
            time.sleep(.12)
        return [(m,y) for y in found.values()]
    def choose(x,matches):
        if len(matches)==1: return matches[0]
        # A verified original platform can disambiguate TV titles with the same name.
        e=x.get("premiereEvidence") or {}
        if e.get("originalService")==x.get("s") and e.get("scope")=="first-us-streaming" and len(matches)<=5 and all(m=="tv" for m,y in matches):
            platform=norm(x["s"])
            platform={"hbomax":"max","appletvplus":"appletv","disney":"disneyplus"}.get(platform,platform)
            network_matches=[]
            for m,y in matches:
                detail=api("tv/"+str(y["id"]))
                names={norm(n.get("name")) for n in detail.get("networks",[])}
                names={{"hbomax":"max","appletvplus":"appletv","disney":"disneyplus","amazonprimevideo":"primevideo"}.get(n,n) for n in names}
                if platform in names: network_matches.append((m,y))
            if len(network_matches)==1: return network_matches[0]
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
    for x in db["titles"] if tmdb_ready else []:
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
                for candidate in posters:
                    poster=image(candidate.get("file_path"))
                    if poster: break
            if not poster:
                unmatched.append({"id":x["id"],"title":x["t"],"reason":"no poster available"})
                continue
            x.update(poster=poster,artworkSource="TMDB",artworkScope=scope,tmdbId=y["id"],tmdbType=m)
            backdrop=image(y.get("backdrop_path"))
            if backdrop: backdrop=backdrop.replace("/w500/","/w1280/")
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
    # Independent TVmaze fallback. Only use exact title and matching network.
    def maze(path):
        req=urllib.request.Request("https://api.tvmaze.com/"+path,headers={"User-Agent":"StreamScout/3.8 artwork","Accept":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=10) as response: return json.load(response)
        except (OSError,ValueError): return None
    def maze_image(value):
        return value if isinstance(value,str) and re.fullmatch(r"https://static\.tvmaze\.com/uploads/images/[A-Za-z0-9_./-]+",value) else None
    def service(value):
        v=norm(value)
        return {"hbomax":"max","amazonprimevideo":"primevideo","amazon":"primevideo","appletvplus":"appletv","disney":"disneyplus"}.get(v,v)
    maze_count=0
    for x in db["titles"]:
        if x.get("poster") or x.get("type") not in ("Series","Documentary"): continue
        rows=maze("search/shows?"+urllib.parse.urlencode({"q":x["t"]})) or []
        matches=[]
        for row in rows:
            y=row.get("show",{})
            if norm(y.get("name"))!=norm(x["t"]): continue
            networks=[service((y.get(k) or {}).get("name")) for k in ("network","webChannel")]
            if service(x.get("s")) not in networks or not date_ok(x,"tv",{"first_air_date":y.get("premiered")}): continue
            matches.append(y)
        if len(matches)==1:
            y=matches[0]
            art=y.get("image") or {}
            poster=maze_image(art.get("original")) or maze_image(art.get("medium"))
            scope="title"
            n=re.search(r"Season\s+(\d+)",x.get("season",""),re.I)
            if n:
                for season in maze("shows/"+str(y["id"])+"/seasons") or []:
                    if season.get("number")!=int(n.group(1)): continue
                    art=season.get("image") or {}
                    specific=maze_image(art.get("original")) or maze_image(art.get("medium"))
                    if specific: poster=specific; scope="season"
            if poster:
                x.update(poster=poster,artworkSource="TVmaze",artworkScope=scope,tvmazeUrl=y.get("url"))
                maze_count+=1
                season_count+=int(scope=="season")
        time.sleep(.3)
    unmatched=[u for u in unmatched if not any(x["id"]==u["id"] and x.get("poster") for x in db["titles"])]
    print("TVmaze fallback matched:",maze_count)
    reasons={u["id"]:u["reason"] for u in unmatched}
    missing=[{"id":x["id"],"title":x["t"],"service":x["s"],"type":x["type"],"reason":reasons.get(x["id"],"no matched poster" if tmdb_ready else "TMDB unavailable; fallback did not match")} for x in db["titles"] if not x.get("poster")]
    from collections import Counter
    providers=Counter(x.get("artworkSource","unspecified") for x in db["titles"] if x.get("poster"))
    by_service={}
    for x in db["titles"]:
        row=by_service.setdefault(x["s"],{"total":0,"poster":0,"backdrop":0})
        row["total"]+=1
        row["poster"]+=bool(x.get("poster"))
        row["backdrop"]+=bool(x.get("backdrop"))
    report={"total":len(db["titles"]),"matched":sum(bool(x.get("poster")) for x in db["titles"]),"season_specific":sum(x.get("artworkScope")=="season" and bool(x.get("poster")) for x in db["titles"]),"unmatched":missing,"missing_count":len(missing),"backdrop_count":sum(bool(x.get("backdrop")) for x in db["titles"]),"providers":dict(providers),"by_service":by_service,"tmdb_available":tmdb_ready,"note":"Matched means a poster URL was assigned, not that its dimensions or HTTP availability were verified."}
    report["placeholder_candidates"]=sum(not x.get("poster") and not x.get("backdrop") for x in db["titles"])
    report["backdrop_only"]=sum(not x.get("poster") and bool(x.get("backdrop")) for x in db["titles"])
    assert report["matched"]+report["missing_count"]==report["total"]
    for item in missing:
        print("Missing poster:",json.dumps(item,ensure_ascii=False))
    print("Artwork coverage summary:",json.dumps({k:v for k,v in report.items() if k not in ("unmatched","by_service")},ensure_ascii=False))
    Path("artwork-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    temp=p.with_suffix(".tmp")
    temp.write_text(json.dumps(db,ensure_ascii=False,indent=2))
    temp.replace(p)
    print("Artwork matched:",count,"of",len(db["titles"]),"; season-specific:",season_count,"; unmatched:",len(unmatched))
if __name__=="__main__":
    main()
    from generate_pages import generate
    generate()
