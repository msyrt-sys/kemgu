# CODEX GÖREVİ 129 — Dil tanımının her cümlesi ve her yerleşik işlev için çalışan örnek

**1.0 ölçütü: H2 (dil donar), H8 (belgeler)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex129_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/inceleme`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Dil tanımındaki yanlış ya da belirsiz cümleyi DÜZELTME; öneriyi `docs/drivers/codex129/tanim.patch` olarak ver. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga129` dalının ilk commit'i. Birleştirme ve rebase YOK, **push ve PR YOK**: yalnız yerel commit. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ; tam takım koşuyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Her deneme `systemd-run --user --scope -p MemoryMax=2G` ile koşar.
**KAPSAM:** `docs/drivers/codex129*`, `test/dilkural129/**`, `tools/belge/*129*`, `tests/drivers/mk/129-dilkural.mk`, `test/kapi_haritasi.d/129-dilkural.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Cümle envanteri
1. `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md` içindeki her normatif cümleyi çıkar: kimlik (bölüm + sıra), metin özeti (en çok 12 sözcük), tür (kabul / ret / çalışma sonucu / panik / üretim). Var olan 40 `DT-` kuralı ve `calistir_dil_tanimi` doğrulamalarıyla eşle. Kaçının bugün hiç sınanmadığını say. Çıktı `test/dilkural129/cumle.tsv`.
2. Kapı envanterin bayatlamasını yakalasın: tanımda cümle eklenir, silinir ya da değişirse kırmızı.
## B. Örnekler
3. Sınanmayan her cümleye en küçük örnek. Geçerli kullanım çalışır ve elle hesaplanmış sonucu verir; geçersiz kullanımın beklenen tanı kodu ve satırı vardır ve yanında ona en yakın geçerli ikizi durur. Beklenen değer cümleden çıkar, derleyici çıktısından KOPYALANMAZ.
4. Sayısal kurallarda bütün genişlikler ve işaretler (8/16/32/64), sınır değerleri; sonuç `-O0` ve `-O2`de aynı olmalı.
## C. Yerleşik işlevler
5. `belgeler/dil/yerlesik.md` içindeki HER işlev: imzası gerçekten bu mu, sıradan değer, boş/sıfır/en büyük girdi, belgede yazan hata dönüşü. Konakta koşulamayan (yalnız çekirdek) işlevler ayrı ve gerekçeli listede.
6. `belgeler/dil/panik.md`: her panik iletisini üreten bir program; ileti metni ve sıfır olmayan çıkış.
## D. Uyuşmazlıklar ve teslim
7. Beklenen ile gerçekleşen ayrılırsa: C129-NNN, en küçük kaynak, tanımın cümlesi, hangisinin düzelmesi gerektiğine dair görüş. Bekleyen listesine gerekçeyle yaz; onarılınca listeden düşmeyi kapı zorlasın.
8. Kapı `calistir_dilkural129` 90 saniyeden kısa (programları tek ikilide topla ya da derlemeyi paylaş); en az sekiz bozmayla kırmızıyı göster (yanlış beklenen değer, silinmiş cümle, atlanan dosya, sıfır örnek ...). "Sıfır örnek koştu" hata olmalı.
9. `codex129_ilerleme.md`, `codex129_bulgular.md` (en üstte üç cümle: kaç cümle, kaçı yeni sınandı, kaç uyuşmazlık). `calistir_dil_tanimi calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil.
Ek havuz: `belgeler/dil/gramer.md`deki her üretim kuralı için bir kabul ve bir ret örneği.
