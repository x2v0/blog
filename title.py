#!/usr/bin/env python3
"""title.py — управление title постов в index.json.

Использование:
  title.py                      # список: id — title
  title.py 43 "Новое название"  # поменять title + git commit/push
  title.py post-43 "..."        # то же (с префиксом)
  title.py 43 "..." --no-push   # без git push (только локально)
"""
import json
import os
import subprocess
import sys


def load_index(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_index(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def list_titles(data):
    for p in data:
        print("%-20s %s" % (p.get("id", "?"), p.get("title", "")))


def main():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    index_path = os.path.join(repo_dir, "index.json")
    if not os.path.exists(index_path):
        print("index.json not found: %s" % index_path, file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) == 1:
        data = load_index(index_path)
        list_titles(data)
        return

    args = sys.argv[1:]
    no_push = "--no-push" in args
    args = [a for a in args if a != "--no-push"]
    if len(args) < 2:
        print("usage: title.py [<id> <new title>] [--no-push]", file=sys.stderr)
        print('example: title.py 43 "Android Studio на телефоне"', file=sys.stderr)
        sys.exit(1)

    pid = args[0]
    if pid.isdigit():
        pid = "post-" + pid
    new_title = " ".join(args[1:])

    data = load_index(index_path)
    target = next((p for p in data if p.get("id") == pid), None)
    if target is None:
        print("not found: %s" % pid, file=sys.stderr)
        sys.exit(1)

    old = target.get("title", "")
    if old == new_title:
        print("no-op: %s title already %r" % (pid, new_title))
        return

    target["title"] = new_title
    save_index(index_path, data)
    print("%s: %r -> %r" % (pid, old, new_title))

    if no_push:
        print("--no-push: only index.json updated")
        return

    try:
        subprocess.run(["git", "add", "index.json"], cwd=repo_dir, check=True)
        subprocess.run(["git", "commit", "-m", "chore(blog): title %s -> %s" % (pid, new_title)], cwd=repo_dir, check=True)
        subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=repo_dir, check=True)
        subprocess.run(["git", "push", "origin", "main"], cwd=repo_dir, check=True)
        print("pushed to origin/main")
    except subprocess.CalledProcessError as e:
        print("git error: %s" % e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

