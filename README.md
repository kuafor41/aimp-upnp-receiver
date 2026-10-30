# AIMP UPnP Receiver (x86)

32-bit AIMP için yerel ağ üzerinden UPnP/DLNA ses alıcısı eklentisi.

## Windows x86 derlemesi

GitHub **Actions → Build AIMP UPnP Receiver (x86)** akışı kaynak ZIP'ini altı metin parçasından tekrar oluşturur ve SHA-256 ile doğrular. Ardından UPnP servis tanımlarını kontrol eder, Visual Studio 2022 ile Win32 DLL üretir ve DLL mimarisi ile AIMP export adını doğrular.

Başarılı çalışmanın **Artifacts** bölümündeki `AIMP-UPnP-Receiver-x86` dosyası, eklenti DLL'ini ve Türkçe kurulum notlarını içeren ZIP'tir.

**Durum:** Bu ilk yükleme kaynak kodunu ve otomatik derleme akışını sağlar. Derlemenin başarılı olduğu, Actions çalışması tamamlanıp artifact üretildiğinde doğrulanmış sayılır. AIMP ve telefonla gerçek cihaz testi ayrıca gerekir.

## Kaynak ve kurulum

`source_bundle/part01.b64` – `part06.b64` dosyaları, kaynak arşivinin metin parçalarıdır.

Derleme başarılı olduğunda:
1. AIMP'i kapatın.
2. AIMP'in `Plugins` dizininde `AIMP-UPnP-Receiver` klasörünü oluşturun.
3. Artifact ZIP'indeki `AIMP-UPnP-Receiver.dll` dosyasını bu klasöre kopyalayın.
4. AIMP'i başlatıp **Ayarlar → Eklentiler** altında eklentiyi kontrol edin.
5. Telefon ve bilgisayar aynı özel yerel ağda olmalı; Windows Güvenlik Duvarı'nda AIMP için Özel ağ erişimi verilmelidir.
6. Telefonda uyumlu UPnP/DLNA kontrol uygulamasından AIMP renderer'ını seçin.

Yalnızca güvenilir özel ağda kullanın; modem üzerinde port yönlendirmesi yapmayın.