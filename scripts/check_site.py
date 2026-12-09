from html.parser import HTMLParser
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HTML_FILES = [
    ROOT / "index.html",
    ROOT / "404.html",
    ROOT / "writing" / "ai-before-2030.html",
]

class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.duplicates = []
        self.local_targets = []
        self.images_without_alt = []
        self.fragments = []
        self.has_main = False
        self.has_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "main":
            self.has_main = True
        if tag == "title":
            self.has_title = True
        if "id" in attrs:
            value = attrs["id"]
            if value in self.ids:
                self.duplicates.append(value)
            self.ids.add(value)
        if tag == "a" and attrs.get("href", "").startswith("#"):
            self.fragments.append(attrs["href"][1:])
        if tag == "img" and "alt" not in attrs:
            self.images_without_alt.append(attrs.get("src", "(unknown image)"))
        if tag == "a" and attrs.get("target") == "_blank":
            rel = set((attrs.get("rel") or "").lower().split())
            if not {"noopener", "noreferrer"}.issubset(rel):
                self.local_targets.append("unsafe external link: " + attrs.get("href", "(unknown)"))
        value = attrs.get("href") or attrs.get("src", "")
        if value and not re.match(r"^(?:[a-z]+:|#|//|data:)", value, re.I):
            self.local_targets.append(value.split("#", 1)[0].split("?", 1)[0])

errors = []
for file in HTML_FILES:
    if not file.is_file():
        errors.append(f"{file.relative_to(ROOT)}: missing")
        continue
    parser = SiteParser()
    parser.feed(file.read_text(encoding="utf-8"))
    if not parser.has_title:
        errors.append(f"{file.name}: missing title")
    if not parser.has_main:
        errors.append(f"{file.name}: missing main landmark")
    if parser.duplicates:
        errors.append(f"{file.name}: duplicate IDs: {', '.join(parser.duplicates)}")
    if parser.images_without_alt:
        errors.append(f"{file.name}: images missing alt text")
    for fragment in parser.fragments:
        if fragment not in parser.ids:
            errors.append(f"{file.name}: missing anchor target #{fragment}")
    for target in parser.local_targets:
        if target.startswith("unsafe external link:"):
            errors.append(target)
        elif target and not (file.parent / target).exists():
            errors.append(f"{file.relative_to(ROOT)}: missing local asset: {target}")

for required in ("index.html", "styles.css", "404.html", "robots.txt", "sitemap.xml"):
    if not (ROOT / required).is_file():
        errors.append(f"{required}: missing")

homepage = (ROOT / "index.html").read_text(encoding="utf-8")
for required_text in (
    'class="index-grid"',
    "Building",
    "Writing",
    "Now",
    'href="./writing/ai-before-2030.html"',
    "mailto:",
):
    if required_text not in homepage:
        errors.append(f"index.html: missing required content: {required_text}")
if homepage.count('class="index-column"') != 2:
    errors.append("index.html: expected exactly two index columns")
if re.search(r"<h2[^>]*>\s*Projects\s*</h2>", homepage, re.I):
    errors.append("index.html: Projects section should be removed")
if homepage.count('href="./writing/ai-before-2030.html"') != 1:
    errors.append("index.html: expected exactly one Writing article link")

essay = (ROOT / "writing" / "ai-before-2030.html").read_text(encoding="utf-8")
for required_text in (
    "Will AI end the world before 2030",
    "International AI Safety Report 2026",
    "Expert Survey on Progress in AI",
    "AI Security Institute",
    "2026 AI Index",
    "Research checked 9 December 2026",
):
    if required_text not in essay:
        errors.append(f"writing/ai-before-2030.html: missing source/content marker: {required_text}")
if essay.count('target="_blank"') != essay.count('rel="noopener noreferrer"'):
    errors.append("writing/ai-before-2030.html: external links should use safe target attributes")

for removed in ("script.js", "assets"):
    if (ROOT / removed).exists():
        errors.append(f"obsolete asset remains: {removed}")

if errors:
    print("\n".join(f"FAIL: {item}" for item in errors))
    sys.exit(1)

print("PASS: homepage, essay, metadata, links, source references, landmarks, accessibility and obsolete-asset checks")