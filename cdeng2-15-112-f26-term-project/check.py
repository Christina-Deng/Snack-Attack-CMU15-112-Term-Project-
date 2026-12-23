#!/usr/bin/env python3
"""
15-112 Term Project: submission readiness check (run it as often as you like)

HOW TO RUN
  1. Put this file in your term project folder (the one with main.py, readme, time_log, ...).
  2. Run it:  python3 check_project.py      (on Windows: python check_project.py)
     or open it in VS Code / IDLE and press Run.
  To check a folder somewhere else:  python3 check_project.py path/to/your/project

It checks the same things as the "Submission readiness" check on GitHub:
  - a file named exactly main.<something> (e.g. main.py) that has changed from the starter,
    has more than one line of code, and has no Python/HTML syntax errors
  - the ai_prompts folder has your prompts in it (not just the starter example)
  - readme, time_log and citations exist and have changed from the starter
  - video_link has a public YouTube or Google Drive link (not the starter's sample video)

It only checks that these exist and have changed. It doesn't grade what's in them.
GitHub only sees what you've committed and pushed, so if the folder is a Git repository it also
tells you about changes that aren't committed or pushed yet (it only reads Git's state).
This file only reads your project; it never changes anything. Needs Python 3.8+ and nothing else.
"""
import ast
import html.parser
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tokenize
import urllib.error
import urllib.parse
import urllib.request

# Fingerprints of the starter (template) files, after ignoring line endings and trailing spaces
TEMPLATE = {
    "ai_prompts/prompt1": "b2c090126aeb9195",
    "citations": "9f5c59edc108b804",
    "main.py": "b64aebef474d36e3",
    "readme": "085342c922df3997",
    "time_log": "73c29d32f0e6ac0b",
    "video_link": "dd2a5a38be7943b9",
}
TEMPLATE_VIDEO_IDS = {"wGpYs8Bexak"}  # the starter's sample video
SKIP_DIRS = {".git", ".venv", "venv", "env", "__pycache__", "node_modules", ".idea", ".vscode"}


# ---------- reading the project ----------

def fingerprint(text):
    """Same text -> same fingerprint, regardless of Windows/Mac line endings or trailing spaces."""
    text = text[1:] if text.startswith("﻿") else text
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+$", "", text, flags=re.M).rstrip("\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

def read_text(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8-sig", errors="replace")

def project_files(root):
    """{relative path with / separators: absolute path} for every file in the project."""
    files = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            files[rel] = full
    return files

def changed(files, path, template_name=None):
    """The file isn't empty and isn't the starter's copy."""
    if os.path.getsize(files[path]) == 0:
        return False
    starter = TEMPLATE.get(template_name or path)
    return starter is None or fingerprint(read_text(files[path])) != starter

def find_required(files, name, any_ext=False):
    """readme may be readme or readme.<anything>; the others may be name, name.txt or name.md."""
    if any_ext:
        found = sorted(p for p in files if re.fullmatch(re.escape(name) + r"(\.[A-Za-z0-9]+)?", p))
    else:
        found = [name + e for e in ("", ".txt", ".md") if name + e in files]
    changed_ones = [p for p in found if changed(files, p, name)]
    return (changed_ones or found or [None])[0]


# ---------- main file ----------

def code_lines(text, ext):
    """Lines (or Python statements) holding code; at least 2 are required."""
    if ext == "py":
        ends = []
        try:
            for tok in tokenize.generate_tokens(io.StringIO(text).readline):
                if tok.type == tokenize.NEWLINE and tok.start[0] not in ends:
                    ends.append(tok.start[0])
            return ends
        except (tokenize.TokenError, SyntaxError, IndentationError):
            pass
    if ext in ("js", "mjs"):
        text = re.sub(r"`(?:\\.|[^`\\])*`|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'",
                      lambda m: m.group(0)[0] * 2, text)
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
        prefix = "//"
    elif ext in ("html", "htm"):
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        prefix = None
    else:
        prefix = "#"
    lines = [l.strip() for l in text.splitlines()]
    return [l for l in lines if l and not (prefix and l.startswith(prefix))]

VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param",
             "source", "track", "wbr"}
