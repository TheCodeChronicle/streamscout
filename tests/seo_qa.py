import json, subprocess, sys
from pathlib import Path
from xml.etree import ElementTree as ET
subprocess.run([sys.executable,"generate_pages.py"],check=True)
db=json.loads(Path("releases.json").read_text())
services={x["s"] for x in db["titles"]}
urls=ET.parse("sitemap.xml").getroot()
paths={list(item)[0].text.removeprefix("https://streamscout-c56u.onrender.com/") for item in urls}
assert len(paths)==len(urls)
assert {"","services/","calendar/","genres/"}.issubset(paths)
assert all("title/"+x["id"]+"/" in paths for x in db["titles"])
assert len([x for x in paths if x.startswith("service/")])==len(services)
months={x["d"][:7] for x in db["titles"] if isinstance(x.get("d"),str) and len(x["d"])>=7}
assert all("calendar/"+m+"/" in paths for m in months)
assert "genre/comedy/" in paths
assert "genre/animation-anime/" in paths
assert "Dates may be tentative" in Path("calendar",sorted(months)[0],"index.html").read_text()
assert "og:description" in Path("genres/index.html").read_text()
for item in urls:
    url=list(item)[0].text
    path=url.removeprefix("https://streamscout-c56u.onrender.com/")
    assert (Path(path)/"index.html").is_file(),path
print("SEO route and sitemap checks passed:",len(urls))
