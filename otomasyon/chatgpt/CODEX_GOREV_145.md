# CODEX GÖREVİ 145 — Sekiz orta boy gerçek program: KEMGU büyük kodda da rahat mı?

**1.0 ölçütü: H2 (dil) ve H8 (belgeler)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dalga 122'nin otuz küçük programı dilin eksiklerini çıkardı. Bir programcının asıl işi ise 600–1.500 satırlık, birkaç modüllü programdır; o boyda dilin, standart kütüphanenin, hata iletilerinin ve derleme süresinin nasıl davrandığını kimse denemedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her program bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `kütüphane/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga145` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Ağdan hiçbir şey indirme.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Programları `systemd-run --user --scope -p MemoryMax=2G` altında koştur.
**KAPSAM:** `ornekler/orta145/**`, `tests/orta145/**`, `tests/drivers/mk/145-orta.mk`, `test/kapi_haritasi.d/145-orta.tsv`, `docs/drivers/codex145*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Programlar (her biri 600–1.500 satır, en az üç modül, kendi testiyle)
1. Hesap tablosu (hücre bağımlılığı, formül, CSV). 2. Markdown → HTML. 3. Satranç kuralları ve basit rakip. 4. Metin tabanlı muhasebe defteri (dosyada saklar, rapor verir). 5. Küçük bir dil yorumlayıcısı (değişken, döngü, işlev). 6. Harita üzerinde en kısa yol ve rota çizimi (metin). 7. Metin düzenleme çekirdeği (geri al, ara, değiştir). 8. Ders programı yerleştirici (kısıt çözme).
2. Önce yalnız kılavuz ve kitapla yaz; bir şey bulamayınca kaynağa bakmadan önce nerede takıldığını not et. Aynı programın Python karşılığını da yaz: çıktı bayt bayt aynı olmalı.
## B. Günlük
3. Her takılma `C145-xxx`: en küçük örnek, derleyicinin ilk iletisi, beklenen davranış, etrafından dolaşma, sınıfı (derleyici kusuru, eksik özellik, eksik kütüphane, kötü ileti, belge boşluğu). Derleyici ya da kütüphane kusurunu ONARMA.
4. Her programda ölç: satır, denetim ve derleme süresi, tepe bellek, çalışma süresi (Python'a göre), derlemeye kadar kaç hata iletisi görüldüğü ve ilk iletinin nedeni doğru gösterip göstermediği.
## C. Teslim
5. `calistir_orta145` (sekiz program, Python karşılığıyla, 90 saniyenin altında). `ornekler/orta145/README.md`: her program bir paragraf.
6. `codex145_bulgular.md`: en üstte "ilk on iyileştirme" (etki × kolaylık sırasıyla) ve programların yarısından çoğunda yinelenen kalıplar (kütüphaneye girmeye aday). `calistir_kitap calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