OPTIONAL_END = {"html", "head", "body", "p", "li", "dt", "dd", "option", "optgroup", "tr", "td", "th",
                "thead", "tbody", "tfoot", "colgroup", "caption", "rt", "rp"}

class TagChecker(html.parser.HTMLParser):
    """Lenient HTML check: unclosed or mismatched tags (ignoring tags whose end is optional)."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.problem = [], None
    def handle_starttag(self, tag, attrs):
        if tag not in VOID_TAGS:
            self.stack.append((tag, self.getpos()[0]))
    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        if not any(t == tag for t, _ in self.stack):
            self.problem = self.problem or f"stray </{tag}> line {self.getpos()[0]}"
            return
        while self.stack:
            t, line = self.stack.pop()
            if t == tag:
                return
            if t not in OPTIONAL_END:
                self.problem = self.problem or f"unclosed <{t}> line {line}"

def html_syntax_error(src):
    c = TagChecker()
    c.feed(src)
    c.close()
    if c.problem:
        return c.problem
    for t, line in c.stack:
        if t not in OPTIONAL_END:
            return f"unclosed <{t}> line {line}"
    return None

def check_main_file(files, path):
    text = read_text(files[path])
    ext = path.rsplit(".", 1)[-1].lower()
    problems = []
    if len(code_lines(text, ext)) < 2:
        problems.append(f"{path} doesn't look right; it should have more than one line of code")
    if ext == "py":
        try:
            ast.parse(text)
        except SyntaxError as e:
            problems.append(f"{path} has a Python syntax error (line {e.lineno})")
    elif ext in ("html", "htm"):
        err = html_syntax_error(text)
        if err:
            problems.append(f"{path} has an HTML syntax error ({err})")
    # JavaScript syntax isn't checked here (that needs extra software); GitHub's check does it.
    return problems


# ---------- video link ----------

VIDEO_RE = r"(?:https?://)?(?:www\.|m\.)?(?:youtube\.com|youtu\.be|drive\.google\.com)\S*"

def video_id(url):
    m = (re.search(r"[?&]v=([\w-]+)", url) or re.search(r"youtu\.be/([\w-]+)", url)
         or re.search(r"/(?:shorts|embed|live)/([\w-]+)", url) or re.search(r"/d/([\w-]+)", url)
         or re.search(r"[?&]id=([\w-]+)", url))
    return m.group(1) if m else url.lower()

def open_url(url):
    """(status code, final URL after redirects). Raises OSError if there's no connection."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (readiness check)"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.geturl() or url

def check_video_link(text):
    candidates = [u.rstrip(").,>]\"'") for u in re.findall(VIDEO_RE, text, re.I)]
    if not candidates:
        return "video_link needs a YouTube or Google Drive link"
    candidates = [u for u in candidates if video_id(u) not in TEMPLATE_VIDEO_IDS]
    if not candidates:
        return "video_link is still the template's sample video"
    uncertain = False
    for url in candidates:
        if not url.lower().startswith("http"):
            url = "https://" + url
        try:
            if "drive.google.com" in url.lower():
                # Without signing in, a file that isn't shared publicly redirects to Google's sign-in page
                code, final = open_url(url)
                if "accounts.google.com" in final or code == 404:
                    continue
                if code == 200:
                    return None
                uncertain = True
            else:
                # YouTube answers 200 for public/unlisted videos, 401/403/404 for private/missing ones
                code, _ = open_url("https://www.youtube.com/oembed?" +
                                   urllib.parse.urlencode({"url": url, "format": "json"}))
                if code == 200:
                    return None
                if code not in (401, 403, 404):
                    uncertain = True
        except (OSError, ValueError):
            uncertain = True
    if uncertain:
        return "couldn't verify video_link; double-check it opens without signing in"
    return "video_link not publicly viewable"


# ---------- git: is everything committed and pushed? ----------

