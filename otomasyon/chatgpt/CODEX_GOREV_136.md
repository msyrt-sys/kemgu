# CODEX GÖREVİ 136 — Tanı iletileri: yeni öğrenen biri ne yapacağını anlasın (yama önerisi)

**1.0 ölçütü: H2 (dil), H8 (belge)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Bağımsız okur `belgeler/dil/tani.md`yi okudu: 234 kodun 219'unda ileti Türkçe karakter taşımıyor ("sozdizimi", "tuketilmedi"), yedi kod aynı `';' bekleniyor` iletisini veriyor, 15 kadar kod iki ilgisiz hatayı birleştiriyor, iletilerin çoğu çözümü söylemiyor. Dil Türkçe olduğunu iddia ediyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her madde bitince commit at.

**DOKUNMA:** izlenen `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md` dosyaları DEĞİŞMEZ. Derleyici değişikliği **yama önerisidir**: kopyayı izlenmeyen `build/oneri/` altında düzenle, orada derle ve sına, sonucu `docs/drivers/codex136/*.patch` olarak teslim et. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga136` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `docs/drivers/codex136*`, `tools/belge/*136*`, `test/tani136/**`, `tests/drivers/mk/136-tani.mk`, `test/kapi_haritasi.d/136-tani.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Envanter
1. `selfhost/codegen.kem`in ürettiği HER ileti metnini çıkar (kod, metin, üretildiği satırlar, kaç neden, örnek tetikleyen program). `tani.md` ile farkını yaz. Aynı kodun ilgisiz nedenlerini ve aynı iletiyi veren kodları listele.
2. İletilere bağımlı her yer: kapılar, altın çıktılar, LSP, editör, kitap, `#hata`/`ret` işaretleri, Python betikleri. Kod mu, metin mi eşleştiriyorlar?
## B. Kural
3. Her ileti en çok iki kısa cümle: ilkinde ne oldu (biliniyorsa ad ve tip içeride), ikincisinde ne yapılacak. Tam Türkçe harf. Kullanıcıya iç terim yok (KARMA, ρ, V1/V2, frame, payload, lvalue, bound, turbofish, callee, WCET, scope).
4. Terim sözlüğü (bir kavrama tek terim): başvuru (referans değil), işaretçi, kapanış (closure/lambda değil), seçenek ve seçenek verisi (varyant/payload), şerit (lane), işleç, içe aktarma, kapsam (scope/frame), yöntem, tip belirtimi (annotasyon), öğe, tek kullanımlık değer (lineer), taşıma, yığın, bağlam, hassasiyet. Dil tanımının kullandığı terimle çelişirse TANIMINKİ geçerli; farkı yaz.
5. **Kodlar değişmez ve bölünmez:** bir kodun iki ayrı nedeni varsa kod aynı kalır, her neden kendi iletisini alır (P018, P130–P132, P150, P200, P201, P210–P212, P260–P269, P350–P355, T028, T050, CP005 ve bulduğun ötekiler). Aynı iletiyi veren kodlar birleştirilmez; ileti hangi deyimin bitmediğini söyler.
## C. Yama
6. Yamaları gruplara böl: sözdizimi (P), tip (T, E, M), güvenlik (L, G, CP, CT, DRF, RT, BL), kalanlar. Her yama tek başına uygulanır, derlenir, kendini derleme sabit noktasını korur, tanı KODLARINI ve satır/sütunlarını hiçbir programda değiştirmez (bütün `.kem` ağacında önce/sonra karşılaştır; fark yalnız metinde).
7. KEMGU dizgisinde kaçış YOK (`\n`, `\"` düz karakterdir). Yeni ileti derleyicinin süresini ve belleğini ölçülebilir artırmamalı.
8. Altın çıktı ve belge değişikliklerini ayrı yama olarak ver.
## D. Kapı ve teslim
9. `calistir_tani136`: her ileti için Türkçe harf, uzunluk (en çok 160 harf), ikinci cümle, yasak terim ve sözlük denetimi; muafiyetler gerekçeli listede. Önerilen derleyicide yeşil, bugünkünde kırmızı olmalı; teslimde bugünkü derleyiciyle yalnız envanter denetimi bağlı olsun.
10. Yirmi iletinin önce/sonra örneğini, tetikleyen programla birlikte `codex136_ilerleme.md`nin başına koy. `codex136_bulgular.md`. En az sekiz sabotaj. `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil (`git fetch` yapma).
