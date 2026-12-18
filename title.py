#!/usr/bin/env python3
"""title.py <id> <new title> — поменять title поста в index.json.

Пример:
  python3 title.py 43 "Android Studio на телефоне"
  python3 title.py post-43 "Android Studio на телефоне"
"""
import json
import sys


def main():
    if len(sys.argv) < 3:
        print("usage: title.py <id> <new title>", file=sys.stderr)
        print('example: title.py 43 "Android Studio на телефоне"', file=sys.stderr)
        sys.exit(1)
    pid = sys.argv[1]
    new_title = " ".join(sys.argv[2:])
    if pid.isdigit():
        pid = "post-" + pid

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.json")
    if not os.path.exists(path):
        print("index.json not found: %s" % path, file=sys.stderr)
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    target = next((p for p in data if p.get("id") == pid), None)
    if target is None:
        print("not found: %s" % pid, file=sys.stderr)
        sys.exit(1)

    old = target.get("title", "")
    if old == new_title:
        print("no-op: %s title already %r" % (pid, new_title))
        return

    target["title"] = new_title
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("%s: %r -> %r" % (pid, old, new_title))


if __name__ == "__main__":
    main()

