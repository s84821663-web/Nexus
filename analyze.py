#!/usr/bin/env python3
"""Analyze a local Git repository. Usage: python analyze.py PATH  -> writes data.js"""
import ast, json, os, re, subprocess, sys, time

repo = sys.argv[1] if len(sys.argv) > 1 else "."
def git(*a):
    return subprocess.run(["git", "-C", repo, "-c", "core.quotepath=off", *a], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=True).stdout

CODE = (".py", ".js", ".ts", ".jsx", ".tsx", ".go", ".java", ".rs")
SECRET = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{36}"
                    r"|(?i:password|secret|api_key|token)\s*=\s*['\"][^'\"]{8,}['\"]")
root = git("rev-parse", "--show-toplevel").strip()
files, imports, findings = [], {}, []
for name in git("-C", root, "ls-files", "-z").split("\0"):
    path = os.path.join(root, name)
    if not name or os.path.islink(path) or not os.path.isfile(path) or os.path.getsize(path) > 1_000_000:
        continue
    with open(path, encoding="utf-8", errors="ignore") as f:
        text = f.read()
    for n, line in enumerate(text.splitlines(), 1):
        if SECRET.search(line):
            findings.append({"file": name, "line": n})  # the value itself is never stored
    if not name.endswith(CODE):
        continue
    lines = text.count("\n") + 1
    branches = len(re.findall(r"\b(if|elif|for|while|case|catch|except)\b", text))
    files.append({"file": name, "lines": lines, "complexity": branches})
    if name.endswith(".py"):
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError):
            continue
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods.add(node.module.split(".")[0])
        imports[name] = sorted(mods)

log = [l.split("\x1f") for l in git("log", "-n", "30", "--format=%h%x1f%ad%x1f%s", "--date=short").splitlines()]
data = {"name": os.path.basename(root), "generated": time.strftime("%Y-%m-%d %H:%M"),
        "commits": int(git("rev-list", "--count", "HEAD")), "files": files, "imports": imports,
        "findings": findings, "log": log}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.js")
with open(out, "w", encoding="utf-8") as f:
    f.write("window.NEXUS=" + json.dumps(data) + ";")
print(f"Done: {len(files)} code files, {len(findings)} possible secrets. Open index.html")
