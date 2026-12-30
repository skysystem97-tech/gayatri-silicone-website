"""Checks the built site before upload.  Run: python source/check.py"""
import json, re, shutil, subprocess, sys
from urllib.robotparser import RobotFileParser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from content import DOMAIN, MAIN, WHATSAPP, tube_facts

SITE = Path(__file__).resolve().parent.parent / "site"
bad = []


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.h1 = 0; self.ids = []; self.links = []; self.imgs = []; self.ld = []; self.title = self.desc = self.canon = ""; self.on = None; self.labels = set(); self.fields = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        if tag == "h1": self.h1 += 1
        if tag == "img": self.imgs.append(a)
        if tag == "label": self.labels.add(a.get("for"))
        if tag in ("input", "select", "textarea") and a.get("type") != "hidden" and "hp" not in a.get("class", ""): self.fields.append(a)
        if tag == "meta" and a.get("name") == "description": self.desc = a["content"]
        if tag == "meta" and a.get("property") == "og:image": self.links.append(a["content"].replace(DOMAIN + "/", ""))
        if tag == "link" and a.get("rel") == "canonical": self.canon = a["href"]
        self.links += [a[k] for k in ("href", "src") if k in a and tag != "base" and a.get("rel") != "canonical"]
        self.on = "title" if tag == "title" else "ld" if a.get("type") == "application/ld+json" else self.on

    def handle_endtag(self, tag):
        if tag in ("title", "script"): self.on = None

    def handle_data(self, s):
        if self.on == "title": self.title += s
        if self.on == "ld": self.ld.append(s)


pages = {f.name: Page(f) for f in SITE.glob("*.html")}
sitemap = set(re.findall(r"<loc>(.*?)</loc>", (SITE / "sitemap.xml").read_text(encoding="utf-8")))
for name, p in pages.items():
    say = lambda msg: bad.append(f"{name}: {msg}")
    if p.h1 != 1: say(f"{p.h1} h1 tags")
    if len(set(p.ids)) != len(p.ids): say("duplicate id")
    if len(p.title) > 60: say(f"title is {len(p.title)} characters")
    if name not in ("404.html", "privacy.html") and not 90 <= len(p.desc) <= 160: say(f"description is {len(p.desc)} characters")
    if name != "404.html" and p.canon not in sitemap: say("canonical is not in the sitemap")
    for i in p.imgs:
        if "alt" not in i or not (SITE / i["src"]).is_file() or "width" not in i: say(f"image problem {i.get('src')}")
    for f in p.fields:
        if f.get("id") not in p.labels and "aria-label" not in f: say(f"field without a label {f.get('name')}")
    for u in p.links:
        u = urlparse(u)
        if u.scheme or u.netloc:
            if u.netloc and u.netloc in MAIN and u.path != "/": say(f"links to {u.path} on the main site, which may move")
            continue
        target = "index.html" if u.path == "./" else u.path or name
        if not (SITE / target).is_file(): say(f"broken link {target}")
        elif u.fragment and u.fragment not in pages[target].ids: say(f"no #{u.fragment} in {target}")
    graph = json.loads("".join(p.ld))["@graph"]
    text = (SITE / name).read_text(encoding="utf-8")
    body = text.split("</head>")[1]
    for node in graph:
        if node["@type"] == "FAQPage":
            for q in node["mainEntity"]:
                if q["name"] not in body or q["acceptedAnswer"]["text"] not in body: say(f"FAQ data not on the page: {q['name']}")
    if "—" in body: say("em dash")
    if body.count(f"https://wa.me/{WHATSAPP}?text=") < 3: say("WhatsApp links are missing")
for a in ("title", "desc"):
    seen = [getattr(p, a) for p in pages.values()]
    if len(set(seen)) != len(seen): bad.append(f"two pages share a {a}")
if len(sitemap) != len(pages) - 1: bad.append("sitemap does not match the pages")

robots = RobotFileParser(); robots.parse((SITE / "robots.txt").read_text(encoding="utf-8").splitlines())
for bot in ("Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot", "Applebot"):
    if not robots.can_fetch(bot, DOMAIN + "/tc-gaskets.html"): bad.append(f"robots.txt blocks {bot}")
if [round(x, 1) for x in tube_facts(8, 2)] != [12, 72.3, 13.8, 50.3]: bad.append("tubing weight calculation is wrong")

if shutil.which("node"):
    test = """const {matchClamp:m}=require(process.argv[1]),a=require('assert'),s=[25,34,50.5,64].map(od=>({od}));
a.equal(m(64,s).hit.od,64);a.equal(m(62,s).hit.od,64);a.equal(m(51,s).hit.od,50.5);
const n=m(57,s);a.equal(n.hit,null);a.equal(n.below.od,50.5);a.equal(n.above.od,64);a.equal(m(90,s).above,undefined);a.equal(m(15,s).below,undefined);"""
    r = subprocess.run(["node", "-e", test, str(SITE / "assets/site.js")], capture_output=True, text=True)
    if r.returncode: bad.append("size finder test failed: " + r.stderr[-300:])
else:
    print("node not found, size finder test skipped")

print("\n".join(bad) or f"OK: {len(pages)} pages, {sum(len(p.links) for p in pages.values())} links and files, structured data and size finder")
sys.exit(bool(bad))
