from pathlib import Path

SOURCE = Path("src/AIMPPlugin.cpp")
SDK_WRAPPER = Path("src/AimpSdkMinimal.h")
CMAKE = Path("CMakeLists.txt")
DOCS = (Path("README_TR.md"), Path("INSTALL_TR.txt"), Path("VALIDATION_REPORT_TR.txt"))


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one source anchor, found {count}")
    return text.replace(old, new, 1)


# The build downloads and SHA-256 verifies the official RC 1 SDK ZIP.
SDK_WRAPPER.write_text(
    """#pragma once
// Official AIMP SDK v6.00 RC 1 (30.11.2026), build 3100.
// CI supplies the exact Sources/Cpp directory from the verified SDK archive.
#include "apiPlugin.h"
#include "apiPlayer.h"
#include "apiFileManager.h"
#include "apiAlbumArt.h"
""",
    encoding="utf-8",
    newline="\n",
)

cmake = CMAKE.read_text(encoding="utf-8")
sdk_var = "$" + "{AIMP_SDK_CPP_DIR}"
if "AIMP_SDK_CPP_DIR" not in cmake:
    old_include = 'target_include_directories(AIMP-UPnP-Receiver PRIVATE src)'
    new_include = (
        "if(NOT DEFINED AIMP_SDK_CPP_DIR OR NOT EXISTS \"" + sdk_var +
        "/apiPlayer.h\" OR NOT EXISTS \"" + sdk_var + "/apiPlugin.h\")\n"
        '  message(FATAL_ERROR "The verified AIMP SDK v6.00 RC 1 Sources/Cpp directory is required.")\n'
        "endif()\n"
        'target_include_directories(AIMP-UPnP-Receiver PRIVATE src "' + sdk_var + '")'
    )
    cmake = replace_once(cmake, old_include, new_include, "CMake RC 1 SDK include path")
if "_UNICODE" not in cmake:
    cmake = replace_once(
        cmake,
        "  _CRT_SECURE_NO_WARNINGS",
        "  _CRT_SECURE_NO_WARNINGS\\n  UNICODE\\n  _UNICODE",
        "CMake Unicode SDK definitions",
    )
elif 'target_include_directories(AIMP-UPnP-Receiver PRIVATE src "' + sdk_var + '")' not in cmake:
    raise SystemExit("CMake already references AIMP_SDK_CPP_DIR but the SDK include path is malformed.")
CMAKE.write_text(cmake, encoding="utf-8", newline="\n")

source = SOURCE.read_text(encoding="utf-8")

# Update the inherited API regression test so it inspects the real SDK headers,
# rather than expecting their declarations to be duplicated in our wrapper.
PLUGIN_TEST = Path("tests_check_plugin_api.py")
if not PLUGIN_TEST.exists():
    raise SystemExit("Required AIMP plugin API regression test is missing from the source archive.")
plugin_test = PLUGIN_TEST.read_text(encoding="utf-8")
plugin_test = plugin_test.replace(
    "from pathlib import Path\n\nROOT = Path(__file__).resolve().parent\n",
    "from pathlib import Path\nimport os\nimport re\n\nROOT = Path(__file__).resolve().parent\n",
    1,
)
old_header_block = 'HEADER = (ROOT / "src" / "AimpSdkMinimal.h").read_text(encoding="utf-8")'
new_header_block = '''WRAPPER = (ROOT / "src" / "AimpSdkMinimal.h").read_text(encoding="utf-8")
SDK_CPP = Path(os.environ.get("AIMP_SDK_CPP_DIR", ""))
SDK_HEADER_NAMES = ("apiPlugin.h", "apiPlayer.h", "apiPlaylists.h", "apiFileManager.h", "apiObjects.h")
if not SDK_CPP.is_dir() or any(not (SDK_CPP / name).is_file() for name in SDK_HEADER_NAMES):
    raise SystemExit("The verified official AIMP SDK headers are required for plugin API checks.")
HEADER = WRAPPER + "\\n" + "\\n".join(
    (SDK_CPP / name).read_text(encoding="utf-8-sig") for name in SDK_HEADER_NAMES
)'''
if old_header_block in plugin_test:
    plugin_test = plugin_test.replace(old_header_block, new_header_block, 1)
