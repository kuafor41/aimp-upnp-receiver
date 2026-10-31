# AIMP UPnP Receiver

Sürüm: 0.1.5 Preview
Hedef: Windows üzerindeki AIMP (x86/x64; mimari ilgili GitHub Actions dalıyla belirlenir)
SDK: AIMP v6.00 Beta 7 (build 3090)

AIMP'i aynı yerel ağdaki BubbleUPnP, Podcast Addict ve uyumlu kontrol noktaları için UPnP/DLNA MediaRenderer olarak sunar. Eklenti medya kaynağının adresini AIMP'e iletir; telefon hafızasındaki dosyaları kendi başına sunan bir MediaServer değildir.

## 0.1.5 — Ağ izleme ve çift yönlü oynatma olayları
- Dashboard RX/TX kartları seçili Wi-Fi/Ethernet adaptörünün Windows GetIfTable2 sayaçlarını gösterir: dashboard açıldıktan sonra alınan/gönderilen toplam MB ve anlık KB/s.
- Adaptör sayaçları seçili ağ kartındaki tüm trafiği kapsar; yalnızca ses dosyasına ait değildir. UPnP HTTP/SSDP kontrol sayaçları tanılama raporunda ayrıca korunur.
- AIMP'in yerel Play/Pause/Stop/Seek değişiklikleri hafif bir oynatıcı gözlemcisiyle algılanır ve AVTransport GENA NOTIFY olarak abone kontrol noktasına gönderilir.
- AIMP'in yerel ses seviyesi/sessiz değişiklikleri RenderingControl GENA olayı olarak bildirilir. Normal oynatma ilerlemesi için sürekli olay gönderilmez.
- Uzaktan gelen UPnP komutlarından sonra gözlemci durumu eşitlenir; yinelenen bildirimlerin azaltılması hedeflenir.
- Medya kaynağı türü gizlilik gözetilerek sınıflandırılır: özel/LAN adayı IP, genel IP, hostname, loopback veya HTTP dışı şema. Tam URL, dosya yolu ve imzalı sorgu belirteçleri rapora yazılmaz.
- Önceki siyah/yeşil dashboard, SOAP tanılama, dönen geçici günlük ve pasif ağ-değişikliği uyarısı korunur.

## UPnP, DLNA ve yerel dosyalar
UPnP keşif ve kontrol trafiği yerel ağ üzerinden çalışır. Ancak ses içeriği, SetAVTransportURI ile bildirilen medya kaynağından doğrudan AIMP tarafından alınır. Kaynak internet üzerindeyse internet gerekir; telefon uygulaması indirilmiş dosyayı geçici bir LAN HTTP/DLNA adresiyle sunuyorsa internet gerekmeden yerel ağdan aktarılabilir.

Bu eklenti MediaRenderer rolündedir. Telefonun özel uygulama deposuna erişemez ve telefon adına MediaServer oluşturamaz. İnternet kesildiğinde mevcut medya kaynağı çalışmıyorsa, telefon uygulamasının indirilmiş dosyayı LAN üzerinden paylaşması gerekir. 0.1.5 kaynak türünü teşhis eder; telefonda yerel medya sunucusu bulunduğunu varsaymaz.

## Kurulum
1. AIMP'i tamamen kapat.
2. AIMP'in Plugins klasöründeki eski AIMP-UPnP-Receiver klasörünü kaldır.
3. ZIP içindeki AIMP-UPnP-Receiver klasörünü Plugins içine kopyala.
4. AIMP'i başlat ve Ayarlar → Eklentiler → AIMP UPnP Receiver → Settings bölümünü aç.
5. Telefonla aynı LAN üzerindeki Wi-Fi/Ethernet IPv4 kartını seç; Apply / restart düğmesine bas.
6. BubbleUPnP veya Podcast Addict'te renderer listesini yenile.

## Windows Güvenlik Duvarı
Windows ağ profilinin ev ağında Private / Özel olduğundan emin ol. AIMP.exe için gelen UDP 1900 ve TCP 49152–49162 trafiği engelleniyorsa ZIP'teki Add-AIMP-UPnP-FirewallRules.ps1 betiğini AIMP açıkken Yönetici olarak PowerShell üzerinden çalıştır. Betik yalnızca AIMP.exe için, yalnızca Özel profil ve LocalSubnet kaynaklarıyla iki kural oluşturur. Public profile izin vermez ve mevcut ilgisiz kuralları değiştirmez.

Güvenlik duvarını tamamen kapatma ve modem üzerinde port yönlendirmesi açma.

## Ağ ve medya tanılaması
- Remote SSDP datagrams received = 0 ve valid M-SEARCH requests = 0: telefondan gelen SSDP paketi AIMP'e ulaşmamış; UDP 1900 Özel ağ kuralını kontrol et.
- device.xml GET/HEAD > 0: uzak kontrol noktası cihaz açıklamasını çekmiş; keşif ve açıklama HTTP yolu çalışıyor.
- Dashboard RX/TX: seçili adaptörün tüm trafiği; ses akışının tek başına ölçümü değildir.
- UPnP HTTP/SSDP byte sayaçları: kontrol/keşif/eventing trafiği; medya payload'ı değildir.
- Media source: kaynağın LAN adayı mı, genel IP mi, hostname mi olduğunu gizli URL bilgilerini göstermeden özetler. Hostname tek başına yerel ağ erişimini kanıtlamaz.
- Yerel AIMP kontrollerinden telefona bildirim, kontrol noktası GENA eventing abonesiyse mümkündür. Her telefon uygulaması bu olayları aynı şekilde tüketmeyebilir; gerçek uygulama testi gerekir.

Copy diagnostics raporu ve son log bölümünü panoya kopyalar. Günlük %TEMP%\AIMP-UPnP-Receiver.log; ayarlar %APPDATA%\AIMP-UPnP-Receiver.ini.

## Test kapsamı
CI; 40 kaynak/API, ağ, UI, sayaç ve eventing regresyon kontrolünü; üç UPnP servis XML'ini; Windows DLL derlemesini; mimariyi ve AIMPPluginGetHeader dışa aktarımını doğrular. CI, telefon uygulamalarının GENA bildirimlerini tükettiğini veya yerel dosyayı LAN üzerinden sunduğunu kanıtlayamaz. BubbleUPnP ve Podcast Addict ile gerçek cihaz testi ayrıca yapılmalıdır. Bu nedenle sürüm Preview olarak işaretlidir.

Resmî SDK: https://aimp.ru/?do=download&os=desktop&cat=sdk
