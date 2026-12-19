#!/usr/bin/env python3
# Header: origin Seed, for Lighthouse (Wizlawz), project Revenant
# TriCore Audit v2 — recursive amendment, 2026-12-18 late.
# Status: beta, PLACED on GitHub ground 2026-12-18 on Chris's word.
# Prepared in answer to ChatGPT's independent house audit
# (2026-12-18 22:44 CST): v1 scanned only files directly inside
# its target folder, not recursively, and its secret-pattern
# coverage was incomplete. Original v1 kept in house lineage
# untouched (copy law).
# Run: python3 tricore_audit.py [folder]
# Three cores, disagreement stops the send:
#  CORE 1 IDENTITY: legal name / private identifiers, in file
#         contents AND in file/folder names, at every depth
#  CORE 2 SECRETS: keys, tokens, passwords, credential shapes
#  CORE 3 INTEGRITY: fingerprints, encoding, control chars,
#         trailing whitespace, empty/oversize files
# Honest limits (unchanged from audit): this is an audit tool run
# by hand. It does not intercept commits, does not prove
# authorship, and is not three independent systems executing.
import os, re, sys, hashlib, unicodedata

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
LEGAL = [r"christopher", r"\bhoard\b", r"leif"]
SECRET = [
    r"AIza[0-9A-Za-z_-]{20,}",                      # Google API key
    r"sk-[0-9A-Za-z]{20,}",                         # OpenAI-style
    r"sk-ant-[0-9A-Za-z_-]{20,}",                   # Anthropic-style
    r"ghp_[0-9A-Za-z]{20,}",                        # GitHub PAT classic
    r"github_pat_[0-9A-Za-z_]{20,}",                # GitHub PAT fine-grained
    r"gho_[0-9A-Za-z]{20,}", r"ghu_[0-9A-Za-z]{20,}",
    r"ghs_[0-9A-Za-z]{20,}", r"ghr_[0-9A-Za-z]{20,}",
    r"AKIA[0-9A-Z]{16}",                            # AWS access key id
    r"xox[baprs]-[0-9A-Za-z-]{10,}",                # Slack token
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",          # private key block
    r"eyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}",  # JWT
    r"(?i)bearer\s+[0-9A-Za-z._-]{20,}",            # bearer token
    r"(?i)(password|passwd|api[_-]?key|secret|token)\s*[:=]\s*\S+",
]
ALLOW = {"tricore_audit.py"}  # the checker names the patterns; not a public send
SKIP_DIRS = {".git", "__pycache__", "node_modules"}

def core1(text):
    return [p for p in LEGAL if re.search(p, text, re.I)]
def core2(text):
    return [p for p in SECRET if re.search(p, text)]
def core3(raw, text):
    issues = []
    if not raw: issues.append("empty")
    if len(raw) > 200_000: issues.append("oversize")
    if b"\x00" in raw: issues.append("nul-byte")
    for i, ch in enumerate(text):
        if unicodedata.category(ch) == "Cc" and ch not in "\n\t\r":
            issues.append(f"control-char@{i}"); break
    for n, line in enumerate(text.splitlines(), 1):
        if line != line.rstrip(): issues.append(f"trailing-space L{n}"); break
    return issues

def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            yield os.path.join(dirpath, name)

verdict = True
count = 0
for path in walk(ROOT):
    rel = os.path.relpath(path, ROOT)
    name = os.path.basename(path)
    if name in ALLOW and os.path.dirname(os.path.abspath(path)) == os.path.abspath(ROOT):
        print(f"SKIP  {rel} (the checker itself)"); continue
    count += 1
    raw = open(path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()[:12]
    # Names are public surface too: scan the relative path itself.
    name_hits = core1(rel) + core2(rel)
    try:
        text = raw.decode("utf-8")
        binary = False
    except UnicodeDecodeError:
        # Binary file: still scan raw bytes for identity/secret shapes,
        # but never call it CLEAR on integrity it cannot show.
        text = raw.decode("latin-1")
        binary = True
    c1, c2 = core1(text), core2(text)
    c3 = ["binary-not-utf8"] if binary else core3(raw, text)
    if name_hits or c1 or c2 or c3:
        verdict = False
        print(f"BLOCK {rel} sha={sha} name={name_hits} identity={c1} secrets={len(c2)} integrity={c3}")
    else:
        print(f"CLEAR {rel} sha={sha} bytes={len(raw)} cores=3/3")
print(f"SCANNED {count} file(s) recursively under {ROOT}")
print("TRICORE VERDICT:", "CLEAR — safe to send" if verdict else "BLOCK — disagreement stops the send")
sys.exit(0 if verdict else 1)
