import argparse
import os
import subprocess
import sys

from devtools.cluster import Cluster
from devtools.refusal import Refusal
from devtools.schema_file import SCHEMA_FILE, regenerate


def main() -> int:
    parser = argparse.ArgumentParser(prog="devtools")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("schema", help=f"Regenerate {SCHEMA_FILE.name}")
    args = parser.parse_args()

    cluster = Cluster.from_url(os.environ["DATABASE_URL"])
    try:
        if args.command == "schema":
            regenerate(cluster)
            print(f"Wrote {SCHEMA_FILE}")
    except Refusal as refusal:
        print(f"devtools {args.command}: {refusal}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        print(f"devtools {args.command}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
