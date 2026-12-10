from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, UTC
from hashlib import sha256
from html.parser import HTMLParser
import json, re, subprocess, sys
from pathlib import Path
from urllib.parse import urljoin

sources = {
 "magdeburg": ("https://1.fc-magdeburg.de/news", "n.rnberg"),
 "nuernberg": ("https://www.fcn.de/news/", "magdeburg"),
 "bielefeld": ("https://www.arminia.de/neues", "kaiserslautern"),
 "kaiserslautern": ("https://fck.de/de/news/", "bielefeld|arminia"),
 "hertha": ("https://www.herthabsc.com/de/nachrichten", "darmstadt"),
 "darmstadt": ("https://www.sv98.de/news/", "hertha"),
 "kiel": ("https://www.holstein-kiel.de/news/", "hannover"),
 "hannover": ("https://www.hannover96.de/aktuelles.html", "holstein|kiel"),
 "braunschweig": ("https://www.eintracht.com/news", "karlsruh"),
 "karlsruhe": ("https://www.ksc.de/profis/aktuelles/", "braunschweig"),
}
out=Path(sys.argv[1])
out.mkdir(exist_ok=True)
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.href=None
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            self.href=dict(attrs).get("href")
    def handle_data(self,data):
        if self.href and data.strip(): self.links.append((self.href,data.strip()))
    def handle_endtag(self,tag):
        if tag=="a": self.href=None

def collect(entry):
    team,(url,pattern)=entry
    path=out/f"{team}.html"
    result=subprocess.run(["curl","--compressed","-LsS","--max-time","12","-w","%{http_code} %{url_effective}","-o",str(path),url],capture_output=True,text=True)
    html=path.read_bytes() if path.exists() else b""
    parser=Links()
    parser.feed(html.decode(errors="replace"))
    links=sorted({(urljoin(url,href),label) for href,label in parser.links if re.search(pattern,href+" "+label,re.I) and not href.startswith(("#","javascript:"))})
    return team, {"url":url,"response":result.stdout,"error":result.stderr,"at":datetime.now(UTC).isoformat(),"sha256":sha256(html).hexdigest(),"candidate_links":links[:20]}
with ThreadPoolExecutor(max_workers=5) as pool:
    records=dict(pool.map(collect,sources.items()))
(out/"source-review.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n")
