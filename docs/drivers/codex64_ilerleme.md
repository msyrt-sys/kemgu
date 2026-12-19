# Dalga 64 ilerleme günlüğü

Spark (aarch64), GNU Make 4.3, başlangıç 19 Aralık 18.29. Dalga 63 üzerine bırakılan 6a8043e5 korundu.
Seçici her adımda önceki bölümün son commit’ine göre çalışır. Seçili koşularda kullanıcı ELF önbelleği açık.
Bölüm test komutu `make -f tests/drivers/Makefile.drivers test-dalga64`. Sayılar seçicinin doğrudan hedef sayılarıdır.

**Profil.** Dalga 63 ham kaydından 25 hedef, gerçek Spark koşusu, süreç türüne göre süreler [profilde](codex64_profil.md). İki birim testi. QEMU sınıfını diğer yaptığımda sınıflandırma testi rc=1. İlk başlatmada Python döngü değişkeni ayrılmış kelimeydi, düzelttim ve ölçümü baştan aldım.

- **1** · 25 hedef ve önkoşulları rc=0 · Seçici 5 hedef, rc=0 · 18.49

- **2** · 21 dizin, 1.406 tekrar. Tek dosya özeti değişince küme eşitliği bozuldu · Seçici 2 hedef, rc=0 · 18.51

- **3** · 12 uyku noktası, eksik çağrı sayımı reddedildi · Seçici 2 hedef, rc=0 · 18.53

- **4** · GNU Make 4.3 ile gerçek önkoşul gecikmesi ve küçük örnekte gecikmeyi geri getiren boş tarif iptali ölçüldü · Seçici 2 hedef, rc=0 · 18.55

- **5** · 26 boş tarama tarifi. Sekiz hedefin birinde kasıtlı hata ile 8/8 çalıştı, rc=2. Tarama üretimi kapatılınca birim testi rc=1. Takım ölçümü aşağıda · Seçici 4 hedef, rc=0 · 18.57

- **6** · İki program × iki derleyici, kapalı 2,254 sn, boş 2,220 sn, isabet 0,291 sn. Aynı boydaki kaynağı değiştirince iki derleyici yeniden üretti. Birleşik girdi anahtardan çıkarılınca yanlış isabet, rc=1 · Seçici 8 hedef, rc=0 · 19.00

- **7** · QMP bağlantısı ve stream yanıtı aynı 10 sn içinde. 7 tur medyan TCG 118→97 ms, ARM KVM 135→133 ms. Beklenen 60 baytın içeriğini kaydırınca paket denetimi kırmızı. ARM önkoşulunda 5 üst bellek bildirimi 1 GiB yapılandırmasına ait · Seçici 4 hedef, rc=0 · 19.03

- **8** · 640×480 karşılaştırma, 15 tur medyan. Tek fark 42,88→4,45 ms, tam fark 45,34→4,89 ms, eşit kare 4,45→3,51 ms. Mavi kanalı çıkarınca fark testi rc=1 · Seçici 7 hedef, rc=0 · 19.06

- **9** · 219 kök, en uzun bağımlılık zinciri. 14 koşucu testi. Zincir hesaptan silindiğinde seri ve paralel sırası yanlış, rc=1 · Seçici 5 hedef, rc=0 · 19.08

- **10** · Çekişmede bir yeniden ölçüm sınırı. İkinci tekrara izin verilince test rc=1. C ve self-host 0/1, eşik 650 ms · Seçici 6 hedef, rc=0 · 19.37

## Ara tam takım 10

`make -k -j10 --output-sync=target test_tumu_olcum` · 299ef93e · rc=0. 265 ölçülen kapı, 24 dk 27 sn, toplam 3 sa 29 dk 46 sn, yeni geçici dizin 0. Önceki 264 kapı, 24 dk 09 sn, 3 sa 40 dk 39 sn. Ek süre satırı soğuk ağaçta UART derlemesi. 18 büyük harfli ATLANDI izi, 45 büyük/küçük harf duyarsız eşleşme (iç testler, mimari, RAM, MMIO ve açıklama satırları dahil). Önceki ölçümdeki bütün kapılar var. C ve self-host yeniden ölçüm 0/1. 8.708 kullanıcı ELF isabeti, 16 derleme.

Disk 1.274,31→221,0 sn, bootstrap checker 1.274,29→241,2 sn başlangıç. Kapı toplamı 653 sn düştü. Duvar 18 sn uzadı. Yerel geçmişi olmayan ilk koşuda ARM ağ tahmini 22,52 sn kaldığından 419,81 sn süren iş 1.047,67’de başladı. Bu ölçüm tek başına takım hızlanması göstermiyor.

- **11** · TCG 50 ve 150 tur, C 45.029, self-host 44.966 boş sayfa. /ram 8→7 sabotajı QMP ile fazla 323. sayfayı yakaladı. Eşit adetli yanlış bit sırası da reddedildi. x86 KVM adımları [ayrı belgede](codex64_kvm.md) · Seçici 7 hedef, rc=0 · 19.41

