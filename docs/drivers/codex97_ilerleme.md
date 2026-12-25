# Dalga 97 · H8, H6, H5

25 Aralık 2026, 07.15 +03. Başlangıç 4232759d, görev tabanı f34119cd
(`origin/entegre/86-90`). Aynı makinede ikinci çalışma ağacı var.
Tam takım, geniş takım, dayanıklılık ve tam takıma genişleyebilen seçici
çalıştırılmadı. Teslim takımı entegrasyona ait.

## A · Kılavuz

- 07.26 · Dalga 85 tabanı 35 girdi ve yardım ekranı, 58,5 sn. Yeni
  `calistir_belge_baglari` denetimi 178 komut ve 143 komut/seçenek çifti.
  TSV raporları her çağrıda yeni bir `build/belge97-*` dizininde.
  Komutun listelenmesi, davranışının doğrulandığı anlamına gelmez.
- x86_64 QEMU'da yedi adım 7/7, ELF önbelleğiyle 22,7 sn. İlk derleme
  üç dakikayı geçtiğinden geniş takımdaki `dalga57-derle` önkoşulu.
  Tek başına `make -f Makefile -f tests/drivers/mk/97-belge.mk yedi97`.
  Önce boş veri dizini eksik çıktı. Ardından kabuğun yönlendirmesi için
  echo.elf gerekti. Kaynaktaki ok yönlendirme olarak yorumlandığı için
  programı Düzenle'de yazıp kaydettik. Son diskte not, günlük ve ELF
  ayrıca okundu. HTTP eşi yalnız QEMU sanal hattında.
- ARM64 QEMU'da 3 seri örnek ve 7 ortak komut, 0,23 sn.
  `calistir_arm_masa_eslik` 35,2 sn, altı uygulama, arama, kilit ve kayıt.
  İki mimaride de FAT32'de ikinci yazma HATA var döndü, eski metin
  korundu. Belgede ve başvuru tablosunda düzeltildi.

## B · Program ve sistem belgeleri

- 07.35 · `calistir_bm_x86_klavye16` 376 sn, PS/2, USB ve seri.
  `calistir_x86_usb_cok_uc` 22 sn, `calistir_x86_usb_matris` 62 sn ve
  belgeyi denetleyen tekrarı 68 sn, `calistir_x86_usb_cikar_tak` 25 sn.
  Topoloji sayısı 10'dan 12'ye düzeltildi.
- `calistir_bm_x86_surec_abi` 4 sn. Genişletilmiş tablo 87 çağrı ve
  24 hata. `calistir_bm_x86_ag_l3` 47 sn ve `calistir_bm_x86_ag_udp`
  46 sn. Sanal eş ve QEMU ağ geçidi, 0 atlama.
- `python3 -B tools/belge/ornek_denetle.py belgeler/kitap/{0*,1[0-5]*}.md README.md`
  ile 47 çalıştırma, 28 beklenen ret. Ayrıca 7 tanı örneği, 3 panik,
  6 modülde 141 sabit girdili örnek ve dosya satırları geçti.
- IPv4 parça kapısı 23 sn, dört yuva ve 12.288 bayt sınırı geçti.

## C · Kurulum ve sürüm

- Konak paketleri ve derleme `belgeler/kurulum/README.md`, tek ilk program
  ve üç komutu kök README, sanal paketler `belgeler/kurulum/qemu.md`.
  Dört kurulum testi, paket eşlemesi ve 134 belgenin bağ kapısı geçti.
  Sürüm notlarında beş deney ve üç sınır kendi kapısına bağlandı.
  Temiz kopya kapısı Git'ten klonladığı için imaj tabloları teslim
  öncesi yenilendikten sonra koşulacak.
- `calistir_bm_x86_http` 143 sn, yerel sunucu ve sanal konuk geçti.

## D · İletiler

- 07.39 · 158 kaynağın metin sabitleri `iletiler.tsv` raporuna çıktı.
  2330 hata yolu veya aday. Dinamik iletilerde son birleşik metin yerine
  parçalar ve satırları var. Hiç yön göstermeyen kısa metinlerden 60'ı
  değişti. x86_64 kabuk 8, masaüstü 5, sekiz kullanıcı programı 47.
- `tests/qemu/ileti97.py` tek başına 47,5 sn. Dört kabuk ve 15 program
  hatası ile iki başarılı komut QEMU seri hattında birebir doğrulandı.
  Aynı deney kılavuzun açılışını paylaşır. Tüm 60 metin kaynakta ayrıca
  denetlenir. Bellek yetersizliği gibi her hata konukta tetiklenmedi.

## E · Geçişli denetimler

