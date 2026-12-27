"""Generate crawlable, source-linked release pages without inventing availability."""
import json, re, html, unicodedata
from pathlib import Path
from collections import defaultdict
from xml.etree.ElementTree import Element, SubElement, tostring
BASE="https://streamscout-c56u.onrender.com"
def esc(value): return html.escape(str(value or ""),quote=True)
def slug(value):
    return re.sub(r"[^a-z0-9]+","-",unicodedata.normalize("NFKD",value).encode("ascii","ignore").decode().lower().replace("+"," plus ")).strip("-")
def source(x):
    u=x.get("url","")
    return '<a href="'+esc(u)+'" rel="noopener noreferrer">Release source</a>' if re.match(r"^https?://",u) else ""
def date_label(x):
    d=x.get("d","")
    return (d+(" (year only)" if len(d)==4 else " (month only)" if len(d)==7 else "")) if d else "Date not announced"
def page(path,title,desc,body,schema=None):
    target=Path(path)/"index.html"; target.parent.mkdir(parents=True,exist_ok=True)
    url=BASE+"/"+path+"/"
    structured=json.dumps(schema or {"@context":"https://schema.org","@type":"WebPage","name":title,"url":url},ensure_ascii=False).replace("<","\\u003c")
    target.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><title>'+esc(title)+' | StreamScout</title><meta name="description" content="'+esc(desc)+'"><link rel="canonical" href="'+esc(url)+'"><meta property="og:title" content="'+esc(title)+'"><meta property="og:description" content="'+esc(desc)+'"><meta property="og:url" content="'+esc(url)+'"><meta property="og:type" content="website"><meta name="twitter:card" content="summary"><script type="application/ld+json">'+structured+'</script><style>body{background:#090c13;color:#f4f6fb;font:16px/1.55 system-ui;margin:auto;padding:20px;max-width:900px}a{color:#8dcaff}article{background:#172132;padding:16px;border-radius:12px;margin:12px 0}h1{line-height:1.2}small{color:#b4c0d3}img{max-width:150px;height:auto;float:right;margin:0 0 12px 12px}article{overflow:auto}.seo-placeholder{box-sizing:border-box;width:150px;aspect-ratio:2/3;float:right;margin:0 0 12px 12px;background:linear-gradient(145deg,#34466b,#101725);border:1px solid #ffffff30;border-radius:10px;display:flex;flex-direction:column;justify-content:space-between;align-items:center;text-align:center;padding:12px;overflow-wrap:anywhere;color:#fff}.seo-placeholder strong{font-size:13px;line-height:1.2}.seo-placeholder small{font-size:9px;color:#dbe3f3}a:focus-visible{outline:3px solid white}nav{display:flex;gap:16px;flex-wrap:wrap}</style></head><body><nav><a href="/">StreamScout home</a><a href="/services/">Streaming services</a><a href="/calendar/">Monthly calendars</a><a href="/genres/">Genres</a></nav><main><h1>'+esc(title)+'</h1>'+body+'<p><small>First U.S. streaming premieres and new seasons only. Later catalog additions and platform transfers are excluded. Original premiere dates and platforms remain subject to source verification.</small></p></main><footer><small>This product uses the TMDB API but is not endorsed or certified by TMDB.</small></footer></body></html>',encoding="utf-8")
    return url
def generate():
    db=json.loads(Path("releases.json").read_text(encoding="utf-8"))
    groups=defaultdict(list)
    for x in db["titles"]: groups[x["s"]].append(x)
    urls=[BASE+"/"]
    directory=[]
    for service,rows in sorted(groups.items()):
        path="service/"+slug(service)
        directory.append('<li><a href="/'+path+'/">'+esc(service)+'</a> — '+str(len(rows))+' recorded releases</li>')
        items=[]
        for x in sorted(rows,key=lambda x:(x.get("d") or "9999",x["t"])):
            id=x["id"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+",id): raise ValueError("unsafe record ID")
            dest="title/"+id
            title=x["t"]+" on "+service+(" — "+x["season"] if x.get("season") else "")
            desc="U.S. release information for "+x["t"]+" on "+service+". "+date_label(x)+". Status: "+x["status"]+"."
            poster=x.get("poster","")
            image='<img src="'+esc(poster)+'" alt="" loading="lazy">' if re.match(r"^https://(?:image\.tmdb\.org/t/p/|static\.tvmaze\.com/uploads/images/)",poster) else ""
            if not image:
                image='<div class="seo-placeholder" role="img" aria-label="Official artwork pending"><small>'+esc(service.upper())+'</small><strong>'+esc(x["t"])+'</strong><small>'+esc(x.get("genre") or x["type"])+'</small><small>Official artwork pending</small><small>STREAMSCOUT</small></div>'
            evidence=x.get("premiereEvidence") or {}
            evidence_url=evidence.get("sourceUrl","")
            valid_evidence=(evidence.get("scope")=="first-us-streaming" and evidence.get("originalDate")==x.get("d") and evidence.get("originalService")==service and re.fullmatch(r"\d{4}-\d{2}-\d{2}",evidence.get("verifiedOn","")) and bool(evidence.get("sourceName")) and re.match(r"^https://",evidence_url))
            evidence_html=('<p><strong>Original premiere evidence recorded:</strong> <a rel="noopener noreferrer" href="'+esc(evidence_url)+'">'+esc(evidence.get("sourceName"))+'</a>. Source still subject to independent review.</p>') if valid_evidence else '<p><strong>Original premiere evidence:</strong> Further source review needed.</p>'
            body='<article>'+image+'<p><strong>Recorded release:</strong> '+esc(date_label(x))+'</p><p><strong>Confidence:</strong> '+esc(x["status"])+'</p><p><strong>Format:</strong> '+esc(x["type"])+'</p><p><strong>Last verified:</strong> '+esc(x.get("v"))+'</p>'+evidence_html+'<p>'+source(x)+'</p><p><a href="/'+path+'/">More releases on '+esc(service)+'</a></p></article>'
            schema={"@context":"https://schema.org","@type":"WebPage","name":title,"description":desc,"url":BASE+"/"+dest+"/"}
            urls.append(page(dest,title,desc,body,schema))
            items.append('<article><a href="/'+dest+'/"><strong>'+esc(x["t"])+'</strong></a><br><small>'+esc(date_label(x))+' · '+esc(x["status"])+' · '+esc(x.get("season") or x["type"])+'</small></article>')
        urls.append(page(path,service+" streaming release calendar","Recorded U.S. release dates, announcements and confidence levels for "+service+".",'<p>'+str(len(rows))+' recorded releases, including historical entries and announcements.</p>'+''.join(items)))
    urls.append(page("services","U.S. streaming service directory","Browse StreamScout release coverage by streaming service.",'<ul>'+''.join(directory)+'</ul>'))
    # Broad, meaningful categories instead of hundreds of near-duplicate tag pages.
    categories={
        "Action & adventure":r"\b(action|adventure|superhero|western)\b",
        "Animation & anime":r"\b(animat\w*|anime)\b",
        "Comedy":r"\b(comedy|stand.up|sitcom)\b",
        "Documentaries":r"\b(documentar\w*|docuseries|nature)\b",
        "Drama":r"\b(drama|k.drama)\b",
        "Family":r"\b(family|kids|children)\b",
        "Fantasy & science fiction":r"\b(fantasy|sci.fi|science fiction)\b",
        "Music & performance":r"\b(music|concert|performance|musical)\b",
        "Reality & competition":r"\b(reality|competition|game show)\b",
        "Sports":r"\b(sports|tennis|wrestling|boxing)\b",
    }
    monthly=defaultdict(list)
    for x in db["titles"]:
        d=x.get("d") or ""
        if re.fullmatch(r"\d{4}-(?:0[1-9]|1[0-2])(?:-\d{2})?",d):
            monthly[d[:7]].append(x)
    def cards(rows):
        return "".join('<article><a href="/title/'+esc(x["id"])+'/"><strong>'+esc(x["t"])+'</strong></a><br><small>'+esc(x["s"])+' · '+esc(date_label(x))+' · '+esc(x["status"])+' · '+esc(x.get("season") or x["type"])+'</small></article>' for x in sorted(rows,key=lambda x:(x.get("d") or "9999",x["t"])))
    from datetime import date
    month_links=[]
    for month,rows in sorted(monthly.items()):
        label=date.fromisoformat(month+"-01").strftime("%B %Y")
        path="calendar/"+month
        month_links.append('<li><a href="/'+path+'/">'+esc(label)+'</a> — '+str(len(rows))+' recorded releases</li>')
        urls.append(page(path,label+" streaming premieres","Browse recorded U.S. streaming premieres and new seasons for "+label+".",'<p>Dates may be tentative. Year-only and undated announcements are not assigned to a month.</p>'+cards(rows)))
    urls.append(page("calendar","Monthly streaming premiere calendars","Browse recorded streaming premieres by month.",'<ul>'+''.join(month_links)+'</ul>'))
    genre_links=[]
    for genre,pattern in categories.items():
        rows=[x for x in db["titles"] if re.search(pattern,str(x.get("genre") or "")+" "+str(x.get("type") or ""),re.I)]
        if not rows: continue
        path="genre/"+slug(genre)
        genre_links.append('<li><a href="/'+path+'/">'+esc(genre)+'</a> — '+str(len(rows))+' recorded releases</li>')
        urls.append(page(path,genre+" streaming premieres","Browse recorded U.S. streaming premiere information for "+genre+".",'<p>Titles may appear in more than one genre. Dates and platforms remain subject to source review.</p>'+cards(rows)))
    urls.append(page("genres","Streaming premieres by genre","Browse release calendars by genre.",'<ul>'+''.join(genre_links)+'</ul>'))
    root=Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for url in sorted(set(urls)): SubElement(SubElement(root,"url"),"loc").text=url
    Path("sitemap.xml").write_bytes(tostring(root,encoding="utf-8",xml_declaration=True))
    print("SEO pages generated:",len(set(urls))-1)
if __name__=="__main__": generate()
