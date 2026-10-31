from pathlib import Path

README = r"""# AIMP UPnP Receiver (64-bit)

**Sürüm:** 0.1.6 Preview  
**Hedef:** Windows üzerinde 64-bit AIMP  
**SDK:** AIMP v6.00 Beta 7 (build 3090)

AIMP'i BubbleUPnP, Podcast Addict ve uyumlu telefon uygulamaları için tek bir UPnP/DLNA **MediaRenderer** olarak sunar. UPnP Renderer Core, DLNA uyumluluğu, ağ tanılaması, GENA ve medya köprüsü aynı `AIMP-UPnP-Receiver.dll` içindedir. Ayrı DLL kurulmaz.

## 0.1.6 — DLNA ve yalnızca medya oturumuna ait RX/TX

- UPnP Renderer Core, SSDP keşfi, SOAP/HTTP kontrolü, oynatma, ses seviyesi ve GENA altyapısı korunur.
- DLNA DMR-1.50 cihaz bildirimi sunulur. ConnectionManager medya formatı bilgisi tek kaynaktan üretilir.
- HTTP GET, HEAD ve byte-range (Range / If-Range) istekleri tek eklentinin yerel medya köprüsünden geçirilir.
- **UPnP AUDIO RX:** yalnızca aktif medya oturumundan başarıyla alınıp AIMP'e teslim edilen ses gövdesi baytları.
- **UPnP AUDIO TX:** yalnızca aynı medya kaynağına gönderilen GET / HEAD / Range isteklerinin uygulama verisi. TCP/IP/TLS/Ethernet çerçeve başlıkları değildir; RX'ten çok daha küçük olması normaldir.
- Her yeni SetAVTransportURI ile sayaçlar sıfırlanır. Önceki parçadan gecikerek gelen veri yeni oturumun sayaçlarına eklenmez.
- Medya URL'si, aynı DLL içindeki ve yalnızca 127.0.0.1 üzerinde dinleyen geçici HTTP köprüsüne çevrilir. Köprü LAN'a açılmaz.
- Köprü başlatılamazsa doğrudan oynatma yedeği korunur ve medya RX/TX değerleri N/A gösterilir.
- SSDP, SOAP, GENA, device.xml ve diğer programların internet trafiği medya sayaçlarına dahil edilmez.
- Başlık yanında küçük puntoda `developed by Altug T.` gösterilir.

## RX/TX yönü ve port ayrımı

Podcast Addict telefondaki indirilmiş dosyayı LAN üzerinden sunuyorsa ses verisi telefondan PC'ye gelir; büyük değer RX'tir. PC'den medya sunucusuna gönderilen GET/Range istekleri TX'tir ve doğal olarak daha küçüktür.

SSDP keşfi UDP 1900, UPnP cihaz/kontrol/eventing HTTP TCP 49152–49162 üzerinden çalışır. Ses dosyası bu kontrol portlarından taşınmaz. AIMP gerçek medya URL'sine ayrı bağlantı açar; RX/TX ölçümü bu ses oturumunu izler.

## Kurulum

1. AIMP'i tamamen kapat.
2. AIMP'in `Plugins` klasöründeki eski `AIMP-UPnP-Receiver` klasörünü yedekleyip kaldır.
3. ZIP içindeki `AIMP-UPnP-Receiver` klasörünü `Plugins` içine kopyala.
4. AIMP'i başlat; Ayarlar → Eklentiler → AIMP UPnP Receiver → Settings bölümünü aç.
5. Telefonla aynı LAN üzerindeki Wi-Fi/Ethernet IPv4 adaptörünü seçip Apply / restart düğmesine bas.
6. Podcast Addict veya BubbleUPnP içinden renderer listesini yenile.

## Güvenlik

Windows ağ profilinin ev ağında Özel / Private olduğundan emin ol. AIMP.exe için gelen UDP 1900 ve TCP 49152–49162 trafiğine Özel ağda izin ver. Medya köprüsü yalnızca loopback kullandığı için LAN üzerinde ek medya portu açılmaz. Güvenlik duvarını tamamen kapatma ve modem üzerinde port yönlendirmesi açma.

## Tanılama

- UPnP AUDIO RX artışı gerçek ses gövdesinin AIMP'e teslim edildiğini gösterir.
- UPnP AUDIO TX yalnızca aynı medya kaynağına giden HTTP istek uygulama verisidir.
- Media proxy READY değilse doğrudan oynatma yedeği kullanılır; medya sayacı N/A olur.
- Tam URL, dosya yolu ve imzalı sorgu parametreleri rapor ve loga yazılmaz.
- GENA bildirimlerinin telefonda görünmesi için kontrol noktasının eventing aboneliği oluşturması ve olayları tüketmesi gerekir.

Günlük: `%TEMP%\\AIMP-UPnP-Receiver.log`  
Ayarlar: `%APPDATA%\\AIMP-UPnP-Receiver.ini`

## Test kapsamı ve sınırlar

CI; AIMP plugin/API, UI, medya oturumu, RX/TX, Range, DLNA, GENA ve ağ regresyon kontrollerini; üç UPnP servis XML'ini; Windows x64 DLL derlemesini, PE AMD64 mimarisini ve AIMPPluginGetHeader dışa aktarımını doğrular. CI gerçek telefon/AIMP oynatmasını kanıtlayamaz; Podcast Addict ve BubbleUPnP ile gerçek cihaz testi ayrıca gereklidir. Bu nedenle sürüm Preview olarak kalır.

Eklenti MediaRenderer rolündedir; telefonun özel uygulama deposuna doğrudan erişmez. Yerel dosyanın internet kesikken çalınabilmesi için telefon uygulamasının indirilmiş dosyayı LAN üzerinden sunması gerekir.

Resmî SDK: https://aimp.ru/?do=download&os=desktop&cat=sdk
"""
INSTALL = r"""AIMP UPnP Receiver 0.1.6 Preview — 64-bit AIMP

Kurulum:
1) AIMP'i tamamen kapat.
2) AIMP\Plugins\AIMP-UPnP-Receiver klasöründeki eski sürümü yedekleyip kaldır.
3) ZIP içindeki AIMP-UPnP-Receiver klasörünü Plugins içine kopyala.
4) AIMP'i başlat ve Ayarlar > Eklentiler > AIMP UPnP Receiver > Settings bölümünü aç.
5) Telefonla aynı LAN üzerindeki Wi-Fi/Ethernet IPv4 adaptörünü seç; Apply / restart düğmesine bas.
6) Podcast Addict veya BubbleUPnP içinden renderer listesini yenile.

RX / TX — YALNIZCA AKTİF UPnP MEDYA OTURUMU
- UPnP AUDIO RX: medya kaynağından alınan ve ses gövdesi olarak AIMP'e teslim edilen baytlar.
- UPnP AUDIO TX: aynı medya kaynağına gönderilen GET / HEAD / Range HTTP istek verileri. TCP/IP/TLS ve fiziksel çerçeve başlıkları dahil değildir.
- Her yeni SetAVTransportURI ile sayaçlar sıfırlanır.
- Başka programların trafiği, Wi-Fi/Ethernet toplamları, SSDP, SOAP ve GENA kontrol mesajları sayılmaz.
- Ses telefondan PC'ye akıyorsa RX yüksek; medya kaynağına giden istekler nedeniyle TX daha düşük olabilir.
- Medya köprüsü hazır değilse doğrudan oynatma yedeği kullanılır ve medya sayaçları N/A gösterilir.

TEK DLL / DLNA
- UPnP Renderer Core, DLNA DMR, ağ tanılama, GENA ve medya köprüsü tek AIMP-UPnP-Receiver.dll içindedir.
- Medya köprüsü yalnızca 127.0.0.1 üzerinde dinamik port kullanır; LAN'a açılmaz.
- DLNA cihaz bildirimi DMR-1.50 olarak sunulur; byte-range / seek istekleri desteklenir.

PORTLAR / GÜVENLİK
- SSDP: UDP 1900.
- UPnP cihaz ve kontrol HTTP: TCP 49152–49162.
- Ses aktarımı kontrol portlarından değil, SetAVTransportURI ile belirlenen kaynak bağlantısından gerçekleşir.
- AIMP.exe için Windows Özel ağ profilinde UDP 1900 ve TCP 49152–49162 erişimi gerekir. Güvenlik duvarını kapatma ve modem port yönlendirmesi yapma.

GİZLİLİK / TANILAMA
- Tam medya URL'si, dosya yolu ve imzalı sorgu parametreleri log/rapora yazılmaz.
- GENA bildirimleri için kontrol noktasının eventing aboneliği gerekir.
- Eklenti MediaRenderer'dır; telefonun özel dosya deposunu doğrudan okuyamaz. Telefon uygulaması indirilmiş dosyayı LAN üzerinden sunmalıdır.

Günlük: %TEMP%\AIMP-UPnP-Receiver.log
Ayarlar: %APPDATA%\AIMP-UPnP-Receiver.ini
"""
VALIDATION = r"""AIMP UPnP Receiver 0.1.6 Preview — 64-bit Doğrulama Notu

Otomatik kontroller:
- AIMP plugin/API, UI, ağ, medya oturumu, RX/TX, Range, DLNA, GENA ve tanılama regresyon kontrolleri.
- AVTransport, RenderingControl ve ConnectionManager servis XML doğrulaması.
- Windows 2022 / Visual Studio 2022 x64 DLL derlemesi, PE AMD64 mimarisi ve AIMPPluginGetHeader export doğrulaması.

0.1.6 medya ölçümü:
- Dashboard'daki LAN Adapter RX/TX adaptör toplamları kullanılmaz.
- RX, aktif medya oturumuna ait başarılı ses yanıtlarından AIMP'e teslim edilen gövde baytlarını sayar.
- TX, aynı kaynak için gönderilen HTTP GET/HEAD/Range istek uygulama verisini sayar; AIMP -> loopback istekleri ve diğer ağ uygulamaları hariçtir.
- SetAVTransportURI yeni medya oturumunu başlatır ve sayaçları sıfırlar; eski oturumdan gecikmiş veri yeni sayaca eklenmez.
- Medya köprüsü aynı DLL içindedir, yalnızca 127.0.0.1 üzerinde dinler ve Range / If-Range başlıklarını kaynak sunucuya iletir.
- Köprü başlatılamazsa doğrudan oynatma yedeği korunur ve medya sayacı N/A gösterilir.
- SSDP/SOAP/GENA ve device.xml kontrol trafiği medya sayaçlarından ayrıdır.

Gerçek cihaz testi gerekenler:
- Podcast Addict ve BubbleUPnP ile ses oynatma.
- Seek/Range davranışı ve uzun süreli medya bağlantısı.
- AIMP duraklatma/devam ettirme davranışı.
- DLNA SinkProtocolInfo uyumluluğu ve GENA bildirimlerinin telefon uygulaması tarafından tüketilmesi.

Sınırlar:
- CI gerçek AIMP oynatıcı motorunu veya fiziksel telefon ağını çalıştıramaz; kaynak kontrollerini, XML'i ve x64 DLL derlemesini doğrular.
- Eklenti MediaRenderer'dır; telefonun özel dosya deposunu doğrudan okuyamaz. Telefon uygulaması indirilmiş dosyayı LAN üzerinden sunmalıdır.
- Gerçek Podcast Addict/BubbleUPnP testi tamamlanmadan kesin cihaz uyumluluğu iddia edilmez. Preview sürümüdür.
"""

for name, content in (
    ("README_TR.md", README),
    ("INSTALL_TR.txt", INSTALL),
    ("VALIDATION_REPORT_TR.txt", VALIDATION),
):
    Path(name).write_text(content, encoding="utf-8", newline="\n")

print("Generated v0.1.6 64-bit installation and validation documentation.")
