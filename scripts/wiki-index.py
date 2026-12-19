#!/usr/bin/env python3
"""Add a relative link to an existing topic or project index."""

import argparse
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote


def register(root, note):
    note = (root / note).resolve()
    parts = note.relative_to(root).parts
    if len(parts) >= 3 and parts[0] == "20_concepts" and note.name != "INDEX.md":
        index = root / parts[0] / parts[1] / "INDEX.md"
        label = note.stem
    elif len(parts) == 3 and parts[0] == "30_projects" and note.name == "README.md":
        index = root / parts[0] / "INDEX.md"
        label = parts[1]
    else:
        raise ValueError("概念ノートまたはプロジェクトの README.md を指定してください")
    if not note.is_file() or note.suffix != ".md":
        raise ValueError("対象の Markdown ファイルがありません")
    if not index.resolve().is_relative_to(root):
        raise ValueError("目次は Vault の中に置いてください")
    content = index.read_text(encoding="utf-8")
    relative = note.relative_to(index.parent).as_posix()
    for target in re.findall(r"\]\(([^)]+)\)", content):
        if os.path.normpath(unquote(target)) == relative:
            return False
    wikilinks = re.findall(r"\[\[([^|#\]]+)", content)
    for target in wikilinks:
        path = target.removesuffix(".md") + ".md"
        if path in (relative, note.relative_to(root).as_posix()):
            return False
    label = re.sub(r"([\\\[\]])", r"\\\1", label)
    with index.open("a", encoding="utf-8") as file:
        file.write(("" if content.endswith("\n") else "\n")
                   + f"\n- [{label}]({quote(relative)})\n")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("note", type=Path)
    args = parser.parse_args()
    try:
        changed = register(Path.cwd().resolve(), args.note)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print("目次に追加しました" if changed else "登録済みです")


if __name__ == "__main__":
    main()
