"""python -m pipeline build episodes/<folder> [--workers N]"""
import argparse
import json
import sys

from .build import build


def main():
    ap = argparse.ArgumentParser(prog="pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build one episode folder end to end")
    b.add_argument("folder")
    b.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.cmd == "build":
        log = build(a.folder, a.workers)
        print(json.dumps({k: log[k] for k in ("episode", "status", "video", "seconds")}, ensure_ascii=False))
        sys.exit(0 if log["status"] == "PASS" else 2)


if __name__ == "__main__":
    main()
