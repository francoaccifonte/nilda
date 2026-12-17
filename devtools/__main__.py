"""Dispatch `python -m devtools <cmd>`."""

import argparse
import os
import sys
from urllib.parse import urlparse

from devtools.clone import clone

COMMANDS = {"clone": clone}

url = urlparse(os.environ["DATABASE_URL"])
os.environ.update(
    PGHOST=url.hostname or "", PGPORT=str(url.port or 5432), PGUSER=url.username or ""
)
parser = argparse.ArgumentParser(prog="devtools")
parser.add_argument("cmd", choices=COMMANDS)
try:
    COMMANDS[parser.parse_args().cmd]()
except RuntimeError as refusal:
    sys.exit(str(refusal))
