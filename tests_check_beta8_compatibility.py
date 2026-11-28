from pathlib import Path
import os
import re
import sys

source_path = Path("src/AIMPPlugin.cpp")
wrapper_path = Path("src/AimpSdkMinimal.h")
cmake_path = Path("CMakeLists.txt")
sdk_cpp = Path(os.environ.get("AIMP_SDK_CPP_DIR", ""))

for required in (source_path, wrapper_path, cmake_path, sdk_cpp / "apiPlayer.h", sdk_cpp / "apiObjects.h", sdk_cpp / "apiPlugin.h", sdk_cpp / "apiFileManager.h", sdk_cpp / "apiAlbumArt.h"):
    if not required.exists():
        raise SystemExit(f"Required Beta 8 SDK/build file missing: {required}")

player_header = (sdk_cpp / "apiPlayer.h").read_text(encoding="utf-8-sig")
objects_header = (sdk_cpp / "apiObjects.h").read_text(encoding="utf-8-sig")
plugin_header = (sdk_cpp / "apiPlugin.h").read_text(encoding="utf-8-sig")
file_manager_header = (sdk_cpp / "apiFileManager.h").read_text(encoding="utf-8-sig")
album_art_header = (sdk_cpp / "apiAlbumArt.h").read_text(encoding="utf-8-sig")
wrapper = wrapper_path.read_text(encoding="utf-8")
source = source_path.read_text(encoding="utf-8")
cmake = cmake_path.read_text(encoding="utf-8")

checks = {
    "official SDK player property ID": "AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK" in player_header,
    "official SDK player StopAfterTrack interface": "virtual HRESULT WINAPI StopAfterTrack() = 0;" in player_header,
    "official SDK IAIMPPropertyList interface": "class IAIMPPropertyList: public IUnknown" in objects_header,
    "official SDK property SetValueAsInt32": "SetValueAsInt32(INT32 PropertyID, INT32 Value)" in objects_header,
    "official SDK plugin header": "class IAIMPPlugin: public IUnknown" in plugin_header,
    "official SDK FileInfo provider interface": "class IAIMPExtensionFileInfoProvider: public IUnknown" in file_manager_header,
    "official SDK AlbumArt provider interface": "class IAIMPExtensionAlbumArtProvider: public IUnknown" in album_art_header,
    "official SDK AlbumArt category ABI": "virtual DWORD WINAPI GetCategory() = 0;" in album_art_header,
    "project includes official apiPlugin.h": '#include "apiPlugin.h"' in wrapper,
    "project includes official apiPlayer.h": '#include "apiPlayer.h"' in wrapper,
    "CMake includes the SDK C++ directory": "AIMP_SDK_CPP_DIR" in cmake,
    "UPnP auto-advance property is disabled": "SetValueAsInt32(\n                AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK, 0)" in source,
    "previous user setting is read": "GetValueAsInt32(\n                    AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK" in source,
    "previous user setting is restored": "m_autoJumpOriginalValue);" in source,
    "AlbumArt provider uses official DWORD ABI": "DWORD WINAPI GetCategory() override" in source and "INT32 WINAPI GetCategory() override" not in source,
    "local playlist is not forcibly navigated on track end": "m_player->GoToNext()" in source,
}
for label, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit("AIMP Beta 8 SDK / UPnP auto-advance checks failed.")

play_idx = source.find("case PlayerOp::Play:")
suppress_idx = source.find("SetUpnpAutoAdvanceSuppressed(true)", play_idx)
play4_idx = source.find("m_player->Play4", play_idx)
if min(play_idx, suppress_idx, play4_idx) < 0 or not (play_idx < suppress_idx < play4_idx):
    raise SystemExit("AIMP auto-advance must be suppressed before the UPnP Play4 call.")
print("PASS: auto-advance suppression is applied before the UPnP URI starts.")
