#!/usr/bin/env python3
"""Bake EmberDesk's name, server and key into the RustDesk sources.

`libs/hbb_common` is a git submodule owned by upstream RustDesk, so it cannot
carry our changes in a commit. This script patches it in place before every
build (locally and in CI). It is idempotent and fails loudly if upstream has
moved one of the lines it expects, so a silent fall-back to RustDesk's public
server is impossible.

Usage:  python3 emberdesk/apply_branding.py
"""

from __future__ import annotations

import pathlib
import re
import sys

APP_NAME = "EmberDesk"
ORG = "com.emberloopstudio"
SERVER = "desk.emberloopstudio.com"
# Public key of the server (cat /opt/rustdesk/data/id_ed25519.pub). Not secret.
KEY = "zQWBA45ttSYHMN2Kqj+ICavewOFQPVTRGoTi28A0pfs="

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG_RS = ROOT / "libs" / "hbb_common" / "src" / "config.rs"

# (description, regex, replacement). Each regex must match exactly once,
# either in its upstream form or already in its branded form.
PATCHES = [
    (
        "app name",
        r'pub static ref APP_NAME: RwLock<String> = RwLock::new\("[^"]*"\.to_owned\(\)\);',
        f'pub static ref APP_NAME: RwLock<String> = RwLock::new("{APP_NAME}".to_owned());',
    ),
    (
        "macOS org",
        r'pub static ref ORG: RwLock<String> = RwLock::new\("[^"]*"\.to_owned\(\)\);',
        f'pub static ref ORG: RwLock<String> = RwLock::new("{ORG}".to_owned());',
    ),
    (
        "rendezvous server",
        r'pub const RENDEZVOUS_SERVERS: &\[&str\] = &\[[^\]]*\];',
        f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{SERVER}"];',
    ),
    (
        "server key",
        r'pub const RS_PUB_KEY: &str = "[^"]*";',
        f'pub const RS_PUB_KEY: &str = "{KEY}";',
    ),
]


def main() -> int:
    if not CONFIG_RS.is_file():
        print(f"error: {CONFIG_RS} not found; run `git submodule update --init` first",
              file=sys.stderr)
        return 1
    text = CONFIG_RS.read_text(encoding="utf-8")
    for name, pattern, replacement in PATCHES:
        text, count = re.subn(pattern, lambda _m, r=replacement: r, text)
        if count != 1:
            print(f"error: expected 1 match for {name} in {CONFIG_RS}, found {count}. "
                  "Upstream changed; update emberdesk/apply_branding.py.", file=sys.stderr)
            return 1
        print(f"ok: {name}")
    CONFIG_RS.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
