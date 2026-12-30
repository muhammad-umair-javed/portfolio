#!/usr/bin/env python3
"""Builds the portfolio site.

Reads everything in content/ and writes the finished site to site/.

    python build.py            build, print warnings
    python build.py --strict   build, exit with an error if there are warnings
"""
import datetime
import functools
import hashlib
import re
import shutil
import sys
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
OUT = ROOT / "site"

LONG_DASHES = ("\u2014", "\u2013")
warnings = []


def warn(message):
    warnings.append(message)


def load_yaml(path, default=None):
    if not path.exists():
        return default
    return yaml.safe_load(path.read_text(encoding="utf-8")) or default


def lint(path, text, banned):
    """Flags long dashes and words you decided to avoid."""
    name = path.relative_to(ROOT)
    if any(ch in text for ch in LONG_DASHES):
        warn(f"{name}: contains a long dash character")
    for word in banned:
        if re.search(r"\b" + re.escape(word) + r"\b", text, re.I):
            warn(f"{name}: contains the word '{word}'")


def media_ok(rel, where):
    """True if content/media/<rel> is a real file. Warns once if it is not."""
    if not rel:
        return False
    path = CONTENT / "media" / rel
    if not path.exists():
        warn(f"{where}: missing file content/media/{rel}")
        return False
    with path.open("rb") as f:
        if f.read(40).startswith(b"version https://git-lfs"):
            warn(f"{where}: content/media/{rel} is an LFS pointer, not the real file")
            return False
    return True

IMG_RE = re.compile(
    r'<p><img alt="(?P<alt>[^"]*)" src="(?P<src>[^"]+)"(?: title="[^"]*")? ?/></p>'
)


def pull_images(html, where):
    """Takes lone markdown images out of the text and returns them for the media grid."""
    found = []

    def repl(m):
        src, alt = m.group("src"), m.group("alt")
        rel = src[len("media/"):] if src.startswith("media/") else src
        if media_ok(rel, where):
            found.append({"file": rel, "caption": alt, "alt": alt})
        return ""

    return IMG_RE.sub(repl, html), found


# These headings are shown in full. All others go under "Technical details".
MAIN_SECTIONS = ("what it does", "result", "limits", "what i want to investigate next")


def split_sections(html):
    """Splits a project's text at its h2 headings into shown and folded sections."""
    parts = re.split(r"<h2[^>]*>(.*?)</h2>", html)
    sections = [{"title": "", "html": parts[0]}] if parts[0].strip() else []
    sections += [{"title": t, "html": h} for t, h in zip(parts[1::2], parts[2::2])]
    main = [s for s in sections if not s["title"] or s["title"].lower() in MAIN_SECTIONS]
    return main, [s for s in sections if s not in main]


