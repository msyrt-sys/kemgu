# CODEX GÖREVİ 178 — Kapı seçicide ölü harita satırları

**1.0 ölçütü: H8** (güvenilir sınama; gereksiz tam takım koşmadan doğru kapıları seçmek).

**Neden (G570, `LOOP.md` sonu):** `test/kapi_haritasi.d/*.tsv` satırlarında ilk tutan normal desen kazanır. Bu yüzden `belgeler/*`, `*.md`, `docs/drivers/*`, `tests/drivers/mk/*.mk`, `tests/qemu/rpi*` gibi genel desenler sonradan gelen onlarca özel satırı ölü bırakıyor; değişen dosyanın kendi kapısı seçilmiyor. Tam takım etkilenmiyor, tekil seçim ve `tools/kabul/durum.py` bayatlık hesabı etkileniyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `drivers/`, `tohum/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, QEMU, tam ve geniş takım yok.
**DALGA TABANI:** `codex/dalga178` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `test/kapi_haritasi*`, `test/kapi_haritasi.d/**`, `tools/kapi/**`, `tools/kabul/durum.py` (yalnız eşleşme işlevi), `tests/kapi178/**`, `tests/drivers/mk/178-*.mk`, `docs/drivers/codex178*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, üretilen haritalar.

1. Eşleşmeyi uygulayan BÜTÜN yerleri bul (seçici, `durum.py`, üretici, denetim, CI betikleri); kural tek işlevde toplansın, herkes onu kullansın.
2. Bugünkü durumu ölç: depodaki her dosya için seçilen kapılar tablosu (`build/` altında), ölü satır sayısı ve kaybolan kapılar.
3. Yeni kural öner ve ölç: en özgül desen kazanır (dosya adından bağımsız, sıra bağımsız) ya da tutan bütün desenlerin birleşimi. Seçim boyunu da ölç: ortalama ve en kötü dosyada seçilen kapı sayısı ile bütçedeki toplam süre. Güvenli yönde kal: yeni kural hiçbir dosyada bugün seçilen kapıyı KAYBETTİRMEZ (kaybettirdiği her durum listelenir ve gerekçelendirilir).
4. Ölü satır, aynı desenin iki dosyada bulunması ve olmayan kapıya bağ sert hata olsun. Şimdiki ölü satırlar canlansın ya da gereksizse kalksın.
5. `tests/kural`, `tools/sabotaj` gibi araçların haritaya bağımlılığı bozulmasın. Birim sınamalar ve en az dört bozma kırmızı.
6. Ayrıca: değişen dosyaların son 30 birleştirmedeki gerçek listeleriyle eski ve yeni seçimi karşılaştır; eskisinin kaçırdığı kapıları raporla (yalnız `git log`, yerel).

Kapanış: `calistir_kapi178` (60 sn'den kısa), `docs/drivers/codex178_bulgular.md`, `codex178_ilerleme.md`, envanter `docs/drivers/codex178_belgeler.tsv`. Yeşil: `calistir_kapi178 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_kabul155 calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_sabotaj158 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
