# AIMP UPnP Receiver (32-bit)

**Sürüm:** 0.1.2 Preview  
**Hedef:** Windows üzerinde 32-bit AIMP  
**AIMP SDK:** v6.00 Beta 7 (build 3090)

AIMP'i yerel ağda UPnP/DLNA **MediaRenderer** olarak sunar. BubbleUPnP veya Podcast Addict gibi uyumlu bir kontrol uygulamasından AIMP seçilerek telefondaki ses akışı AIMP'e gönderilebilir. Bu eklenti ses alıcısıdır; video oynatmaz.

## Bu sürümde

- AIMP'in **Ayarlar → Eklentiler** bölümünden açılabilen bir ayarlar/tanılama penceresi.
- Wi-Fi/Ethernet IPv4 ağ kartını otomatik seçme veya elle seçip kaydetme.
- Ağ arayüzleri üzerinden gerçek SSDP **M-SEARCH** taraması.
- Ağ servislerini yeniden başlatma ve tanılama raporu + günlük kaydını panoya kopyalama.
- Ağ başlatma hatalarının tek başına AIMP eklentisinin yüklenmesini engellememesi.
- Ayrıntılı başlangıç ve ağ günlüğü: `%TEMP%\AIMP-UPnP-Receiver.log`.
- Seçilen ağ arayüzünün SSDP çoklu yayın çıkışı ve grup üyeliği için birlikte kullanılması.

## Kurulum

1. AIMP'i tamamen kapat. Görev Yöneticisi'nde AIMP işleminin kalmadığından emin ol.
2. Önceki `AIMP-UPnP-Receiver` klasörünü AIMP'in `Plugins` klasöründen kaldır. Başka bir yerde ikinci bir eski DLL bırakma.
3. ZIP içindeki `AIMP-UPnP-Receiver` klasörünü AIMP'in `Plugins` klasörüne kopyala. Yapı şu şekilde olmalı: `Plugins\AIMP-UPnP-Receiver\AIMP-UPnP-Receiver.dll`.
4. AIMP'i yeniden başlat ve **Ayarlar → Eklentiler** bölümünde eklentinin durumunu kontrol et.
5. Eklentinin **Settings / Ayarlar** penceresini aç. Telefonun bağlı olduğu aynı LAN'a ait Wi-Fi/Ethernet IPv4 adresini seç veya **Auto** kullan.
6. **Apply / Restart** ile ağ servislerini başlat; ardından **Scan all networks** ile SSDP taraması yap.
7. Sonuç alınamazsa **Copy report + log** düğmesiyle tanılama çıktısını kopyala.

## Ağ bilgileri

- SSDP keşfi: UDP 1900, çoklu yayın adresi `239.255.255.250`.
- Cihaz açıklaması ve SOAP kontrolü: TCP 49152–49162 aralığındaki ilk boş port.
- Telefon ve AIMP aynı yerel ağda olmalı.
- Windows Güvenlik Duvarı sorarsa AIMP için **Özel ağ** erişimine izin ver. Güvenlik duvarını tamamen kapatma ve modem üzerinde port yönlendirmesi açma.

Ayarlar dosyası: `%APPDATA%\AIMP-UPnP-Receiver.ini`  
Günlük: `%TEMP%\AIMP-UPnP-Receiver.log`

## Önemli test notu

GitHub Actions; kaynak bütünlüğünü, API/ağ regresyon kontrollerini, UPnP servis XML'lerini, x86 derlemesini ve AIMP giriş noktasının dışa aktarımını denetler. Gerçek AIMP eklenti yöneticisi durumu ve telefonun AIMP renderer'ını bulması fiziksel bilgisayarda ayrıca doğrulanmalıdır. Bu nedenle bu sürüm hâlâ Preview olarak işaretlidir.

Resmî SDK: https://aimp.ru/?do=download&os=desktop&cat=sdk
