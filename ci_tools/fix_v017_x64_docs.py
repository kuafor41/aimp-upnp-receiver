from pathlib import Path


def replace_once(path: Path, old: str, new: str) -> None:
    content = path.read_text(encoding="utf-8")
    count = content.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one documentation marker, found {count}: {old!r}")
    path.write_text(content.replace(old, new, 1), encoding="utf-8", newline="\n")


readme = Path("README_TR.md")
content = readme.read_text(encoding="utf-8")
if content.count("**Sürüm:** 0.1.6 Preview") != 1:
    raise SystemExit("README_TR.md: expected one v0.1.6 x64 version marker")
content = content.replace("**Sürüm:** 0.1.6 Preview", "**Sürüm:** 0.1.7 Preview", 1)
section = """## 0.1.7 — Doğrudan AIMP URL izleme ve Media Source ayrımı

- AIMP oynatıcısının mevcut URL'si `IAIMPServicePlayer::GetInfo()` / `IAIMPFileInfo` üzerinden okunur; `SetAVTransportURI` göndermeyen kontrol noktalarında da Media Source görünür.
- AIMP içinde doğrudan açılan HTTP/HTTPS URL'leri `OnCheckURL` hook'u ile loopback medya köprüsüne alınır; LAN ve internet akışları aynı medya oturumu sayaçlarıyla izlenir.
- Kaynak türleri `LOCAL FILE`, `LOCAL NETWORK`, `INTERNET` ve `UNKNOWN` olarak ayrılır. Proxy'nin kendi `127.0.0.1` adresi gerçek kaynak olarak gösterilmez.
- Yerel dosya veya proxy'yi kullanmayan ölçülemeyen akışlarda MEDIA AUDIO RX/TX `N/A` gösterilir. Yeni ölçüm için mevcut parçayı yeniden açmak gerekir.
- Tam URL, dosya yolu, oturum token'ı ve imzalı sorgu parametreleri rapor ve günlüğe yazılmaz.

"""
marker = "## 0.1.6 — DLNA ve yalnızca medya oturumuna ait RX/TX"
if content.count(marker) != 1:
    raise SystemExit(f"README_TR.md: expected one v0.1.6 feature section, found {content.count(marker)}")
content = content.replace(marker, section + marker, 1)
content = content.replace("UPnP AUDIO RX", "MEDIA AUDIO RX").replace("UPnP AUDIO TX", "MEDIA AUDIO TX")
readme.write_text(content, encoding="utf-8", newline="\n")

install = Path("INSTALL_TR.txt")
content = install.read_text(encoding="utf-8")
old_title = "AIMP UPnP Receiver 0.1.6 Preview — 64-bit AIMP"
if content.count(old_title) != 1:
    raise SystemExit("INSTALL_TR.txt: expected one v0.1.6 x64 title")
content = content.replace(old_title, "AIMP UPnP Receiver 0.1.7 Preview — 64-bit AIMP", 1)
install_section = """MEDIA SOURCE AYRIMI:
- LOCAL FILE: bu bilgisayardaki sürücü/dosya yolu; ağ medya RX/TX sayacı uygulanmaz.
- LOCAL NETWORK: telefon, NAS veya yerel ağ HTTP/DLNA kaynağı (özel IPv4, yerel IPv6 ve .local/.lan gibi adlar).
- INTERNET: genel IP adresi veya genel alan adı üzerinden gelen akış.
- UNKNOWN: protokol veya adres güvenilir biçimde sınıflandırılamadı.
- AIMP'in mevcut medya adresi GetInfo() üzerinden okunur; doğrudan açılan HTTP/HTTPS URL'leri de OnCheckURL ile medya köprüsüne yönlendirilir.
- Önceden açılmış bir akışın geçmiş baytları geriye dönük ölçülemez; yeni sayaç için parçayı yeniden aç.

"""
marker = "RX / TX — YALNIZCA AKTİF UPnP MEDYA OTURUMU"
if content.count(marker) != 1:
    raise SystemExit("INSTALL_TR.txt: expected one RX/TX section marker")
content = content.replace(marker, install_section + marker, 1)
content = content.replace("UPnP AUDIO RX", "MEDIA AUDIO RX").replace("UPnP AUDIO TX", "MEDIA AUDIO TX")
install.write_text(content, encoding="utf-8", newline="\n")

validation = Path("VALIDATION_REPORT_TR.txt")
content = validation.read_text(encoding="utf-8")
old_title = "AIMP UPnP Receiver 0.1.6 Preview — 64-bit Doğrulama Notu"
if content.count(old_title) != 1:
    raise SystemExit("VALIDATION_REPORT_TR.txt: expected one v0.1.6 x64 title")
content = content.replace(old_title, "AIMP UPnP Receiver 0.1.7 Preview — 64-bit Doğrulama Notu", 1)
validation_section = """0.1.7 kaynak izleme ve Media Source ayrımı:
- IAIMPServicePlayer::GetInfo / IAIMPFileInfo URL ve başlık okuması.
- IAIMPExtensionPlayerHook::OnCheckURL ile doğrudan HTTP/HTTPS URL'lerinin loopback medya köprüsüne yönlendirilmesi.
- LOCAL FILE / LOCAL NETWORK / INTERNET / UNKNOWN kaynak sınıflandırması ve loopback proxy adresinin gizlenmesi.
- Yerel dosya ve proxy dışında kalan akışlarda medya RX/TX için N/A davranışı.
- Gerçek AIMP / telefon testi CI kapsamında değildir; BubbleUPnP ve Podcast Addict ile ayrıca doğrulanmalıdır.

"""
marker = "Otomatik kontroller:"
if content.count(marker) != 1:
    raise SystemExit("VALIDATION_REPORT_TR.txt: expected one automatic checks marker")
content = content.replace(marker, validation_section + marker, 1)
validation.write_text(content, encoding="utf-8", newline="\n")

print("Updated x64 package documentation for v0.1.7 and Media Source classification.")
