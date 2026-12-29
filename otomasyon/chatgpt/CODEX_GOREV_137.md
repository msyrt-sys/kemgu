# CODEX GÖREVİ 137 — Kılavuz: komut satırı bilmeyen birinin ilk günü

**1.0 ölçütü: H8 (belge), H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Bağımsız okur, komut satırı bilmeyen bir kullanıcı gözüyle kılavuzu okudu: ilk cümlede `make` ve "depo kökü" ile karşılaşıyor, USB'yi nasıl hazırlayacağını, dosyayı nereye kaydedeceğini, bilgisayarı masaüstünden nasıl kapatacağını bulamıyor; aynı konu dört yerde çelişiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga137` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek diske ya da USB'ye yazma.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `belgeler/KEMGU_OS_*.md`, `belgeler/kullanici/**`, `belgeler/KURULUM.md`, `README.md`nin kullanıcı bölümü, `boot/kilavuz.dat`, `boot/masa_yardim.dat` ve üreticileri, `tests/drivers/kilavuz137/**`, `tests/drivers/mk/137-kilavuz.mk`, `test/kapi_haritasi.d/137-kilavuz.tsv`, `docs/drivers/codex137*`, `otomasyon/chatgpt/**`, üretilen haritalar. Masaüstü kodu (`test/kullanici/masaustu.kem`) dalga 135'te; oraya DOKUNMA, eksik özelliği bulgu yaz.

## A. Çelişkiler (önce koddan ve QEMU'dan doğrusunu ölç)
1. `yaz` var olan dosyada: "HATA var ile durur" mu, "içeriğini değiştirir" mi? Masaüstünü kilitleme: Super+L mi, Ctrl+Alt+L mi? Dosyalar'da F7: çöpü açar mı, dizin mi oluşturur (kabuk uygulaması ile masaüstü uygulaması ayrı mı)? Klavye düzeni: Ctrl+Alt+Boşluk mu, Ctrl+Boşluk mu? Aynı türden bütün çelişkileri bul: her kısayol ve komut için tek kaynak tablo, belgeler ondan üretilsin.
## B. İki belge
2. Kullanıcı kılavuzu (en çok 25 sayfa, komut satırı bilmeyen için) ile başvuru (komutlar, seri hat, PXE, sanal makine, MAVLink, sınama alıştırmaları) ayrılsın. Kullanıcı kılavuzunda `make`, QEMU, ELF, UART gibi hiçbir terim açıklamasız geçmesin. Aynı liste iki yerde durmasın.
3. Kullanıcı kılavuzunun sırası: Başlarken (tek sayfa) · USB hazırlama ve açma · ilk açılış ve hesap (parola unutulursa) · internete bağlanma (Wi-Fi yoksa açıkça "yalnız kablolu") · dosyalarım nerede (`/ev` kalıcı, `/ram` silinir, USB nerede görünür, güvenle çıkarma) · altı uygulama, her biri bir sayfa · ses, ekran, klavye, saat · kapatma · sorun giderme (ekran dondu, internet yok, ses yok, dosya kaydedilmiyor, bilgisayar kapanmıyor, bir program yanıt vermiyor).
4. "Başlarken" her adımı QEMU'da baştan sona yürünmüş olsun; ekranda görünen yazıyla kılavuzdaki yazı birebir aynı.
## C. Eksik özellikler
5. Kılavuzu yazarken kullanıcının masaüstünden YAPAMADIĞI her şeyi ölç ve yaz: kaydederken klasör seçme, tarih ve saati elle düzeltme, menüden bilgisayarı kapatma, dosyada Ctrl+C/Ctrl+V, yanıt vermeyen programı tanıma. Her biri için bugünkü en kısa yol ve önerilen küçük değişiklik. Olmayan özelliği kılavuza var gibi yazma.
## D. Kapı ve teslim
6. `calistir_kilavuz137`: kullanıcı kılavuzundaki her kısayol, menü adı ve ileti kaynakta var mı; yasak terim denetimi; iki belgede aynı konunun iki kez anlatılmaması; "Başlarken" adımlarının QEMU koşumu (`test_dayaniklilik` değilse 5 dakikanın altında).
7. `codex137_ilerleme.md`, `codex137_bulgular.md` (en üstte üç cümle). En az sekiz sabotaj. Var olan kılavuz ve yardım kapıları, `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil (`git fetch` yapma).
