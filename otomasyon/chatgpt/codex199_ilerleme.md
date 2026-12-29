# Dalga 199 ilerleme

30 Aralık 2026, 01.06, dal codex/dalga199, görev de7faaebe, taban
codex/dalga196 (6cac2dbc0). Tam, geniş ve dayanıklılık takımı yok.
Seçim için önce python3 -B tools/kapi/kapi_secici.py --taban codex/dalga196
ile yasak hedef kontrolü yapılıyor.

## 1 · Kıyas

01.10. Okunabilir vmlinuz sayısı sıfır. Statik ARM64 yalın TCP konuğu,
aynı kullanıcı ağı ve 196 sunucusu. CPU 12'de beş çift, 32 KiB ve 4 MiB
medyanları ms olarak yalın 1,947 ve 56,108, taban 1,214 ve 153,232.
QEMU özellikleri 0x30bf8024. Taban calistir_ag196 geçti, 16 bozma.
İlk modelde used hizası hatası boy denetiminde durdu. ARP yuvası
sarıldığında başlık artığı zaman aşımına yol açtı. İkisi de düzeltildi.

`make -j1 test_secili TABAN=codex/dalga196` C199-001 ile kırmızı.
Üretim değişikliği yokken uygulama132.py derlemesinde kullanıcı ELF'inde
kdl_metin_tam_gecerli dış sembolü bulundu. Kapsam dışı. Derleyici
kaynağına veya kullanıcı çalışma zamanına müdahale edilmedi.

## 2 · Zaman çizgisi

01.12. İz imajı ayrı dizinde, tabanın TCP kaynağına bağlı.
Üç koşumda 1024 toplu bildirim, sıfır pencere ve cwnd duruşu.
Ortadaki süre 196,238 ms, ilk engellenen yazıdan iadeye 126,592 ms.
QEMU ana iş parçacığı 81,554 ms, vCPU 75,389 ms, sunucu 28,823 ms CPU.
Sayaç sınırları bulgularda. Hazır ARM imajıyla seçili tekrar C199-001.

## 3 · Uçuş ve iade

01.19. ELF istemcisi için 256 ve üzeri split kuyruk, her zincire
dört tanımlayıcı. Aynı anda 64 zincir ve iki kayıt, ters sıra,
indeks sarması, erken ACK, sıfırlama ve hatalı iade modelden geçti.
Altı bozma doğru çıkışlarla reddedildi (10, 12, 13, 14, 15, 17).
ARM imajı, onarım181 ve 196 geçti. Seçili takım C199-001.
NO_NOTIFY uygulandıktan sonra tek 4 MiB örneği 46,949 ms.

## 4 · Segment boşaltma

01.23. TSO4, sağlama bağımlılıkları, kısmi sağlama, 65495 bayt sınırı,
tek MSS yeniden iletim ve RX büyük çerçeve. Beş bozma 20, 24, 24, 25, 28.
QEMU kullanıcı ağı özellikleri sağlamıyor. Gerçek QEMU fallback ve model
yardımlı yol ayrıldı. 196, 181 ve 186 geçti. İlk 176 çalıştırmasında
pompa gövdesi çıkarılırken fazladan kapanış ayracı kaldı. Gönderim
durumunu iki dalın içinde kaydederek modelin kaynak sınırını korudum.
TCP ortak modülü değiştiğinden seçici 214 hedef ve G6 provası seçiyor.
Paralel koşum ekine göre seçimi kaydedip yalnız kendi kapılarımı ve
istenen ortak kontrolleri çalıştırıyorum.

## 5 · Alış

01.25. Düzeltilen 176 geçti, 70 sn. 181 ve kuyruk/TSO modeli geçti.
Sıralı alımda tek kopya. 17 + 32768 + 4194304 = 4227089 bayt doğrudan
kullanıcıya geçti, QMP okumasında tutulan tampon sayısı sıfır. Beş çiftte
32 KiB ve 4 MiB alış medyanları taban 1,664 ve 104,241 ms, yeni 0,595
ve 36,418 ms. Seçim aynı G6 provası şemsiyesini içeriyor.

## 6 · Intel TX

01.27. E1000 ve I219 TCP yolu tabanda ag_tx_toplu ve ag_tx_yayim
kullanıyor. Donanım yazmaçlarını değiştirmedim. İki modelde 31, 1,
3 paket, DD bekleme ve sarma sınandı. Beş bozma 71, 72, 72, 72, 74.
dalga46-i219 ve calistir_bm_x86_e1000 geçti. x86 TCP hedefleri tek
tek sırada. Seçici yine G6 provasını içerdiğinden dar kapılar kullanıldı.

## 7 · Doğruluk ve kapı

