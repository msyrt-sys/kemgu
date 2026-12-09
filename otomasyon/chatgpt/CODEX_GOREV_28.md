# CODEX GÖREVİ 28 — Uzun dalga: ext2 yazma · kabuk iş denetimi · arşiv/sıkıştırma · ağ hizmetleri · ARM paritesi · uygulamalar

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve 127.0.0.1 üzerinde koşar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex28_bulgular.md`'ye **C28-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`, `test/lex_korpus`),
`LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA** (Claude C26-011 bellek büyümesini araştırıyor).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex28_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 27 ile aynı)
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex28_ilerleme.md` notu. Özelliği gerçekten ekle.
- **Her 5 bölümde bir (5, 10, 15) ARA TAM TAKIM ZORUNLU; sonucu ilerleme notuna `## Ara tam takım N` başlığıyla yaz**
  (rc, kapı sayısı, duvar saati, kırmızılar). Dalga 27'de bu başlıklar yazılmadı — tekrarlama. Önce `build/*.??????`,
  `build/kemgu-py.*` sil.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- En sonda draft PR (`gh pr create --draft --base main`); auto-merge açma, ready yapma.

## A. ext2 yazma
1. ext2'de dosya oluşturma ve üzerine yazma (blok/inode bit eşlemleri, grup sayaçları). Kâhin: konakta `e2fsck -fn` temiz +
   `debugfs -R 'cat'` bayt eşitliği.
2. Dizin oluşturma/silme, dosya silme, yeniden adlandırma; tek ve çift dolaylı bloklu büyük dosya yazma (16 MiB, SHA-256).
3. Disk dolu ve inode tükenmesinde anlamlı hata; dosya sistemi `e2fsck` ile tutarlı kalır.

## B. Kabuk
4. İş denetimi: `isler`, `on <n>`, `arka <n>`; arka plan işinin bitiş bildirimi.
5. Sekme tamamlama: komut adları ve dosya yolları (göreli/mutlak, dizin sonu `/`), birden çok eşleşmede liste.
6. Betikte `için x içinde a b c { ... }` döngüsü ve `koşul` ifadeleri (`-f`, `-d`, `=`, `!=`, sayısal karşılaştırma).
7. Ortam değişkenleri: `dışa ad=değer`, alt süreçlere aktarım, `ortam` komutu.

## C. Arşiv ve sıkıştırma
8. `tar` okuma: `arsiv liste|ac dosya.tar` (ustar); kâhin konakta `tar -tvf` ve dosya baytları.
9. gzip/DEFLATE açma (sabit ve dinamik Huffman, saklı bloklar): `gzip_ac`; kâhin `python3 -c zlib`/`gzip` ile 1 MiB rastgele + metin, CRC32 doğrulama; bozuk girdide anlamlı hata.
10. `tar.gz` birleşimi ve `arsiv olustur` (sıkıştırmasız tar yazma); kâhin `tar -tvf`.

## D. Ağ hizmetleri (yalnız yerel)
11. Saat eşitleme: konakta Python NTP-benzeri yerel sunucu, `saat esitle`; sapma ve RTC güncellemesi.
12. `sunucu http` için dosya yükleme (PUT) ve dizine yazma; boy sınırı, eksik gövdede hata; `curl -T` kâhini.
13. `ag baglantilar`: açık TCP/UDP uçları tablosu (yerel/uzak, durum); QMP/pcap ile doğrulama.

## E. ARM paritesi
14. ARM'da ext2 okuma (Dalga 27 sürücüsü) ve sembolik bağlantılar.
15. ARM açılış süresi kapısı ve iyileştirmesi (profil + önce/sonra).

## F. Uygulamalar
16. `daha`: sayfalayıcı (ileri/geri sayfa, arama).
17. `tablo`: CSV görüntüleyici (sütun hizalama, sıralama).

## G. Teslim
18. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
19. Sabotaj envanteri; iki ardışık tam takım; `codex28_ilerleme.md`, `codex28_bulgular.md`; draft PR.

## Ek havuz
1. `gzip` sıkıştırma (sabit Huffman yeterli); kâhin `gunzip -t`.
2. Kabuk geçmişinde arama (Ctrl+R).
3. ext2 üzerinde `fsck` (salt okuma) bulguları `e2fsck -fn` ile aynı.
4. ARM'da `top` ve `ag istatistik` paritesi.
5. C27-003/C27-005: çıplak metal çalışma zamanında eksik semboller (`kdl_metin_kirp_r`; kullanıcı ELF'inde `kdl_metin_kes`). Tanımları `runtime/mimari/**` altındaki .kem çalışma zamanına (ör. `kem_gc_yurut.kem`'deki `kdl_metin_kes_r` deseni) ekle, Dalga 27'deki elle kırpma/dilimleme dolanmalarını `metin_kirp`/`metin_kes`e geri çevir; iki derleyicide aynı sonuç.
