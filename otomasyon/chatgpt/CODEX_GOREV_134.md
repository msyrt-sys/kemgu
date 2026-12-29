# CODEX GÖREVİ 134 — Dil tanımının söylemediği davranışlar

**1.0 ölçütü: H2 (dil tanımı), H8 (belge)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Bağımsız bir okur dil tanımını ilk kez okuyup 45'e yakın soru sordu. Programları derleyicide koşturduk: derleyici her birinde tutarlı davranıyor, ama tanım davranışı yazmıyor. 1.0 tanımı, ikinci bir derleyiciyi yazacak kişiye yetmelidir.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga134` dalının ilk commit'i. Birleştirme ve rebase YOK, **push ve PR YOK**. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI; tam takım koşuyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM (bu dalgada izinli):** `belgeler/dil/**`, `belgeler/kitap/**`, `test/dilkural129/**`, `test/dilkural134/**`, `tools/belge/*134*` ve 129'un üretici tablosu, `docs/drivers/codex134*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Sorular
Girdi: `otomasyon/chatgpt/dalga134_sorular.md` (soru, program, bizim ölçtüğümüz çıktı). Bizim ölçümümüze güvenme, her programı yeniden koştur.
1. Her soru için önce tanımda, yerleşik tablosunda ve gramerde yanıt ara. Yanıt varsa "yazılı" de ve cümleyi göster; okurun neden bulamadığını bir satırla yaz (gerekirse çapraz bağ).
2. Yanıt yoksa davranışı üç yoldan ölç: optimizasyonsuz, `-O2`, sanitizer. Üçü aynıysa tanıma EN ÇOK iki kısa cümle ekle. Farklıysa cümle ekleme; derleyici bulgusu olarak yaz.
3. Davranış yazılınca kötü görünüyorsa (şaşırtıcı ya da güvensiz) tanıma YAZMA; "karar gerekir" listesine koy: davranış, seçenekler, öneri.
## B. Kendi sorularını sor
4. Aynı gözle tanımın her bölümünü tara: değerlendirme sırası (argüman, alan, dizi, atama hedefi, metot alıcısı, kısa devre), kopya/paylaşım (yapı, çeşit, dizi, metin, kapanış, `seçimlik`/`sonuç` yükü), ömür, sarma/panik, dönüşüm, gölgeleme, desen sırası, `için` sınırlarının ne zaman hesaplandığı, sabitlerin ne zaman hesaplandığı, küresel ilk değer sırası, panikte tamponlanmış çıktının ve açık dosyanın durumu. En az 40 ek soru; her biri program ve ölçümle.
5. Kitaptaki HER program parçası için: tanıma göre beklenen sonuç ile gerçek sonuç aynı mı? Kitabın tanımla çelişen cümlelerini düzelt (bilinen: 09-metin.md `==` hakkında yanıltıyor; yerleşik tablosu `bellek_al`/`bellek_kopyala`/`bellek_serbest` için "normal" diyor ama derleyici `güvensiz` istiyor).
## C. Kalıcılık
6. Eklenen her cümleye çalıştırılabilir örnek ve `cumle.tsv` kaydı. Sıra ve kopya cümleleri için yanlış yorumu yakalayan örnek (yalnız doğru yorumu geçiren).
7. Tek komutluk kapı `calistir_dilkural134`: bütün soruların programlarını koşar. Var olan `calistir_dilkural129` ile birleştirilebiliyorsa ayrı kapı açma.
## D. Teslim
8. `codex134_ilerleme.md`, `codex134_bulgular.md` (en üstte: kaç soru, kaçı yazılıydı, kaçı eklendi, kaç "karar gerekir", kaç derleyici bulgusu). En az sekiz sabotaj. `calistir_dilkural129 calistir_dil_tanimi calistir_kitap calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil (`git fetch` yapma). Tanım metni sade ve kısa kalmalı: toplam büyüme en çok %12.
