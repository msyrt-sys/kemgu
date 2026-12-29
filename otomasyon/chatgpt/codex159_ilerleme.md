# Dalga 159 · H1.3 ve H1.4

Taban `518438db0`, ARM64 Linux, 29 Aralık 2026. Tohumun ürettiği IR
hazır ikilinin IR dosyasıyla aynı (`cmp`). Son paralel koşum eki gereği
tam takım ve QEMU yok. Her bölümde önce
`python3 -B tools/kapi/kapi_secici.py --taban 518438db0` ile seçime bakıldı.
`test_tumu` seçildiğinde `make test_secili` de aynı takımı çalıştıracağından
yalnız bölüm kapıları koşuldu.

1. [Ölçüm](../../docs/drivers/codex159_olcum.tsv) · 80 ayrı ret, 80 düzeltme
   ile başarılı `--llvm`. İlk ileti 16 evet, 19 kısmen, 45 hayır.
   53 sözcükleyici veya ayrıştırıcı önerisi hedeflendi. 11 örnekte yalnız
   tip tanısı var. Tabloda satır sonu `\n`, dökümde kod, satır ve bayt
   sütunu iki noktayla ayrılır. Seçici ölçüm dosyası için tam takım seçti.

2. Tohumun ürettiği IR, clang ile hızlı deneme ikilisine bağlandı.
   `python3 -B tests/ilkgun159/dene.py build/d159/yeni` ile 80/80 ret,
   döküm ve düzeltme geçti. 52 farklı ileti 53 örnekte sınandı (ön ve
   son `++` aynı öneri). `tani136.py` 234 metin ve 119 sabit ek, 37
   ek programla geçti. Seçici tam takımı seçti.

3. [Bulgular](../../docs/drivers/codex159_bulgular.md) · Aynı kapıda
   80 ilk ve 4 artık tanı iki sürümde eşit. Seçici tam takımı seçti.

4. C153-001 · Her belgenin çözümlenen modül yolları son tanı koşusunda
   yenilenir. Sunucu açık tamponu okur, kapanışta diske döner. Kayıt ve
   dosya değişim bildirimlerini işler. Hızlı ikiliyle LSP kâhini 58/58,
   eski oturumlar 4/4, yeni oturumlar 5/5 geçti. Kapalı ve açık ara
   modül, eski bağı kaldırma, döngü, silme ve diskte olmayan komşu,
   arka arkaya 50 değişiklik, 30 açık belgede 500 değişiklik denendi.
   İlgisiz 28 belgeye yayın gelmedi. Seçici tam takımı seçti.

5. C154-001 · Dil tanımındaki iki ifade düzeltildi. `python3 -B -X utf8
   tools/belge/dilkural129.py --yenile` yalnız DT-YER-001.04 için gözden
   geçirme istedi. Üretilen cümle haritasında bu satırın özetini de
   güncelledim. İkinci üretim aynı, 40 kural ve 371 cümle denetlendi.
   Tablo son üretim commit'ine ayrıldı. Seçici tam takımı seçti.

4. Ek doğrulama · Kurulu VSIX ile ilk deneme, yeni bildirim ile kaydetme
   kuyruğunun yarıştığını gösterdi. Tüketici önce, değiştirilen belge
   sonra yayımlandığında aynı kurulu paket sınaması 3/3 geçti. Ayrıca
   ilk altın karşılaştırma `1 ! 2` için gereksiz öneriyi buldu. Öneriyi
   önekle sınırladım. `tc120_04_sozcuk_hatalari.kem` insan çıktısı
   tekrar birebir aynı. Yedi ek bağlam sınaması geçti.

6. Kanıt · Taban ikilisi değişikliklerden önce `build/d159/once` olarak
   korundu. İlk karşılaştırmada 5.279/5.279 döküm aynı, 3.126 OK,
   2.153 ret, 28.387 tanı. Son kaynağın hızlı ikilisi de iki çekirdekte
   aynı IR'ı üretti. Tekrarlama komutu aşağıda. Seçici tam takımı seçti.

   ```sh
   python3 -B tests/ilkgun159/kanit.py build/d159/once build/kemgu
   ```

   | Çekirdek | IR bayt | SHA-256 |
   | --- | ---: | --- |
   | ARM64 | 10090282 | b07dbc44f8f670b4e1ac4b71623d30c849bad272dec497a834a17f2d3aff131f |
   | x86_64 | 2181455 | 702c53e40eebc75cb62463363beecfdd5709aa4b0232c81a8930cf3e273d5d6a |