@functools.lru_cache(maxsize=None)
def version(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


LOCAL_FILE = re.compile(r'((?:src|href|poster)=")((?:\.\./)*)((?:(?:cv|resume)\.pdf|media/|assets/[^"/]+\.(?:css|js))[^"?#]*)"')


def add_versions(html):
    """Adds ?v=<hash> to styles, scripts and media, so browsers never show an old copy."""

    def repl(m):
        path = OUT / m.group(3)
        return f'{m.group(1)}{m.group(2)}{m.group(3)}?v={version(path)}"' if path.is_file() else m.group(0)

    return LOCAL_FILE.sub(repl, html)


def split_frontmatter(text, name):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise SystemExit(f"{name}: missing frontmatter block between --- lines")
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def load_projects(cfg):
    md = markdown.Markdown(extensions=["extra", "sane_lists"])
    projects = []
    for path in sorted((CONTENT / "projects").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        lint(path, text, cfg.get("avoid_words", []))
        meta, body = split_frontmatter(text, path.name)
        if meta.get("draft"):
            continue
        p = dict(meta)
        p["slug"] = path.stem
        for key in ("title", "one_liner", "status"):
            if not p.get(key):
                warn(f"{path.name}: '{key}' is empty")
        if p.get("status") not in cfg["statuses"]:
            warn(f"{path.name}: unknown status '{p.get('status')}'")
        for key in ("areas", "contexts"):
            p[key] = p.get(key) or []
            for value in p[key]:
                if value not in cfg[key]:
                    warn(f"{path.name}: unknown {key[:-1]} '{value}' (add it to site.yml)")
        p["tools"] = p.get("tools") or []
        p["pipeline"] = p.get("pipeline") or []
        p["hero"] = p.get("hero") if media_ok(p.get("hero"), path.name) else None
        p["video"] = p.get("video") if media_ok(p.get("video"), path.name) else None
        p["thumb"] = p.get("thumb") if media_ok(p.get("thumb"), path.name) else p["hero"]
        p["clip"] = p.get("clip") if media_ok(p.get("clip"), path.name) else None
        md.reset()
        html, body_images = pull_images(md.convert(body), path.name)
        p["main"], p["details"] = split_sections(html)
        # The picture on the project's card is also the first one inside the project:
        # as the cover of the video if it is a frame from it (kept in clips/), else as the main picture.
        media = []
        if p["hero"]:
            media.append({"file": p["hero"], "caption": p.get("hero_caption"), "alt": p.get("hero_alt")})
        if p["video"]:
            media.append({"file": p["video"], "caption": p.get("video_caption")})
        if p["video"] and (p["thumb"] or "").startswith("clips/"):
            media.reverse()
        if media and p["thumb"]:
            media[0]["cover"] = p["thumb"]
        media += body_images
        media += [g for g in p.get("gallery") or [] if media_ok(g.get("file"), path.name)]
        for m in media:
            m["caption"] = (m.get("caption") or "").rstrip(".")
            m["is_video"] = m["file"].lower().endswith((".mp4", ".webm"))
        p["media"] = media
        projects.append(p)
    projects.sort(key=lambda p: (not p.get("featured", False), p.get("order", 100), p["title"]))
    return projects


def keep_certificates(items):
    """Keeps the certificates that exist. A missing one only hides its link."""
    for item in items:
        item["certificates"] = [c for c in item.get("certificates") or [] if (CONTENT / "media" / c["file"]).is_file()]


def load_experience(by_slug):
    path = CONTENT / "experience.yml"
    items = load_yaml(path, [])
    for item in items:
        resolved = []
        for slug in item.get("projects", []):
            if slug in by_slug:
                resolved.append(by_slug[slug])
            else:
                warn(f"experience.yml: unknown project '{slug}'")
        item["project_objs"] = resolved
    return items


def main():
    cfg = load_yaml(CONTENT / "site.yml", {})
    banned = cfg.get("avoid_words", [])
    for path in CONTENT.glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        if path.name == "site.yml":
            # do not lint the avoid_words list against itself
            data = {k: v for k, v in yaml.safe_load(text).items() if k != "avoid_words"}
            text = yaml.safe_dump(data, allow_unicode=True)
        lint(path, text, banned)

    projects = load_projects(cfg)
    by_slug = {p["slug"]: p for p in projects}
    experience = load_experience(by_slug)
    about = load_yaml(CONTENT / "about.yml", {})

    for pl in about.get("platforms", []):
        if not media_ok(pl.get("image"), "about.yml"):
            pl["image"] = None

    for item in about.get("leadership", []):
        if item.get("image") and not media_ok(item["image"], "about.yml"):
            item["image"] = None

    keep_certificates(experience + about.get("awards", []) + about.get("leadership", []))

    used_areas = [k for k in cfg["areas"] if any(k in p["areas"] for p in projects)]

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / ".nojekyll").write_text("")
    shutil.copytree(STATIC, OUT / "assets")
    if (CONTENT / "media").exists():
        shutil.copytree(CONTENT / "media", OUT / "media")
    documents = {}
    for name in ("cv", "resume"):
        documents[name] = (CONTENT / f"{name}.pdf").exists()
        if documents[name]:
            shutil.copy(CONTENT / f"{name}.pdf", OUT / f"{name}.pdf")
    photo = cfg.get("photo")
    photo = photo if photo and media_ok(photo, "site.yml") else None

    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals.update(
        site=cfg,
        has_cv=documents["cv"],
        has_resume=documents["resume"],
        photo=photo,
        updated=datetime.date.today().strftime("%B %Y"),
    )

    def render(template, out_rel, **ctx):
        root = "../" * out_rel.count("/")
        html = env.get_template(template).render(root=root, **ctx)
        html = add_versions(html)
        target = OUT / out_rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")

    featured = [p for p in projects if p.get("featured")][:4]
    render("index.html", "index.html", active="home", featured=featured)
    render("projects.html", "projects.html", active="projects", projects=projects,
           used_areas=used_areas)
    render("background.html", "background.html", active="background", experience=experience, about=about)
    for old in ("experience.html", "about.html"):  # keep old links working
        (OUT / old).write_text('<!doctype html><meta charset="utf-8"><title>Moved</title>'
                               '<meta http-equiv="refresh" content="0; url=background.html">'
                               '<a href="background.html">This page has moved</a>', encoding="utf-8")
    for i, p in enumerate(projects):
        render("project.html", f"projects/{p['slug']}.html", active="projects", p=p,
               next=projects[(i + 1) % len(projects)])

    print(f"Built {len(projects)} projects into {OUT.relative_to(ROOT)}/")
    if warnings:
        print(f"\n{len(warnings)} warning(s):")
        for w in warnings:
            print("  " + w)
        if "--strict" in sys.argv:
            sys.exit(1)


if __name__ == "__main__":
    main()