- 07.40 · `calistir_belge_baglari` önce sağlam dosyaları kabul etti.
  Ardından eksik ve fazla komut, seçenek, program iletisi, çağrı numarası,
  ad, girdi, dönüş, hata kodu ve kanıtsız sürüm maddesi olmak üzere on
  ayrı bozulmayı beklenen nedenden reddetti. Denemeler bellekte ve
  geçici dizinde, kaynak ağacına yazmadan çalıştı.

## Ek havuz

- 07.43 · ARM64 RAMFB'den altı PNG kesiti alındı. Üretim komutu
  `python3 -B tools/kapi/konak.py yalniz:aarch64 tests/qemu tests/drivers/uart tools/codex tools -- tests/qemu/goruntu97.py --yaz`.
  İkinci açılışta 1,1 sn içinde altısı da eşleşti. Görev yöneticisinde
  çekirdek boyuyla değişen Bellek değerinin on basamağı dışarıda.
  `calistir_kurulum_qemu` güncelliği yeni bir sanal diskle sınar.
- `python3 -B tools/belge/durum97.py` 130 arşiv dışı Markdown belgesi,
  13 tarihî kayıt. Güncel sınıfı tabloda belirtilen kontrolle sınırlı.
  Başvuruları geçerli belgelere sırf çalıştırılmadıkları için silme
  önerilmedi. Kılavuzdaki bağı olmayan davranışlar açık kalıyor.

## Doğrulama tekrarları

- 07.51 · Örneklere `sonuc` için 21 değer ve metin hata tipli bir
  program eklendi. `calistir_kitap` 35 sn, 97 koşum ve 29 beklenen ret.
  `calistir_bm_x86_surec_abi` 4 sn. ABI sürümü hem x86 hem ARM
  çekirdeklerinin doğrudan dönüşlerinden denetleniyor.
- İleti deneyi genişledi. 19 olumsuz örnek ve dokuz olumlu komut 72,2 sn.
  Kılavuz örneğinden bir komutun silinmesi on birinci sabotaj oldu.
- `calistir_bm_x86_tcp_temel` 33 sn, `calistir_bm_x86_tcp_kayip`
  kesilen koşudan sonra 126 sn, 4 MiB çift yön, pcap ile konukta
  137 yeniden iletim. Birleşme sonrasında iki iş aynı derleyiciyi
  üretmeye başlayınca yinelenen derlemeyi durdurup kapıyı tek başına
  tekrarladım. `calistir_bm_x86_tcp_secenek` 102 sn,
  `calistir_bm_x86_soket` 15 sn, `calistir_bm_x86_ag_arac` 42 sn.
- Kapı kaydı 837 kapı, `calistir_chatgpt_kopru` 97 sn kart ve 321 test,
  `calistir_uretilenler` 5 sn ve sürücü alt Makefile'ı ile `lint`
  derleme dahil 227 sn geçti.

## Teslim öncesi konuklar

- 07.54 · `calistir_kurulum` 574 sn. Temiz Linux klonunda tohum,
  README'nin 42 ve 21 çıktıları, LSP, ARM64'te 3+7 komut ve PSCI,
  x86_64'te 78 örnek, 178 yardım yanıtı, iki masaüstü ve S5 geçti.
  `calistir_bm_x86_tftp_teshis` 197 sn.
- 07.57 · `calistir_kilavuz` 76,6 sn. 35 girdi, yardım dosyası, 19 hata
  ve dokuz olumlu komut. `calistir_bm_x86_belge15` 133 sn, sekiz gerçek
  kullanıcı programı, 178 yardım metni, 30 kılavuz konusu.
- `donusler.tsv` 87 çağrı için 88 dağıtım dalı içeriyor. Yazma iki
  dağıtıcıda da var. 19 sayısal dönüş doğrudan veya en çok iki hizmet
  çağrısından çıkarılıyor. `kapat` dalının dönüşünü yalnız bellekte
  0'dan 5'e çeviren on ikinci sabotaj reddedildi.

## Kapanış

- `calistir_kurulum_qemu` ARM64 canlı görüntü karşılaştırmalarını, x86 USB
  açılışını ve yalıtılmış PXE açılışını geçti. Beş küçük RAM açılışında
  1 GiB üstü bellek sınaması atlandı. Ana hedefler atlanmadı.
- `yedi97` 7/7, 81,2 sn. `calistir_bm_x86_log` dosyaya 8.183 bayt yazdı,
  FAT denetimi geçti. `calistir_bm_x86_duzenle` on açılışı geçti.
  `calistir_x86_masaustu_temel` boş çerçeve sayıları 94.140 → 90.546 → 94.140.
