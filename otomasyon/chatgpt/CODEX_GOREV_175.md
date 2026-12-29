# CODEX GÖREVİ 175 — Standart kütüphanenin hızı

**1.0 ölçütü: H0** (hız, projenin üç kurucu ilkesinden biri).

**Neden:** Gemini incelemesi (`~/kemgu_benim/hiz_os/gemini30.md`, yalnız okunur; "tahmin"ler ölçülmemiştir) kütüphanede karesel ve gereksiz kopyalı işlevler buldu. Bu dalga 5, 6, 7, 8, 16, 17, 18, 19 numaralıları ve aynı sınıftan bulacaklarını alır. 12 (kripto) DIŞARIDA.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**İZİN (bu dalgaya özel):** `stdlib/**` düzenlenebilir, `stdlib/kripto/**` HARİÇ.
**DOKUNMA:** `src/`, `selfhost/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/dil/`, `test/kullanici/**`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga175` dalının ilk commit'i.
**KAPSAM:** `stdlib/**` (kripto hariç), `tests/hiz175/**`, `tests/drivers/mk/176-*.mk`, `docs/drivers/codex175*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/176-*.tsv`, üretilen haritalar.

Her madde: (1) bulgu güncel kodda doğru mu, (2) sayaçla ÖNCE ölç, (3) en dar onarım, (4) SONRA ölç, (5) davranış aynı (eski ve yeni sürüm rastgele ve sınır girdilerde aynı sonucu verir), (6) onarımı geri alınca kapı kırmızı. Kazancı ölçülemeyen değişikliği geri al ve öyle yaz.

- Genel imzalar ve belgelenmiş davranış (sıra, kararlılık, boş girdi, hata) DEĞİŞMEZ. İmza değişmeden çözülemeyen (ör. kuyruktan sabit sürede çıkarma) öneri olarak yazılır; küçük yeni işlev eklemek serbest, eskisi kalır.
- `metin` NUL ile biter ve `metin_bayt` her çağrıda baştan tarar; bayt dizisini bir kez al. Yeni tahsis eklerken döngü başına bölge büyümesini de ölç (10 kat girdi, tepe bellek).
- Yeni kaynak eski tohum derleyicisi tarafından da kabul edilmeli (`make` ile `calistir_codegen_bootstrap`).
- Kapı `calistir_hiz175`: N ve 4N girdide iş oranı (karesel olan kırmızı), süreden bağımsız sayaçla; 2 dakikadan kısa.
- Kapanış: `docs/drivers/codex175_bulgular.md` (işlev başına önce/sonra), `codex175_ilerleme.md`, envanter `docs/drivers/codex175_belgeler.tsv`. Yeşil: kütüphane kapıları (`calistir_stdlib*`), `calistir_hiz175 calistir_modul_cifti calistir_codegen_bootstrap calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
