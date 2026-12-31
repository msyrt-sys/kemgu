# Dalga 155 · yerel ilerleme

Taban 766ed454, codex/dalga155. 29.12.2026, başlangıç yaklaşık 06.47 TSİ.
Her bölümde seçici önce çalıştırma olmadan incelenir. Seçim tam takım
veya QEMU içerirse paralel koşum kuralına göre yalnız izinli kapılar koşar.

- [x] A · 58 alt madde, 39 otomatik, 16 fiziksel, 3 kullanıcı kararı.
  Tarif ve sayı karşılaştırması [bulgularda](../../docs/drivers/codex155_bulgular.md).
  `make -j2` ile cli_kahin 51 senaryo, rt_kahin 118 satır, dil_tanimi 40/117,
  anahtar_kelime_kapisi 46. Dört rc 0, atlama yok. Sonuçlar takım dosyasında.
  `python3 -B tools/kapi/kapi_secici.py --taban 766ed454` üç eşlenmemiş
  dosyadan test_tumu seçti, bu yüzden test_secili yürütülmedi.
- [x] B · Tek komut, JSON ve Markdown üretimi denendi. Depo ölçümünde
  yalnız H1.3, H1.5 ve H2.1 karşılandı. H2.2 yeşil kapıya karşın açık.
  Seçici taban 766ed454 ile yeniden test_tumu seçti, çalıştırılmadı.
  İzlenen tablo kapının kaydı tamamlanınca son ayrı üretim commit'inde.
- [x] C · 07.02 TSİ. Sürüm notlarında 13 kanıt yorumu. G159, G186 ve
  G245 kapsamı doğrulandı. G186 yerel programı −3 ve 1 yazdı. Belge
  bağlantıları 140 belge, 12 ret sabotajı, rc 0. Seçici 766ed454
  tabanında test_tumu seçti, çalıştırılmadı.
- [x] D · 07.09 TSİ. `make -j2 -f tests/drivers/Makefile.drivers calistir_kabul155`
  21 test, 3,57 sn. İlk turdaki yanlış ret, uzun bellek deneyinin yalnız
  kısa takımda aranmasından kaynaklandı. Sürüm notu denetimi artık iki
  takımın tariflerini okuyor. Kayıt 961 farklı kapı, kapsam 631/631.
  `make -j2 calistir_chatgpt_kopru` 174,24 sn, kart ve 322 test,
  ek biçim testiyle 324 doğrulama satırı, 0 atlama. Seçici 766ed454
  tabanında test_tumu seçti, çalıştırılmadı.
- İlk `calistir_uretilenler` rc 2 verdi. Tek fark üretilen
  KAPI_YUZEY_HARITASI.md. Tabanın kayıt tablosunda kısa takım 385,
  dayanıklılık 44 görünüyordu. Gerçek sayılar 386 ve 45. Yeni kapıyla
  kısa takım 387 oldu.

## Sabotaj sonuçları

| Bozma | Gözlenen sonuç |
|---|---|
| Kapıyı tarif kümesinden sil | ölçülmüyor |
| Takım üyeliğini kaldır | açık |
| Kanıtı sil | açık |
| Commit'i sil | açık |
| Commit'i sıfırlarla değiştir | bayat |
| Dil tanımının son değişikliğinden önceki commit'i kullan | bayat |
| Ek harita desenine dokun | bayat, komşu dosyada değişmedi |
| CLI sayısını sıfırla | açık |
| Kelime sayısı ile eşik veya dizin uyuşmasın | açık |
| Ölçek 4,50 → 4,51 veya aynı kipi iki kez ölç | açık |
| 156.250 KiB → 156.251 KiB | açık |
| Günlüğe KIRMIZI, 🔴, ATLANDI, FAIL, rc=2, 1 hata veya çift özet ekle | her biri açık |
| Üç kullanıcı kararı için yeşil günlük ver | üçü de kullanıcı kararı |
| Kart ölçümü yerine otomatik kayıt ver | açık |
| Fiziksel satırda eksik kaynak, eksik commit, çift tarih, yanlış tür veya hüküm | ret |
| Zaman satırında kod 7 ardından kod 0 | açık |
| Başlangıç zamanı NaN | ret |
| Ortak günlükte atlama | açık |
| Aynı kapıyı iki kez yaz | ret |
| Kimliği çoğalt, türü boz, H9 ekle veya kararı geçti yap | ret |
| Tabloda H0.1 → H0.0 | ret |
| Sürüm notunda yorum sil veya uydurma kapı kullan | ret |

Üç ek kod sabotajı bellekte derlenmiş ayrı kopyalarda uygulandı.
Eksik kanıta, kullanıcı kararına ve bilinmeyen commit'e sırayla
“karşılandı” döndürünce ilgili üç test beklenen açık, kullanıcı kararı
ve bayat sonuçlarıyla çelişerek ayrı ayrı kırmızı verdi.

## Teslim

- [x] 07.11 TSİ, yaklaşık 24 dakika. `make -j2 --output-sync=target calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint`
  18,03 sn, rc 0. 140 belge, 961 kapı, 94 gerekçeli istisna,
  631/631 çağrı, 65 güncel türev. Uyarı veya atlama yok.
  `make -j2 -f tests/drivers/Makefile.drivers calistir_kabul155`
  3,26 sn, 21/21, rc 0. Üretilen kabul tablosu ve yüzey haritası
  tek ayrı commit'te. Haritada yalnız iki takım sayacı değişti.
- Ayrı bir ek havuz listelenmedi. Ek sınama olarak gerçek
  `ZAMAN_KAYDI` ile iki konak kapısının ortak günlüğünü ve zaman
  dosyasını ayrı ayrı `--takim` girdisi yaptım. İkisinde de yalnız
  H1.3 ve H1.5 karşılandı. Depodaki dört kapılık kayıt 3 karşılandı,
  37 açık, 0 bayat, 15 ölçülmüyor, 3 kullanıcı kararı veriyor.
- 766ed454 tabanıyla kapsam denetimi 13 yol, `git diff --check` temiz.
  Görev dosyasında ve derleyici kaynağında değişiklik yok. Yeni C155
  kusuru bulunmadı. Tam takım, QEMU, donanım erişimi, ağdan indirme,
  dal değişimi, birleştirme, rebase, push ve PR yapılmadı.
