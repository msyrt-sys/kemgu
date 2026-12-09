# CODEX GÖREVİ 29 — Uzun dalga: IPv6 · temel araçlar · ses · grafik · ext4 okuma · kabuk dili · ARM

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve 127.0.0.1 / QEMU'nun yerel sanal ağı üzerinde koşar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex29_bulgular.md`'ye **C29-xxx**, en küçük tekrar üretimi + C/self
çıktısı), derleyici fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`,
`test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA** (Claude C26-011'i araştırıyor).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex29_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 28 ile aynı)
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex29_ilerleme.md` notu. Özelliği gerçekten ekle.
- Her 5 bölümde bir (5, 10, 15, 20) ARA TAM TAKIM ZORUNLU; sonucu `## Ara tam takım N` başlığıyla yaz (rc, kapı sayısı,
  duvar saati, kırmızılar). Önce `build/*.??????`, `build/kemgu-py.*` sil.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- En sonda draft PR (`gh pr create --draft --base main`); auto-merge açma, ready yapma.

## A. IPv6 (yalnız QEMU yerel ağı)
1. IPv6 çerçeve ayrıştırma, bağlantı-yerel adres (EUI-64), ICMPv6 Neighbor Solicitation/Advertisement.
2. `ping6` (ICMPv6 Echo) konak tarafındaki yerel Python eşine; pcap + Scapy'siz kendi ayrıştırıcımızla kâhin.
3. SLAAC: yerel Router Advertisement ile küresel adres edinimi; `ag adres` iki ailede.
4. UDP/TCP üzerinde IPv6 (sözde başlık sağlaması); `indir` için `[::1]`-benzeri yerel adres biçimi.

## B. Temel araçlar (konak GNU araçları kâhin)
5. `sirala` (sort: -n, -r, -k), `tekil` (uniq: -c), `say` (wc: -l -w -c).
6. `bas` (head -n) ve `son` (tail -n, -f olmadan), `kes` (cut -d -f), `cevir` (tr basit kümeler).
7. `fark` (diff: birleşik çıktı, `diff -u` ile aynı hunk'lar), `ara` için `-n -i -v` seçenekleri.

## C. Ses
8. Intel HDA ya da AC97 (QEMU) sürücüsü: PCM çalma; kâhin QEMU `-audiodev wav` çıktısı + konakta Python ile örnek
   karşılaştırma (sinüs frekansı FFT tepe noktası).
9. `cal` komutu: WAV dosyası (FAT32/ext2) çalma; ses düzeyi; hatalı başlıkta anlamlı hata.

## D. Grafik
10. Çerçeve tamponu çizim API'si (çizgi, dikdörtgen, daire, metin) ve `ciz` örneği; kâhin QMP `screendump` piksel denetimi.
11. BMP görüntüleyici (`goster dosya.bmp`, 24/32 bit); kâhin konakta Python ile üretilen BMP ve screendump karşılaştırması.

## E. Dosya sistemleri
12. ext4 salt-okuma: extent ağacı (derinlik ≥1), 64-bit blok numaraları, `dir_index` olmadan dizin okuma; kâhin
    `mke2fs -t ext4 -d` + `debugfs`.
13. `df` ve `du`: FAT32, ext2/ext4 için boş/dolu blok; konakta `df`/`du` ile karşılaştırma (imaj üzerinden hesap).

## F. Kabuk dili
14. Yönlendirmeler: `>>`, `2>`, `2>&1`, `<`; alt kabuk `( ... )` ve `{ ... }` gruplama.
15. `eşleş`/`durum` deseni (`durum $x { a|b) ...; *) ...; }`), `oku` komutu (satır okuma), `kaynak dosya` (betiği içeri al).

## G. ARM
16. ARM'da ext2 yazma (Dalga 28 sürücüsü) ve gzip/tar paritesi.
17. ARM'da `top`, `ag istatistik` ve `ag baglantilar` paritesi.

## H. Teslim
18. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
19. Sabotaj envanteri; iki ardışık tam takım; `codex29_ilerleme.md`, `codex29_bulgular.md`; draft PR.

## Ek havuz
1. IPv6 DNS (AAAA) sorgusu yerel DNS eşine.
2. `ciz` ile basit fare izleme (USB fare, Dalga 25) — imleç çizimi.
3. ext4 `dir_index` (htree) dizin okuma.
4. `fark` için dizin karşılaştırma (`-r`).
5. Ses: kayıt (HDA girişi) ve `kaydet` komutu (QEMU wav kaynaklı giriş varsa).
