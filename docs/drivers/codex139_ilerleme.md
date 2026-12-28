# Dalga 139 · H6

Taban `1f77e80c`, dal `codex/dalga139`. Başlangıç 28 Aralık 23.41 TSİ.
Yalnız yerel QEMU ve build altındaki imajlar. Paralel koşum eki geçerli.

## A · Ortak düzen

- 23.46 · Değişiklik öncesi `olc_masa135` ARM64 KVM üzerinde geçti. Dar
  pencere ve iki başlık, 22 olayda RGB eşitliği, 100 turda ilk ve son
  2.095.616 piksel ve 311 glif. ARM64 kullanıcı ELF boyu 1.202.432 bayt.
- 23.47 · `calistir_masa139` ile 64 metin çifti en az 5,169 ve 12
  yüzey çifti en az 3,486. Mavi seçim, hata çizgisi, araç çizgisi, ipucu,
  hata yazısı ve serbest renk bozması doğru nedenle reddedildi.
  Kullanıcı ELF birleşik kaynağında eksik PNC_KENAR içe aktarımı
  giderildikten sonra x86_64 tip kapısı geçti.
- `python3 -B tools/kapi/kapi_secici.py --taban 1f77e80c` tam takımı
  seçti. Paralel koşum eki nedeniyle `test_secili` yürütülmedi.

## B · On iki madde

- 29 Aralık 00.05 · Çerçeve, araçlar, başlat menüsü, görev çubuğu,
  simgeler ve altı uygulamanın içerik düzeni değişti. Çizim ile fare aynı
  araç ve kutu koordinatlarını kullanıyor. Kısayol renkleri dahil 72 metin
  çifti en az 5,169. Altı renk bozması reddedildi.
- 117 ARM64 ilk denemede on sekiz pencere kapatıldıktan sonra geri yükleme
  tıklamasını kaçırdı. Sekmeleri yalnız geçerli masadaki açık kimliklere
  göre sıralayınca 18 pencere, fare ve klavye geçti. Birleşik kaynak tip
  kontrolü geçti. Seçici yine tam takıma yöneltti, çalıştırılmadı.

- 00.06 · `calistir_masa_eslik117` iki mimaride geçti. Kopyalama, taşıma,
  çöp, geri alma, UTF-8, resim, klavye, fare ve kapanıştaki FAT denetlendi.
- 00.16 · `calistir_x86_pencere100` on pencere ve yüz açıp kapama boyunca
  39.700 boş çerçeve ile geçti. `calistir_x86_klavye100` altı uygulamada geçti.
  Çöp, yardım ve ağ araçları görünür sayfaya göre değişiyor. Etiketler
  geçici çizim bölgesinden pencere oturumuna taşındı.
- 00.18 · Köprüde pencere89 denemesinin 9. adımı y=535, yükseklik=216
  vererek 744 pikseli aştı. Eski 160 piksel yüksekliğindeki pencereyi yatay
  büyütürken diğer eksen artık korunuyor. Her iki pencere testi ve altı
  genişlikteki 9.744 pikselin düğme/kapatma sınaması geçti.

## C · Ölçek, maliyet ve bellek

- İlk geçişte 1366×768 yapılandırması ayar çözücüsünden geçmediği için
  %200 isteği etkisiz kaldı. GOP kipini doğrudan doğrulayıp ayar dosyasına
  yalnız ölçeği koydum. Dar görev yöneticisinde sığmayan sayaç başlıklarını
  kaldırdım. Kutuda sözcük kaydırmayı, 2× yazıda imleç çizgisini düzelttim.
- 00.20 · `tests/qemu/ekran139.py --kaydet` ile 144 GOP karesi geçti.
  Dört çözünürlük, iki ölçek, dokuz sahne ve iki boyut. Masa ve menü
  sahnelerinde açık pencere yok. En dar boyut 256×216. Her karede
  denetlenen en düşük metin karşıtlığı 5,169. Kayıt ve kapsam kapıları geçti.
- 00.21 · `kapi_secici.py --taban 1f77e80c` tam takımı seçti.
  Paralel koşum ekine uyarak yalnız ilgili kapılara devam ettim.
- 00.30 · `butce139.py` geçti. Hızlı yolun 22 olaylık toplamı 5.731.185
  pikselden 4.976.113'e, 1.698 gliften 1.535'e indi. Taban sürümün
  kullanıcı öbeği üst sınırı 100 turda değişmeden 2.385.344 bayt kaldı.
- 00.24'te yeniden başlayan saatlik koşum için önceki kısa ve kesilen
  denemeler toplam süreye katılmadı. Araç oturumları iki kez sonlandığı
  için son ölçüm geçici kullanıcı hizmetinde çalıştırıldı.

## D · Teslim ve geri dönüş denetimleri

- 00.22 · `calistir_chatgpt_kopru lint` geçti. Belge bağlantıları da geçti.
- 00.25 · `calistir_gunluk_konak127` geçti. Düzenle ve Dosyalar araçları
  üretim kaynağından alınıyor. 56 koşul, 16 onarım bozması.
- 00.27 · `calistir_arm_masa100` geçti. EL0 klavye, süreç, giriş, ekran,
  dosya, terminal, betik, ayar, pencere, eski RAMFB ve ikinci açılış.
- 00.32 · `calistir_masa_eslik117` iki mimaride yeniden geçti.
- 00.33 · `calistir_masa_kabul120` x86_64 üzerinde 800×600 tek işlemcili
  ve 1024×768 altı işlemcili QEMU'da geçti. E onayında önceki üretici
  A'nın tarama kodunu veriyordu. Fiziksel E koduyla düzeltildi.
