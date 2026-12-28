# Dalga 135 • H6

Taban `1589f244`, yerel dal `codex/dalga135`. Başlangıç 28 Aralık 22.28 TSİ.
Tam takım, uzaktaki koşucular ve fiziksel makine kapsam dışında.

## A • Görüntü

- QEMU x86_64, OVMF, ağ kartı yok. Dört GOP kipinde dokuzar sahne.
  Görüntüler [ölçüm dizininde](codex135_ekran/once.tsv). 36 karenin
  33'ünde en az bir sorun var. Normal temada odak kontrastı 4,42.
- İlk denemede seri hatta açılış öncesini de tarayan hata filtresi yanlış
  alarm verdi. Kabuk işaretinden itibaren okunduğunda 36/36 kare alındı.
- Fotoğrafın [kaynağı ve lisansı](../../tests/drivers/masa135/README.md).
- `make -j1 test_secili TABAN=1589f244` altı hedef seçti, üretilen
  sürücü ve yüzey haritaları bayat olduğu için rc=2. Yenileme son adımda.

## B • Yerleşim

- Ortak başlık, araç, içerik ve durum satırları. 1280×800'de 800×536
  pencere, ilk iki başlık arasında 32 piksel. Elle verilen boy ve konum
  aynı oturumda saklanıyor. 1920×1080'de otomatik %200.
- İlk deneme Türkçe baytların işaret genişletmesini ve tüm araç
  satırlarında ilk dalın seçilmesini gösterdi. Baytlar 255 ile maskelendi,
  araçlar açık eşitlikle seçildi. 1920 kipinde 23 satır veren alt pay düzeltildi.
- İlk ARM64 eşlik koşumu 18 pencereyi iki girişle geçti. Günlük sınamanın
  9. işinde otomatik açılışın da kullanıcı tercihi sanıldığını kaydedilen
  karede PSF ile doğruladım. Kaydı elle yapılan değişikliklerle sınırladım.
- Seçili takım 13 hedef seçti. A'daki iki tablo yenilenene kadar rc=2.

## C • Çizim

- x86_64 eşliğinde 18. terminalde seri hat bellek tükenmesi bildirdi.
  Geçmişi ilk tuşa ertelemek tek başına yetmedi. Üç hücre dizisini
  bilinen boyda ayırıp 32×8 başlangıç görünümünü aynı tamponlara
  kurduktan sonra klavye ve fareyle 18 pencere açılıp kapandı.
- Konsol ve sınır testleri geçti. İlk sabotajda boş hücre yerine 33
  yazılması boyut değişince silindi. İlk durum da sınanınca kurucu ve codegen
  ile sağlam 0, sabotaj 9 döndü. 127'nin 24. işinde End sonrası
  imleç için ayrılan son hücreyi saydım ve x=848 konumunu PSF ile doğruladım.
- 23.06 TSİ, ARM64 KVM, 1280×800. `olc_masa135` geçti. 22 olayın
  tam RGB kareleri birebir aynı. Piksel ve glif dökümü
  [bulgularda](codex135_bulgular.md). 100 kez aynı oturumda açma,
  metni değiştirme, Ctrl+S ve Alt+F4 denendi. Kirli bayrağı ve kayıt
  iletisi her turda, FAT içeriği ve yapısı çıkışta denetlendi.
  İlk ve son tur 2.095.616 piksel, 311 glif. Artış iki ölçüde de %0.
- Seçici ön denetimi bayat sürücü haritası yüzünden tam takımı seçti.
  Paralel koşum kuralı nedeniyle bu çağrı yürütülmedi.

## D • Teslim

- [Son görüntüler](codex135_ekran/sonra.tsv) dört kipte 36/36 geçti.
  İki serinin toplam 72 PNG dosyası çözüldü ve boyutları kontrol edildi.
  1920×1080 görev düğmelerinde Türkçe harfler ilk kontrolden kaçmıştı.
  Düğme rasteri de ölçülünce dört sahnede hata çıktı. Ölçekli metnin
  ilk UTF-8 baytı maskelendikten sonra tekrar sınandı. Son karelerde
  ölçülen en düşük metin kontrastı 5,54.
