# Dalga 230 ilerleme

30.12.2026, 12.39 TSİ. Taban 699d706f7 (h0/k119-onar), görev b778dbaed.
Yerel çalışma, TCG, tek QEMU, make -j1/-j2, sinirli.sh (8 GiB).
Seçiciyi çalıştırmadan önce --taban 699d706f7 ile inceledim. Tam takım,
geniş takım ve dayanıklılık koşulmadı. Teslim takımını entegrasyon koşacak.

- 1 · İki mimaride 6 paket ve 11 kayıt penceresi geçti. Taban x86 VirtIO
  16 MiB/yön + 1000 kısa bağ, al/yaz 4,5401/7,4243 komut/bayt, düşen 0.
  Yerel x86 Linux imajı yok. Karşılaştırma için Dalga 213'ün kayıtlı Linux
  konuk ölçümü kullanıldı. Seçici yeni dosyalar için test_tumu seçti, koşulmadı.
- 2 · 256 dilimlik türlü yuva deneyinde kopyalı → yerinde ARM64
  524 → 333, x86_64 591 → 352 komut/dilim. Yerinde alımı çıkarma → 41.
  Üretim engeli G672. ag_tcp_girdi ve ag_tcp_adim kapsam dışında.
  Ham yuva için &değişken *p T022, doğrudan p T001, dönüşüm E002.
  Seçici test_tumu seçti, yalnız bölüm sınamaları koşuldu.
- 3 · 100.000 rastgele kesit, önceki çiftli toplam ve iki ayrı tampon eşit.
  Şerit 33, tek sınır 34, çift ön ek 34, aralık 30, ikinci hata 31.
  Tek sekizli x86'da geriledi. İki sekizliyi birlikte yükleme UDP alışını
  ARM64 5768 → 2872 ve x86_64 5096 → 4213 komuta indirdi.
  Seçici test_tumu seçti, bölümün iki mimari ölçümü ve eşliği koşuldu.
- 4 · VirtIO gerçek kısa aktarımda 780 RX/0 zil ve 436 TX/81 zil.
  Dört sayaç bozması ve Dalga 213'ün 9 gövde bozması beklenen nedenle
  reddedildi. TX NO_NOTIFY geçici imajında 3988 zil (taban 4064),
  al/yaz 4,5295/7,3922. %3 eşiği aşılmadı, değişiklik tutulmadı.
  Mevcut toplu RX/TX kapsam dışındaki kabukta. Seçici test_tumu seçti.
- 5 · Yeniden derlenen x86 imajında her yönde 16.777.216 bayt,
  1000 kısa bağ, SHA-256 tabanla eşit, düşen 0. İlk tur al/yaz
  4,5286/7,3921, kısa bağ yönü 61134. Üçü de %3 altında.
  Seçici test_tumu seçti. Ek turlardan sonra ölçüm yinelenecek.
- 6 · calistir_ag230 ilk koşu 30,27 sn (ölçüm ve eşlik 3,51 sn).
  Altı pencere için sıfır, tavan+1 ve eksik küme reddedildi. Yerinde
  işlemin kopyayla aynı maliyete çıkması da reddedildi. Seçici test_tumu.
- Ek tur 2 · TCP TX/RX kopyası, başlık okuma ve MAC. 1400 bayt
  TX/RX ARM64 5291/4395, x86_64 6712/5758. Sıkışık 32 bitlik okuma
  kaldı. 16 bitlik okuma ve MAC okuma denemeleri çıkarıldı. MAC üst
  sözcük 51, örtüşme 36, kopya 35, sıra 38. Seçici test_tumu seçti.
- Ek tur 3 · Dört sekizli, 64 bayt kopya, MAC'in altı baytını açarak
  okuma. 100.000 paket eşit, MAC son baytı bozması 52. ARM kapısı 3,2 sn.
  x86 konuk al/yaz 4,4186/7,3250, düşen 0. --pc iki mimariyi ölçtü,
  ardından aktar adlı iki modül çakıştı. Yerel araca aktar230 adını verdim.
  Seçici test_tumu seçti.
- Başlık takibi · 100.000 rastgele TCP başlığı eski alan okumaları ve
  gönderim değerleriyle aynı, her pencere bit bozması reddedildi. Boy 60,
  port 61, bayrak ve pencere 62. Kopya çıktısı her baytta denetlendi.
  Son imajın ilk 16 MiB alış ölçümü 4,3802 (%3,52 daha az). Kısa
  bağlantılar daha değişken, aynı iki ELF ile tekrar ölçülecek.
  calistir_chatgpt_kopru kart + 323 test ve calistir_ag230 (5,17 sn) geçti.
- İki ayrı tampon · 64 farklı bölme, 1400 bayt. Önce birleştirme ve
  doğrudan sağlama ARM64 3075 → 2291, x86_64 2937 → 2125 komut.
  Her iki ölçüm için eşit maliyet ve sıfır sayaç bozmaları kapıya eklendi.

## Kapanış ölçümleri

- İlk çifte iki çapraz tekrar eklendi. Aynı taban ve son ELF'leriyle
  6 × (16 MiB/yön + 1000 kısa bağ). SHA-256 altı kez aynı, düşen paket
  sıfır. Ortanca al/yaz 4,5423/7,4243 → 4,3810/7,2879 komut/bayt.
  Alış −%3,55. Yazma −%1,84, eşik altında. Açık bağda yankı −%3,61.
  Kısa bağ yönü 62883 → 65870 komut, +%4,75. Gerilemenin nedeni
  ayrıştırılamadı. Tekrarlar ve dağılım [raporda](../../docs/drivers/codex230_bulgular.md).
- `tests/ag230/kapi.py --pc` 27,65 sn. Her iki mimaride altı paket
  penceresi, yerinde yuva ve iki tampon deneyi geçti. VirtIO 512 KiB/yön,
  sekiz kısa bağ, 780 RX/0 bildirim, 436 TX/80 bildirim. 15 ayrı gövde
  bozması, 17 × 2 sayaç bozması ve dört halka bozması reddedildi.
- `tests/ag230/olc230.py --eslik` konaktan bağımsız olarak ARM64 ve
  x86_64 QEMU'da da geçti. Her mimaride 100.000 başlık, 100.000 tek bit
  bozması, 100.000 kesit. `OLC_N=65536` ile 24 pencerede 379 işlev
  satırı, 24 toplam da simgelerle birebir eşit.
- [C230-001](../../docs/drivers/codex230_yamalar/README.md) ARM64 konuk
  derleyicisinin IR girdili ELF'inde 96 baytlık .bss havuzla çakıştı.
  Ağsız bağımsız derlemede aynı ELF. Taban girdileri aynı. Kaynaklar
  kapsam dışı. G672 de açık. Derleyiciye ve kabuğa dokunulmadı.
- Harita kaydından sonra `tools/kapi/kapi_secici.py --taban 699d706f7`
  214 hedef seçti. Paralel koşum eki gereği yalnız görev kapıları ve köprü
  çalıştırıldı. `test_secili` ve toplu takımlar çalıştırılmadı.
  Belge envanteri yalnız başlık içeriyor. Kök ve belgeler altında yeni
  bağımsız el kitabı yok.
