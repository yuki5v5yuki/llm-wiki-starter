#!/usr/bin/env python3
"""Compare recorded Wiki answer trials before and after a change."""

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean


COLUMNS = ["phase", "question", "result", "read_bytes", "seconds"]


def load_trials(path):
    groups = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as file:
        rows = csv.reader(file, delimiter="\t")
        if next(rows, None) != COLUMNS:
            raise ValueError("Expected TSV columns: " + ", ".join(COLUMNS))
        for line, row in enumerate(rows, start=2):
            try:
                phase, question, result, size, duration = row
                size, duration = int(size), float(duration)
                if phase not in {"before", "after"} or not question.strip():
                    raise ValueError
                if result not in {"correct", "incorrect", "error"}:
                    raise ValueError
                if size < 0 or not math.isfinite(duration) or duration < 0:
                    raise ValueError
            except ValueError:
                raise ValueError(f"Invalid trial on line {line}") from None
            groups[phase, question].append((result, size, duration))
    if not groups:
        raise ValueError("No trials")
    return groups


def compare(groups):
    questions = sorted({question for _, question in groups})
    for question in questions:
        before = len(groups.get(("before", question), []))
        after = len(groups.get(("after", question), []))
        if before != after or before < 4:
            raise ValueError(f"{question!r}: record at least four trials in each phase, "
                             "with equal counts before and after")

    print("question\tphase\tcorrect/answered\terrors\tmean_read_bytes\tmean_seconds")
    for question in questions:
        for phase in ("before", "after"):
            trials = groups[phase, question]
            answered = [(result, size, time) for result, size, time in trials
                        if result != "error"]
            errors = len(trials) - len(answered)
            if answered:
                results, sizes, times = zip(*answered)
                scores = f"{results.count('correct')}/{len(answered)}"
                measures = f"{mean(sizes):.1f}\t{mean(times):.2f}"
            else:
                scores, measures = "—", "—\t—"
            print(f"{question}\t{phase}\t{scores}\t{errors}\t{measures}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trials", type=Path, help="TSV with matched before/after trials")
    args = parser.parse_args()
    try:
        compare(load_trials(args.trials))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