elif "SDK_HEADER_NAMES" not in plugin_test:
    raise SystemExit("Could not locate the original plugin API test header-loading statement.")
plugin_test = plugin_test.replace(
    '"IAIMPFileInfo** FileInfo" in HEADER',
    're.search(r"IAIMPFileInfo\\s*\\*\\*\\s*FileInfo", HEADER) is not None',
)
plugin_test = plugin_test.replace(
    '"IAIMPPlaylistItem** Item" in HEADER',
    're.search(r"IAIMPPlaylistItem\\s*\\*\\*\\s*Item", HEADER) is not None',
)
plugin_test = plugin_test.replace(
    '"IID_IAIMPExternalSettingsDialog" in HEADER\n        and "0x41494D50,0x4578,0x7472" in HEADER',
    '"IID_IAIMPExternalSettingsDialog" in HEADER\n        and re.search(r"0x41494D50\\s*,\\s*0x4578\\s*,\\s*0x7472", HEADER) is not None',
)
PLUGIN_TEST.write_text(plugin_test, encoding="utf-8", newline="\n")
source = replace_once(
    source,
    "INT32 WINAPI GetCategory() override { return AIMP_ALBUMART_PROVIDER_CATEGORY_INTERNET; }",
    "DWORD WINAPI GetCategory() override { return AIMP_ALBUMART_PROVIDER_CATEGORY_INTERNET; }",
    "RC 1 IAIMPExtensionAlbumArtProvider::GetCategory ABI",
)

enum_old = "enum class PlayerOp { Play, Resume, Pause, Stop, Next, Previous, Seek, Volume, Mute, Snapshot };"
enum_new = "enum class PlayerOp { Play, Resume, Pause, Stop, Next, Previous, Seek, Volume, Mute, Snapshot, RestoreAutoAdvance };"
if "RestoreAutoAdvance" not in source:
    source = replace_once(source, enum_old, enum_new, "PlayerOp enum")

field_anchor = "    IAIMPServicePlayer* m_player = nullptr;\n"
field_text = "    bool m_autoJumpOriginalCaptured = false; // Accessed on the AIMP dispatch/UI thread only.\n    INT32 m_autoJumpOriginalValue = 1;\n"
if "m_autoJumpOriginalCaptured" not in source:
    source = replace_once(source, field_anchor, field_anchor + field_text, "AIMP auto-jump state fields")

helper_anchor = "    static LRESULT CALLBACK WindowProc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {\n"
helper = """    HRESULT SetUpnpAutoAdvanceSuppressed(bool suppress) {
        if (!m_player) return E_NOINTERFACE;

        IAIMPPropertyList* playerProperties = nullptr;
        HRESULT hr = m_player->QueryInterface(
            IID_IAIMPPropertyList, reinterpret_cast<void**>(&playerProperties));
        if (FAILED(hr) || !playerProperties) {
            if (playerProperties) playerProperties->Release();
            return FAILED(hr) ? hr : E_NOINTERFACE;
        }

        if (suppress) {
            if (!m_autoJumpOriginalCaptured) {
                INT32 originalValue = 1;
                hr = playerProperties->GetValueAsInt32(
                    AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK, &originalValue);
                if (FAILED(hr)) {
                    playerProperties->Release();
                    return hr;
                }
                m_autoJumpOriginalValue = originalValue;
                m_autoJumpOriginalCaptured = true;
            }

            hr = playerProperties->SetValueAsInt32(
                AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK, 0);
            if (FAILED(hr)) {
                m_autoJumpOriginalCaptured = false;
            } else {
                LogLine("UPnP session: disabled AIMP automatic jump to the next local playlist item; saved previous value=" +
                    std::to_string(m_autoJumpOriginalValue) + ".");
            }
        } else if (m_autoJumpOriginalCaptured) {
            hr = playerProperties->SetValueAsInt32(
                AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK, m_autoJumpOriginalValue);
            if (SUCCEEDED(hr)) {
                LogLine("UPnP session ended: restored AIMP automatic-next-track setting to " +
                    std::to_string(m_autoJumpOriginalValue) + ".");
                m_autoJumpOriginalCaptured = false;
            }
        } else {
            hr = S_FALSE;
        }

        playerProperties->Release();
        return hr;
    }

"""
if "HRESULT SetUpnpAutoAdvanceSuppressed(bool suppress)" not in source:
    source = replace_once(source, helper_anchor, helper + helper_anchor, "RC 1 property helper")

