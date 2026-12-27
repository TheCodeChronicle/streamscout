#!/usr/bin/env python3
"""Generate non-mutating research priorities; never change release confidence."""
import json, re, collections
from pathlib import Path
from datetime import date, timedelta
def main():
    db=json.loads(Path("releases.json").read_text(encoding="utf-8"))
    html=Path("index.html").read_text(encoding="utf-8")
    services=json.loads(re.search(r"var SV=(\[[^\n]+\]);",html).group(1))
    rows=db["titles"]
    counts=collections.Counter(x["s"] for x in rows)
    cutoff=(date.today()-timedelta(days=30)).isoformat()
    def entry(x):
        return {k:x.get(k) for k in ("id","t","s","d","status","v","url")}
    report={"generated":date.today().isoformat(),"total":len(rows),"platform_counts":dict(counts),"empty_platforms":[s for s in services if not counts[s]],"undated":[entry(x) for x in rows if not x.get("d")],"stale_verification":[entry(x) for x in rows if x.get("v","")<cutoff],"nonconfirmed":[entry(x) for x in rows if x.get("status")!="Confirmed"],"note":"These are review candidates, not proof of errors or current availability. Repository artwork is not production artwork."}
    Path("research-priorities.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Records:",len(rows),"Empty platforms:",len(report["empty_platforms"]),"Undated:",len(report["undated"]))
if __name__=="__main__": main()
