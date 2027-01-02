"""Dispatch `python -m devtools <cmd>`."""

import argparse
import os
import sys
from urllib.parse import urlparse

from devtools.clone import clone
from devtools.promote import promote
from devtools.prune import prune
from devtools.replay import replay
from devtools.reset import reset

COMMANDS = {
    "clone": clone,
    "reset": reset,
    "promote": promote,
    "prune": prune,
    "replay": replay,
}

url = urlparse(os.environ["DATABASE_URL"])
os.environ.update(
    PGHOST=url.hostname or "", PGPORT=str(url.port or 5432), PGUSER=url.username or ""
)
parser = argparse.ArgumentParser(prog="devtools")
parser.add_argument("cmd", choices=COMMANDS)
parser.add_argument(
    "--verbose", action="store_true", help="prune: say why each branch stays"
)
args = parser.parse_args()
try:
    if args.cmd == "prune":
        prune(args.verbose)
    else:
        COMMANDS[args.cmd]()
except RuntimeError as refusal:
    sys.exit(str(refusal))