- **12** · 41 aday, 28 dosya. ARM ağ medyanı 417,319 sn ile sıralamada 4. Eski 22,520 sn geri konunca 62. sıraya kaydı. Hiçbir süre sınırı değişmedi · Seçici 4 hedef, rc=0 · 19.44

- **13** · İki kılavuz güncellendi. Profil komutu rc=0. Bozuk bağlantı kontrolü reddedildi · Seçici 2 hedef, rc=0 · 19.46

- **E1** · İki gerçek kapının üç tarifinden profil özeti. CPU alanına duvar süresi verince toplam testi rc=1 · Seçici 4 hedef, rc=0 · 19.49

- **E2** · 4 aynı imaj üretimi ortalama 327→208 ms, blok yazımı 26.320.896→11.640.832 bayt. Kaydırma dosyası atılınca SHA-256 testi rc=1. 9 hedef geçti · Seçici 9 hedef, rc=0 · 19.53

- **E3** · 295 yeni dosyada dalga başına göre eşlenmeyen 111→0. t1 kuralını kaldırınca kontrol rc=1. Tam takım isteyen iki açık kural değişmedi · Seçici 4 hedef, rc=0 · 19.56

## Teslim hazırlığı

`git merge origin/main` ile 20cc2eba, 8ac45f09 birleşmesinde alındı. E3 ile birleşme arasındaki Makefile değişikliği açıkça tam takım gerektirdiğinden teslim değişikliklerinin seçici tabanı 8ac45f09. Birleşme sonrasındaki tüm kaynaklar son takımın kapsamında.

Lint önce Dalga 64 görev dosyasını kapsam dışında saydı. Görev envanterine özgün 6a8043e5 eklendi ve lint geçti. Disk sıralamasının çıktı satırları ilk yama sırasında dönüşten sonra kalmıştı. Rapor işlevine taşındı ve ters sıralama sabotajı rc=1 verdi. Yeni kapı, iki derleyiciyi de önkoşul olarak hazırlıyor.

- **14** · Birleşme sonrası 12 Dalga 64 testi geçti. Lint ve disk sıralaması kontrolü geçti · Seçici 6 hedef, rc=0 · 20.21

## Son tam takım

19 Aralık 20.00–20.20, Spark aarch64, 63d86fed, `make -k -j10 --output-sync=target test_tumu_olcum` · rc=0. Her iki tam takımdan önce geçici dizinler ve Python önbellekleri temizlendi. Bu dalgada toplam iki tam takım koştu.

| Koşu | Ölçülen kapı | Duvar | Kapı toplamı | Disk başlangıcı | Bootstrap checker başlangıcı | ARM ağ başlangıcı |
|---|---:|---:|---:|---:|---:|---:|
| Dalga 63 | 264 | 24 dk 09 sn | 3 sa 40 dk 39 sn | 1.274,31 sn | 1.274,29 sn | 405,51 sn |
| Ara 10 | 265 | 24 dk 27 sn | 3 sa 29 dk 46 sn | 220,98 sn | 241,16 sn | 1.047,67 sn |
| Son | 264 | 20 dk 26 sn | 3 sa 23 dk 16 sn | 432,59 sn | 520,96 sn | 527,93 sn |

Dalga 63’e göre ham sürelerde duvar 222,49 sn (%15,4), kapı toplamı 1.042,51 sn (%7,9) azaldı. Ara takıma göre azalma sırasıyla 241,00 ve 390,14 sn. İş yükü, profil ve önbellek durumu değiştiğinden fark tek bir iyileştirmeyi ölçmüyor. ARM ağ kapısı 943,14. saniyede tamamlandı. Başlangıç sırası işletim sistemi ve Make zamanlamasına bağlı.

- Dalga 63 ile ölçülen hedef kümeleri birebir aynı. `kapilar.tsv` içinde 265 sıfır kodu, 18 şemsiye, 1 önbellek kaydı var. Ara takımdaki ek UART derlemesi önceki ve son takımda önbellekte. Yeni geçici dizin 0. Paralellik verimi %99,4.
- C ve self-host açılış yeniden ölçümü 0/1. Kullanıcı ELF günlüğünde 8.714 isabet, 0 yeni derleme. 264 kapının tamamında [konak profili ve disk sayacı](codex64_profil.md) var. QMP sayfa hesabı her iki derleyiciyle 50 ve 150 turda geçti.
- Günlükte 18 büyük harfli ATLANDI, `grep -ic atlandı` ile 46 satır var. İç sınamaların artımlı derleme sayaçları, yabancı mimari, konakta bağlanamayan MMIO, C kontrolü ve 1 GiB RAM koşulları bu sayıya dahil. Ara takıma göre ek satır `tests/kosucu/takim_test.py` içindeki kasıtlı QEMU yokluğu örneği. Koşucunun 52 birim sınamasından ShellCheck gerektiren biri araç kurulu olmadığı için atlandı.
