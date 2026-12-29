# CODEX GÖREVİ 152 — Tam takımın en uzun kapıları kısalsın

**1.0 ölçütü: H5 ve H6** (gerçek makinede günlük kullanım; `belgeler/KEMGU_1.0_Hedefi.md`). Her birleştirme tam takım bekler; takım kısaldıkça düzeltmeler daha çabuk girer.

**Neden:** Takım 12 iş parçacıklı bir x86 makinede sekiz koşut işle 98 dakika sürdü. Kapıların toplam işi 473 dakika; en uzun 50 kapı bunun 277'si. O koşumda kullanıcı programı önbelleği kapalıydı; açılınca beş kapının toplamı 2.003 saniyeden 964 saniyeye indi. Kalan sürenin nereye gittiği bilinmiyor. Dalga 147 yalnız ELF önbelleğine baktı (`otomasyon/chatgpt/codex147_ilerleme.md`).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga152` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Bu makine ARM64: x86 konukları yazılım öykünmesiyle koşar, süreler tablodakinden uzundur. Mutlak süre değil, aşama payı ve sanal/duvar bekleme sayısı ölç.
**KAPSAM:** `tests/qemu/**`, `test/*.sh`, `tests/drivers/**`, `Makefile` (yalnız ilgili kapıların tarifi ve önkoşulu), `tools/kapi/**`, `tools/kosucu/**`, `docs/drivers/codex152*`, `otomasyon/chatgpt/**`, üretilen haritalar.
Dalga 151 aynı anda `tests/drivers/omur*`, `test/kullanici/` ve `TAHLIYELI` üzerinde: oralara dokunma.

## A. Ölç
1. En uzun 25 kapıyı aşamalara böl: derleme, imaj, açılış, sabit bekleme (`sleep`, sabit süreli `wait`), konuk işi, kapanış, konak denetimi. Sabit beklemeleri dosya ve satırıyla listele.
2. Aynı işi iki kez yapan kapıları bul: aynı imajın yeniden kurulması, aynı oturumun iki kapıda birebir koşması, art arda yinelenen açılış turları. Yineleme bir şey kanıtlıyorsa (ör. aralıklı kusur için on açılış) neyi kanıtladığını kayıttan bul.
## B. Kısalt
3. Sabit beklemeyi olay beklemeye çevir (istem, ekran imzası, QMP olayı). Zaman aşımı sınırı aynı kalsın.
4. Aynı girdiden kurulan imaj ve çekirdek ortak önbellekten gelsin; anahtar bütün girdileri kapsasın.
5. Birbirinden bağımsız turları, bellek tablosuna (`tools/kosucu/bellek.tsv`) doğru yansıtarak koşut koş.
6. **Kapsamı azaltma.** Tur, sınama ya da iddia çıkarma. Yinelenen iş gerçekten aynıysa önce iki kapının aynı kusuru yakaladığını sabotajla göster, sonra birleştir.
## C. Kanıt ve teslim
7. Her değişen kapı için eski kusur örneğiyle sabotaj: hâlâ kırmızı olmalı.
8. Kapı başına önce/sonra tablosu; kazanç yoksa değişikliği geri al ve yaz. Beklenen toplam kazancı dürüst söyle.
9. `codex152_ilerleme.md`; değişen kapılar + `calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler calistir_kapi_butcesi lint` yeşil (`git fetch` yapma).

## Süre tablosu (29.12, x86_64, KVM, koşut 8, önbellek kapalı)