def git_report(root):
    """Lines describing what GitHub can't see yet, or None if Git can't tell us (not installed,
    not a repository, or anything unexpected). Only reads Git's state; never commits, pushes or
    contacts GitHub."""
    try:
        git = shutil.which("git")
        if not git:
            return None
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
        # Only when this folder is the top of its own repository (not a folder inside another one)
        top = subprocess.run([git, "-C", root, "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=20, env=env)
        if top.returncode != 0 or os.path.realpath(top.stdout.strip()) != os.path.realpath(root):
            return None
        r = subprocess.run([git, "--no-optional-locks", "-C", root, "status", "--porcelain=v1", "-b"],
                           capture_output=True, text=True, timeout=20, env=env)
        if r.returncode != 0:
            return None
        lines = r.stdout.splitlines()
        if not lines or not lines[0].startswith("## "):
            return None
        branch = lines[0][3:]
        me = os.path.basename(os.path.abspath(__file__))
        changed_files = []
        for line in lines[1:]:
            path = line[3:].split(" -> ")[-1].strip('"')
            if os.path.basename(path) != me:  # this checker itself doesn't need committing
                changed_files.append(path)
        report = []
        if changed_files:
            shown = ", ".join(changed_files[:8]) + (f" (+{len(changed_files) - 8} more)" if len(changed_files) > 8 else "")
            report.append(f"! Not committed yet: {shown}")
        if branch.startswith("No commits yet"):
            report.append("! Nothing has been committed yet")
        elif "..." not in branch:
            report.append("! This branch isn't connected to GitHub, so I can't tell whether it's pushed")
        else:
            ahead = re.search(r"ahead (\d+)", branch)
            behind = re.search(r"behind (\d+)", branch)
            if ahead:
                n = int(ahead.group(1))
                report.append(f"! {n} commit{'s' if n != 1 else ''} not pushed to GitHub yet")
            if behind:
                n = int(behind.group(1))
                report.append(f"! GitHub had {n} newer commit{'s' if n != 1 else ''} the last time this "
                              f"folder synced; pull first so you're checking the latest version")
        return report or ["✓ Everything here is committed and pushed (as of the last time this folder synced with GitHub)"]
    except Exception:
        return None


# ---------- all checks ----------

def check(root):
    files = project_files(root)
    problems = []

    mains = [p for p in files if re.fullmatch(r"main\.[A-Za-z0-9]+", p)]
    if not mains:
        problems.append("no main file")
    elif not any(changed(files, p) for p in mains):
        problems.append("main unchanged from template")
    else:
        for p in sorted(mains):
            problems.extend(check_main_file(files, p))

    prompts = {p: f for p, f in files.items() if p.startswith("ai_prompts/")}
    if not prompts or all(os.path.getsize(f) == 0 for f in prompts.values()):
        problems.append("ai_prompts folder empty")
    elif {p: fingerprint(read_text(f)) for p, f in prompts.items()} == \
            {p: fp for p, fp in TEMPLATE.items() if p.startswith("ai_prompts/")}:
        problems.append("ai_prompts unchanged from template")

    found = {}
    for name in ("readme", "time_log", "citations", "video_link"):
        path = found[name] = find_required(files, name, any_ext=(name == "readme"))
        if path is None:
            problems.append(f"{name} missing")
        elif not changed(files, path, name):
            problems.append(f"{name} unchanged from template")

    vpath = found["video_link"]
    if vpath and changed(files, vpath, "video_link"):
        problem = check_video_link(read_text(files[vpath]))
        if problem:
            problems.append(problem)
    return problems


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # so ✓/✗ print on Windows too
    except (AttributeError, ValueError):
        pass
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
    if not os.path.isdir(root):
        print(f"Can't find the folder {root}")
        return 1
    print(f"Checking {root}\n(checking the video link can take a few seconds)\n")
    problems = check(root)
    if problems:
        print("✗ Not ready yet. Fix these:")
        for p in problems:
            print(f"   - {p}")
    else:
        print("✓ Required files look complete (auto-check; content not reviewed)")
    git = git_report(root)
    print("\nGit:")
    if git is None:
        print("   (couldn't check: Git isn't available here or this folder isn't a Git repository)")
        print("   Remember: GitHub only sees what you've committed and pushed.")
    else:
        for line in git:
            print(f"   {line}")
    return 0


if __name__ == "__main__":
    code = main()
    # When opened by double-clicking on Windows, keep the window open so the result can be read
    if os.name == "nt" and "PROMPT" not in os.environ and sys.stdout.isatty():
        input("\nPress Enter to close...")
    sys.exit(code)