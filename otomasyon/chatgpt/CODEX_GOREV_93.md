# CODEX GÖREVİ 93 — Sekiz saatlik kabul koşuları ve açılış bütçesi (QEMU)

**1.0 ölçütü: H4, H5 ve H6** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex93_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex93_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `origin/entegre/86-90` (86–92 içinde). Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`,
`test/moduller`, `test/altin`, `tools/altin/`, `tools/derleme/`, `tools/tohum/`, `belgeler/dil/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`,
`CLAUDE.md`. Derleyici kusurunu DÜZELTME: **C93-xxx** kaydı.

**KAPSAM:** `drivers/**`, `runtime/mimari/**`, `runtime/kem_*` (yukarıdaki ikisi dışında), `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`,
`tests/drivers/**`, `tools/{yuk,kosucu,g6,codex,kapi}/**`, `docs/drivers/codex93_*`, `test/kapi_haritasi.d/**`, `test/olcum/**`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Uzun koşular (ilk iş: arka planda BAŞLAT, sonra öteki bölümleri yap)
1. Sekiz saatlik masaüstü oturumu (`masa89_8s`) ve sekiz saatlik hizmet yükü (`kabul87_kos.py --dakika 480`, QEMU) ayrı, sabit bir çekirdek kopyasıyla arka planda
   koşar. Çekirdek imajını ve betikleri koşu klasörüne KOPYALA: sonraki düzenlemelerin koşuyu bozmamalı. Oturumdan bağımsız başlat (`systemd-run --user`).
2. Sonuç eğilim kararıyla yazılır: çekirdek yığını, kullanıcı yığını, boş çerçeve, soket, FD için eğim ve güven aralığı; ilk saat ısınma. "Büyüme görülmedi" ile
   "ölçüm yetersiz" ayrı kararlardır. Kararı veren betik bilinen küçük sızıntılı (dakikada 64 bayt) yapay kayıtta KIRMIZI olmalı.
3. Koşu sırasında bir sayaç büyürse kökü bul: büyüyen bölgeyi ve tahsis yerini adıyla yaz, düzelt, kısa koşuyla kanıtla, uzun koşuyu yeniden başlat.
4. Aynı iki koşu 24 saat için G6'da tek komutla başlatılabilir olsun (komut, süre, beklenen seri satırlar, yarıda kesilince devam). G6'ya SEN bağlanma.
## B. Açılış bütçesi
5. Açılış tanısının maliyeti son ölçümde %7,6, hedef %5. Önce maliyeti kalem kalem ölç (yazma, FLUSH, biçimleme, bekleme), sonra en büyük kalemi düşür. Güç kesintisi
   güvencesi ZAYIFLATILMAZ: kesinti kâhinleri aynen yeşil. En az 20 eşli ölçüm, aynı çekirdek, sıralı değil dönüşümlü.
6. Soğuk açılıştan `KABUK_HAZIR`a ve `MASAUSTU HAZIR`a kadar evre evre süre tablosu; en uzun üç evreden gereksiz beklemeyi kaldır. Donanımın istediği bekleme kaynağıyla yazılır.
## C. Kaydırma ve büyük içerik
7. Dalga 89'da Page Up/Page Down p95'i 14 ms'den 22 ms'ye çıktı. Kökü bul, eski değere indir ya da ölçümle neden olamayacağını yaz.
8. 4 MiB belgenin açılması 0,9–1,3 s. İlk ekran 200 ms altında çizilsin; dizinleme sonra sürsün, arama ve sona gitme doğru sonucu versin.
## D. Küçük imaj
9. C92-001: `yardim` küçük USB imajında bulunmayan programları da listeliyor. Yardım yalnız imajda olanı göstersin; olmayan komut "bu imajda yok" desin.
## E. Teslim
10. `docs/drivers/codex93_ilerleme.md`, `docs/drivers/codex93_bulgular.md`; uzun koşuların kaydı ve kararı PR'da. Koşular teslimden önce biter; bitmediyse bekle ve o sırada ek havuzu yap.

## Ek havuz (yalnız 1–9 bittiyse)
1. Üç rastgele tohumla ikişer saatlik masaüstü oturumu daha. 2. ARM64 masaüstünde A.1'in iki saatlik eşi. 3. `yardim` metinlerinde kullanıcı kılavuzuyla ayrışan her satır.
