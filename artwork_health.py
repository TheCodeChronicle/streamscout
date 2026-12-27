#!/usr/bin/env python3
"""Read-only artwork availability audit; restricted to authorized image CDN hosts."""
import json, urllib.request, urllib.parse, concurrent.futures
from pathlib import Path
from collections import Counter
HOSTS={"image.tmdb.org","static.tvmaze.com"}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
def check(url):
    try:
        u=urllib.parse.urlsplit(url)
        if u.scheme!="https" or u.hostname not in HOSTS or u.username or u.password or u.port not in (None,443):
            return {"status":"blocked-origin"}
        opener=urllib.request.build_opener(NoRedirect())
        req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":"StreamScout artwork health audit"})
        with opener.open(req,timeout=12) as r:
            return {"status":"ok" if r.headers.get_content_type().startswith("image/") else "unexpected-content-type","http":r.status,"contentType":r.headers.get_content_type(),"contentLength":r.headers.get("Content-Length")}
    except urllib.error.HTTPError as e: return {"status":"http-error","http":e.code}
    except (OSError,ValueError): return {"status":"unreachable"}
def main():
    url="https://streamscout-c56u.onrender.com/releases.json"
    with urllib.request.build_opener(NoRedirect()).open(url,timeout=30) as r:
        raw=r.read(8_000_001)
    if len(raw)>8_000_000: raise ValueError("Feed exceeds limit")
    rows=json.loads(raw)["titles"]
    urls=sorted({x[k] for x in rows for k in ("poster","backdrop") if isinstance(x.get(k),str) and x[k]})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=dict(zip(urls,pool.map(check,urls)))
    report={"records":len(rows),"uniqueImages":len(urls),"statusCounts":dict(Counter(x["status"] for x in results.values())),"missingPosters":[{"id":x["id"],"title":x["t"]} for x in rows if not x.get("poster")],"checks":results,"note":"HEAD checks do not establish image dimensions, identity or usage rights. HTTP errors may reflect rate limits."}
    Path("artwork-health.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print(json.dumps({k:v for k,v in report.items() if k not in ("checks","missingPosters")}))
if __name__=="__main__": main()