- 00.36 · `calistir_gunluk_masa127` her mimaride 30 işi geçti.
  ARM64 806 olay, x86_64 805 olay. Son disk içerikleri eşit.
- 00.41 · `calistir_masa135` ve `olc_masa135` geçti. 36 GOP sahnesi,
  kip başına 20 bozma, ARM dar pencere ve 22 olayda tam RGB eşitliği.
  Yeniden açılan Dosyalar konumu saklıyor ve /ev'den başlıyor.
  Tek öğe sayımı için aynı IS dizinine tekrar giriliyor.
- 00.45 · `calistir_x86_masa100`, `calistir_x86_ayar100`,
  `calistir_x86_pencere100` ve `calistir_x86_klavye100` geçti.
  Ağ sayacı metnine son piksel sırasında başlık çizgisi eklendi.
- 00.48 · ARM64 için ek 120 sınamasında 21/21 PSF ve görüntü özeti geçti.
  RAMFB 1280×800, kurulu FAT'ta BIN önünde üç örnek var.
  Renk taramasında 76 metin çifti, 20 yüzey çifti ve sekiz bozma geçti.
- 00.50 · `calistir_masa139` son bileşimle geçti. 144 kare, 68 tek
  piksel bozması, tablet, ARM64 kabulü ve bütçe ölçümü aynı çağrıda
  tamamlandı. x86_64 `calistir_masa_kabul120` tekrarı da geçti.
- 00.54 · Ek GOP 100 denetimi önce eski çubuk rengi ve başlık konumunu,
  sonra 1920×1080'de otomatik %200 ölçeği yakaladı. PSF beklentisi
  ölçeği ve son tam hücre satırını hesaba katıyor. Seri özette pencere
  konumu mantıksal kaldığından fiziksel başlık ile araçları ayrıca sınadım.
- D seçicisinde `test_tumu` çıktığı için `make test_secili TABAN=1f77e80c`
  çalıştırılmadı. Ortak haritalar yalnız kapanışta yenileniyor.
- 00.59 · Üretilenler ön denetiminde yazı tipini ayırırken kalmış iç
  `güvensiz` bloğu bulundu. Onu kaldırınca masaüstü 84 blok sınırına
  döndü. İki üretim ELF'i ve saatlik deneyin ARM64 ELF'i için önceki ve
  sonraki dosyalar bayt bayt aynı. Yalnız iki türetilmiş harita bayat.
- 00.59 · `calistir_ekran100` ve `calistir_x86_gop100` geçti. Dört
  bölgeyi 1024×768, 1366×768, 1920×1080 ve satır dolgulu 1366×768
  kiplerinde seri kayıt ve GOP belleğiyle karşılaştırdım. QEMU std VGA
  düz 1366 kipinde 1360 piksel tarıyor. Tam görünür alanı satır dolgulu
  kip doğruluyor.
- 01.10 · `calistir_x86_sabotaj100` geçti. Sarma, klasör, büyütme,
  süreç sayısı, ayar, GOP, kesme, ad çakışması ve tırnak denemeleri
  doğru noktada reddedildi. Sağdan hizalama ile aynı sayı yordamı birden
  çok kez kullanıldığı için bozmayı yalnız süreç sayısı satırına bağladım.
- 40 PNG açılıp boyutları doğrulandı. 18 önce görüntüsü 135 ile bayt
  bayt eşit ve her biri yeni karşılığından farklı. TSV'de 144 ayrı
  çözünürlük, ölçek, boyut ve sahne birleşimi var.
- 01.12 · Son kaynakla `calistir_masa139` yeniden geçti. ARM64
  kabulünün 21 adımı, 22 olay bütçesi ve 144 GOP karesi doğrulandı.
- 01.14 · `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari`
  ile `calistir_chatgpt_kopru lint` aynı çağrıda geçti. Kayıt denetimi
  944 kapı, 94 gerekçeli istisna bildirdi.
- 01.24 · `olc_masa139` tek ARM64 KVM oturumunda geçti. 100 tur,
  ilk ve son örnek arası 3.600,055 saniye. Her tur 1.666.816 piksel,
  251 glif, 2.385.344 bayt ayırıcı üst sınırı verdi. Her ölçünün ilk
  ve son farkı ve eğimi sıfır. FAT ve son kayıt geçti. Dalga 135'in
  sabit gösterge düzeninde tur aralığı yaklaşık 36,36 saniyeydi.
- Paralel koşum eki uyarınca tam takım, geniş sürücü ve dayanıklılık
  takımları çağrılmadı. Bütün denemeler yerel. Birleştirme ve teslim
  takımı entegrasyona bırakıldı.
- 01.25 · `uretilenler_yenile` yalnız `tools/kapi/surucu_kapilari.tsv`
  ve `belgeler/KAPI_YUZEY_HARITASI.md` dosyalarını yeniledi.
  `calistir_uretilenler` 65 güncel dosya, sıfır fark bildirdi.
  `calistir_kapi_kapsam calistir_belge_baglari` yeniden geçti.
- Yenilenmiş haritada `kapi_secici.py --taban 1f77e80c` 220 hedef
  seçti. Listede `calistir_g6_kabul_prova` ve dayanıklılık kapıları da
  olduğundan toplu çağrı yapılmadı. İstenen masaüstü ve teslim kapıları
  ayrı ayrı çalıştırıldı. `git diff --check 1f77e80c` ve görevdeki
  kapsam denetimi geçti. Değişen 79 dosyanın 40'ı PNG, ikisi harita.
