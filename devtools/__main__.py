import argparse
import os
import subprocess
import sys
from urllib.parse import urlsplit

import django

from devtools.clone import clone
from devtools.cluster import Cluster
from devtools.main_checkout import main_checkout
from devtools.migrations_on_disk import disk_migrations
from devtools.promote import promote
from devtools.prune import prune
from devtools.refusal import Refusal
from devtools.reset import reset
from devtools.schema_file import REPO, SCHEMA_FILE, regenerate


def main() -> int:
    parser = argparse.ArgumentParser(prog="devtools")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("schema", help=f"Regenerate {SCHEMA_FILE.name}")
    commands.add_parser("prune", help="Remove merged worktrees, branches and databases")
    commands.add_parser("clone", help="Create this worktree's database from main's")
    commands.add_parser("reset", help="Replace this worktree's database with main's")
    promote_parser = commands.add_parser(
        "promote", help="Replace main's database with this worktree's"
    )
    promote_parser.add_argument(
        "--force", action="store_true", help="Overwrite main even if promoted to since"
    )
    args = parser.parse_args()

    url = os.environ["DATABASE_URL"]
    cluster = Cluster.from_url(url)
    current = urlsplit(url).path.lstrip("/")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "nilda.settings")
    django.setup()
    try:
        if args.command == "clone":
            clone(cluster, current, disk_migrations(), REPO)
            print(f"Created {current}")
        elif args.command == "reset":
            reset(cluster, current, disk_migrations(), REPO)
            print(f"Reset {current}")
        elif args.command == "promote":
            promote(cluster, current, main_checkout(REPO), args.force)
            print(f"Promoted {current}")
        elif args.command == "prune":
            prune(cluster, main_checkout(REPO), REPO)
        elif args.command == "schema":
            regenerate(cluster)
            print(f"Wrote {SCHEMA_FILE}")
    except Refusal as refusal:
        print(f"devtools {args.command}: {refusal}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        print(f"devtools {args.command}: {error}", file=sys.stderr)
        if error.stderr:
            print(error.stderr.strip(), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
