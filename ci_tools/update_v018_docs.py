from pathlib import Path

README = Path("README_TR.md")
INSTALL = Path("INSTALL_TR.txt")
VALIDATION = Path("VALIDATION_REPORT_TR.txt")


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    return text.replace(old, new, 1)


def insert_once(text: str, anchor: str, addition: str, label: str) -> str:
    if addition.strip() in text:
        return text
    count = text.count(anchor)
    if count != 1:
        raise SystemExit(f"{label}: expected one insertion anchor, found {count}")
    return text.replace(anchor, anchor + addition, 1)

readme = README.read_text(encoding="utf-8")
if "**Sürüm:** 0.1.8 Preview" not in readme:
    readme = replace_once(readme, "**Sürüm:** 0.1.7 Preview", "**Sürüm:** 0.1.8 Preview", "README version")
readme = insert_once(
    readme,
    "**SDK:** AIMP v6.00 Beta 7 (build 3090)\n",
    """

## 0.1.8 — UPnP parça metadata'sını AIMP'e aktarma

- Podcast Addict veya başka kontrol noktalarında değişiklik gerektirmez. Eklenti, `SetAVTransportURI` içindeki `CurrentURIMetaData` DIDL-Lite alanını okur.
- `dc:title`, `upnp:artist` (yoksa `dc:creator`), `upnp:album`, `upnp:albumArtist`, `upnp:genre`, `dc:date`, açıklama, track number ve `res duration` alanları ayrıştırılır.
- AIMP `IAIMPExtensionFileInfoProvider` uzantısı, metadata'yı geçerli proxy oturumunun URL'sine göre eşleştirip `IAIMPFileInfo` alanlarına sunar. AIMP'in listesinde/arayüzünde loopback URL yerine etiket bilgileri gösterilebilir.
- `upnp:albumArtURI` varsa AIMP `IAIMPExtensionAlbumArtProvider` üzerinden kapak isteyebilir. Yalnız HTTP(S), image/* yanıtı ve en fazla 8 MiB dosya kabul edilir; aynı medya kaynağının host'u veya DNS ile doğrulanan genel adresler dışındaki yerel hedefler engellenir.
- Metadata yoksa veya sağlayıcı başarısızsa oynatma akışı durdurulmaz; AIMP'in kendi medya/etiket okuyucusu normal şekilde çalışmaya devam eder.
- Ses akışı yine aynı `127.0.0.1` loopback proxy'sinden geçer. İndirme tamamlanmasını bekleme, tam dosya kopyası oluşturma veya RX/TX sayaçlarının anlamını değiştirme yoktur.
- Tanı raporu metadata sağlayıcılarının durumunu ve DIDL-Lite alan sayısını gösterir; kapak URL'sini veya kaynak URL'sinin sırlarını açığa çıkarmaz.
""",
    "README v0.1.8 section",
)
README.write_text(readme, encoding="utf-8", newline="\n")

install = INSTALL.read_text(encoding="utf-8")
install = replace_once(install, "AIMP UPnP Receiver 0.1.7 Preview", "AIMP UPnP Receiver 0.1.8 Preview", "INSTALL version")
install_section = """

UPnP PARÇA BİLGİSİ / KAPAK:
- Podcast Addict'in değiştirilmesi gerekmez. Uygulamanın SetAVTransportURI ile gönderdiği DIDL-Lite CurrentURIMetaData alanı okunur.
- Başlık, sanatçı, albüm, tarih, tür, süre ve kapak adresi varsa AIMP'e aktarılır.
- Metadata gönderilmemişse mevcut ses akışı kesilmez; AIMP'in gömülü MP3/FLAC vb. etiket okuması kendi normal davranışında devam eder.
- Medya tam dosya olarak diske önbelleklenmez; akış/proxy ve medya RX/TX sayaçları v0.1.7 ile aynı şekilde çalışır.

"""
if "UPnP PARÇA BİLGİSİ / KAPAK:" not in install:
    candidates = [
        "6) BubbleUPnP veya Podcast Addict uygulamasında renderer listesini yenile.\n",
        "6) Podcast Addict veya BubbleUPnP içinden renderer listesini yenile.\n",
    ]
    matches = [anchor for anchor in candidates if install.count(anchor) == 1]
    if len(matches) != 1:
        raise SystemExit(f"INSTALL v0.1.8 section: expected one known install step 6, found {len(matches)}")
    install = insert_once(install, matches[0], install_section, "INSTALL v0.1.8 section")
INSTALL.write_text(install, encoding="utf-8", newline="\n")

validation = VALIDATION.read_text(encoding="utf-8")
validation = replace_once(validation, "AIMP UPnP Receiver 0.1.7 Preview", "AIMP UPnP Receiver 0.1.8 Preview", "validation version")
validation_section = """0.1.8 değişiklikleri:
- UPnP CurrentURIMetaData / DIDL-Lite içinden başlık, sanatçı, albüm, album artist, tür, tarih, açıklama, track number ve süre ayrıştırılır.
- IAIMPExtensionFileInfoProvider, aktif token ile eşleşen loopback medya URL'si için AIMP IAIMPFileInfo alanlarını sağlar.
- IAIMPExtensionAlbumArtProvider, upnp:albumArtURI adresini AIMP'in kapak servisine sunar; host kontrolü, image MIME türü, zaman aşımı ve 8 MiB boyut sınırı uygulanır.
- Sağlayıcı kayıt/çıkış yaşam döngüsü ve başarısız metadata/kapak durumlarında mevcut medya proxy yolunun bozulmaması kontrol edilir.
- Tam dosyanın diske indirilmesi veya çalma başlamadan tamamlanmasını bekleme yapılmaz; native etiket okuyucu fallback olarak kalır.

"""
if "0.1.8 değişiklikleri:" not in validation:
    first_line_end = validation.find("\n")
    if first_line_end < 0:
        raise SystemExit("Validation report title line was not found")
    validation = validation[:first_line_end + 1] + "\n" + validation_section + validation[first_line_end + 1:]
validation = validation.replace(
    "56 AIMP plugin/API, UI, ağ, medya oturumu, URL hook, mevcut dosya bilgisi, kaynak sınıflandırması, RX/TX, Range, DLNA ve GENA regresyon kontrolü.",
    "56 mevcut AIMP plugin/API regresyon kontrolüne ek olarak v0.1.8 metadata sağlayıcı kontrolleri; UPnP DIDL-Lite, FileInfo ve AlbumArt uzantı kayıtları, token eşlemesi ve güvenli kapak indirme sınırları.",
)
VALIDATION.write_text(validation, encoding="utf-8", newline="\n")
print("Updated v0.1.8 metadata documentation (x86/x64 install-step variants supported).")
