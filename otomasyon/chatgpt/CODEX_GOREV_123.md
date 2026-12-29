# CODEX GÖREVİ 123 — Hata iletileri: programcı ilk satırdan nedeni anlasın (yama önerisi)

**1.0 ölçütü: H2 (dil donar), H3 (derleyici doğruluğu), H8 (belgeler)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex123_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**KAYNAK:** Dalga 122 otuz programı ilk kez yazarken 39 satırda derleme hatası aldı; 18'inde tanı asıl nedeni göstermiyordu. Salt oku: `/home/msyrt/Desktop/kc122/docs/drivers/codex122_bulgular.md` ve `codex122_ilk_deneme.tsv`. Baş neden: modül yüklenemeyince (T040) ardından gelen T002/T007 yığını.
**BİÇİM:** depodaki `selfhost/`, `tohum/`, `stdlib/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md` DEĞİŞMEZ. Çıktı bağımsız **öneri**dir; Claude okuyup uygular. Denemeyi izlenmeyen kopyada yap: `build/oneri/T123_N/selfhost/` (içindeki `konak.kem` dâhil), IR'yi `build/codegen --llvm` ile üret, clang ile bağla (`make -n build/codegen`). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). KEMGU dizgi literalinde kaçış yoktur.
Her öneri `docs/drivers/codex123/` altında üç dosyadır: `T123_N.patch` (`git apply --check` tabanda geçer, en az satır), `T123_N_*.kem` örnekler, `T123_N.md` (en çok 25 satır: önce/sonra ileti, kök dosya:satır, denenen kaçış yolları, ölçüm).

**DALGA TABANI:** `codex/dalga123` dalının ilk commit'i (`h3/oneri118`). Birleştirme ve rebase YOK, **push ve PR YOK**: yalnız yerel commit (Claude alacak). G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ:** `MemAvailable` 10 GB altındaysa derleme başlatma. Derleyici kopyası aynı anda en çok bir tane, `make` en çok -j2, QEMU yok, tam takım yok. Üretilen her programı `systemd-run --user --scope -p MemoryMax=2G` ile koştur.
**KAPSAM:** `docs/drivers/codex123*`, `tools/derleme/tani123.py`, `belgeler/kitap/**`, `belgeler/dil/**` (yalnız tanı açıklaması), `test/tani_korpus123/**`, `tests/drivers/mk/123-*.mk`, `test/kapi_haritasi.d/123-*.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## Her öneri için zorunlu ölçüt
1. **Karar değişmez.** Ret edilen program ret, kabul edilen kabul kalır; hata KODU, satırı ve sütunu aynıdır. Yalnız iletinin metni, altındaki açıklama satırı ve (yalnız A maddesinde) ikincil tanının bastırılması değişebilir. `--checkdump` bütün izlenen `.kem` dosyalarında, A dışında, tabanla birebir aynıdır (karşılaştırma: `tools/derleme/tani123.py`).
2. Yeni derleyici kendini derler, ikinci kuşak IR birincisiyle aynıdır. Kabuk kaynağının `--check` süresi ve belleği %1'den fazla artmaz.
3. İleti Türkçe, en çok iki kısa tümce: ne oldu, ne yapmalı. Bilinen adı, tipi, dosyayı söyler; bilinmeyeni uydurmaz. Emin olunmayan öneri "olabilir" diye yazılmaz, hiç yazılmaz.

## A. Modül yüklenemeyince gelen yığın (en değerlisi)
1. T040 hangi dosyanın neden yüklenemediğini söylesin: dosya yok mu, ayrıştırılamadı mı (o dosyanın ilk hatasının satırı), döngü mü. Çok dosyalı ve iç içe `kullan` ile sına.
2. Yüklenemeyen modülden `kullan m::*` ya da `kullan m::ad` ile gelebilecek adların T002/T007/T031'i bastırılsın ya da tek satırda toplansın. ŞART: program yine ret; T040 HER ZAMAN basılır; yüklenen modüller ve yereldeki gerçek yazım hatası bastırılmaz (nitelikli `m::ad` yalnız `m` yüklenemediyse). En az on karışık örnek: iki modülden biri bozuk, aynı ad yerelde tanımlı, yazım hatası da var.
## B. Tek tek iletiler
3. P319 (`Dizi<metin>=` boşluğu), L013 (hangi karakter, UTF-8 dizisi tek tanı olarak mı?), P046 (ayrılmış sözcük), P010 (`Halka<T> { }`), P051 (`genel` sonrası), P220 (kol koşulu), T007 (alıcının özellik sınırı), T031. L013'ün baytlara bölünmesi tanı SAYISINI değiştirir; onu ayrı öneri yap ve farkı listele.
4. T002'de yakın ad önerisi: yalnız aynı kapsamda tek bir ad 1 düzenleme uzaklığındaysa ve ad en az 4 karakterse "`x` mi demek istediniz?" satırı. Türkçe harf farkı (ı/i, ş/s, ğ/g, ü/u, ö/o, ç/c) sıfır uzaklık sayılsın. Yanlış öneri oranını, korpustaki doğru adları bozarak ölç. Maliyet yalnız hata yolunda olmalı.
5. T001'de beklenen ve bulunan tipi söyle (derleyicinin bildiği yerde; "?" hiçbir zaman basılmaz). Kapsamı ölç: korpustaki T001'lerin yüzde kaçında iki tip de biliniyor?
## C. Ölçüm ve belge
6. Otuz programın ilk denemelerindeki 39 satırı yeniden üret (`test/tani_korpus123/`), önce/sonra iletileri yan yana tablo yap. Kaçında ilk tanı artık asıl nedeni gösteriyor?
7. `belgeler/kitap` tanı bölümünü (varsa) yeni iletilerle değil, bugünkü davranışla doğru tut; yeni metinleri `T123_N.md`ye yaz.
## D. Birleşik deneme
8. Bütün önerileri tek kopyada üst üste uygula, ölçütleri yeniden koştur. `docs/drivers/codex123/SIRA.md`: sıra, satır sayısı, risk. `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil. `docs/drivers/codex123_ilerleme.md`, `docs/drivers/codex123_bulgular.md` (en üstte üç cümle: kaç öneri hazır, en riskli hangisi, yapılamayan ve nedeni).
