# Dalga 207 · x86-64 süreç ve ağ yolu

Taban ccfc445e2. [PC tabanı](codex207_ilk.tsv) ve [ARM64](codex207_arm.tsv)
aynı işlerde ölçüldü. Her satırda pencere başına çekirdek ve kullanıcı
komutları, iş başına toplam ve en pahalı beş simge var. Beşten az
simge çalıştıysa yalnız gözlenenler yazıldı. Derleyicinin içe açtığı
iş, çağıranın hanesinde. Çocuk ve ebeveyn aynı sanal adresleri kullandığı
için süreç ve boru işlerinde sıralama yalnız çekirdek simgelerini içeriyor.
Kullanıcı toplamına her iki ELF de dahil.

Tek vCPU, QEMU 8 TCG, ilk komut adresine göre çeviri bloğu sayımı.
ELF saat okumasının arkasındaki komutlar sınırda düzeltilir. Kesilen
bloklar ve kesmeler sayımı değiştirir. QEMU aynı REP komutunun her
yinelemesini sayabilir. Tablolar donanım süresi vermez. 20 pencere için
40 sınır, doğru çıktı sırası ve dört bağımsız piksel özeti aranır.

* Boş çağrı tanımsız 999 için -38 dönüşü. FD işi aynı süreçte tek bayt
  boru yazma ve okuma. PID, süreç başlatma, tek bayt ve akış, çizim ve
  UDP için [200'ün tanımı](codex200_bulgular.md) geçerli. Geçiş tek
  bayt gidiş dönüşünün yarısıdır, salt yazmaç maliyeti değildir.
* 4 ve 64 KiB işlerinde önce tamamı gider, sonra tamamı döner. Yön
  başına 1 ve 16 çağrı. Son yankı bütünüyle karşılaştırılır. Çocuk
  çıkış için EOF bekler. TCP, [199](codex199_bulgular.md) gönderiminde
  olduğu gibi 17 yankı, 32 KiB ve 4 MiB. Bağlantı ölçüm dışında,
  her yükün son baytına kadar denetim ve yanıt pencere içinde.
  PC E1000, ARM VirtIO. Sunucu yalnız 127.0.0.1'e bağlıdır.

## Mimari karşılaştırması

| Önceki iş | x86 tabanındaki karşılığı ve eksik kalan |
|---|---|
| 199 TX | Intel DD denetimi, bariyer ve toplu kapı bildirimi var. Kullanıcı soketinde tur başına tek kesit. ARM'ın ayrık başlık, uçuş ödüncü, grup gönderimi ve TSO pazarlığı yok. |
| 199 RX | Intel aygıt halkası ayrı. ARM'daki son okumaya kadar RX ödüncü, büyük RX ve used kesme yönetimi yok. |
| 200 yüzey | Dolgu, kaydırma, glif tablosu ve değişmeyen şerit aynı kullanıcı kaynağından geliyor. |
| 200 kopya | PC borusu her baytta halka indisi hesaplıyor. ARM'daki sözcük grupları yok. |
| 200 süreç | PC eşlenen öbek ve yığını önceden sıfırlıyor. ARM ilk dokunuşta çerçeve açabiliyor. |
| 203 giriş | PC'de COM1/2 kesmesi ve dolu halka maskesi var. PL011 ve GIC yerine IOAPIC, LAPIC ve HLT var. Desteklenmeyen portta yoklama kalıyor. |
| 203 çağrı | PID ek VFS vekiline gitmiyor ama genel dağıtıcı çalışıyor. Boruda geçici bölge, UDP'de genel ağ dağıtımı var. |
| 203 geçiş | PC her adımda aygıtları yokluyor, büyük bağlamı birkaç kez kopyalıyor ve bekleyeni tekrar deniyor. ARM uç başına bekleme maskesi kullanıyor. |
