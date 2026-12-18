#!/usr/bin/env python3
"""tg.py — отправить один пост в Telegram (без git/VK/Codeberg/ZIP)."""
import json
import os
import sys
import importlib.util

def load_publish():
    spec = importlib.util.spec_from_file_location("publish", os.path.join(os.path.dirname(os.path.abspath(__file__)), "publish.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def find_post(arg):
    with open("index.json", encoding="utf-8") as f: index = json.load(f)
    for p in index:
        if p["id"] == arg or p["slug"] == arg: return p
    for p in index:
        if arg.lower() in p["title"].lower(): return p
    return None

def read_body(slug):
    md = f"posts/{slug}.md"
    if os.path.exists(md):
        return open(md, encoding="utf-8").read()
    js = f"posts/{slug}.json"
    if os.path.exists(js):
        return json.load(open(js, encoding="utf-8")).get("body", "")
    return None

def main():
    if len(sys.argv) < 2:
        print("usage: python3 tg.py <slug|post-id>", file=sys.stderr); return 2
    entry = find_post(sys.argv[1])
    if not entry:
        print("not found:", sys.argv[1], file=sys.stderr); return 1
    body = read_body(entry["slug"])
    if body is None:
        print("body not found:", entry["slug"], file=sys.stderr); return 1
    print("Telegram: %s — %s" % (entry["id"], entry["title"]))
    pub = load_publish()
    pub.send_to_telegram(entry["title"], entry["excerpt"], body, entry["id"])
    print("DONE"); return 0

if __name__ == "__main__":
    sys.exit(main())

