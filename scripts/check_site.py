from html.parser import HTMLParser
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HTML_FILES = [ROOT / "index.html", ROOT / "404.html"]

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
        if (tag in ("a", "link", "script") and "href" in attrs) or (tag == "script" and "src" in attrs) or (tag == "img" and "src" in attrs):
            value = attrs.get("href") or attrs.get("src", "")
            if value and not re.match(r"^(?:[a-z]+:|#|//|data:)", value, re.I):
                self.local_targets.append(value.split("#", 1)[0].split("?", 1)[0])

errors = []
for file in HTML_FILES:
    parser = SiteParser()
    parser.feed(file.read_text(encoding="utf-8"))
    if not parser.has_title:
        errors.append(f"{file.name}: missing title")
    if file.name == "index.html" and not parser.has_main:
        errors.append("index.html: missing main landmark")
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
        elif target and not (ROOT / target).exists():
            errors.append(f"{file.name}: missing local asset: {target}")

for required in ("index.html", "styles.css", "404.html", "robots.txt", "sitemap.xml"):
    if not (ROOT / required).is_file():
        errors.append(f"{required}: missing")

html = (ROOT / "index.html").read_text(encoding="utf-8")
for required_text in ('class="index-grid"', "Building", "Writing", "Now", "mailto:"):
    if required_text not in html:
        errors.append(f"index.html: missing Paco-style content element: {required_text}")
if re.search(r"<h2[^>]*>\s*Projects\s*</h2>", html, re.I):
    errors.append("index.html: Projects section should be removed")
if html.count('class="index-column"') != 2:
    errors.append("index.html: expected exactly two index columns (Building and Writing)")
for removed in ("script.js", "assets"):
    if (ROOT / removed).exists():
        errors.append(f"obsolete asset remains: {removed}")

if errors:
    print("\n".join(f"FAIL: {item}" for item in errors))
    sys.exit(1)

print("PASS: document metadata, landmarks, links, two-column index, accessibility and obsolete-asset checks")