- `dalga45-sanal-masa` ilk denemede 25 sn sonra konum beklentisinden
  kaldı. Başlığın gidiş ve dönüşünü sınayan düzeltme ile 18 sn'de geçti.
  Klavye, masaüstü ve ağ kanıtlarının eklenmesinden sonra 2862 satırın
  971 tanesinde kapı bağı var. Kalan 1891 satır için doğrudan ölçüm yok.
- `git fetch origin` sonrası `origin/main` (2b0a4ccd)
  dalın atasıydı. `origin/entegre/86-90` (e20d6670)
  birleştirildi. Görev dosyasının içeriği 4232759d ile aynı.
  `origin/main` farkında 794 yol,
  entegrasyon tabanında önceden 746 yol var.
  Dalga 97'nin değiştirdiği 59 yol kapsam denetiminden geçti.
  Üretilen tabloların tek yenilemesi 6b0d4664. Son denetim 65 dosyayı
  yeniden yazmadan doğruladı.

### Son başarılı koşular

Linux ARM64 konakta `make -j2 <hedef>`, `dalga*` ve `lint` için
`make -j2 -f tests/drivers/Makefile.drivers <hedef>` kullanıldı.
`yedi97` için komut A bölümünde. Aynı anda en çok iki QEMU çalıştı.
Tablodaki 66 hedefin son çıkış kodu sıfırdır. Süreler paylaşımlı konakta
derleme ve önbellek beklemesini içerir. Tam takım entegrasyona bırakıldı.

| Hedef | Saniye |
|---|---:|
| `calistir_belge_baglari` | 1 |
| `calistir_bm_x86_ag_arac` | 42 |
| `calistir_bm_x86_ag_l3` | 47 |
| `calistir_bm_x86_ag_parca` | 23 |
| `calistir_bm_x86_ag_udp` | 46 |
| `calistir_bm_x86_belge15` | 133 |
| `calistir_bm_x86_duzenle` | 224 |
| `calistir_bm_x86_http` | 143 |
| `calistir_bm_x86_klavye16` | 376 |
| `calistir_bm_x86_log` | 383 |
| `calistir_bm_x86_soket` | 15 |
| `calistir_bm_x86_surec_abi` | 4 |
| `calistir_bm_x86_tcp_kayip` | 126 |
| `calistir_bm_x86_tcp_secenek` | 102 |
| `calistir_bm_x86_tcp_temel` | 33 |
| `calistir_bm_x86_tftp_teshis` | 197 |
| `calistir_chatgpt_kopru` | 97 |
| `calistir_kapi_kayit` | 1 |
| `calistir_kilavuz` | 77 |
| `calistir_kitap` | 35 |
| `calistir_kurulum` | 574 |
| `calistir_kurulum_qemu` | 78 |
| `calistir_uretilenler` | 6 |
| `calistir_x86_masaustu_temel` | 52 |
| `calistir_x86_usb_cikar_tak` | 25 |
| `calistir_x86_usb_cok_uc` | 22 |
| `calistir_x86_usb_matris` | 68 |
| `dalga42-belgeler` | 19 |
| `dalga42-cubuk` | 14 |
| `dalga42-dose` | 11 |
| `dalga42-dosyalar` | 12 |
| `dalga42-duvar` | 23 |
| `dalga42-ekran-goruntusu` | 18 |
| `dalga42-erisim` | 11 |
| `dalga42-islemler` | 10 |
| `dalga42-menu` | 8 |
| `dalga42-odak` | 9 |
| `dalga42-pano` | 9 |
| `dalga42-surukle` | 13 |
| `dalga42-takvim` | 8 |
| `dalga42-uygulamalar` | 11 |
| `dalga43-arama` | 13 |
| `dalga43-ayarlar` | 31 |
| `dalga43-bildirim` | 21 |
| `dalga43-cop` | 28 |
| `dalga43-galeri` | 11 |
| `dalga43-kilit` | 52 |
| `dalga43-kisayol` | 18 |
| `dalga43-oturum` | 28 |
| `dalga45-bilimsel-hesap` | 11 |
| `dalga45-doseme` | 11 |
| `dalga45-goruntu-alma` | 23 |
| `dalga45-masa-yardim` | 28 |
| `dalga45-otomatik-tema` | 46 |
| `dalga45-pano-gecmis` | 18 |
| `dalga45-pencere-gecisi` | 11 |
| `dalga45-sanal-masa` | 18 |
| `dalga45-simge-dose` | 18 |
| `dalga45-takvim-not` | 18 |
| `dalga49-arama` | 12 |
| `dalga49-arsiv` | 12 |
| `dalga49-ayarlar` | 17 |
| `dalga49-giris` | 11 |
| `dalga49-zip-yaz` | 11 |
| `lint` | 5 |
| `yedi97` | 81 |
