#!/usr/bin/env python3
"""Check Git filename byte lengths and choose safe names for incoming Wiki articles."""

import argparse
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

GIT_COMPONENT_LIMIT = 255
NEW_COMPONENT_LIMIT = 180
ARTICLE_EXTENSION = ".md"


def filename_key(name):
    """Compare names as on a case-insensitive macOS volume."""
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", name).casefold())


def fit_article_name(stem, suffix=""):
    ending = suffix + ARTICLE_EXTENSION
    budget = NEW_COMPONENT_LIMIT - len(ending.encode("utf-8"))
    prefix = ""
    used = 0
    for char in unicodedata.normalize("NFC", stem):
        # Leave room even if a filesystem represents accents as combining characters.
        used += len(unicodedata.normalize("NFD", char).encode("utf-8"))
        if used > budget:
            break
        prefix += char
    prefix = re.sub(r"^[\s.]+|[\s.]+$", "", prefix)
    return (prefix or "untitled") + ending


def article_name(directory, title, source_id):
    # Preserve the existing 100-character convention and the full title in the note.
    stem = re.sub(r'[\\/:*?"<>|\x00-\x1f\x7f]', "", title).strip(" .")[:100]
    stem = stem or "untitled"
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", source_id):
        raise ValueError("source ID must be 1–64 letters, digits, hyphens or underscores")
    occupied = {filename_key(path.name) for path in directory.iterdir()}
    candidate = fit_article_name(stem)
    if filename_key(candidate) not in occupied:
        return candidate
    candidate = fit_article_name(stem, f" {source_id}")
    number = 2
    while filename_key(candidate) in occupied:
        candidate = fit_article_name(stem, f" {source_id}-{number}")
        number += 1
    return candidate


def git_paths(ref):
    if ref is None:
        command = ["git", "ls-files", "--cached", "-z"]
    else:
        command = ["git", "ls-tree", "-r", "--name-only", "-z", "--end-of-options", ref]
    return set(subprocess.check_output(command).split(b"\0")) - {b""}


def path_components(paths):
    components = set(paths)
    for path in paths:
        while b"/" in path:
            path = path.rsplit(b"/", 1)[0]
            components.add(path)
    return components


def check_paths(paths, previous_paths):
    previous = path_components(previous_paths)
    failed = False
    for path in sorted(path_components(paths)):
        length = len(path.rsplit(b"/", 1)[-1])
        limit = GIT_COMPONENT_LIMIT if path in previous else NEW_COMPONENT_LIMIT
        if length > limit:
            displayed = path.decode("utf-8", errors="backslashreplace")
            print(f"Wiki path exceeds {limit} bytes ({length}): {displayed!r}",
                  file=sys.stderr)
            failed = True
    return int(failed)


def comparison_paths(ref, against):
    if against is not None:
        return git_paths(against)
    # A root commit and an index before the first commit have no baseline.
    revision = f"{ref}^1" if ref is not None else "HEAD"
    result = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", "--end-of-options", revision],
        stdout=subprocess.PIPE, check=False,
    )
    if result.returncode == 1:
        return set()
    result.check_returncode()
    return git_paths(result.stdout.decode("ascii").strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check every component in the Git index")
    check.add_argument("--ref", help="check a commit (default baseline: its first parent)")
    check.add_argument("--against", help="compare new names to this tree (index default: HEAD)")
    choose = commands.add_parser("article-name", help="choose an available .md filename")
    choose.add_argument("--directory", required=True, type=Path)
    choose.add_argument("--id", required=True, dest="source_id")
    choose.add_argument("title")
    args = parser.parse_args()

    try:
        if args.command == "check":
            return check_paths(git_paths(args.ref), comparison_paths(args.ref, args.against))
        print(article_name(args.directory, args.title, args.source_id))
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Wiki path check: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
