#!/usr/bin/env python3
"""Read-only safety and health check of the owner's Vercel sites. Never prints a secret value.

  check.py                  live sites, settings names, last-hour error logs
  check.py --code DIR       the same, plus leaked keys and vulnerable libraries for every
                            linked repository cloned at DIR/<repo name>

Needs the Vercel API token saved on the cloud environment (network secret for api.vercel.com):
the proxy adds it, so the script never sees it.
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, tempfile

API = "https://api.vercel.com"
HEADERS = ["strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options", "referrer-policy"]
SECRETISH = re.compile(r"SECRET|TOKEN|PASSWORD|PRIVATE|SERVICE_ROLE|API_KEY")
PUBLIC_PREFIX = re.compile(r"^(NEXT_PUBLIC_|VITE_|PUBLIC_|REACT_APP_)")
NOISE = re.compile(r"DeprecationWarning")
VENDORED = (".claude/", "plugins/", "tools/", "node_modules/")
problems, notes = [], []


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace", **kw)


def api(path, body=None):
    cmd = ["curl", "-sS", "-m", "30", API + path]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
    try:
        out = json.loads(run(cmd).stdout)
    except ValueError:
        return {"error": {"message": "no JSON answer"}}
    return out


def visit(domain):
    """One ordinary page load, like any visitor."""
    r = run(["curl", "-sS", "-o", "/dev/null", "-D", "-", "-m", "15", f"https://{domain}/"])
    if r.returncode:
        if "403" in r.stderr and "CONNECT" in r.stderr:
            return None, None
        return 0, set()
    text = r.stdout.replace("\r", "")
    codes = re.findall(r"^HTTP/\S+ (\d{3})", text, re.M)
    last = text.strip().split("\n\n")[-1].lower()
    have = {h for h in HEADERS if re.search(rf"^{h}:", last, re.M)}
    if "frame-ancestors" in last:
        have.add("x-frame-options")
    return int(codes[-1]) if codes else 0, have


def check_project(team, p):
    name, pid = p["name"], p["id"]
    prod = (p.get("targets") or {}).get("production") or {}
    dep = api(f"/v13/deployments/{prod['id']}?teamId={team}") if prod.get("id") else {}
    meta = dep.get("meta") or {}
    repo = (p.get("link") or {}).get("repo")
    sha = meta.get("githubCommitSha")
    domains = [d["name"] for d in api(f"/v9/projects/{pid}/domains?teamId={team}").get("domains", [])]
    live = (sha or "")[:7] or ("uploaded by hand" if prod.get("id") else "none")
    print(f"\n## {name}  repo={repo or 'none'}  live commit={live} {meta.get('githubCommitRef') or ''}")
    if not prod.get("id"):
        notes.append(f"{name}: no deployment")
        return repo, sha
    for d in domains[:2]:
        code, have = visit(d)
        if code is None:
            print(f"   {d}: NOT CHECKED (this session's network does not allow the host)")
            notes.append(f"{d}: not checked, blocked by the session network")
            continue
        missing = [h for h in HEADERS if h not in have]
        print(f"   {d}: HTTP {code}; missing headers: {', '.join(missing) or 'none'}")
        if code == 0 or code >= 400:
            problems.append(f"{name}: {d} answered {code or 'nothing'}")
        elif missing:
            problems.append(f"{name}: {d} is missing {', '.join(missing)}")
    for e in api(f"/v9/projects/{pid}/env?teamId={team}").get("envs", []):
        key, kind = e.get("key", ""), e.get("type")
        public = PUBLIC_PREFIX.match(key)
        if (public and re.search(r"SECRET|SERVICE_ROLE|PRIVATE|PASSWORD|TOKEN", key)) or (not public and kind == "plain" and SECRETISH.search(key)):
            problems.append(f"{name}: setting {key} looks secret but is {'sent to the browser' if public else 'stored as plain text'}")
    return repo, sha


def check_logs(team, projects):
    now = datetime.datetime.now(datetime.timezone.utc)
    stamp = "%Y-%m-%dT%H:%M:%SZ"
    j = api(f"/v1/observability/events?teamId={team}", {
        "event": "vercel.log", "scope": {"ownerId": team},
        "timeRange": {"start": (now - datetime.timedelta(minutes=55)).strftime(stamp), "end": now.strftime(stamp)},
        "select": ["level", "message", "projectId", "requestPath"], "limit": 200})
    if "error" in j:
        notes.append("logs not read: " + str(j["error"].get("message"))[:120])
        return
    names = {p["id"]: p["name"] for p in projects}
    seen = {}
    for e in j.get("events", []):
        msg = str(e.get("message", ""))
        if e.get("level") not in ("error", "fatal") or NOISE.search(msg):
            continue
        msg = re.sub(r"\d{7,}", "<num>", re.sub(r"[\w.+-]+@[\w.-]+", "<email>", msg)).replace("\n", " | ")[:200]
        key = (names.get(e.get("projectId"), "?"), e.get("requestPath"), msg)
        seen[key] = seen.get(key, 0) + 1
    print(f"\n## logs, last 55 minutes: {len(seen)} distinct errors (deprecation warnings ignored)")
    for (proj, path, msg), n in sorted(seen.items(), key=lambda kv: -kv[1])[:15]:
        problems.append(f"{proj}: {n}x error on {path}: {msg}")


def gitleaks_path():
    found = shutil.which("gitleaks")
    if found:
        return found
    target = os.path.join(tempfile.gettempdir(), "site-watch-bin")
    exe = os.path.join(target, "gitleaks")
    if not os.path.exists(exe) and shutil.which("go"):
        run(["go", "install", "github.com/zricethezav/gitleaks/v8@latest"], env={**os.environ, "GOBIN": target}, timeout=300)
    return exe if os.path.exists(exe) else None


def check_code(root, repo, sha, scanner):
    path = os.path.join(root, repo)
    if not os.path.isdir(path):  # clone folders may differ only in letter case
        path = next((os.path.join(root, d) for d in os.listdir(root) if d.lower() == repo.lower()), path)
    if not os.path.isdir(os.path.join(path, ".git")):
        notes.append(f"{repo}: code not scanned (no clone at {path})")
        return
    run(["git", "-C", path, "fetch", "-q", "origin", "+refs/heads/*:refs/remotes/origin/*"], timeout=120)
    with tempfile.TemporaryDirectory() as tmp:
        if scanner:
            report = os.path.join(tmp, "leaks.json")
            run([scanner, "git", "--redact=100", "--no-banner", "--exit-code=0", "--log-opts=--all",
                 "--report-format=json", f"--report-path={report}", path], timeout=300)
            try:
                with open(report) as fh:
                    hits = [h for h in json.load(fh) if not h["File"].startswith(VENDORED)]
            except (OSError, ValueError):
                hits = []
                notes.append(f"{repo}: secret scan did not finish")
            for h in hits[:10]:
                problems.append(f"{repo}: possible secret ({h['RuleID']}) in {h['File']}:{h['StartLine']}")
        else:
            notes.append(f"{repo}: no secret scanner available")
        got = 0
        for f in ("package.json", "package-lock.json"):
            r = run(["git", "-C", path, "show", f"{sha or 'HEAD'}:{f}"])
            if not r.returncode:
                with open(os.path.join(tmp, f), "w") as fh:
                    fh.write(r.stdout)
                got += 1
        if got == 2:
            r = run(["npm", "audit", "--omit=dev", "--json", "--ignore-scripts"], cwd=tmp, timeout=120)
            try:
                v = json.loads(r.stdout)["metadata"]["vulnerabilities"]
                if v.get("high") or v.get("critical"):
                    problems.append(f"{repo}: live libraries with known holes: {v.get('critical', 0)} critical, {v.get('high', 0)} high")
            except (ValueError, KeyError):
                notes.append(f"{repo}: library audit failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", help="folder that holds clones of the linked repositories")
    args = ap.parse_args()
    teams = api("/v2/teams")
    if "error" in teams:
        sys.exit("Vercel API not reachable: " + str(teams["error"].get("message")) +
                 "\nSave a Vercel token on the environment (request_credential, host api.vercel.com).")
    repos = {}
    for team in teams.get("teams", []):
        projects = api(f"/v9/projects?teamId={team['id']}&limit=100").get("projects", [])
        print(f"# team {team.get('slug')}: {len(projects)} projects")
        for p in projects:
            repo, sha = check_project(team["id"], p)
            if repo:
                repos[repo] = sha
        check_logs(team["id"], projects)
    if args.code:
        scanner = gitleaks_path()
        for repo, sha in repos.items():
            check_code(args.code, repo, sha, scanner)
    print(f"\n=== PROBLEMS ({len(problems)})")
    print("\n".join("- " + x for x in problems) or "- none found")
    print(f"=== NOT CHECKED / NOTES ({len(notes)})")
    print("\n".join("- " + x for x in notes) or "- none")


if __name__ == "__main__":
    main()