01.44. İki canlı sokette ayrı veri ve ters sırada yanıt, toplam
163840 bayt. Sunucunun ilk sürümünde zaman aşımlı recv parçalı
dönüyordu. Tam boyu bir döngüde toplayarak düzelttim. Kuyruk modeli
sarmış halka, RTO, RST, son iadeden önce kapatma, iki tanımlayıcıdan
kısmi okuma ve 196 ile bayt eşitliğini sınadı. Ödünç modelinde
ara halkaya fazladan kopya, örtüşme ve pencere sınırı denetlendi.
196'nın 16 ve 199'un 27 bozması yalnız beklenen kodla reddedildi.

`make -j1 -f Makefile -f tests/drivers/mk/199-ag.mk calistir_ag199`
bağımsız koşum 55,531 sn, ARM imajı ve calistir_ag196 dahil geçti.
TCG gönderiminde 32 KiB ve 4 MiB için 284570 ve 34600845 ağ komutu,
24 ve 3071 veri paketi, oturum genelinde 40 ve 299 TX bildirimi.
Ters işlerde 1211783 ve 157490655 tüm konuk komutu. CPU 12'de KVM
11 tur medyanları ve karşılaştırma sınırları bulgularda. Yalın konuğa
göre 1,55 ve 2,65 kat, tarihsel 4 MiB tabanına göre 5,26 kat hızlanma,
aynı koşum tabanına göre 1,78 kat. H0 / H1.6 açık.

01.47. 196 izleyicisinde iki gövdenin ortak satırı ayrıldı. Birden çok
uçuşu ayrı yayım ve used olaylarıyla izliyor. `--iz --geciktir --cpu 12`
ile 40 ms gecikmede 40,797 ms toplam, 39,983 ms uyku, son onay görüldü.
Taban seçiminde 214 hedef arasında G6 provası var. Bu toplu hedef
çalıştırılmadı. Görev belgesinde ayrıca numaralanmış ek havuz yok.
Ek denetimler iki soket, ters yalın kıyas, eşdeğerlik, örtüşme,
izleyici ve E1000e kopması oldu.

## Kapanış

Komutlar tek tek `make -j1 -f Makefile -f tests/drivers/Makefile.drivers`
ile, hazır ARM imajında `D84_ARM_HAZIR=1` kullanılarak çalıştırıldı.
Lint için `make -j1 -f tests/drivers/Makefile.drivers lint` kullanıldı.

- x86 tek tek geçti. dalga46-i219, calistir_bm_x86_e1000,
  calistir_bm_x86_tcp_temel, calistir_bm_x86_tcp_kayip,
  calistir_bm_x86_tcp_secenek, calistir_bm_x86_tcp_verim_olcekli,
  calistir_bm_x86_tcp_verim_olceksiz, calistir_bm_x86_tcp_verim,
  calistir_x86_e1000e_kopma. Kayıp koşumunda 4194304 bayt iki yönde,
  konuk ve PCAP yeniden iletim sayıları 146 ve 146.
- calistir_kem_os_arm, calistir_arm_http111, calistir_hiz176,
  calistir_onarim181, calistir_hizos186 yeşil. HTTP 152 bağlantı.
- calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam,
  calistir_kapi_butcesi, calistir_tarif_tasinabilir,
  calistir_belge_baglari, calistir_belge154, calistir_chatgpt_kopru
  geçti. Köprü 323 test. Bütçe kapısının 58 birim testinden biri
  shellcheck bulunmadığı için atlandı. İlk kayıt ve 178 denetiminde
  belge henüz yoktu. Envanter eklendikten sonra ikisi de geçti.
- İlk üretilenler, sabotaj ve lint denetimleri eski tabloyu bildirdi.
  `make -j1 uretilenler_yenile` ve
  `python3 -B tools/sabotaj/denetle.py --yaz` ile yalnız yüzey haritası
  ve sabotaj envanteri yenilendi. calistir_sabotaj158,
  calistir_uretilenler ve lint geçti. Sabotaj envanterinde 864 kayıt,
  139 statik olarak çözülemeyen aday, sıfır hata. Geniş takım koşum
  kaydı yok uyarısı var. Paralel koşum kuralı gereği geniş takım yok.
  Belge envanteri kapsamındaki kök veya belgeler altında yeni el yazımı
  belge olmadığı için 199 TSV'si 196 gibi yalnız başlık içeriyor.
- calistir_kem_os_arm_ag ilk koşumda ağ denetimlerini geçtikten
  sonra konak panik37 programının 5 sn sınırında durdu. Süreyi ve
  testi değiştirmeden tekrarlanan kapı 294 sn'de geçti. ARM56,
  panik37 dahil 123 vaka. Son hazır imaj koşumunda calistir_ag199
  17 sn sürdü. HTTP, sabotaj, üretilenler, kayıt ve lint tekrar geçti.
- 01.48. Görev commit'inden sonra 25 yol kapsamında. Birleşik
  kem_vfs_hw.kem içinde yalnız ağ, soket ve ağ pompası çağrıları
  değişti. Görev metni değişmedi. Üretilen iki tablo ayrı son commit.
  Tam takım, uzak koşucu, push, PR, birleştirme ve rebase yok.
