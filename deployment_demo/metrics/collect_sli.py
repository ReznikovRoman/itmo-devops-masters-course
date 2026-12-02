#!/usr/bin/env python3
import sys

from metrics.sli import compute_sli


def main():
    if len(sys.argv) != 2:
        print("usage: collect_sli.py <access.log>", file=sys.stderr)
        sys.exit(2)

    with open(sys.argv[1]) as f:
        report = compute_sli(f.readlines())

    print(report.as_text())


if __name__ == "__main__":
    main()