7. `python3 -B -X utf8 tests/ilkgun159/boz.py` (25 sn) · Her bozma
   geçici bir kopyada tohumla derlenip clang ile bağlandı. Her sınama
   beklenen yerden 1 döndü. Kopyalar ve ikililer silindi. Seçici tam
   takımı seçti.

   | Bozma | Yakalandığı yer |
   | --- | --- |
   | `fn` satırını sil | 33, “Burada bir tanım bekleniyor” |
   | `değil a` yerine `ve a` öner | 1, “Örneğin 've a' yazın” |
   | Tüketici yayınını kapat | `FAIL: test_iz_kayit` |
   | Her açık belgeyi incele | `FAIL: test_iz_yuk` |

8. `calistir_ilkgun159` derleyici sınıfına ve seçiciye bağlandı.
   Kurulu derleyiciyle 3 sn. 80 ret, 80 düzeltme, 7 bağlam ve 6
   LSP oturumu geçti. Ek oturum aynı adlı iki dosya, UTF-8 yol ve
   yıldızlı içe aktarmayı sınadı. `calistir_editor153` ve
   `calistir_tani136` geçti. 30 belgeli ölçümün ve ek 10.000 değişiklik
   deneyinin süre ve bellek verileri C159-004'te. Seçici tam takımı seçti.

## Son doğrulama

29 Aralık 08.17–09.00 (TSİ), `-j2`. Tohumla son kurulum 6 dk 30 sn.
`make` hedefleri aşağıda. Kökten doğrudan görünmeyen hedefler için
`make -f Makefile -f tests/drivers/Makefile.drivers` kullanıldı.
Tüm grupların son çıkışı 0. Atlama görülmedi. Kayıtlı C129-002
ayrışması (`ayri-modul-ret`, T001:4 beklenirken kabul) sürüyor.

| Hedefler veya karşılaştırma | Süre (sn) | Sonuç |
| --- | ---: | --- |
| calistir_ilkgun159 | 3 | 80/80, 52 farklı öneri, 6 oturum |
| calistir_editor153, calistir_tani136 | 12 | 4 stdio oturumu, 2 editör ve 3 paket testi, Node 1+7, 234 metin ve 119 ek |
| kanit.py | 131 | 5.279/5.279 döküm ve iki çekirdek IR'ı bayt bayt eşit |
| Hatalı dosyaların --check karşılaştırması | 29 | 2.153 dosya, 28.332 tanı, iki dosyada yalnız ileti metni değişti |
| calistir_lsp_kahin, calistir_cli_kahin, calistir_parser_diff, calistir_lexer_diff, calistir_altin_cikti, calistir_codegen_bootstrap | 35 | LSP 58/58, CLI 51/51, ayrıştırıcı 20/20, sözcükleyici 24/24, 4.168 altın satırda sıfır fark, 350.726 IR satırı ve 669 dosyada sabit nokta |
| uretilenler_yenile | 10 | 65 dosyadan yalnız kapı yüzey haritası değişti |
| calistir_kapi_kayit, calistir_uretilenler, calistir_chatgpt_kopru | 140 | 965 kapı, 65 güncel dosya, kart ve 322 test |
| calistir_dilkural129, calistir_dil_tanimi, lint | 135 | 198 örnek, 40 kural, 117 doğrulama, lint uyarısız |

İnsan çıktısı değişenler `test/inceleme/10/p60_soz_artiesit_gkullan.kem`
ve `test/lex_korpus/m3_04_ayrac_hata.kem`. Altın tablo değişmedi.
Kapsam kontrolü 17 yol, `110-mk-takim.mk` bir satır, dil tanımı iki
satır. Son üretim commit'i yalnız `belgeler/KAPI_YUZEY_HARITASI.md`
ve `--yenile` komutunun ürettiği `test/dilkural129/cumle.tsv` haritasını
içerir. Görev 159 ayrı bir ek havuz tanımlamıyor. Ek ölçümler 10.000
değişiklik ve insan çıktısı karşılaştırmasıydı. Birleştirme, push ve
PR yapılmadı.