| Kapı | Saniye | Çıkış |
|---|---:|---:|
| kurulum_komutlari | 668 | 1 |
| calistir_bm_x86_duzenle | 456 | 0 |
| calistir_bm_x86_boru | 451 | 1 |
| calistir_bm_x86_v1_kesinti | 444 | 0 |
| calistir_bm_x86_kabuk_tahliye | 443 | 0 |
| calistir_bm_x86_ekran_fare_bolum_usb | 427 | 0 |
| calistir_bm_x86_dosyalar_bolum_gezgin | 425 | 0 |
| calistir_bm_x86_cok_surec_arka | 401 | 0 |
| calistir_bm_x86_kabuk14_6 | 397 | 0 |
| calistir_bm_x86_kabuk14_1 | 390 | 0 |
| calistir_bm_x86_surec | 362 | 0 |
| calistir_bm_x86_cok_surec_cocuk_bolum_1 | 358 | 0 |
| calistir_bm_x86_v1_tam_bolum_1 | 357 | 0 |
| calistir_bm_x86_cok_surec_hesap | 356 | 0 |
| calistir_bm_x86_v1_tam_bolum_6 | 355 | 0 |
| calistir_bm_x86_cok_surec_cocuk_bolum_6 | 353 | 0 |
| calistir_bm_x86_klavye16 | 352 | 0 |
| calistir_bm_x86_dosyalar_bolum_gezgin_salt | 352 | 0 |
| calistir_bm_x86_kaynak_editor_bolum_1 | 344 | 0 |
| calistir_bm_x86_buyuk_elf | 344 | 0 |
| calistir_bm_x86_ramdisk | 335 | 0 |
| calistir_bm_x86_kaynak_cocuk_bolum_1 | 334 | 0 |
| calistir_bm_x86_kaynak_editor_bolum_6 | 333 | 0 |
| calistir_bm_x86_smp_surec_boru | 330 | 0 |
| calistir_bm_x86_kaynak_cocuk_bolum_6 | 327 | 0 |
| calistir_bm_x86_ekran_fare_bolum_ps2 | 319 | 1 |
| calistir_x86_usb_matris | 312 | 0 |
| calistir_bm_x86_arac16 | 303 | 0 |
| calistir_bm_x86_smp_surec_hesap | 299 | 0 |
| calistir_x86_surucu_seri | 297 | 2 |
| calistir_bm_x86_disk_hata | 292 | 0 |
| calistir_bm_x86_smp_bellek | 290 | 0 |
| calistir_bm_x86_girdi15 | 289 | 0 |
| calistir_bm_x86_usb_hub | 280 | 0 |
| calistir_bm_x86_donanim | 275 | 0 |
| calistir_bm_x86_smp_surec_kabuk14 | 271 | 0 |
| calistir_bm_x86_saglamlik | 270 | 0 |
| calistir_bm_x86_acilis_suresi | 269 | 0 |
| calistir_bm_x86_smp_surec_dosyalar | 269 | 0 |
| calistir_bm_x86_smp_tlb | 269 | 0 |
| calistir_bm_x86_kapat | 267 | 0 |
| calistir_bm_x86_belge15 | 266 | 1 |
| calistir_x86_erken_gop | 266 | 0 |
| calistir_bm_x86_log | 265 | 0 |
| calistir_x86_kabuk_gecmisi | 264 | 0 |
| calistir_bm_x86_program15 | 264 | 0 |
| calistir_x86_acilis_kaydi | 262 | 0 |
| calistir_kem_os_ayristirici | 262 | 0 |
| calistir_bm_x86_pci16 | 261 | 0 |
| calistir_x86_tani_imaji | 254 | 0 |
| calistir_x86_usb_cok_uc | 254 | 0 |
| calistir_x86_kalici_ev | 250 | 0 |
| calistir_bm_x86_smp_tik | 250 | 0 |
| calistir_x86_dsdt | 250 | 0 |
| calistir_x86_kok_guvenligi | 248 | 0 |
| calistir_bm_x86_smp_ap | 248 | 0 |
| calistir_x86_rtc_fat | 237 | 0 |
| calistir_bm_x86_tftp_teshis | 181 | 0 |
| calistir_bm_arm_es101 | 172 | 0 |
| calistir_bm_x86_ps2_irq | 168 | 0 |
