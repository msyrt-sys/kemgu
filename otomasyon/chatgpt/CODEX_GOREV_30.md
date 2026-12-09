# CODEX GÖREVİ 30 — Uzun dalga: ağ sunucuları · ISO9660/zip · USB ağ · sanal konsollar · kabuk dili · araçlar · ARM

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve QEMU'nun yerel sanal ağı / 127.0.0.1 üzerinde koşar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex30_bulgular.md`'ye **C30-xxx**, en küçük tekrar üretimi + C/self
çıktısı), derleyici fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`,
`test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA** (Claude C26-011'i araştırıyor).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex30_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 29 ile aynı)
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex30_ilerleme.md` notu. Özelliği gerçekten ekle.
- Her 5 bölümde bir (5, 10, 15, 20) ARA TAM TAKIM ZORUNLU; sonucu `## Ara tam takım N` başlığıyla yaz (rc, kapı sayısı,
  duvar saati, kırmızılar). Önce `build/*.??????`, `build/kemgu-py.*` sil.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- En sonda draft PR (`gh pr create --draft --base main`); auto-merge açma, ready yapma.

## A. Ağ sunucuları (iki QEMU konuğu arası, yerel)
1. DHCP sunucusu: bir konuk sunucu, diğeri istemci; kira tablosu, yenileme; kâhin pcap + konak `dnsmasq` ile çapraz
   doğrulama (konak dnsmasq yalnız QEMU soket ağına bağlı bir ad alanında, root gerektirmeyen biçimde; olmuyorsa Python eşi).
2. DNS sunucusu: A/AAAA kayıtları dosyadan; özyinelemesiz yanıt; kâhin konakta Python ile sorgu.
3. `sunucu http` için basit betik uçları (`/cgi/<betik>` kabuk betiği çıktısı); zaman aşımı ve çıktı sınırı.

## B. Arşiv ve dosya sistemleri
4. ISO9660 salt-okuma (Joliet/Rock Ridge olmadan, düzey 1-2): QEMU CD-ROM (AHCI/ATAPI ya da virtio-scsi), `bagla iso`;
   kâhin konakta `xorriso -as mkisofs` ile üretilen imaj + `xorriso -indev ... -find` listesi.
5. zip okuma: `arsiv ac dosya.zip` (saklı + deflate; Dalga 28 inflate'i yeniden kullan), CRC32; kâhin konakta `zip`/`unzip -l`.
6. FAT12/FAT16 desteği (disket ve küçük bölümler); kâhin konakta Python ile üretilen imaj + `fsck.fat` (varsa) ya da Python okuyucu.

## C. USB ve aygıtlar
7. USB ağ aygıtı (QEMU `usb-net`, CDC-ECM/RNDIS): DHCP ile adres, `ping`, `indir`.
8. Sanal konsollar: Alt+F1..F4 ile dört bağımsız kabuk; her birinin kendi geçmişi ve geri kaydırma tamponu; QMP klavye + ekran kâhini.

## D. Kabuk dili
9. Dizi değişkenleri (`d=(a b c)`, `${d[1]}`, `${#d[@]}`) ve `için x içinde ${d[@]}`.
10. `tuzak` (Ctrl+C/çıkış işleyicisi), işlev dönüş değeri (`dön N`) ve `$?`.
11. `oku` ile döngüde satır satır dosya işleme (`iken oku satir { ... } < dosya`).

## E. Araçlar
12. `ozet sha256|md5 dosya` ve `base64 kodla|coz`; kâhin konak `sha256sum`/`md5sum`/`base64`.
13. `takvim` (ay görünümü, RTC'den bugünü işaretle) ve `tarih` biçim seçenekleri; kâhin Python `calendar`.
14. `bul` için `-boyut`, `-yeni`, `-tip` süzgeçleri; kâhin konakta `find` aynı imaj ağacında (mtools/debugfs ile çıkarılmış).

## F. ARM
15. ARM'da IPv6 (Dalga 29) paritesi: ND, `ping6`, SLAAC.
16. ARM'da ses (virtio-sound ya da HDA) ve çizim API'si paritesi; olmuyorsa nedenini ölçerek yaz.

## G. Teslim
17. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
18. Sabotaj envanteri; iki ardışık tam takım; `codex30_ilerleme.md`, `codex30_bulgular.md`; draft PR.

## Ek havuz
1. HTTP sunucusu için `If-Modified-Since` ve 304.
2. ISO9660 Joliet uzun adları.
3. zip yazma (saklı + sabit Huffman).
4. Sanal konsollar arasında kopyala/yapıştır.
5. `tablo` (Dalga 28) için sütun toplamları ve süzgeç.
