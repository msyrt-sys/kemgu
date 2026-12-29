# CODEX GÖREVİ 132 — Kesirli sayı metni, rastgelelik ve JSON çekirdekte de çalışsın

**1.0 ölçütü: H1, H5, H6** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex132_bulgular.md`de "1.0 sonrası" başlığına yazılır.

**Neden:** Dalga 131 matrisi (`docs/drivers/codex131_matris.md`) çekirdekte ve kullanıcı ELF'inde bağlanamayan 277 hücre bıraktı. En çok program isteyen grup kesirli sayıların metne çevrilmesi ve okunması: JSON modülü ve hesap makinesi türü uygulamalar bu yüzden KEMGU-OS'ta kurulamıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga132` dalının ilk commit'i. Birleştirme ve rebase YOK, **push ve PR YOK**. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI; tam takım koşuyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `docs/drivers/codex132*`, `test/kesirli132/**`, `tests/qemu/*132.py`, `tools/kapi/*132*`, `tests/drivers/mk/132-kesirli.mk`, `test/kapi_haritasi.d/132-kesirli.tsv`, yeni `runtime/kem_kesirli.kem`, `runtime/kem_dizi_genis.kem` ve `runtime/mimari/**` (yalnız eksik işlev eklemek için), çekirdek birleştirme tarifleri (yalnız yeni dosyayı eklemek için), `test/hedef131/**` ve `tools/kapi/*131*` (yalnız beklenti güncellemesi), `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Sözleşme
1. Konaktaki C gövdelerini oku ve sözleşmeyi yaz (`docs/drivers/codex132/SOZLESME.md`): kesirli→metin (`kesirli_metin`, `ondalik_bicimle`, `yazdir_kesirli*`), metin→kesirli ve geçerlilik işlevleri. Hangi biçim, kaç basamak, yuvarlama, eksi sıfır, sonsuz, NaN, taşma, alt normal, `kesirli32`, boş ve bozuk girdi, yerel ayar etkisi. Belgeyle (`belgeler/dil/yerlesik.md`) ayrışan her satır bulgudur.
## B. Gövdeler
2. Aynı sonucu bit bit veren KEMGU gövdeleri. libc, 128 bit tür ve kayan nokta kısayolu yok; büyük tamsayı aritmetiği ya da bilinen kesin yöntem (yöntemin adını ve kaynağını yaz, kod kopyalama). Kesme işleyicisinde ve çekirdekte güvenli: gizli ayırma sınırlı ve belgeli.
3. x86_64 çekirdeğinde SSE durumu: kesirli işlem yapan yolun kesmede ya da görev değişiminde yazmaç bozup bozmadığını ölç; bozuyorsa onarma, bulgu yaz.
4. Diferansiyel: C ile en az 2 milyon rastgele bit deseni (`kesirli64`), `kesirli32` için en az 2 milyon, bütün üslerin sınırları, yarım durumlar, gidiş-dönüş; metin okumada en az 500 bin üretilmiş girdi, bozuklar dahil. ASan ile bir alt küme. Bir baytlık fark kusurdur.
5. Hız ve kod boyu: C ile ve önceki çekirdek imajıyla karşılaştır; 5 katından yavaşsa nedenini yaz ve bir tur iyileştir.
## C. Rastgelelik
6. `os_rastgele` çekirdekte: x86_64'te RDRAND/RDSEED varlığı CPUID ile, ARM64'te RNDR varlığı kimlik yazmacından denetlenir. Donanım yoksa SABİT ya da saat tabanlı değer VERME: panik iletisi ("donanım rastgelelik kaynağı yok") sözleşmesiyle uyumlu davran. Mevcut çekirdek rastgelelik kodunu ara ve onu kullan; ikinci bir kaynak yazma.
## D. Kullanım
7. `stdlib` JSON modülünü kullanan bir kullanıcı programı iki mimaride KEMGU-OS'ta koşsun: dosyadan oku, bir kesirli alanı değiştir, yaz; sonuç konaktaki programla ve Python `json` ile aynı. QEMU kapısı 90 saniyenin altında.
8. Hesap makinesi: kullanıcı ELF'i olarak dört işlem, parantez, kesirli; konaktaki aynı programla 200 ifade karşılaştır.
9. `calistir_hedef131` ve matris güncellensin: kapanan hücreler; kaç hücre kaldı.
## E. Teslim
10. `codex132_ilerleme.md`, `codex132_bulgular.md` (en üstte üç cümle: kaç hücre kapandı, kaç fark bulundu, kaçı açık). En az sekiz sabotaj, her birinin uygulandığını say. `calistir_kapi_kayit calistir_kapi_kapsam calistir_hedef131 calistir_belge_baglari lint` yeşil (`git fetch` yapma; `lint100` tabanı `origin/main`dir).