- 20 sabotaj × 4 kip = 80 beklenen ret. Simge, menü düğmesi, klavye,
  göstergeler, saat, on ikinci dosya, kısayol, başlık, araç satırı,
  kontrast, durum, görev düğmesi, pencere boyu, terminal boyu,
  ekran sınırı, iç boşluk, içerik taşması, sözcük, hata ve fotoğraf.
  Sağlam kareler de aynı denetleyiciden geçer.
- Dört ayrı ızgara deneyi, gerçek klavye ve tabletle 32 sütunda
  sözcük sarma, iki açık başlık ve 30 sütunda uzun Türkçe ad,
  F1, taşıma, boyut ve yeniden açma geçti. Test şablonu her kipin
  son hücre indisini o kipin boyundan üretir.
- [Görsel rehber](codex135_ekran/README.md) ana kullanıcı kılavuzundan
  bağlantılıdır. Gövdeye doğrudan ekleme kapsam dışındaki iki konuk
  veri dosyasıyla dizin kaynak dosyasını değiştiriyordu. Yardım dizini
  aynı 30 konuyla doğrulandı.
- `calistir_x86_masa100` geçti. Dar terminalde 1002'den 994'e
  kaydırma, pano, Ctrl+C, FAT, PNG/JPEG, ayarların yeniden açılması
  ve görev yöneticisi sınandı.
- `calistir_masa_eslik117` ARM64 ve x86_64'te geçti.
  `calistir_masa_kabul120` 1 vCPU 800×600 ve 6 vCPU 1024×768'de
  geçti. İki ölçümde de iç disk ve USB yazma sayacı sıfırdı.
- `calistir_gunluk_masa127` iki mimaride de 30 iş ve 806 olay geçti.
  `calistir_chatgpt_kopru` ilk çalışmada kesildi. Baştan tekrarında
  dil kartı ve 322 test geçti.
- `calistir_kapi_kayit`, `calistir_kapi_kapsam`, `calistir_belge_baglari`,
  `calistir_uretilenler` ve `lint` birlikte rc=0. 941 kapı, 631
  çağrı kalıbı, 136 belge, 65 güncel türev. Yalnız
  `tools/kapi/surucu_kapilari.tsv` ve `belgeler/KAPI_YUZEY_HARITASI.md`
  yenilendi.
- Harita yenilenince seçici 220 hedef bildirdi. Ortak konsolun
  tüketicileri arasında G6 prova ve dayanıklılık hedefleri de var.
  Paralel koşum eki uyarınca geniş seçim başlatılmadı. Tam takım
  bütünleştirmeye bırakıldı. Görev dosyasında ayrıca bir ek havuz yok.

### Yerel tekrarlama

Kök Makefile'ın eklediği dosyalar sabit. Yeni hedefler sürücü alt
Makefile'ında tanımlı. `calistir_seri_qmp` üzerinden görüntü kapısına da
ulaşılır. Doğrudan çağırmak için depo kökünde şu komutlar kullanılabilir.

```bash
make -j1 -f Makefile -f tests/drivers/mk/135-masa.mk calistir_masa135
make -j1 -f Makefile -f tests/drivers/mk/135-masa.mk olc_masa135
make -j1 calistir_masa_eslik117 calistir_masa_kabul120 calistir_gunluk_masa127
make -j1 calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_uretilenler calistir_chatgpt_kopru lint
```

Yerel koşumda ARM imajı bir kez hazırlandı ve takip eden çağrılarda
`D84_ARM_HAZIR=1` kullanıldı. Son denetimlerde doğrulanmış konak
dosyasını yeniden üretmemek için `-o selfhost/konak.kem` kullanıldı.

### Son doğrulama • 28 Aralık 23.21 TSİ

- Son kodla yinelenen 117, ARM64'te 29,85 sn ve x86_64'te 99,41 sn
  sürdü. 120 toplam 212 sn, 127 günlük kapısı 332,61 sn sürdü.
  127 konak kapısında 56 koşul ve kullanıcı ELF metin eşitliği de geçti.
- Son ölçümdeki 22 olay raporla birebir eşleşti. 72 PNG doğrulandı.
  Son harita denetiminde 65 türev güncel, değişiklik sayısı sıfır.
- `git diff --check 1589f244` temiz. 102 yolun tamamı kapsamda.
  Karşılaştırma verilen görev tabanıyla yapıldı. Dal değişmedi,
  uzaktaki depoya işlem yapılmadı.
