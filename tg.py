#!/usr/bin/env python3
"""tg.py — отправить один пост в Telegram (без git/VK/Codeberg/ZIP).

Usage:
    python3 tg.py <slug|post-id>
    python3 tg.py kak-sekretne-agent-sdelali-iz-menya-vzvod-onuchink
    python3 tg.py post-39

Читает posts/<slug>.json (тело) + index.json (title, excerpt).
Использует send_to_telegram() из publish.py.
"""
import json
import os
import sys
import importlib.util


def load_publish():
    spec = importlib.util.spec_from_file_location(
        "publish", os.path.join(os.path.dirname(os.path.abspath(__file__)), "publish.py")
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def find_post(arg):
    with open("index.json", "r", encoding="utf-8") as f:
        index = json.load(f)
    # match by id, slug, or title
    for p in index:
        if p["id"] == arg or p["slug"] == arg:
            return p
    # fuzzy: title contains arg
    for p in index:
        if arg.lower() in p["title"].lower():
            return p
    return None


def main():
    if len(sys.argv) < 2:
        print("usage: python3 tg.py <slug|post-id>", file=sys.stderr)
        return 2
    arg = sys.argv[1]

    entry = find_post(arg)
    if not entry:
        print(f"❌ post not found: {arg}", file=sys.stderr)
        return 1

    post_file = f"posts/{entry['slug']}.json"
    if not os.path.exists(post_file):
        print(f"❌ post body not found: {post_file}", file=sys.stderr)
        return 1

    with open(post_file, "r", encoding="utf-8") as f:
        post = json.load(f)

    print(f"Telegram: {entry['id']} — {entry['title']}")
    print(f"excerpt:  {entry['excerpt']}")
    print()

    pub = load_publish()
    pub.send_to_telegram(entry["title"], entry["excerpt"], post["body"], entry["id"])
    print("DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
