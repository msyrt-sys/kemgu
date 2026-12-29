# Dalga 180 ilerlemesi

Taban `93a415e7c`, yerel ARM64, 29 Aralık 2026, başlangıç 19.27 (TSİ).
Paylaşımlı koşum eki gereği en çok iki yapım işi kullanıldı. Seçicinin ön denetimi
`python3 -B tools/kapi/kapi_secici.py --taban 93a415e7c` ile yapıldı.
`stdlib/` eşlenmediği için seçimin `test_tumu` olduğu bölümlerde
`make test_secili` başlatılmadı. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. **19.33 · Eşlem ve tablo.** 23 örnek. Tabanla aynı çıktıda 1–6 ve 8 numaralı
   sayaç sınırları kırmızı, onarımla yeşil. Yok araması 65,72 → 42,81 ns,
   128 çakışan kovada güncelleme 148,11 → 84,53 ns. Tek kovada güncelleme
   yavaşladı. Seçici tam takım dedi. Geçen kapılar (0 atlama) `calistir_hiz180`,
   `calistir_hiz175` (17 modül), `calistir_hiz172` (22 iş), `calistir_stdlib_check`,
   `calistir_stdlib_ithal` (30/30), `calistir_chatgpt_kopru` (322).

2. **19.46 · Özet ve akış.** 23 boyda altı işlev. Tabanla 9–12 kırmızı,
   onarımla yeşil. SHA-256 sözcük yazımını yanlış kaynakla değiştirince boş
   mesaj vektörü kırmızı, geri alınca yeşil. Seçici tam takım dedi. Geçenler
   (0 atlama) `calistir_hiz180`, `calistir_ct_bariyer` (38 + 33 nokta, kontrol 10),
   `calistir_kripto_kosum` (8/8 ve KGH1), `calistir_stdlib_check`,
   `calistir_stdlib_ithal`, x86_64 QEMU'da `calistir_dalga37_kripto`
   (43 + 33 + 1000 vektör, 0 sapma), `calistir_dalga36_rastgele` (iki kip).
   Yerel önbellekteki blake3 1.0.11 ile `tests/stdlib/kahin.py eslem tablo kripto`
   her grupta 2004 girdiyle düz ve ASan+tahliye kiplerinde geçti.

3. **19.47 · Matris.** 24 tam eşitlik ve iki panik örneği. Sekizli bloğun
   son sütununda taşma ve hatalı biçim beklenen nedenlerle reddedildi.
   Tabanla okuma sayacı 15 kırmızı (3072), yeni sürüm yeşil (2304).
   513 × 513 işlemde 62,92 → 47,91 ms. Seçici tam takım dedi.
   `calistir_hiz180`, `calistir_stdlib_check`, `calistir_hiz175` geçti, atlama yok.
   `tests/stdlib/kahin.py matris` her iki kipte 2004 girdide geçti.

4. **19.48 · Bellek.** 128/1280 ve kriptoda ayrıca 4096/40960 çifti.
   SHA-256'ya yalnız büyük girdide bir ek çalışma dizisi konunca tepe değişmedi,
   kalan 448 → 736 bayt oldu, yeni denetim 9'u reddetti. Geri alındı.
   Tüm tabanda 12 sayaç reddi, 0 çıktı farkı. Seçici tam takım dedi.
   `calistir_hiz180` ve `calistir_hiz175` geçti, atlama yok.

5. **19.49 · Eski tohum.** `python3 -B tests/hiz180/kapi.py --derleyici build/kurucu`
   ile üç programın 70 girdisi ve iki panik sınaması geçti. Güncel derleyiciyle
   sayaç dökümleri birebir aynı. `calistir_codegen_bootstrap` 365686 IR satırında
   sabit nokta, 754 dosyada aynı tanılar (624 hatalı girdi). `calistir_modul_cifti`
   1243 program, 5884 ölçüm, 6 bilinen fark, 0 hata. Kapı 212 programı atladı,
   55'i bölünmedi. `calistir_std113` geçti. Seçici tam takım dedi. Bu aşamada kütüphane için
   derleyiciler arasında fark gözlenmedi.

6. **19.52 · Ek ölçüm.** Tek kovadaki güncelleme maliyeti için geçerli kova
   numarasında kalanı eledim. Ekten önce sayaç 16 kırmızı, sonra yeşil.
   Beş kapasitede 5120 karışık işlem ve Türkçe metin anahtarları eklendi.
   76 girdi ve iki panik örneği eski tohumla da geçti. Sayaç dökümleri eşit.
   Tabanla 13 performans reddi, 0 davranış farkı. Seçici tam takım dedi.
   `calistir_hiz180`, `calistir_hiz175`, `calistir_stdlib_check`,
   `calistir_stdlib_ithal` ve `calistir_modul_cifti` aynı sonuçlarla geçti.
   Eşlem ve tablo kâhinleri iki kipte yeniden yeşil.

## Kapanış · 19.56 TSİ, yaklaşık 29 dakika

Beş bölüm ve ek ölçüm tamamlandı. Son `calistir_hiz180` yaklaşık 4 saniyede
76 örnek ve 2 beklenen paniği doğruladı. 16 iş numarasından 13'ü tabandaki
maliyeti reddetti. Ayrıca iki geçici bozma (yanlış sözcük, fazladan dizi)
yakalandı. Ölçümler ve sınırlar [bulgu raporunda](../../docs/drivers/codex180_bulgular.md).
Kök veya `belgeler/` altında yeni okuyucu belgesi olmadığı için
`codex180_belgeler.tsv` yalnız başlık içeriyor.

- Geçti · `calistir_ct_bariyer`, `calistir_kapi_kayit` (989 kapı),
  `calistir_kapi_kapsam` (631/631), `calistir_kapi_butcesi` (58 test,
  shellcheck kurulu olmadığı için 1 atlama), `calistir_belge_baglari`
  (150 belge), `calistir_tarif_tasinabilir` (152 dosya), `lint` ve
  `calistir_chatgpt_kopru` (kart + 322 test).
- Envanter ve yüzey haritası ilk denetimde güncel değildi. Yalnız kapanışta
  `python3 -B tools/sabotaj/denetle.py --yaz` ve
  `python3 -B tools/kapi/yuzey_haritasi.py --yaz` ile yenilendi.
  `calistir_uretilenler` (65 güncel) ve `calistir_sabotaj158` (23 test,
  841 kayıt, 117 çözülemeyen, 0 hata) geçti. Geniş koşum kaydı yok uyarısı
  kaldı. Üretilen iki dosya önceki dalgalardan bekleyen satırları da içeriyor.
- Kırmızı · `calistir_belge154` iki koşumda aynı tek tanı farkını verdi.
  C180-001 için üç satırlık örnek ve her iki çıktı `codex_bulgular.md` içinde.
  `python3 -B -X utf8 tests/belge154/sabotaj.py` bağımsız geçti.
- Ek kapılardan `calistir_altin_cikti` 4533 satırda 77 farkla (64'ü tabanda),
  `calistir_altin_sonuc` şifre çekirdeği kaynak özetiyle kırmızı.
  Altı modülün genel arayüzleri tabanla aynı. Kapsam dışı donuk tablolar,
  derleyici ve dil tanımı değiştirilmedi. Son seçim de tam takımdı.
