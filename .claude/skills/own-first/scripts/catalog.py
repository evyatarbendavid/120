#!/usr/bin/env python3
"""Search and extend the owner's private catalog of things they already built.

usage:
  catalog.py search <words...>        lines of the catalog that match every word (case-insensitive)
  catalog.py list                     the whole index
  catalog.py add --slug S --does "..." --where "repo/path or URL" [--replaces "..."] [--tags a,b] [--status "..."]

The catalog is catalog/INDEX.md in the owner's private repo (REPO below), on BRANCH. It is read and written
through `gh api` (repo-scoped endpoints only). No secrets or personal data may go in it; `add` refuses text
that looks like a token, an email or a phone number. `add` never overwrites: an existing slug is refused.
Env: OWN_FIRST_REPO, OWN_FIRST_BRANCH override the defaults (tests).
"""
import argparse, base64, datetime, json, os, re, subprocess, sys

REPO = os.environ.get("OWN_FIRST_REPO", "evyatarbendavid/99")
BRANCH = os.environ.get("OWN_FIRST_BRANCH", "claude/session-data-management-2aem9s")
PATH = "catalog/INDEX.md"
SECRET = re.compile(r"(sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|eyJ[A-Za-z0-9_-]{20,}|[\w.+-]+@[\w-]+\.[\w.]+|\b0\d{1,2}[- ]?\d{7}\b|\b\+?972\d{8,9}\b|Bearer\s+\S+)")


def gh(*args, data=None):
    cmd = ["gh", "api", *args]
    r = subprocess.run(cmd, input=data, capture_output=True, text=True)
    if r.returncode:
        sys.exit("gh api failed: " + (r.stderr or r.stdout).strip()[:300])
    return json.loads(r.stdout) if r.stdout.strip() else {}


def read():
    d = gh(f"repos/{REPO}/contents/{PATH}?ref={BRANCH}")
    return base64.b64decode(d["content"]).decode(), d["sha"]


def items(text):
    return [l for l in text.splitlines() if l.count(" | ") >= 4 and not l.startswith(("#", "Format"))]


def find_checkout():
    """A local checkout of REPO on BRANCH: $OWN_FIRST_LOCAL, cwd and parents, /home/user/<name>, else a fresh shallow clone."""
    name = REPO.split("/")[1]
    cands = [os.environ.get("OWN_FIRST_LOCAL", "")] + [f"/home/user/{name}"]
    d = os.getcwd()
    while d != "/":
        cands.append(d); d = os.path.dirname(d)
    for c in cands:
        if c and os.path.isfile(os.path.join(c, PATH)):
            r = subprocess.run(["git", "-C", c, "remote", "get-url", "origin"], capture_output=True, text=True)
            if r.returncode == 0 and r.stdout.strip().rstrip("/").removesuffix(".git").endswith("/" + name):
                return c
    import tempfile
    t = tempfile.mkdtemp(prefix="own-first-")
    r = subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", BRANCH, f"https://github.com/{REPO}.git", t],
                       capture_output=True, text=True)
    return t if r.returncode == 0 else None


def write_line(line, slug):
    """Writes go through git push: the proxy refuses `gh api` writes. Never force-pushes."""
    c = find_checkout()
    if not c:
        sys.exit("CANNOT WRITE: the private repo is not reachable from this session. Add it with add_repo "
                 f"(owner {REPO.split('/')[0]}, repo {REPO.split('/')[1]}, access push) and run again, or give the owner this line "
                 "to add to catalog/INDEX.md:\n" + line)
    g = lambda *a: subprocess.run(["git", "-C", c, *a], capture_output=True, text=True)
    g("pull", "-q", "--no-rebase", "origin", BRANCH)
    fp = os.path.join(c, PATH)
    cur = open(fp, encoding="utf-8").read()
    if any(r.split(" | ")[0] == slug for r in items(cur)):
        sys.exit(f"slug {slug} already exists")
    open(fp, "w", encoding="utf-8").write(cur.rstrip("\n") + "\n" + line + "\n")
    g("add", PATH)
    g("commit", "-q", "-m", f"catalog: add {slug}")
    for _ in range(3):
        r = g("push", "-q", "origin", f"HEAD:{BRANCH}")
        if r.returncode == 0:
            break
        g("pull", "-q", "--no-rebase", "origin", BRANCH)
    else:
        sys.exit("push refused: " + r.stderr.strip()[:300] + "\nGive the owner this line for catalog/INDEX.md:\n" + line)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("words", nargs="+")
    sub.add_parser("list")
    a = sub.add_parser("add")
    a.add_argument("--slug", required=True); a.add_argument("--does", required=True); a.add_argument("--where", required=True)
    a.add_argument("--replaces", default="-"); a.add_argument("--tags", default=""); a.add_argument("--status", default="working")
    o = ap.parse_args()
    text, _ = read()
    rows = items(text)
    if o.cmd == "list":
        print("\n".join(rows)); return
    if o.cmd == "search":
        ws = [w.lower() for w in o.words]
        hit = [r for r in rows if all(w in r.lower() for w in ws)] or [r for r in rows if any(w in r.lower() for w in ws)]
        print("\n".join(hit) if hit else "NO MATCH: nothing built yet for these words. Build it, then add it with `add`.")
        return
    slug = re.sub(r"[^a-z0-9-]+", "-", o.slug.lower()).strip("-")
    if any(r.split(" | ")[0] == slug for r in rows):
        sys.exit(f"slug {slug} already exists; pick another or tell the owner")
    line = " | ".join([slug, o.does, o.where, o.replaces, o.tags, datetime.date.today().isoformat(), o.status])
    if SECRET.search(line) or "|" in (o.does + o.where + o.replaces + o.tags + o.status):
        sys.exit("refused: text looks like a secret/personal detail, or contains '|'. Keep the catalog clean.")
    write_line(line, slug)
    print("ADDED", line)


if __name__ == "__main__":
    main()
