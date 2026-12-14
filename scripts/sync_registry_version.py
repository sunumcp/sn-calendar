#!/usr/bin/env python3
"""Copy package __version__ into server.json (MCP registry metadata)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INIT = ROOT / "src" / "sn_calendar" / "__init__.py"
SERVER_JSON = ROOT / "server.json"


def read_version() -> str:
    text = INIT.read_text(encoding="utf-8")
    match = re.search(r'^__version__\s*=\s*["\']([^"\']+)["\']', text, re.M)
    if not match:
        raise SystemExit(f"__version__ not found in {INIT}")
    return match.group(1)


def main() -> None:
    version = read_version()
    data = json.loads(SERVER_JSON.read_text(encoding="utf-8"))
    data["version"] = version
    packages = data.get("packages") or []
    for pkg in packages:
        pkg["version"] = version
    SERVER_JSON.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"server.json -> {version}", file=sys.stderr)


if __name__ == "__main__":
    main()