play_anchor = """        case PlayerOp::Play: {
            IAIMPString* s = nullptr;
"""
play_new = """        case PlayerOp::Play: {
            const HRESULT autoAdvanceHr = SetUpnpAutoAdvanceSuppressed(true);
            if (FAILED(autoAdvanceHr))
                LogLine("WARNING: could not disable AIMP auto-advance for UPnP: " + HrText(autoAdvanceHr) +
                    ". Continuing playback without the playlist-isolation safeguard.");
            IAIMPString* s = nullptr;
"""
if "SetUpnpAutoAdvanceSuppressed(true)" not in source:
    source = replace_once(source, play_anchor, play_new, "Play suppression")

play_tail = """                if (SUCCEEDED(c->result)) c->result = m_player->Play4(s, AIMP_SERVICE_PLAYER_FLAGS_PLAY_WITHOUT_ADDING_TO_PLAYLIST);
                s->Release();
            }
            break;
        }
"""
play_tail_new = """                if (SUCCEEDED(c->result)) c->result = m_player->Play4(s, AIMP_SERVICE_PLAYER_FLAGS_PLAY_WITHOUT_ADDING_TO_PLAYLIST);
                s->Release();
            }
            if (FAILED(c->result)) {
                const HRESULT restoreHr = SetUpnpAutoAdvanceSuppressed(false);
                if (FAILED(restoreHr))
                    LogLine("WARNING: failed to restore AIMP auto-advance after UPnP Play failure: " + HrText(restoreHr));
            }
            break;
        }
"""
if "failed to restore AIMP auto-advance after UPnP Play failure" not in source:
    source = replace_once(source, play_tail, play_tail_new, "Play failure restoration")

stop_anchor = "        case PlayerOp::Stop: c->result = m_player->Stop(); break;\n"
stop_new = """        case PlayerOp::Stop: {
            c->result = m_player->Stop();
            const HRESULT restoreHr = SetUpnpAutoAdvanceSuppressed(false);
            if (FAILED(restoreHr))
                LogLine("WARNING: failed to restore AIMP auto-advance after UPnP Stop: " + HrText(restoreHr));
            break;
        }
        case PlayerOp::RestoreAutoAdvance:
            c->result = SetUpnpAutoAdvanceSuppressed(false);
            break;
"""
if "case PlayerOp::RestoreAutoAdvance:" not in source:
    source = replace_once(source, stop_anchor, stop_new, "Stop restoration")

# StopNetwork is also called when settings restart networking and during Finalize.
# Restore the exact pre-UPnP value there; the old Finalize() anchor differs between
# CI source snapshots, so this single lifecycle point is deliberately authoritative.
stop_network_anchor = "    void StopNetwork() {\n        m_running = false;\n"
stop_network_new = """    void StopNetwork() {
        if (m_hwnd && m_player && m_autoJumpOriginalCaptured) {
            PlayerCommand restore{};
            restore.op = PlayerOp::RestoreAutoAdvance;
            const HRESULT restoreHr = Dispatch(restore);
            if (FAILED(restoreHr))
                LogLine("WARNING: could not restore AIMP auto-advance while stopping UPnP services: " + HrText(restoreHr));
        }
        m_running = false;
"""
if "could not restore AIMP auto-advance while stopping UPnP services" not in source:
    source = replace_once(source, stop_network_anchor, stop_network_new, "StopNetwork restoration")

