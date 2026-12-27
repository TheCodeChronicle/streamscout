import json, subprocess, sys
from pathlib import Path
from xml.etree import ElementTree as ET
subprocess.run([sys.executable,"generate_pages.py"],check=True)
db=json.loads(Path("releases.json").read_text())
services={x["s"] for x in db["titles"]}
urls=ET.parse("sitemap.xml").getroot()
assert len(urls)==len(db["titles"])+len(services)+2
for item in urls:
    url=list(item)[0].text
    path=url.removeprefix("https://streamscout-c56u.onrender.com/")
    assert (Path(path)/"index.html").is_file(),path
print("SEO route and sitemap checks passed:",len(urls))
