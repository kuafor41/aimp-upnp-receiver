from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

sdk_cpp = Path(os.environ.get("AIMP_SDK_CPP_DIR", ""))
required = (
    "apiCore.h",
    "apiObjects.h",
    "apiPlayer.h",
    "apiPlaylists.h",
    "apiPlugin.h",
    "apiFileManager.h",
    "apiAlbumArt.h",
)
if not sdk_cpp.is_dir():
    raise SystemExit(f"Official AIMP SDK C++ directory is missing: {sdk_cpp}")
missing = [name for name in required if not (sdk_cpp / name).is_file()]
if missing:
    raise SystemExit("Official AIMP SDK RC 1 headers are missing: " + ", ".join(missing))

# Git blob hashes pin the exact API headers extracted from the official RC 1 ZIP.
# All existing C++ API headers used by the plugin are unchanged from Beta 8.
EXPECTED_BLOB_SHAS = {
    "apiCore.h": "e2f997a0bfebcac0bc109ec8d6d7b51fea2e995a",
    "apiObjects.h": "3b8731d911dd4299f02f5672f023e74dc8db054f",
    "apiPlayer.h": "cbd420370d09c2ddc12832ed000a53a590ddfc46",
    "apiPlaylists.h": "dbe3e13a1ca6ea74695d9b7c6c3a1669ed5d6408",
    "apiPlugin.h": "8b0b60e5b21c015dac5184f84be47c5dfc11e06d",
    "apiFileManager.h": "4c7c0cfae4f5a5f1cea3b02445936ae2c05f70f1",
    "apiAlbumArt.h": "6c21b726e3a3a66ea204c308ac66e9f12bfdcdb0",
}

def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()

failed = False
for name, expected in EXPECTED_BLOB_SHAS.items():
    actual = git_blob_sha((sdk_cpp / name).read_bytes())
    passed = actual == expected
    print(f"{'PASS' if passed else 'FAIL'}: RC 1 header pin {name} ({actual})")
    failed |= not passed

playlist = (sdk_cpp / "apiPlaylists.h").read_text(encoding="utf-8-sig")
player = (sdk_cpp / "apiPlayer.h").read_text(encoding="utf-8-sig")
objects = (sdk_cpp / "apiObjects.h").read_text(encoding="utf-8-sig")
album_art = (sdk_cpp / "apiAlbumArt.h").read_text(encoding="utf-8-sig")

checks = {
    "RC 1 adds the playlist queue 3 GUID":
        "IID_IAIMPPlaylistQueue3" in playlist,
    "RC 1 declares IAIMPPlaylistQueue3":
        re.search(r"class\\s+IAIMPPlaylistQueue3\\s*:", playlist) is not None,
    "RC 1 queue 3 Clear signature":
        re.search(r"virtual\\s+HRESULT\\s+WINAPI\\s+Clear\\s*\\(\\)\\s*=\\s*0\\s*;", playlist) is not None,
    "RC 1 queue 3 Load signature":
        re.search(r"virtual\\s+HRESULT\\s+WINAPI\\s+Load\\s*\\(\\s*IAIMPConfig\\s*\\*\\s*Source\\s*,\\s*IAIMPString\\s*\\*\\s*SourceSection\\s*\\)\\s*=\\s*0\\s*;", playlist) is not None,
    "RC 1 queue 3 Save signature":
        re.search(r"virtual\\s+HRESULT\\s+WINAPI\\s+Save\\s*\\(\\s*IAIMPConfig\\s*\\*\\s*Target\\s*,\\s*IAIMPString\\s*\\*\\s*TargetSection\\s*\\)\\s*=\\s*0\\s*;", playlist) is not None,
    "existing playlist queue 2 remains declared":
        re.search(r"class\\s+IAIMPPlaylistQueue2\\s*:\\s*public\\s+IAIMPPlaylistQueue", playlist) is not None,
    "existing playlist queue 2 ListenerAdd remains":
        "virtual HRESULT WINAPI ListenerAdd(IAIMPPlaylistQueueListener* AListener) = 0;" in playlist,
    "existing playlist queue 2 ListenerRemove remains":
        "virtual HRESULT WINAPI ListenerRemove(IAIMPPlaylistQueueListener* AListener) = 0;" in playlist,
    "existing player auto-jump property remains":
        "AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK" in player,
    "existing player StopAfterTrack ABI remains":
        "virtual HRESULT WINAPI StopAfterTrack() = 0;" in player,
    "existing player Play4 ABI remains":
        re.search(r"virtual\\s+HRESULT\\s+WINAPI\\s+Play4\\s*\\(", player) is not None,
    "existing IAIMPPropertyList SetValueAsInt32 ABI remains":
        "SetValueAsInt32(INT32 PropertyID, INT32 Value)" in objects,
    "existing AlbumArt category ABI remains DWORD":
        "virtual DWORD WINAPI GetCategory() = 0;" in album_art,
}
for label, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}: {label}")
    failed |= not passed

if failed:
    raise SystemExit("AIMP SDK v6.00 RC 1 API compatibility validation failed.")

print("PASS: RC 1 SDK API baseline verified; no runtime feature changes are required for this plugin.")