# Verify the completed source before writing it. These guards also make a rerun safe.
required = (
    "HRESULT SetUpnpAutoAdvanceSuppressed(bool suppress)",
    "AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK, 0",
    "AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK, m_autoJumpOriginalValue",
    "SetUpnpAutoAdvanceSuppressed(true)",
    "case PlayerOp::RestoreAutoAdvance:",
    "could not restore AIMP auto-advance while stopping UPnP services",
)
for marker in required:
    if marker not in source:
        raise SystemExit(f"RC 1 UPnP isolation validation failed: missing {marker!r}")
play_index = source.find("case PlayerOp::Play:")
suppress_index = source.find("SetUpnpAutoAdvanceSuppressed(true)", play_index)
play4_index = source.find("m_player->Play4", play_index)
if not (0 <= play_index < suppress_index < play4_index):
    raise SystemExit("AIMP auto-advance must be suppressed before the UPnP Play4 call.")

SOURCE.write_text(source, encoding="utf-8", newline="\n")

release_note = """## 0.1.8.2 — AIMP SDK v6.00 RC 1 ve UPnP playlist izolasyonu

- x86 DLL, 30.11.2026 tarihli resmî AIMP SDK v6.00 RC 1 (build 3100) C++ başlıklarıyla derlenir.
- RC 1, Beta 8'e göre playlist API'sine yeni IAIMPPlaylistQueue3 arayüzünü ve Clear / Load / Save metotlarını ekler. Mevcut IAIMPPlaylistQueue ve IAIMPPlaylistQueue2 arayüzleri korunmuştur.
- Eklentinin kullandığı player, property-list, FileInfo, AlbumArt ve plugin COM arayüzlerinin mevcut imzaları Beta 8 ile aynıdır; bu yüzden çalışma zamanı C++ kodunda değişiklik gerekmez.
- UPnP oynatımında AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK geçici olarak kapatılır ve önceki kullanıcı değeri Stop, Play hatası veya servis/eklenti kapanışında geri yüklenir.
- AIMP'in yerel playlist'i değiştirilmez; UPnP renderer, medya aktarımı, metadata, album art ve Podcast Addict kontrol akışı korunur.
- CI, resmî RC 1 ZIP SHA-256 değerini, kullanılan C++ header blob imzalarını, RC 1 playlist API eklemesini, x86 DLL mimarisini ve AIMPPluginGetHeader dışa aktarımını doğrular.
- Telefon uygulamasının gerçek GENA/playlist davranışı CI tarafından kanıtlanamaz; AIMP v6.00 RC 1 + Podcast Addict ile gerçek cihaz testi gereklidir.
"""
for path in DOCS:
    if not path.exists():
        raise SystemExit(f"Required package document missing: {path}")
    text = path.read_text(encoding="utf-8")
    text = text.replace("**Sürüm:** 0.1.8 Preview", "**Sürüm:** 0.1.8.2 Preview")
    text = text.replace("AIMP UPnP Receiver 0.1.8 Preview", "AIMP UPnP Receiver 0.1.8.2 Preview")
    text = text.replace("SDK: AIMP v6.00 Beta 7 (build 3090)", "SDK: AIMP v6.00 RC 1 (build 3100)")
    text = text.replace("AIMP SDK v6.00 Beta 8", "AIMP SDK v6.00 RC 1")
    if release_note.strip() not in text:
        text = text.rstrip() + "\n\n" + release_note.strip() + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")

print("Configured official AIMP SDK v6.00 RC 1 headers and session-scoped UPnP auto-advance suppression.")
