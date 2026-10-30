# AIMP UPnP Receiver (x86)

**Sürüm:** 0.1.0 Preview  
**Hedef:** 32-bit AIMP for Windows, AIMP SDK v6.00 Beta 7 arayüzü  
**Durum:** Kaynak kodu hazır; ilk Windows DLL derlemesi ve gerçek AIMP/telefon testi bekleniyor.

AIMP'i yerel ağda UPnP/DLNA MediaRenderer olarak duyurmayı amaçlar. Telefonunuzdaki uyumlu bir kontrol noktası AIMP'i seçerek ses akışını AIMP'e gönderebilir.

Telefon uygulaması, telefonda barındırılan ses dosyasının HTTP/HTTPS adresini alıcıya gönderir. Eklenti bu adresi AIMP'in `IAIMPServicePlayer::Play4` API'sine aktarır; ses dosyasının önce bilgisayara indirilmesi gerekmez.

## Servisler
- **AVTransport:1:** URI ayarlama, oynat/duraklat/durdur, sonraki/önceki ve zaman konumuna atlama.
- **RenderingControl:1:** ses seviyesi ve sessize alma.
- **ConnectionManager:1:** desteklenen giriş aktarım protokollerini bildirir.

SSDP keşfi UDP 1900 portunda; HTTP cihaz açıklaması ve SOAP kontrol uçları TCP 49152–49162 aralığındaki ilk boş portta çalışır.

## Derleme ve kurulum

**Actions → Build AIMP UPnP Receiver (x86)** akışı Windows 2022 üzerinde Win32/x86 DLL üretmeyi hedefler. Derleme başarılı olursa Actions çalışmasının **Artifacts** bölümünden `AIMP-UPnP-Receiver-x86` ZIP'ini indirin.

1. AIMP'i tamamen kapatın.
2. AIMP'in `Plugins` klasöründe `AIMP-UPnP-Receiver` klasörü oluşturun.
3. ZIP içindeki `AIMP-UPnP-Receiver.dll` dosyasını bu klasöre kopyalayın.
4. AIMP'i başlatın ve **Ayarlar → Eklentiler** altında eklentiyi kontrol edin.
5. AIMP ve telefon aynı yerel ağda olsun. Windows Güvenlik Duvarı sorarsa AIMP için Özel ağ erişimine izin verin.
6. Telefonda BubbleUPnP veya uyumlu bir UPnP/DLNA kontrol uygulamasından AIMP renderer'ını seçin.

**Önemli:** UPnP servis XML'leri ve kaynak kontrolleri hazırlanmıştır. DLL'in üretildiği, x86 mimarisinde olduğu ve beklenen AIMP export'unu taşıdığı yalnızca Actions kontrolleri başarılı olduktan sonra doğrulanmış olur. Gerçek AIMP ve telefonla birlikte çalışma testi ayrıca yapılmalıdır. Bazı kaynak sunucularının özel HTTP başlık/range davranışları cihaz testi gerektirebilir. Bu sürüm ses alıcısıdır, video alıcısı değildir.

Yalnızca güvenilir özel ağda kullanın; modem üzerinde port yönlendirmesi yapmayın.

## SDK
AIMP resmi SDK: https://aimp.ru/?cat=sdk&do=download&os=windows  
Hazırlıkta referans alınan SDK: v6.00 Beta 7, 22.10.2026.