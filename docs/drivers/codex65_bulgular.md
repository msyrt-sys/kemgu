# Dalga 65 bulguları

- QEMU intel-hda ve hda-output, 44,1 ve 48 kHz. Konak çıkış hızı konukla eşitken baştan sona örnek farkı sıfır. Eski dalga 44 deneyi ilk 32 çerçeveyi karşılaştırmıyordu. Yeni kapı baş ve son sessizliğin dışındaki tüm çerçeveleri karşılaştırır.
- ALC897, PCI SOL ve akustik sonuç bu makinede fiziksel olarak ölçülmedi. Başlangıç G6 değerleri görev dosyasından. `ses dur` çalma sırasında seri satırla çalışır. Çalma eşzamanlı olduğu için o sırada diğer seri komutlar işlenmez.
- `seri crlf` tel biçimini değiştirir. Eski seri otomasyonunun tam satır beklentisi LF olduğundan başlangıçta LF korunur. QEMU sanal UART testi gerçek 115200 bit/sn hat hızını ölçmez.
- İlk rapor deneyinde normal kayıt ve USB kaydı aynı dosyayı hedefledi. İkinci yazma “HATA var” döndürdü. Kapı tek normal raporu temiz FAT imajındaki /donanim.txt ile karşılaştırıyor.
- İlk yerel derlemede eksik x86 nesneleri kök hedeflerden üretildi. Yeni komutların deneme sürümünde ayrılmış ad, bayt türü ve başvuruya atama hataları düzeltildi. Geçici arıza çekirdeğinde küresel değişken erişimi düzeltildi. Derlenmeyen denemeler mutasyon sayılmadı.
