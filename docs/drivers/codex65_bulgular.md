# Dalga 65 bulguları

- QEMU intel-hda ve hda-output, 44,1 ve 48 kHz. Konak çıkış hızı konukla eşitken baştan sona örnek farkı sıfır. Eski dalga 44 deneyi ilk 32 çerçeveyi karşılaştırmıyordu. Yeni kapı baş ve son sessizliğin dışındaki tüm çerçeveleri karşılaştırır.
- ALC897, PCI SOL ve akustik sonuç bu makinede fiziksel olarak ölçülmedi. Başlangıç G6 değerleri görev dosyasından. `ses dur` çalma sırasında seri satırla çalışır. Çalma eşzamanlı olduğu için o sırada diğer seri komutlar işlenmez.
- `seri crlf` tel biçimini değiştirir. Eski seri otomasyonunun tam satır beklentisi LF olduğundan başlangıçta LF korunur. QEMU sanal UART testi gerçek 115200 bit/sn hat hızını ölçmez.
- İlk rapor deneyinde normal kayıt ve USB kaydı aynı dosyayı hedefledi. İkinci yazma “HATA var” döndürdü. Kapı tek normal raporu temiz FAT imajındaki /donanim.txt ile karşılaştırıyor.
- İlk yerel derlemede eksik x86 nesneleri kök hedeflerden üretildi. Yeni komutların deneme sürümünde ayrılmış ad, bayt türü ve başvuruya atama hataları düzeltildi. Geçici arıza çekirdeğinde küresel değişken erişimi düzeltildi. Derlenmeyen denemeler mutasyon sayılmadı.
- Lint ilk çalışmada Claude'un görev dosyasını kapsam dışında saydı. Dalga 43 envanterine özgün b3fc0206 kaydı eklendi. Aynı dosyanın bu commit'e göre değişmediği doğrulandı ve lint geçti.
- Okuyucu T1–T5 için mevcut 58 konak deneyi C ve self-host ile geçti. T3 alan kâhini odaklı metni artık mavi kenar dahil tam piksel karşılaştırıyor. T3'teki POST akışı korundu. T6 yeni gönderim deneyi GET ile sınırlı.
- T6 tek yatay satır ve düşey iç kaydırma uygular. Yeniden yerleşimde kutuların önceki kaydırma konumu saklanmaz. Klavyeyle odak değiştiğinde yeni hedef görünür konuma alınır.
- QEMU hda-output HDMI sağlamıyor. ELD yanıtları yalnız geçici test kaynağında üretildi. Fiziksel ekran adı ve güç kuyusu sınanmadı. Sayısal çıkışa yönlendirme tasarım notuyla sınırlı.
- QEMU hda-duplex pin 5'i hat girişi olarak bildiriyor. Kayıtta kaynak ALSA dosyasıdır. Mikrofon önceliği, karıştırıcı indisi ve VREF için geçici çekirdekte sentetik ağacı kullandım. Fiziksel mikrofon ölçümü yapılmadı.

## C65-001 · ARM64 KVM aşırı yükte aralıklı süre aşımı

Teslim öncesi ikinci tam takımda 8 vCPU, iki konak CPU'su ve GICv3 ile
`calistir_arm_smp_asiri` 16. turda `ARM KILIT ZAMAN HATA` bildirdi.
12,034 saniyede 14268 yerel yazım ve 14268 toplam görüldü. Sayaç kaybı
yoktu. Görev dağılımı 2048, 2048, 1568, 2048, 2048, 2048, 1230, 1230 idi.
Tek başına `make calistir_arm_smp_asiri` art arda üç kez geçti. Altmış
turun en uzunu 0,456 saniye sürdü. Aynı kaynakla ek tam takım geçti.
Dalga 47 bulgularındaki benzer olay gibi kök neden açık. ARM kilit koduna,
kâhine veya süre sınırına müdahale edilmedi.
