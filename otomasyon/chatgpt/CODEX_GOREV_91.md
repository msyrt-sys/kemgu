# CODEX GÖREVİ 91 — Derleyiciyi anlamı koruyan dönüşümlerle sınama

**1.0 ölçütü: H2 ve H3** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex91_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex91_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `origin/entegre/86-90`. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `runtime/`, `stdlib/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`,
`test/altin`, `test/c_mirasi`, `tools/altin/`, `tools/tohum/`, `belgeler/dil/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Derleyici kusurunu DÜZELTME: **C91-xxx** kaydı (en küçük örnek, beklenen, gelen, dil tanımındaki kural).

**KAPSAM:** `tools/donusum/**` (yeni), `tests/derleyici/donusum/**`, `tests/drivers/mk/91-*.mk`, `docs/drivers/codex91_*`, `test/kapi_haritasi.d/**`,
`tools/kapi/**`, `otomasyon/chatgpt/**`, üretilen haritalar.

## Neden
Son iki av turunda 110'dan çok kusur bulundu. Çoğu tek özellikte değil, özelliklerin KESİŞİMİNDEydi: modül × generic, kapanış × desen, dizi × döngüden dönüş,
çeşit × içe aktarma. Elle yazılan örnek bu kesişimleri tüketmez. Çalışan bir programı anlamını bozmadan dönüştürüp aynı sonucu istemek, ayrı bir kâhin gerektirmez.

## A. Dönüştürücü
1. `tools/donusum/`: girdi, `test/cg_korpus` ve `test/ornekler`den çalışan (çıkışı ve çıktısı bilinen) programlar; `build/kemgu --ast`/belirteç düzeyinde,
   Python standart kitaplığıyla. Her dönüşüm ayrı ve birleştirilebilir; tohumlu, yeniden üretilebilir. En az şunlar:
   - tipleri/işlevleri bir modüle taşı; iki modüle böl; ad, takma ad, seçili ve `::*` ile içe aktar; iki modüle AYNI ADLI ama başka alanlı tip ekle;
   - işlevi generic yap ve tek tiple çağır (çıkarımla ve `::<T>` ile); yapıyı generic yap;
   - ifadeyi kapanışa sar ve çağır; kapanışı ada bağla, yapı alanına, diziye, çeşide koy;
   - değeri `seçimlik`/`sonuç`/çeşide koyup `eşleş` ile çıkar; `eğer` zincirini `eşleş`e çevir; `desen => ifade;` ile `desen => { ifade; }` arası;
   - tip yazımını kaldır / ekle; ara değişken ekle / kaldır; iç kapsamda aynı adla gölgele;
   - gövdeyi `iken doğru { … ver …; }` içine al; işlevi metoda çevir (`kendin`, `&kendin`); çağrıyı bir göreve taşı ve birleştir;
   - `tam32` değerlerini `tam64`e, dizileri `Dizi<Dizi<T>>`ye genişlet (2^33'ten büyük sabitlerle).
2. Dönüşümün anlamı koruduğu, dil tanımının (`belgeler/dil/KEMGU_Dil_Tanimi_1.0.md`) kural numarasıyla gerekçelendirilir. Kuralın bilerek reddettiği
   sonuç (ör. doğrusal değer iki kez) dönüşümün ön koşuludur, kusur değildir.
## B. Koşucu ve küçültücü
3. Her türev iki kipte (düz, `--tahliye`; ayrıca `KEMGU_TAHLIYE_ESIK=0`) derlenir; çıkış ve çıktı özgün programla karşılaştırılır; örneklem ASan ile.
   Sınıflar: denetleyici kabul edip clang reddetti · çöktü · sonuç farklı · geçerli program reddedildi · derleyici çöktü/asıldı.
4. Küçültücü: kusur sürdükçe satır/işlev/dönüşüm çıkar. Kayda en küçük örnek girer; aynı kökten gelenler tek kayıtta toplanır.
5. Verim: tek süreçte çok program; makineye saygı (en çok 4 süreç). Süre ve derleme başına maliyet ölçülür.
## C. Av
6. En az 20.000 türev, dönüşüm çiftlerinin hepsi en az 50 kez. Kapsama tablosu (dönüşüm × özellik) üretilir; boş göze gerekçe ya da örnek ister.
7. Bulguları sınıf ve sıklığa göre sırala; ilk 20'sini elle doğrula ve küçült. Üç "geçerli program reddi" için dil tanımı ne diyor, ayrıca yaz.
8. Ters yön: dönüşümle GÜVENLİK kuralını çiğne (kapanış/modül/generic sarmalı içinde doğrusal değeri iki kez tüket, yerel başvuruyu kaçır, gizli değerle dallan,
   görevler arası paylaş) ve reddin SÜRDÜĞÜNÜ doğrula. `tools/derleme/garanti.py`deki ihlaller hazır girdidir.
## D. Kapı
9. `calistir_donusum`: tohumu sabit, 3 dakikanın altında, bilinen açık kusurlar gerekçeli listede; listede olmayan sapma kırmızı, kapanan kayıt da kırmızı.
   Sabotaj: dönüştürücüyü anlam bozacak biçimde boz → kapı yakalar; derleyicinin KOPYASINDA üç kural boz → en az ikisi yakalanır.
## E. Teslim
10. `git merge origin/main` → `docs/drivers/codex91_ilerleme.md`, `docs/drivers/codex91_bulgular.md`; draft PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. `stdlib` kullanan programlar da girdi olsun. 2. Dört farklı tohumla 20.000'er türev daha; yeni kök çıkmayana dek.
