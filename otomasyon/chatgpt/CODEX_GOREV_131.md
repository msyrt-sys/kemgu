# CODEX GÖREVİ 131 — Yerleşik işlev × hedef: eksik çekirdek sembolü saniyeler içinde yakalansın

**1.0 ölçütü: H1 (tek derleyici), H5, H8** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex131_bulgular.md`de "1.0 sonrası" başlığına yazılır.

**Neden:** 28.12'de `stdlib/regex.kem` `metin_baytlari` kullanmaya başladı. Konakta her kapı yeşildi; ARM64 çekirdeği ancak bir QEMU kapısında `undefined symbol: kdl_metin_baytlari_r` ile bağlanamadı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga131` dalının ilk commit'i. Birleştirme ve rebase YOK, **push ve PR YOK**. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `docs/drivers/codex131*`, `test/hedef131/**`, `tools/kapi/*131*`, `tests/drivers/mk/131-hedef.mk`, `test/kapi_haritasi.d/131-hedef.tsv`, `runtime/kem_dizi_genis.kem` ve `runtime/mimari/**` (yalnız eksik işlev eklemek için), `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Matris
1. Derleyicinin çağırabildiği bütün çalışma zamanı işlevleri (`kdl_*`; `selfhost/codegen.kem`deki `declare` ve çağrılar) × hedefler: konak, ARM64 çekirdek, x86_64 çekirdek (BIOS ve UEFI), x86_64 kullanıcı ELF'i, ARM64 kullanıcı ELF'i. Her hücre: var / yok ve derleyici o hedefte reddediyor / yok ve bağlama hatası. Üçüncü tür kusurdur.
2. `belgeler/dil/yerlesik.md`deki her dil işlevi için aynı tablo, dil adıyla. Belgede "yalnız konak" yazan ile gerçek uyuşuyor mu?
## B. Hızlı kapı
3. `calistir_hedef131`: hiçbir imaj kurmadan ve QEMU'suz, çekirdeğe ya da kullanıcı ELF'ine giren bütün `.kem` kaynaklarının (hangi dosyaların girdiğini Makefile tariflerinden OKU, elle liste yazma) istediği sembollerin o hedefin çalışma zamanında tanımlı olduğunu denetler. Hedef: 60 saniyenin altında.
4. `stdlib/` ve `kütüphane/` modülleri de dahil: hangi modül çekirdekte kullanılabilir, hangisi değil; neden. Sonuç tablo olarak `docs/drivers/codex131_matris.md`.
5. Kapıyı kanıtla: 28.12 hatasını geri koy (`kdl_metin_baytlari_r`i çekirdek dosyasından çıkar) → kırmızı ve ileti sembolü, isteyen kaynağı, hedefi söylemeli. En az sekiz bozma daha: yeni dosya eklenmesi, tarif değişmesi, imza değişmesi, zayıf (`weak`) sembol, yalnız bir mimaride eksik ...
## C. Eksikler
6. "Bağlama hatası" hücrelerinden çekirdekte anlamlı olanları `kem_dizi_genis.kem`e ekle (konak davranışıyla aynı: boş girdi, sınır, bellek bitmesi). Anlamlı olmayanlar için derleyicinin anlaşılır ret vermesi gerekir: öneri yaması `docs/drivers/codex131/` altında.
7. Eklenen her işlev konakta diferansiyel sınanır (aynı girdi, C ve KEMGU sürümü; en az 5.000 rastgele + sınırlar; ASan).
## D. Teslim
8. `codex131_ilerleme.md`, `codex131_bulgular.md` (en üstte üç cümle: kaç işlev, kaç eksik, kaçı kapandı). `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil.
