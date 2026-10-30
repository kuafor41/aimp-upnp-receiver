# AIMP UPnP Receiver (x86)

**Sürüm:** 0.1.1 Preview  
**Hedef:** 32-bit AIMP for Windows / Win32, AIMP SDK v6.00 Beta 7 (build 3090)

## Bu düzeltme neyi ele alıyor?

- AIMP oynatıcı servisi, SDK'ya uygun olarak \`IAIMPCore::QueryInterface(IID_IAIMPServicePlayer, ...)\` ile edinilir. \`CreateObject\` artık servis oluşturmak için kullanılmaz.
- Renderer'ın yerel IPv4 adresi seçilir; loopback adresiyle cihaz ilan edilmez.
- SSDP multicast üyeliği ve giden multicast paketleri aynı seçilmiş LAN arayüzüne sabitlenir.
- AIMP başlatma aşaması, HTTP ve SSDP servisleri gerçekten açılmadan başarılı dönmez.

## Windows x86 derlemesi

GitHub **Actions → Build AIMP UPnP Receiver (x86)** akışı kaynak ZIP'ini dokuz metin parçasından tekrar oluşturur ve SHA-256 ile doğrular. Ardından plugin API/SSDP regresyon testlerini, UPnP servis XML kontrollerini çalıştırır; Visual Studio 2022 ile Win32 DLL üretir ve DLL'in I386 mimarisini ve AIMP export'unu doğrular.

Başarılı çalışmanın **Artifacts** bölümündeki \`AIMP-UPnP-Receiver-x86\` dosyası, DLL ve Türkçe güncelleme notlarını içeren ZIP'tir.

**Önemli:** CI derlemesi DLL mimarisini ve eklenti export'unu doğrulayabilir; gerçek AIMP kurulumu ve telefon uygulamasıyla keşif/akış testi yalnızca kullanıcının yerel ağında yapılabilir.

## Kurulum / güncelleme

1. AIMP'i tamamen kapatın.
2. \`AIMP\\Plugins\\AIMP-UPnP-Receiver\` klasöründeki eski DLL'i yeni \`AIMP-UPnP-Receiver.dll\` ile değiştirin.
3. AIMP'i başlatın. **Ayarlar → Eklentiler** sayfasında ünlem işareti olmadığını doğrulayın.
4. Telefon ve bilgisayar aynı özel Wi-Fi/LAN üzerinde olmalı. Windows Güvenlik Duvarı'nda AIMP için Özel ağ erişimi verin.
5. BubbleUPnP veya uyumlu UPnP/DLNA kontrol uygulamasının Renderer listesini yenileyin ve AIMP'i seçin.

Yalnızca güvenilir özel ağda kullanın; modem üzerinde port yönlendirmesi yapmayın.

## Kaynak paket

\`source_bundle/part01.b64\` – \`part09.b64\` v0.1.1 kaynak ZIP'inin base64 parçalarıdır. Beklenen SHA-256:

\`e70e106f9c0efcdc42ff3dcac519401936c313c2cf9d402100618d346acc058e\`

Resmî SDK: https://aimp.ru/?do=download&os=desktop&cat=sdk