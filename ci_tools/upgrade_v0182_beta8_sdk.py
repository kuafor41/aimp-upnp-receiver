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


# This wrapper now resolves to the official, checksum-verified Beta 8 SDK headers.
SDK_WRAPPER.write_text(
    """#pragma once
// Official AIMP SDK v6.00 Beta 8 (17.11.2026), build 3100.
// CI supplies the exact Sources/Cpp directory from the verified SDK archive.
#include "apiPlugin.h"
#include "apiPlayer.h"
""",
    encoding="utf-8",
    newline="\n",
)

cmake = CMAKE.read_text(encoding="utf-8")
sdk_var = "$" + "{AIMP_SDK_CPP_DIR}"
old_include = 'target_include_directories(AIMP-UPnP-Receiver PRIVATE src)'
new_include = (
    "if(NOT DEFINED AIMP_SDK_CPP_DIR OR NOT EXISTS \"" + sdk_var +
    "/apiPlayer.h\" OR NOT EXISTS \"" + sdk_var + "/apiPlugin.h\")\n"
    '  message(FATAL_ERROR "The verified AIMP SDK v6.00 Beta 8 Sources/Cpp directory is required.")\n'
    "endif()\n"
    'target_include_directories(AIMP-UPnP-Receiver PRIVATE src "' + sdk_var + '")'
)
cmake = replace_once(cmake, old_include, new_include, "CMake Beta 8 SDK include path")
CMAKE.write_text(cmake, encoding="utf-8", newline="\n")

source = SOURCE.read_text(encoding="utf-8")
source = replace_once(
    source,
    "enum class PlayerOp { Play, Resume, Pause, Stop, Next, Previous, Seek, Volume, Mute, Snapshot };",
    "enum class PlayerOp { Play, Resume, Pause, Stop, Next, Previous, Seek, Volume, Mute, Snapshot, RestoreAutoAdvance };",
    "PlayerOp enum",
)

field_anchor = "    IAIMPServicePlayer* m_player = nullptr;\n"
source = replace_once(
    source,
    field_anchor,
    field_anchor + "    bool m_autoJumpOriginalCaptured = false; // AIMP UI-thread only.\n    INT32 m_autoJumpOriginalValue = 1;\n",
    "AIMP auto-jump state fields",
)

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
                LogLine("UPnP session: disabled AIMP auto-advance to the next local playlist item; saved previous value=" +
                    std::to_string(m_autoJumpOriginalValue) + ".");
            }
        } else if (m_autoJumpOriginalCaptured) {
            hr = playerProperties->SetValueAsInt32(
                AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK, m_autoJumpOriginalValue);
            if (SUCCEEDED(hr)) {
                LogLine("UPnP session ended: restored AIMP auto-advance setting to " +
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
source = replace_once(source, helper_anchor, helper + helper_anchor, "Beta 8 property helper")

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
                    LogLine("WARNING: failed to restore AIMP auto-advance after Play failure: " + HrText(restoreHr));
            }
            break;
        }
"""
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
source = replace_once(source, stop_anchor, stop_new, "Stop restoration")

finalize_anchor = """    HRESULT WINAPI Finalize() override {
        LogLine("Finalize called by AIMP.");
        StopNetwork();
"""
finalize_new = """    HRESULT WINAPI Finalize() override {
        LogLine("Finalize called by AIMP.");
        if (m_hwnd && m_player) {
            PlayerCommand restore{};
            restore.op = PlayerOp::RestoreAutoAdvance;
            const HRESULT restoreHr = Dispatch(restore);
            if (FAILED(restoreHr))
                LogLine("WARNING: could not restore AIMP auto-advance during plugin finalization: " + HrText(restoreHr));
        }
        StopNetwork();
"""
source = replace_once(source, finalize_anchor, finalize_new, "Finalize restoration")
SOURCE.write_text(source, encoding="utf-8", newline="\n")

release_note = """## 0.1.8.2 — AIMP SDK v6.00 Beta 8 ve UPnP playlist izolasyonu

- x86 DLL, 17.11.2026 tarihli resmî AIMP SDK v6.00 Beta 8 (build 3100) C++ başlıklarıyla derlenir; el yazımı Beta 7 ABI kopyası kaldırılmıştır.
- UPnP akışı başlatılmadan önce IAIMPServicePlayer'ın IAIMPPropertyList özelliği üzerinden AIMP_PLAYER_PROPID_AUTO_JUMP_TO_NEXT_TRACK geçici olarak 0 yapılır.
- Böylece AIMP'in yerel playlist'indeki sıradaki parçaya otomatik geçiş engellenir; Podcast Addict'in GENA STOPPED bildiriminden sonra sonraki SetAVTransportURI / Play komutunu göndermesi beklenir.
- Kullanıcının mevcut otomatik-sonraki-parça değeri önce okunur; Podcast Addict üzerinden Stop komutu verildiğinde, oynatma başlatılamadığında veya eklenti kapandığında aynı değer geri yüklenir.
- AIMP'in yerel playlist içeriği değiştirilmez, silinmez veya yeniden sıralanmaz.
- CI derlemesi ve ABI kontrolleri telefon uygulamasının gerçek GENA davranışını kanıtlamaz; AIMP Beta 8 + Podcast Addict cihaz testi gereklidir.
"""
for path in DOCS:
    if not path.exists():
        raise SystemExit(f"Required package document missing: {path}")
    text = path.read_text(encoding="utf-8")
    text = text.replace("**Sürüm:** 0.1.8 Preview", "**Sürüm:** 0.1.8.2 Preview")
    text = text.replace("AIMP UPnP Receiver 0.1.8 Preview", "AIMP UPnP Receiver 0.1.8.2 Preview")
    if release_note.strip() not in text:
        text = text.rstrip() + "\n\n" + release_note.strip() + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")

print("Configured official AIMP SDK v6.00 Beta 8 headers and session-scoped UPnP auto-advance suppression.")
