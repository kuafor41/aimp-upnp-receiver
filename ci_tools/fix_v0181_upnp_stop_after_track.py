from pathlib import Path

SOURCE = Path("src/AIMPPlugin.cpp")
SDK_HEADER = Path("src/AimpSdkMinimal.h")
README = Path("README_TR.md")
INSTALL = Path("INSTALL_TR.txt")
VALIDATION = Path("VALIDATION_REPORT_TR.txt")

OLD_PLAY_CALL = (
    "if (SUCCEEDED(c->result)) c->result = m_player->Play4("
    "s, AIMP_SERVICE_PLAYER_FLAGS_PLAY_WITHOUT_ADDING_TO_PLAYLIST);"
)

NEW_PLAY_BLOCK = """if (SUCCEEDED(c->result)) {
                    c->result = m_player->Play4(s, AIMP_SERVICE_PLAYER_FLAGS_PLAY_WITHOUT_ADDING_TO_PLAYLIST);
                    if (SUCCEEDED(c->result)) {
                        // UPnP owns this playback session. Stop at the end of the
                        // remote item instead of falling through to AIMP's local playlist.
                        const HRESULT stopAfterTrackHr = m_player->StopAfterTrack();
                        LogLine("UPnP StopAfterTrack: " + HrText(stopAfterTrackHr) +
                            (SUCCEEDED(stopAfterTrackHr)
                                ? " (armed for the current remote item; local playlist auto-advance suppressed)."
                                : " (WARNING: AIMP could not arm stop-after-current-track; local auto-advance may remain enabled)."));
                    }
                }"""


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}")
    return text.replace(old, new, 1)


def append_once(path: Path, section: str) -> None:
    if not path.exists():
        raise SystemExit(f"Required package documentation is missing: {path}")
    text = path.read_text(encoding="utf-8")
    if section.strip() not in text:
        text = text.rstrip() + "\n\n" + section.strip() + "\n"
        path.write_text(text, encoding="utf-8", newline="\n")


source = SOURCE.read_text(encoding="utf-8")
header = SDK_HEADER.read_text(encoding="utf-8")

if header.count("virtual HRESULT WINAPI StopAfterTrack() = 0;") != 1:
    raise SystemExit("AIMP SDK interface does not expose exactly one IAIMPServicePlayer::StopAfterTrack method.")

if "m_player->StopAfterTrack()" not in source:
    source = replace_once(source, OLD_PLAY_CALL, NEW_PLAY_BLOCK, "UPnP Play4 / StopAfterTrack insertion")
elif source.count("m_player->StopAfterTrack()") != 1:
    raise SystemExit("Expected exactly one UPnP StopAfterTrack call; refusing ambiguous source state.")

if source.count("m_player->StopAfterTrack()") != 1:
    raise SystemExit("UPnP StopAfterTrack implementation was not applied exactly once.")
play_index = source.find("m_player->Play4(s, AIMP_SERVICE_PLAYER_FLAGS_PLAY_WITHOUT_ADDING_TO_PLAYLIST)")
stop_index = source.find("m_player->StopAfterTrack()")
if play_index < 0 or stop_index < play_index:
    raise SystemExit("StopAfterTrack must execute after the successful UPnP Play4 call.")

SOURCE.write_text(source, encoding="utf-8", newline="\n")

version_replacements = (
    (README, "**Sürüm:** 0.1.8 Preview", "**Sürüm:** 0.1.8.1 Preview"),
    (INSTALL, "AIMP UPnP Receiver 0.1.8 Preview", "AIMP UPnP Receiver 0.1.8.1 Preview"),
    (VALIDATION, "AIMP UPnP Receiver 0.1.8 Preview", "AIMP UPnP Receiver 0.1.8.1 Preview"),
)
for path, old, new in version_replacements:
    if not path.exists():
        raise SystemExit(f"Required package documentation is missing: {path}")
    doc = path.read_text(encoding="utf-8")
    if old in doc:
        doc = replace_once(doc, old, new, f"{path.name} version")
        path.write_text(doc, encoding="utf-8", newline="\n")
    elif new not in doc:
        raise SystemExit(f"{path.name}: neither old nor new 0.1.8 version marker was found.")

release_note = """## 0.1.8.1 — UPnP parça sonu / yerel playlist yalıtımı

- UPnP üzerinden başlatılan her medya öğesi başarıyla AIMP'e verildikten sonra IAIMPServicePlayer::StopAfterTrack() etkinleştirilir.
- Uzak parça bittiğinde AIMP'in kendi yerel playlist'indeki sıradaki dosyaya geçmesi yerine oynatma durur.
- Mevcut AIMP playlist'leri silinmez, temizlenmez veya yeniden sıralanmaz.
- AIMP'in STOPPED durum değişikliği mevcut AVTransport GENA gözlemcisi tarafından kontrol noktasına bildirilir; Podcast Addict sonraki medya URI'sini gönderdiğinde yeni UPnP öğesi başlatılır.
- Log kaydında StopAfterTrack çağrısının HRESULT sonucu yer alır. Gerçek Podcast Addict / AIMP cihaz testi, kontrol noktasının AVTransport event aboneliğini ve sonraki URI komutunu doğrulamak için gereklidir.
"""
for path in (README, INSTALL, VALIDATION):
    append_once(path, release_note)

print("Applied UPnP stop-after-track isolation and updated v0.1.8.1 package documentation.")
