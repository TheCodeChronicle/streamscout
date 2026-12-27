"""Build a review queue; a recorded date is not proof of a first streaming debut."""
import json
from pathlib import Path
from collections import Counter
from datetime import date
from urllib.parse import urlsplit

def evidence_valid(x):
    e=x.get("premiereEvidence")
    if not isinstance(e,dict): return False
    try:
        u=urlsplit(e["sourceUrl"])
        checked=date.fromisoformat(e["verifiedOn"])
        original=e["originalDate"]
        date.fromisoformat(original+{4:"-01-01",7:"-01",10:""}[len(original)])
        return (u.scheme in ("http","https") and bool(u.hostname) and checked<=date.today()
                and e["scope"]=="first-us-streaming" and e["originalService"]==x["s"]
                and original==x["d"] and bool(e["sourceName"].strip()))
    except (KeyError,ValueError,TypeError,AttributeError): return False

def review(rows):
    queue=[]
    for x in rows:
        if evidence_valid(x): continue
        flags=[]
        if x.get("premiereScopeNote"): flags.append("cross-platform consolidation requires evidence")
        if x.get("originalYear") and x.get("d") and str(x["originalYear"])!=x["d"][:4]: flags.append("original year differs from recorded streaming year")
        if x.get("kind")=="Returning": flags.append("verify this season has not streamed before")
        if not x.get("d"): flags.append("date not announced")
        if x.get("status")!="Confirmed": flags.append("release date not marked confirmed")
        flags.append("first US streaming evidence missing or invalid")
        priority=1 if any("cross-platform" in f or "original year" in f for f in flags) else 2 if x.get("d") else 3
        queue.append({"id":x["id"],"title":x["t"],"service":x["s"],"date":x.get("d"),"season":x.get("season"),"recordedStatus":x.get("status"),"existingSource":x.get("url"),"priority":priority,"flags":flags})
    queue.sort(key=lambda x:(x["priority"],x["date"] or "9999",x["id"]))
    return {"total":len(rows),"evidence_fields_valid":len(rows)-len(queue),"review_needed":len(queue),"priority_counts":dict(Counter(x["priority"] for x in queue)),"queue":queue,"note":"Structural evidence checks only; source claims must be checked by a researcher. A confirmed date is not necessarily a confirmed first streaming premiere."}

def main():
    db=json.loads(Path("releases.json").read_text(encoding="utf-8"))
    result=review(db["titles"])
    Path("premiere-review.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Premiere review:",result["total"],"records;",result["review_needed"],"need evidence")
if __name__=="__main__": main()
