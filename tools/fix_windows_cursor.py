#!/usr/bin/env python3
"""Normalize the Win32 system-cursor resource to the explicit wide API.

The AIMP SDK plugin uses the Unicode Win32 APIs. IDC_ARROW expands to an
ANSI-typed resource pointer in this build configuration, so passing it to
LoadCursorW fails the x86 MSVC build. MAKEINTRESOURCEW(32512) is the same
standard system arrow cursor resource with the correct pointer type.
"""
from pathlib import Path
import re

source_path = Path("src/AIMPPlugin.cpp")
if not source_path.is_file():
    raise SystemExit(f"Expected extracted plugin source: {source_path}")

source = source_path.read_text(encoding="utf-8")
pattern = re.compile(r"LoadCursor(?:A|W)?\(\s*nullptr\s*,\s*IDC_ARROW\s*\)")
updated, count = pattern.subn("LoadCursorW(nullptr, MAKEINTRESOURCEW(32512))", source, count=1)

if count == 0:
    already_fixed = "LoadCursorW(nullptr, MAKEINTRESOURCEW(32512))" in source
    if not already_fixed:
        raise SystemExit("Expected LoadCursor(..., IDC_ARROW) call was not found; refusing an unverified build patch.")
    print("Win32 cursor resource already uses MAKEINTRESOURCEW(32512).")
else:
    source_path.write_text(updated, encoding="utf-8", newline="")
    print("Fixed Win32 cursor resource: LoadCursorW + MAKEINTRESOURCEW(32512).")
