# CODEX GÖREVİ 35 — Uzun dalga: uzun süreç belleği · yerel DNS/keep-alive · ext2 bağları · iş denetimi · masaüstü uygulamaları · zip · ARM

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve QEMU'nun yerel sanal ağı / 127.0.0.1 üzerinde koşar. Dış ağa (internet, gerçek
DNS sunucuları dahil) ÇIKILMAZ; ad çözümleme kâhini konakta 127.0.0.1'de koşan Python DNS sunucusudur (QEMU `guestfwd`).

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex35_bulgular.md`'ye **C35-xxx**, en küçük tekrar üretimi + C/self
çıktısı), derleyici fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`,
`test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.**

**Derleme belleği:** `calistir_derleme_olcum` tavanını YÜKSELTME.
**Çıplak işlev değerleri** artık doğru çağrılıyor (D-940: fat değerin env yuvasında işaret); `sinyal_kaydol`un ham
işaretçi deseni değişmedi. **`bölge_bu()`** (D-938) x86 sistem çağrısı vekilinde kullanılıyor; akışını bozma.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex35_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 31-34 ile aynı — doğru uygulandı, sürdür)
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex35_ilerleme.md` notu. Özelliği gerçekten ekle.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`,
  sonuç `## Ara tam takım N` başlığıyla. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Yeni komut eklediğinde kılavuz ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga35`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Uzun süreç belleği (LOOP G54 — sürücü tarafı)
1. x86 kabukta TEK uzun süreç sistem çağrısı başına büyüyor (~250 KB/tur; 30 FAT32 turu 5,2 → 12,6 MB; 1000 tur 256 MB
   konukta tükenir). Kök: sistem çağrısı tahsisleri `ks_adim`ın bölgesine gidiyor ve ön plan süreç döngüsü E4k tahliye
   noktası değil. Çözüm (ARM `afd_vekil` deseni): sistem çağrısı başına geçici bölge + kalıcı bağlamın (`KsvBaglam`) ham
   alanda tutulması. Ölçüm: omur kâhini tek süreçte 1000 FAT32 turu 256 MB konukta tamamlanır; 10 ısınma + 30 ölçüm
   turunda canlı heap büyümesi tur başına ≤ 4 KB. Sabotaj: geçici bölgeyi kapat → kâhin kırmızı.
2. Aynı ölçüm ağ (TCP gönder/al) ve boru sistem çağrıları için; sınır ölçülerek seçilir, bulguya yazılır.

## B. Ağ (yalnız yerel)
3. DNS istemcisi + önbellek (TTL) ve `cozumle ad` komutu; kâhin konakta 127.0.0.1 Python DNS sunucusu (`guestfwd`).
4. `sunucu http` kalıcı bağlantı (keep-alive) ve `indir` ile aynı bağlantıdan çoklu URL; kâhin `curl --keepalive`.

## C. Dosya sistemi
5. ext2 sembolik bağlar: `bag -s hedef ad`, `okubag ad`, yol çözümünde izleme (döngü sınırı ELOOP); kâhin `debugfs`.
6. FAT32 uzun dosya adı Türkçe karakterlerle YAZMA (UTF-16 LFN, sağlama toplamı); kâhin Python FAT okuyucusu + `fsck.fat`.
7. Dosya izleme: `izle yol` olay kuyruğu (oluştur/yaz/sil/yeniden adlandır); kâhin bilinen işlem dizisi.

## D. Kabuk
8. İş denetimi: `isler`, `on N`, `arka N`, Ctrl-Z ile durdurma (Dalga 31 sinyalleri); kâhin seri konsol betiği.
9. Tab tamamlama (komut adları + dosya yolu, çoklu adayda liste); kâhin seri konsol.
10. `bul yol -ad desen -tur d|f -boyut +N` ve `sirala -k N -t ayırıcı`; kâhin GNU find/sort aynı ağaçta.

## E. Masaüstü (GOP)
11. Pencere boyutlandırma (köşeden sürükleme) ve tıklayınca en üste getirme; screendump kâhini.
12. Dosya yöneticisi penceresi: dizin listesi, çift tıkla aç (metin/resim), sil onayı.
13. Resim görüntüleyici penceresi (Dalga 34 GIF/JPEG/PNG); ölçekleme en yakın komşu; screendump kâhini.

## F. Uygulamalar
14. `zip`/`unzip`: depolama + deflate çözme (Dalga 28 inflate), CRC-32 doğrulama; kâhin Python `zipfile`.
15. Metin düzenleyicide geri al/yinele ve arama/değiştir.

## G. ARM
16. ARM'da A.1 ölçümü (uzun süreç belleği) paritesi.
17. ARM'da zip, `bul`, sembolik bağ ve DNS paritesi.

## H. Teslim
18. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
19. Sabotaj envanteri; iki ardışık tam takım; `codex35_ilerleme.md`, `codex35_bulgular.md`; draft PR.

## Ek havuz
1. DNS için AAAA kaydı ve ters çözümleme (yerel kâhin).
2. Masaüstünde sürükle-bırak ile dosya taşıma.
3. `zip` sıkıştırma (sabit Huffman yeterli).
4. İş denetiminde `bekle %N`.
5. Dosya izlemede özyinelemeli dizin izleme.
