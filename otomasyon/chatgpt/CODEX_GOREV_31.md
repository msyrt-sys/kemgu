# CODEX GÖREVİ 31 — Uzun dalga: kullanıcılar ve izinler · disk araçları · PNG · RAID-1 · kabuk · uygulamalar · ARM

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve QEMU'nun yerel sanal ağı / 127.0.0.1 üzerinde koşar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex31_bulgular.md`'ye **C31-xxx**, en küçük tekrar üretimi + C/self
çıktısı), derleyici fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`,
`test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA** (Claude C26-011'i araştırıyor).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex31_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex31_ilerleme.md` notu. Özelliği gerçekten ekle.
- **ARA TAM TAKIM — ATLANAMAZ.** 5., 10. ve 15. bölümün commit'inden HEMEN SONRA, bir sonraki bölüme başlamadan önce
  `make -k -j10 --output-sync=target test_tumu_olcum` koş ve sonucu `## Ara tam takım N` başlığıyla `codex31_ilerleme.md`'ye
  yaz (rc, kapı sayısı, duvar saati, kırmızı kapıların adları ve kökleri). Kırmızıyı düzeltmeden sonraki bölüme geçme.
  Dalga 30'da bu ara takımların HİÇBİRİ koşulmadı ve Claude'un koştuğu takım 6 kırmızı gösterdi (yardım metni ayrışması,
  GOP konsol farkı). Önce `build/*.??????`, `build/kemgu-py.*` sil. Aynı anda birden fazla tam takım koşma (yük altında
  süre bütçeli kapılar sahte kırmızı verir).
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Yeni komut eklediğinde kılavuz ve yardım (`tools/codex/dalga27_yardim.py`) aynı commit'te güncellenir.
- En sonda draft PR (`gh pr create --draft --base main`); auto-merge açma, ready yapma.

## A. Kullanıcılar ve izinler
1. Kullanıcı veritabanı (`/sistem/kullanicilar`): ad, uid, gid, ev dizini, parola özeti (SHA-256 + tuz); `kullanici ekle/sil/listele`.
2. Giriş ekranı ve `giris`/`cikis`; yanlış parolada gecikme; süreçler uid/gid taşır.
3. ext2 üzerinde sahiplik ve kip denetimi (okuma/yazma/çalıştırma, uid/gid/diğer); `sahiplik`, `kip` komutları;
   kâhin `debugfs stat` ile uid/gid/mode; izinsiz erişimde anlamlı hata (EACCES).
4. `yonetici` (sudo benzeri): yalnız yönetici grubundaki kullanıcıya tek komut yükseltme; günlük kaydı.

## B. Disk araçları
5. `bolumle`: GPT bölüm tablosu oluşturma/listeleme (birincil + yedek başlık, CRC32); kâhin konakta `sgdisk -p` (varsa) ya da Python GPT okuyucu.
6. `bicimle fat32|ext2 <bölüm>`: dosya sistemi oluşturma; kâhin `fsck.fat -n` / `e2fsck -fn` temiz.
7. RAID-1 (iki virtio-blk ayna): yazma iki diske, bir disk çıkarılınca okuma sürer, yeniden eşitleme; kâhin iki imajın bayt eşitliği.

## C. Grafik ve dosya biçimleri
8. PNG çözücü (Dalga 28 inflate'i kullanarak; filtreler 0-4, RGB/RGBA, 8 bit); `goster dosya.png`; kâhin Python `zlib` ile
   üretilen PNG + screendump karşılaştırması; bozuk CRC'de anlamlı hata.
9. `resim kucult`/`resim kirp`: BMP/PNG çıktı; kâhin Python ile piksel karşılaştırması.

## D. Kabuk
10. Betik izleme kipi (`-x`), `hata_durdur` (ilk hatada çık), betik satır numaralı hata iletileri.
11. Zamanlanmış işler (`zamanla <dakika> <komut>`, liste/iptal); kâhin QMP ile RTC ilerletme ya da kısa aralıklı ölçüm.
12. Komut takma adlarında argüman, `geçmiş` için arama ve sayısal aralık (`!-3`).

## E. Uygulamalar
13. `duzenle`: bul/değiştir (tümü/onaylı), geri al/yinele çoklu adım.
14. Basit oyun (`yilan`): GOP çizimi, klavye, skor; kâhin QMP tuş dizisi + screendump.
15. `ton`: hoparlör/AC97 ile frekans ve süre; kâhin wav FFT.

## F. ARM
16. ARM'da Dalga 30 paritesi: sanal konsollar, ISO9660/zip, DHCP/DNS istemci-sunucu.
17. ARM'da kullanıcılar ve izinler (A bölümünün ortak kodla taşınması).

## G. Teslim
18. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
19. Sabotaj envanteri; iki ardışık tam takım; `codex31_ilerleme.md`, `codex31_bulgular.md`; draft PR.

## Ek havuz
1. Parola değiştirme (`parola`) ve hesap kilitleme (N başarısız girişte).
2. PNG için palet (renk tipi 3) ve 16 bit.
3. RAID-1 için arka planda yeniden eşitleme ilerleme göstergesi.
4. `yilan` için en yüksek skor dosyası (kullanıcı ev dizininde).
5. GPT bölümünü büyütme (`bolumle buyut`) + ext2 çevrimdışı büyütme.
