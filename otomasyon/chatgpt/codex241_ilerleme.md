# Dalga 241 ilerleme notu

30 Aralık 2026, başlangıç 16.05 TSİ. Taban `h0/k119-onar` (f88e6c9c5),
görev 1631bc81f. Dal `codex/dalga241`. Ölçümler aarch64 konakta,
x86_64 TCG ve OVMF ile. İlk ölçümler tek make işiyle, son seçim iki işle
yapıldı. Tam, geniş ve dayanıklılık takımları paralel koşum eki gereği kapalı.

- 1 · Taban 75 sn, üç hata. UART 78/10 ve sıcak blok için CR3,
  boy, yeniden kullanım ve çıkış denetimi e8a0e69fe. Harita eklendi.
  `make -j1 test_secili TABAN=h0/k119-onar` 10 hedef seçti.
  İlk seçim 587 sn, çıkış 0. GPT ve MBR, 1–5 ve 6–10 çocuk
  açılışları, on düzenleyici açılışı geçti. Her açılışta 100 canlı çocuk,
  99 toplama ve iki kabuk ölçümüyle toplam 201 kayıt. 178 komut ile 374 betik de denetlendi.
- 2 · Taban 167 sn, kesilmeyen yazının seri dökümü eksik.
  İki ölçümde de 22 yazma, 87 sektör ve kabuğa dönüşte 3 ek yazma.
  Sayaç ve kapanış düzeltmesi 6160f13ab. Tek başına
  `make -j1 calistir_bm_x86_disk` 439 sn, çıkış 0. 21 SIGKILL,
  her açılışta temiz fsck. SATA, NVMe ve USB'de 64 MiB özetleri eşit.
- 3 · HIZ174 fd izleri, HIZ175 bölme sayıları ve HIZ180 sabit
  dal giderleri 61efa1b4c. Üçü birlikte 9 sn, çıkış 0.
  HIZ187 ilk JSON ölçümünde duruyordu. 08ccda41f sonrasında
  eski 15 bozmanın hepsi yakalandı (13 sn). İlk
  `make -k -j1 calistir_surucu_konak` taraması 743 sn sürdü.
  HIZ175, HIZ180, HIZ187 ve Tanı136 hata verdi. P010 için C241-001.
- 4 · HIZ195 tabanda geçti. 502.500 girdi, 11 komut tavanı,
  9 farklı bozma ve 25 bit deneyi. Eşleşmesi eksik satır bulunmadı.
- 5 · Atölye kılavuzunun dizin ve okuyucu bağı 2caf39b45.
  Belge154 yedi hatadan sıfıra indi. 26 bozma yakalandı, 7 sn.
- 6 · Onarım241 c7cd65ee9, sayaç sırası 7a2b2b61f. 30 sn üst sınır.
  Beş kaynak, disk ve belge sınaması ile beş ölçüm sınaması. On ayrı
  kural bozulduğunda ilgili sınamalar düştü. Geçici kopyada maske
  kapalıyken HIZ175 üç, HIZ180 beş hatayı bildirdi. QEMU'da sıcak
  blok adresine 4.096 eklenince yanlış adres yakalandı.
- Ek havuz · İkinci ve üçüncü tur 151 sn, çıkış 0. Her turda 22
  yazmanın yeniden ölçümü, üç güç kesintisi, 100 çocuk ve beş konak
  kapısı. [Tur ölçümleri ve kalanlar](../../docs/drivers/codex241_bulgular.md).

## Kapanış

- Bölüm kapıları ayrı çalıştırıldı. 2–6 için ortak
  `make -j1 test_secili TABAN=h0/k119-onar` 18 hedef seçti.
  Yedi saniyede yeni kapının henüz yenilenmeyen yüzey haritasında
  durdu. Harita girdilerinin commit'inden sonra denetim yapıldı.
- `make -j1 calistir_chatgpt_kopru` 72 sn, kart ve 323 test geçti.
- `make -j1 uretilenler_yenile` 5 sn, 65 dosyadan yalnız
  `belgeler/KAPI_YUZEY_HARITASI.md` değişti. Kapı sayısı 469'dan
  470'e çıktı. Üretilen dosya ayrı son commit'e ayrıldı.
- Aşağıdaki kapanış koşumu 56 sn, çıkış 0. Onarım241'in iki parçası
  0,018 ve 2,831 sn. Lint geçti. 1.217 canlı harita satırı, 1.048
  farklı kapı, 94 gerekçeli istisna, 631 çağrı ve 211 tarif dosyası
  denetlendi. Sabotaj158'de 1.101 kayıt, 374 çözülemeyen kayıt ve
  sıfır hata var. Geniş takımın ölçüm kaydı bulunmadığı bildirildi.

```sh
make -k -j1 -f Makefile -f tests/drivers/Makefile.drivers \
  calistir_onarim241 calistir_hiz195 calistir_hiz174 calistir_belge154 \
  calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 \
  calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari \
  calistir_tarif_tasinabilir lint
```

- `make -j1 calistir_uretilenler` ikinci denetimde 6 sn, 65 dosya
  güncel, sıfır değişiklik.
- Son `make -j2 test_secili TABAN=h0/k119-onar` 18 hedef seçti.
  `SUREC_TUR_ISCISI=1 KEMGU_208_IS=1` ile çalıştı. Seçicinin alt
  make çağrısı iş havuzunu iki iş için yeniden kurduğunu bildirdi.
  GPT, MBR ve Belge15 tekrar geçti. 242 sn sonunda çıkış 2.
  Konak şemsiyesinde Tanı136 tek P010 ihlali bildirdi. Seçim
  tüm hedefleri yeniden bitiremedi. Disk, iki çocuk bölümü,
  düzenleyici ve köprü sonuçları yukarıdaki başarılı koşumlardan.
- `make -j1 calistir_stdlib_check calistir_takim233` 8 sn, geçti.
  İlk taramanın dört kırmızı hedefi de aynı sürücü alt yapımında
  `-k -j1` ile tekrar denendi. 9 sn içinde HIZ175, HIZ180 ve HIZ187
  geçti, yalnız Tanı136 kaldı. [C241-001](../../docs/drivers/codex241_yamalar/C241-001.md)
  en küçük örneği, ölçümü ve yama önerisini içeriyor.
- 16.28 TSİ, yaklaşık 23 dakika. Görev commit'inden sonra 20 dosya,
  tamamı görev kapsamında. `git diff --check h0/k119-onar` temiz.
  Değişen 11 Python dosyası uyarılar hataya çevrilerek derlendi.
  Derleyici, standart kütüphane, görev dosyası ve kök Makefile korundu.
  Tam takım entegrasyona bırakıldı. Yalnız yerel commit atıldı.
