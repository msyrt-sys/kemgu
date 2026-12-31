# CODEX GÖREVİ 200 — İşletim sistemi hız haritası: süreç, çizge, bellek, kesme yolunda Linux'a karşı kalan farklar

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dosya (193, 197), ağ (196, 199) ve kitaplık (195, 198) yolları ölçülüp hızlandırılıyor. Kalan çekirdek yolları dalga 186'dan beri yeniden ölçülmedi: sistem çağrısı giriş çıkışı, süreç kurma ve bitirme, boru ve soket çifti, zamanlayıcı geçişi, sayfa hatası, bellek verme/geri alma, ekran çizimi (kompozit, yazı, kaydırma), açılış süresi. Hedef: her yol için Linux'a karşı oran; en pahalı beş yolda en az 2 kat kazanç ya da neden olamayacağının kanıtı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex186_bulgular.md`, `codex193_bulgular.md`, `codex197_bulgular.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kdl_dizi.inc`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `drivers/ag/**` ve ağ/soket dosyaları (dalga 199 orada), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, gerçek aygıtlar. Çekirdek bölge ve tampon ömrü kuralları ile sayfa izinleri değişmez; bunlarda kazanç görürsen yalnız bulgu yaz. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. İndirme ve gerçek ağ yok. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda bir QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga200` dalının ilk commit'i (taban `codex/dalga197`).
**KAPSAM:** `runtime/mimari/**` (yukarıdakiler dışında), masaüstü ve çizim kodu, `tests/cekirdek200/**`, `tests/hizos186/**`, `tests/drivers/mk/200-*.mk`, `docs/drivers/codex200*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/200-*.tsv`, üretilen haritalar.

1. Harita: yukarıdaki her yol için ARM64 (KVM) ve x86_64 (TCG komut sayısı) ölçümü, aynı işi yapan C programının Linux'taki süresi, oran. Aynı ölçüm iki kez koşar; yankı ve hazırlık ölçüm dışıdır. Tablo `docs/drivers/codex200_harita.tsv`.
2. En pahalı beş yol: komut dökümüyle neden, düzeltme, önce/sonra. Her iş ayrı commit; kazanmayan geri alınır.
3. Çizim: değişmeyen dikdörtgeni yeniden çizmeme, satır kopyasını geniş sözcükle yapma, yazı biçimi önbelleği. Ekran çıktısı piksel piksel aynı kalır; kanıtı ekran özeti karşılaştırmasıdır.
4. Açılış: istemciye kadar geçen sürenin payları; gereksiz bekleme ve yoklama. Gerçek donanım için konmuş beklemeleri kısaltma, listele.
5. Derleyiciden ya da çalışma zamanından gelen maliyetler için C200-NNN: en küçük program, üretilen komutlar, beklenen kazanç; yama önerisi `docs/drivers/codex200_yamalar/`.

Kapanış: `calistir_cekirdek200` (90 sn'den kısa; komut sayısı tavanları, davranış ve ekran eşliği, bozmalar), `docs/drivers/codex200_bulgular.md`, `otomasyon/chatgpt/codex200_ilerleme.md`, envanter `docs/drivers/codex200_belgeler.tsv`. Yeşil: `calistir_cekirdek200 calistir_onbellek197 calistir_hizos186 calistir_hiz176 calistir_kem_os_arm calistir_kem_os_arm_ag calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen yolun x86 kapıları (tek tek) (`git fetch` yapma).
