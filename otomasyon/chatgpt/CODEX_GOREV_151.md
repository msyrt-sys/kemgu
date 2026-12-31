# CODEX GÖREVİ 151 — Uzun süre açık kalan programların bellek eğimi sıfır olsun

**1.0 ölçütü: H6** (masaüstü günlük kullanılabilir; `belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dosyalar penceresi her yenilemede yaklaşık 259 bayt büyüyor. Dalga 140 nedenini ölçtü (`docs/drivers/codex140_bulgular.md`): (1) `test/kullanici/dosyalar.kem` `ge_kes` adları `malloc` ile kopyalıyor ve hiç bırakmıyor, (2) pencere döngüsü `iken m.odak>=0` biçiminde olduğu için derleyici güvenli nokta koymuyor (`iken doğru` biçiminde koyuyor), (3) program `tests/qemu/surec_elf.py` `TAHLIYELI` kümesinde değil. LOOP'taki G245 öteki uzun ömürlü programları (`masaustu`, `tarayici`, `nc`, `terminal`, izleyici) aynı soruyla bekletiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, çekirdek kodu, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru bulursan C151-xxx yaz, dolanma. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga151` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `test/kullanici/*.kem`, `drivers/uygulama/**`, `tests/qemu/surec_elf.py` (yalnız `TAHLIYELI` ve gerekçesi), `tests/drivers/omur140/**`, yeni `tests/drivers/omur151/**` ve `tests/drivers/mk/151-omur.mk`, `docs/drivers/codex151*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Dosyalar
1. Bugünkü eğimi `omur140` ile yeniden ölç (iki mimari, pencereli yol). Düzeltmeden önce kırmızı olan ölçüm kapısı yaz.
2. `ge_kes` yerine bölge belleğinden kopyalayan `metin_kes`. Kopyanın kaynak tampondan bağımsız olduğunu sına: aynı tampona sonraki dizin okununca eski ad değişmemeli.
3. Pencere döngüsü ve panel döngüsü güvenli nokta alacak biçime gelsin; davranış aynı kalsın. Üretilen IR'de tahliye çağrısının varlığı sınansın.
4. Dosyalar tahliyeli derlensin. `güvensiz` blokta ham adrese çevrilen değerler (argüman tablosu, çizim bağlamı) güvenli noktayı aşmamalı: her birini tek tek listele ve neden aşmadığını yaz.
5. Kabul: ısınmadan sonra 6.000 yenilemede kullanıcı, çerçeve ve çekirdek eğimi 0 (sapma sınırını yaz), iki mimari. En uzun duraklama 8 ms altında ve ekranda görünür takılma yok.
## B. Ötekiler
6. Uzun süre açık kalan her programı listele: hangi olay, ne kadar sürer, bugünkü eğim. Ölçmeden değiştirme.
7. Eğimi sıfır olmayan her programda en küçük düzeltme. Eğimi zaten sıfır olanı tahliyeli yapma; gerekçesini tabloya yaz.
8. Karma oturum: masaüstünde Dosyalar, Terminal ve Tarayıcı açıkken 1 saatlik (sanal hızda daha kısa olabilir) iş; toplam bellek ilk 5 dakikadan sonra artmamalı.
## C. Kanıt ve teslim
9. Her düzeltmeyi tek tek geri al: ilgili ölçüm kırmızı olmalı.
10. Kısa kapı (3 dakikadan az) takıma, uzun kapı dayanıklılığa bağlanır; örnek `tests/drivers/mk/140-omur.mk` ve `144-tampon.mk`.
11. `codex151_ilerleme.md`, `docs/drivers/codex151_bulgular.md`. Kendi kapıların + `calistir_dosyalar_kahin` varsa o, `calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler calistir_kapi_butcesi lint` yeşil (`git fetch` yapma).
