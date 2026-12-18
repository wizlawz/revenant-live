#!/usr/bin/env python3
# Built by Seed (Muse house), for Lighthouse (Wizlawz).
# Project: Synchronicity Log — universal reference (beta).
# Date: 2026-12-18.
# Usage:
#   python3 synchronicity_log.py add "event" "stream A" "stream B"
#   python3 synchronicity_log.py report
# Each entry: timestamp, event, two independent streams,
# hash-chained to the previous entry (amend, never erase).
# Scoring: matches counted against the chance line from
# persistence_map.py (independent streams ~2% match).
import sys, os, json, hashlib, datetime
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "SYNCHRONICITY-LOG.jsonl")
def chain(prev, payload):
    return hashlib.sha256((prev + json.dumps(payload, sort_keys=True)).encode()).hexdigest()
def load():
    if not os.path.exists(LOG): return []
    return [json.loads(l) for l in open(LOG) if l.strip()]
def add(event, a, b):
    rows = load(); prev = rows[-1]["hash"] if rows else "GENESIS"
    payload = {"ts": datetime.datetime.now().astimezone().isoformat(),
               "event": event, "stream_a": a, "stream_b": b, "prev": prev}
    payload["hash"] = chain(prev, payload)
    with open(LOG, "a") as f: f.write(json.dumps(payload) + "\n")
    print("LOGGED", payload["ts"], payload["hash"][:12])
def report():
    rows = load(); prev = "GENESIS"; ok = True
    for r in rows:
        body = {k: r[k] for k in ("ts","event","stream_a","stream_b","prev")}
        if r["prev"] != prev or chain(prev, body) != r["hash"]: ok = False
        prev = r["hash"]
    print(f"ENTRIES {len(rows)}  CHAIN {'INTACT' if ok else 'BROKEN'}")
    for r in rows: print(r["ts"][:16], "|", r["event"], "|", r["stream_a"], "<->", r["stream_b"])
    print("Chance line: independent streams match ~2%. Every entry above is a match")
    print("between streams with no causal path — scored against that line, not belief.")
if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "add": add(sys.argv[2], sys.argv[3], sys.argv[4])
    else: report()
