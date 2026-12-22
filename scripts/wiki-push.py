#!/usr/bin/env python3
"""Inspect and send explicitly reviewed Wiki commits to an approved destination."""

import argparse
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def stop(reason):
    raise ValueError(reason)


def remote_refs(url, branch_ref, tag_ref):
    refs = [branch_ref] + ([tag_ref] if tag_ref else [])
    rows = git("ls-remote", "--refs", "--", url, *refs)
    return {ref: oid for oid, ref in (row.split("\t") for row in rows.splitlines())
            if ref in refs}


def sync(args):
    if git("symbolic-ref", "--quiet", "--short", "HEAD") != args.branch:
        stop("The current branch differs from the approved branch.")
    for flag in ((), ("--push",)):
        if git("remote", "get-url", *flag, "--all", "--", args.remote) != args.url:
            stop("The configured fetch or push URL differs from the approved URL.")
    mirror = subprocess.run(
        ["git", "config", "--type=bool", "--get", f"remote.{args.remote}.mirror"],
        capture_output=True, text=True,
    )
    if mirror.returncode not in (0, 1) or mirror.stdout.strip() == "true":
        stop("The remote must allow an ordinary push of explicitly named refs.")

    branch_ref = f"refs/heads/{args.branch}"
    tag_ref = f"refs/tags/{args.tag}" if args.tag else None
    head = git("rev-parse", "HEAD")
    observed = remote_refs(args.url, branch_ref, tag_ref)
    base = observed.get(branch_ref)
    if base:
        subprocess.run(["git", "merge-base", "--is-ancestor", base, head], check=True)
    pending = git("rev-list", head, *([f"^{base}"] if base else [])).splitlines()
    print("Unsent commits:", " ".join(pending) or "(none)", flush=True)
    tag_target = git("rev-parse", "--verify", f"{tag_ref}^{{commit}}") if tag_ref else None
    if tag_target:
        print("Tag target:", tag_target, flush=True)
    if not args.send:
        return

    approved = set(args.allow)
    if (set(pending) | ({tag_target} if tag_target else set())) - approved:
        stop("The branch or tag contains commits without explicit approval.")
    for oid in approved:
        if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", oid):
            stop("Approval requires complete commit IDs.")
        subprocess.run(["git", "merge-base", "--is-ancestor", oid, head], check=True)
        if re.search(r"(?im)^\s*Wiki-Sync\s*:", git("show", "-s", "--format=%B", oid)):
            stop("A commit contains a Wiki-Sync hold or an unrecognized sync marker.")

    changes = {branch_ref: head} if pending else {}
    if tag_ref:
        tag_oid = git("rev-parse", "--verify", tag_ref)
        old_tag = observed.get(tag_ref)
        if old_tag and old_tag != tag_oid:
            stop("The destination already has a different tag with that name.")
        if not old_tag:
            changes[tag_ref] = tag_oid
    if changes:
        if pending:
            check = [sys.executable, "scripts/wiki-paths.py", "check", "--ref", head]
            if base:
                check += ["--against", base]
            subprocess.run(check, check=True)
        if remote_refs(args.url, branch_ref, tag_ref) != observed:
            stop("The destination changed. Inspect again before sending.")
        subprocess.run(["git", "push", "--atomic", "--no-follow-tags", "--", args.remote,
                        *(f"{oid}:{ref}" for ref, oid in changes.items())], check=True)
    expected = {branch_ref: head}
    if tag_ref:
        expected[tag_ref] = tag_oid
    if remote_refs(args.url, branch_ref, tag_ref) != expected:
        stop("Could not confirm the expected branch and tag on the destination.")
    print("Destination verified." if changes else "Already synchronized.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("remote")
    parser.add_argument("branch")
    parser.add_argument("url", help="exact, independently verified destination URL")
    parser.add_argument("--tag", help="include only this tag")
    parser.add_argument("--allow", nargs="+", default=[], metavar="COMMIT")
    parser.add_argument("--send", action="store_true", help="send the reviewed commits")
    args = parser.parse_args()
    try:
        sync(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Sync stopped or unconfirmed: {error}\n")


if __name__ == "__main__":
    main()
