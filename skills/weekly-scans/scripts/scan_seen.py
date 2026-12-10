#!/usr/bin/env python3
# scan_seen.py — deterministic seen.json bookkeeping for /ai-tools-scan & /lit-scan.
# Project: AI Qualitatively (aiqualitatively.com), weekly scans | Author: Saskia Wright (built with Claude)
# Created: Jul 13, 2026 | Last updated: Dec 10, 2026, Saskia Wright
# ---------------------------------------------------------------------------
# WHY: the scans used `cat seen.json | python3 …` pipes and `python3 <<EOF …`
# heredocs for dedup/persist. Those compound forms are the ONLY thing that makes
# an unattended scan stop and ask for a Bash permission. This helper does the
# same work as ONE `python3 scan_seen.py <cmd> …` command, which auto-approves
# under the existing Bash(python3:*) allow — so no broad Bash, no injection
# surface added, and the scans stop prompting.
#
# COMMANDS (all print plainly to stdout; seen.json shape: {"items":{key:{...}}, "voice_candidates":{...}}):
#   dedup <seen.json> <sibling_seen.json> <title...>     -> "NEW" or "SEEN"
#   filter-new <seen.json> <sibling> <titles_file>       -> prints only the NEW titles (one per line)
#   add <seen.json> <YYYY-MM-DD> <url> <source> <title...>   -> add one shipped item
#   add-batch <seen.json> <YYYY-MM-DD> <tsv_file>        -> tsv lines: title<TAB>url<TAB>source
#   voice <seen.json> <YYYY-MM-DD> <handle> <platform> <topic...>  -> +1 to voice_candidates[handle]
#   dump <seen.json>                                      -> list item keys
# The dedup key is the normalized title (matches how the scans already store keys).
# ---------------------------------------------------------------------------

import sys, os, json, re


def norm(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", (t or "").lower())).strip()


def load(p):
    if p and os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except Exception:
            return {}
    return {}


def items(d):
    return d.get("items", {}) if isinstance(d, dict) else {}


def seen_keys(*paths):
    ks = set()
    for p in paths:
        for k in items(load(p)):
            ks.add(norm(k))
    return ks


def save(p, d):
    json.dump(d, open(p, "w", encoding="utf-8"), indent=2)


def main():
    if len(sys.argv) < 2:
        print("usage: dedup|filter-new|add|add-batch|voice|dump ...")
        return
    cmd = sys.argv[1]

    if cmd == "dedup":
        seen, sib = sys.argv[2], sys.argv[3]
        title = " ".join(sys.argv[4:])
        print("SEEN" if norm(title) in seen_keys(seen, sib) else "NEW")

    elif cmd == "filter-new":
        seen, sib, tf = sys.argv[2], sys.argv[3], sys.argv[4]
        ks = seen_keys(seen, sib)
        for line in open(tf, encoding="utf-8"):
            t = line.rstrip("\n")
            if t and norm(t) not in ks:
                print(t)

    elif cmd == "add":
        p, today, url, source = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
        title = " ".join(sys.argv[6:])
        d = load(p)
        d.setdefault("items", {})[norm(title)] = {"first_seen": today, "url": url, "source": source}
        save(p, d)
        print("added:", norm(title))

    elif cmd == "add-batch":
        p, today, tf = sys.argv[2], sys.argv[3], sys.argv[4]
        d = load(p)
        d.setdefault("items", {})
        n = 0
        for line in open(tf, encoding="utf-8"):
            parts = line.rstrip("\n").split("\t")
            if parts and parts[0].strip():
                title = parts[0]
                url = parts[1] if len(parts) > 1 else ""
                source = parts[2] if len(parts) > 2 else ""
                d["items"][norm(title)] = {"first_seen": today, "url": url, "source": source}
                n += 1
        save(p, d)
        print(f"added {n} items")

    elif cmd == "voice":
        p, today, handle, platform = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
        topic = " ".join(sys.argv[6:])
        d = load(p)
        vc = d.setdefault("voice_candidates", {})
        e = vc.get(handle) or {"platform": platform, "substantive_posts": 0, "first_seen": today, "topic": topic}
        e["substantive_posts"] = e.get("substantive_posts", 0) + 1
        if topic:
            e["topic"] = topic
        vc[handle] = e
        save(p, d)
        print(f"{handle}: {e['substantive_posts']} posts")

    elif cmd == "dump":
        d = load(sys.argv[2])
        it = items(d)
        print(f"{len(it)} items")
        for k in list(it):
            print(" ", k[:90])

    else:
        print("unknown cmd:", cmd)


if __name__ == "__main__":
    main()
