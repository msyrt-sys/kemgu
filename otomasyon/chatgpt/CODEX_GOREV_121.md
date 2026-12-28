# CODEX GÖREVİ 121 — Üretilen kod ve derleyici daha hızlı, daha küçük: denenmiş yama önerileri

**1.0 ölçütü: H0 (başarım), H4 (bellek)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex121_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 150 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**BİÇİM:** depodaki `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md` DEĞİŞMEZ. Çıktı, dalga 118'deki gibi maddeye özel bağımsız **öneri**dir (örnek biçim: `git show codex/dalga118:docs/drivers/codex118/G299.md` ve `.patch`): `docs/drivers/codex121/<ad>.patch` + örnek programlar + en çok 30 satırlık `<ad>.md`. Denemeyi izlenmeyen `build/oneri/<ad>/` kopyasında yap; karşılaştırma betiği dalga 118'de hazır (`git show codex/dalga118:tools/derleme/oneri118.py`), kendi adınla kopyala. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').

**DALGA TABANI:** `codex/dalga121` dalının ilk commit'i. Teslimden önce `git merge entegre/113` ve `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ; Claude birkaç saat tam takım koşacak:** `MemAvailable` 10 GB altındaysa derleme BAŞLATMA. Derleyici kopyası aynı anda en çok bir tane, `make` en çok -j2, QEMU yok, tam takım yok. Üretilen programı `systemd-run --user --scope -p MemoryMax=2G` ile koştur. `perf` kapalı. Süre ölçümü: hızlı çekirdeğe `taskset`, dönüşümlü taban/yeni, en az 7 çift, kullanıcı süresinin en azı ve ortancası.

## Her öneri için zorunlu ölçüt
1. Kazanç ölçülür ve gerçek bir programda da görülür (yalnız mikro ölçüm yetmez); %5 altında kazanç öneri değildir, negatif sonuç da yazılır.
2. Program çıktısı, panik iletisi ve panik turu değişmez: sınır dışı, taşma, sıfır tur, tek öğe, büyüyen dizi, takma ad (aynı dizi iki adla) örnekleri ASan altında.
3. İki kuşak IR aynı; `test/**`, `stdlib`, `kütüphane` üzerinde `--check` birebir aynı.

## A. Vektörleşmeyen döngüler (LOOP G331; önceki adım D-1272: `gk_iken`, `gk_kapi`)
4. Sabit ya da ayrı üst sınırlı döngü (`iken i < 65536`, `iken i < n`), iki dizili döngü (`a[i] = b[i] + c[i]`), aynı diziye yazıp okuyan döngü, içinde küçük kullanıcı işlevi çağıran döngü. Her biri ayrı öneri. clang'ın neden vektörleştirmediğini `-Rpass-missed=loop-vectorize` ile göster. Takma ad denetimi çalışma zamanında mı, derleme zamanında mı; hangisi neden doğru?
## B. Birikim ve metin (LOOP G218)
5. `y.cikti = metin_birlestir(y.cikti, x)` (alanda, dizi gözünde, yakalanan adda) her adımda tam kopya: n ve 4n ölçümüyle karesel. Yerel değişkendeki var olan çözümü oku, alana genişlet; eski metni başka adın gördüğü durumda sonuç değişmemeli.
## C. Derleyicinin kendi belleği ve süresi
6. Dalga 119 ölçtü: birleştirilmiş çekirdekte bir gövdeyi ayrı modüle taşımak `--check` tepe belleğini 89,5 → 97,7 MB yapıyor (`docs/drivers/codex119_bulgular.md`, "--check bellek sınırı"). 8 MB'nin sahibini bul (belirteç dizisi, AST kopyası, tablo iki katına büyümesi), en küçük onarımı öner.
7. `--check` ve `--llvm`de en çok süre alan ilk on işlevi bul (deney kopyasına sayaç; `calistir_derleme_olcum` girdileri). İlk üçü için öneri. Üstel ve karesel davranış ara: iç içe dizi literali, iç içe çağrı, iç içe yapı literali, uzun `ve`/`veya` zinciri, 500 varyantlı çeşit, 1.000 alanlı yapı, 5.000 işlevli dosya; n, 2n, 4n ile (LOOP G154, G159). Tablo: biçim, üs.
## D. Üretilen IR'nin boyu
8. Aynı generic örneğin iki kez üretilmesi, hiç çağrılmayan işlev, kullanılmayan sabit metin: gerçek üç programda (kabuk, masaüstü, `test/ornekler`in en büyüğü) pay ölç; %3'ü geçen kalem için öneri.
## E. Teslim
9. Bütün öneriler tek kopyada üst üste: `docs/drivers/codex121/SIRA.md` (sıra, satır sayısı, kazanç, risk). `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil. `docs/drivers/codex121_ilerleme.md`, `docs/drivers/codex121_bulgular.md` (en üstte üç cümle); taslak PR.
