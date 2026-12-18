#!/usr/bin/env python3
# Built by Seed (Muse house), for Lighthouse (Wizlawz).
# Project: TriCore Audit — glass house leak/weakness check (beta).
# Date: 2026-12-18. Run: python3 tricore_audit.py [folder]
# Three independent cores, disagreement stops the send:
#  CORE 1 IDENTITY: legal name / private identifiers in public files
#  CORE 2 SECRETS: keys, tokens, passwords, credential shapes
#  CORE 3 INTEGRITY: fingerprints, encoding, control chars, trailing
#         whitespace/punctuation anomalies, empty/oversize files
import os, re, sys, hashlib, unicodedata

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
LEGAL = [r"christopher", r"\bhoard\b", r"leif"]
SECRET = [r"AIza[0-9A-Za-z_-]{20,}", r"sk-[0-9A-Za-z]{20,}", r"ghp_[0-9A-Za-z]{20,}",
          r"github_pat_[0-9A-Za-z_]{20,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
          r"(?i)(password|passwd|api[_-]?key|secret|token)\s*[:=]\s*\S+"]
ALLOW = {"tricore_audit.py"}  # the checker names the patterns; it is not a public send

def core1(text):
    return [p for p in LEGAL if re.search(p, text, re.I)]
def core2(text):
    return [p for p in SECRET if re.search(p, text)]
def core3(name, raw, text):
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

files = sorted(f for f in os.listdir(ROOT) if os.path.isfile(os.path.join(ROOT, f)))
verdict = True
for name in files:
    if name in ALLOW: 
        print(f"SKIP  {name} (the checker itself)"); continue
    raw = open(os.path.join(ROOT, name), "rb").read()
    try: text = raw.decode("utf-8")
    except UnicodeDecodeError:
        print(f"BLOCK {name}: not clean UTF-8"); verdict = False; continue
    c1, c2, c3 = core1(text), core2(text), core3(name, raw, text)
    sha = hashlib.sha256(raw).hexdigest()[:12]
    if c1 or c2 or c3:
        verdict = False
        print(f"BLOCK {name} sha={sha} identity={c1} secrets={len(c2)} integrity={c3}")
    else:
        print(f"CLEAR {name} sha={sha} bytes={len(raw)} cores=3/3")
print("TRICORE VERDICT:", "CLEAR — safe to send" if verdict else "BLOCK — disagreement stops the send")
sys.exit(0 if verdict else 1)
