# CODEX GÖREVİ 149 — Kurucu yarıda kalsa da onarılabilsin

**1.0 ölçütü: H8** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dalga 143'ün kurucusu (`tools/surum/kur.sh`, `kemgu`, `qemu.sh`) düzgün yolda çalışıyor. Bağımsız inceleme ve Claude'un denemesi (29.12) şunları gösterdi; ilk dördü tekrarlandı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga149` dalının ilk commit'i (dalga 143'ün üstünde). Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Kullanıcının gerçek `~/.local` klasörüne kurma: her deneme `build/` altında geçici HOME ile.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `tools/surum/**`, `tests/surum143/**`, `tests/drivers/mk/143-surum.mk`, `belgeler/Kurulum_Paket.md`, `docs/drivers/codex149*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Yarıda kalan işlem
1. Kaldırma önce `kemgu` bağını siliyor. Sonra bir dosya silinemezse (ör. alt klasör salt okunur) kurulum ne kaldırılabiliyor ("Kurulum bulunamadı") ne de yeniden kurulabiliyor (`SHA256SUMS` yok). İstenen: sürüm klasörü önce tek adımda geçici ada taşınır, sonra silinir; kesilen kurulum, güncelleme ve kaldırmanın artığını bir sonraki çalıştırma temizler ya da tamamlar.
2. Bozuk paketle ilk kurulum boş hedef klasörü bırakıyor, sonra yapılan kaldırma da klasörü bırakıyor. Paket, klasör açılmadan önce doğrulansın.
3. İki ad değişikliği arasında kesilen ilk kurulum, yinelemede ikinci bir kopya kuruyor. Hazır ve doğru duran sürüm klasörü yeniden kopyalanmasın, etkinleştirmeden önce yeniden doğrulansın.
4. Eski sürüm klasöründe kullanıcının ek dosyası kalmışsa o sürüme dönüş ham "No such file" ile duruyor. Kullanıcının dosyası korunur, dönüş çalışır ya da ne yapılacağı söylenir.
## B. Aynı anda iki işlem
5. Biri kaldırırken öteki kurarsa bekleyen kurucu, silinmiş klasörün kilidini alıp "[Errno 2]" ile düşüyor. Kilit alındıktan sonra klasörün hâlâ aynı klasör olduğu doğrulansın, değilse baştan alınsın.
## C. Yollar ve ortam
6. Hedefin bağ olamayacağı kuralı `bag/alt/..` ile aşılıyor. `..` içeren hedef reddedilsin; üst klasör bağsa gerçek yol yazılsın.
7. `-` ile başlayan hedef adı, kullanıcının `PYTHONPATH`/`sitecustomize` ayarı, var olmayan hedefte `--kaldir`, UTF-8 olmayan özet listesi, `derle -o <klasör>`: hepsinde tek satırlık anlaşılır ileti, Python yığın izi yok.
8. `qemu.sh`: `sh qemu.sh`, `CDPATH`, simgesel bağ ve kök dizinden çağrı doğru klasöre geçer; fazla argüman reddedilir; QEMU ya da OVMF yoksa hangi paketin kurulacağı yazılır.
9. Eski sürümü yeni sürümün üstüne kurmak sessizce geçmesin: bir satır uyarı yaz.
## D. Kanıt ve teslim
10. Her madde önce eski kurucuda kırmızı, sonra yeşil. Kesinti denemesi her ad değişikliği ve silme adımında (yalnız birinde değil), her birinden sonra kaldır ve kur çalışıyor. `dash` ve `bash` ile.
11. Kılavuzda söz verilen her davranışın bir denemesi var; tablo.
12. `codex149_ilerleme.md`; `calistir_surum143 calistir_kitap calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
