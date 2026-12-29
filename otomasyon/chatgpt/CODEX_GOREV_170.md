# CODEX GÖREVİ 170 — Makine hızına güvenen sınamalar

**1.0 ölçütü: H1.6** (bütün takımlar birlikte yeşil).

**Neden:** `calistir_bm_x86_smp_saglamlik` HP G6'da kırmızı oldu, Spark'ta yeşildi. Dört `hesap.elf uzun` süreci sınama boyunca çalışıyor varsayılıyordu; program sınırlı iş yapar (200 × 120 milyon adım) ve hızlı KVM konağında `sonlandir 1`den önce kendisi bitti. Claude o hedefi `hesap.elf uzun surekli` ile onardı (tabanda). Aynı varsayım başka sınamalarda da olabilir: yavaş konakta (TCG) ölçülüp hızlı konakta kırılan ya da tersi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". `docs/drivers/codex167_bulgular.md`yi oku.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/`, `test/kullanici/**`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Ürün kusuru bulursan yaz, düzeltmeyi `build/` altındaki kopyada doğrula. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga170` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `tests/drivers/mk/170-*.mk`, `docs/drivers/codex170*`, `docs/drivers/codex158_envanter.tsv` (yalnız `tools/sabotaj/denetle.py --yaz` ile), `tools/belge/tani_nedenleri.tsv`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/170-*.tsv`, üretilen haritalar.

1. Envanter: QEMU kâhinlerinde konuk işinin süresine dayanan her yeri çıkar. Sınıflar: (a) sınırlı iş sürerken yapılan denetim ("hâlâ çalışıyor" varsayımı), (b) sabit uyku sonrası denetim, (c) konak saatine göre üst sınır, (d) iki olayın sırasının hıza bağlı olması. Her satırda dosya, satır, varsayım, hızlı ve yavaş konakta ne olur.
2. (a) ve (d) için onarım: süreyi büyütme; işi sürekli yap, ya da bir olayı bekle (süreç durumu, sayaç, seri satırı). Var olan `bekle` yardımcısını kullan. `hesap.elf uzun` kullanan bütün sınamaları tek tek değerlendir: bitmesini bekleyenler olduğu gibi kalır.
3. (b) uykular: beklenen olay adlandırılabiliyorsa olay beklemeye çevir. "Bir şey OLMAMALI" denetimindeki uyku meşrudur; öyle işaretle ve gerekçesini yaz.
4. (c) sınırlar: neyi koruduğunu yaz. Başarım sınırıysa konuk işlemci süresi ya da sayaçla ölçülebiliyor mu bak; askıda kalma sınırıysa dokunma.
5. Hız deneyi: aynı kâhini iki farklı konuk hızında koşturan ucuz bir araç yaz (`-icount shift=N` ya da işlemci payı kısma; hangisi doğru varsayımı bozuyor, önce ölç). Onardığın her hedefi yavaş ve hızlı uçta geçir. KVM bu konakta x86 için yoktur; bunu sonuçlarda açıkça söyle.
6. QEMU'suz hızlı denetim: yeni eklenen kâhin sınırlı iş programını "hâlâ çalışıyor" varsayımıyla kullanırsa kırmızı olsun. Kural dar ve anlaşılır olsun, yanlış kırmızı vermesin; olumlu örnekler ekle.
7. Bozma: her onarım için eski varsayımı geri koyunca hız deneyi kırmızı olmalı.
8. Yan iş (C169-007): `tools/belge/tani_nedenleri.tsv` içine CP005 (lineer yük atılması), T014 (eksik desen yükü) ve G006 (sınırlı çağrı) nedenlerini ekle; ileti metnini derleyiciyi koşturup ölç, tahmin etme.
9. Yeni belge sayfası eklersen envanter satırını (`docs/drivers/codex170_belgeler.tsv`) da ekle. `codex170_ilerleme.md`, `docs/drivers/codex170_bulgular.md`. `calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` yeşil (`git fetch` yapma).
