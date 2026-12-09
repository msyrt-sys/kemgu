# CODEX GÖREVİ 27 — Uzun dalga: ext2 okuma · kabuk dilinin olgunlaşması · çok istemcili ağ · ARM depolama · yardım sistemi · açılış

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve 127.0.0.1 üzerinde koşar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex27_bulgular.md`'ye **C27-xxx**), derleyici fikstürleri (`test/moduller`,
`test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`, `test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ. **`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA** (Claude bu dalga
boyunca C26-011 bellek büyümesini araştırıyor).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex27_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 26 ile aynı)
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex27_ilerleme.md` notu. Özelliği gerçekten ekle.
- Her 5 bölümde bir ARA TAM TAKIM ZORUNLU, sonucu ilerleme notuna yazılır (önce `build/*.??????`, `build/kemgu-py.*` sil).
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- En sonda draft PR (`gh pr create --draft --base main`); auto-merge açma, ready yapma.

## A. ext2 salt-okuma
1. ext2 süper blok, grup tanımlayıcıları, inode tablosu ve dizin girdileri okuma sürücüsü (`drivers/fs/ext2_*.kem`). Kâhin: konakta `mke2fs -d` (root gerekmez) ile üretilen imaj; `debugfs -R` ile karşılaştırma.
2. Dolaylı bloklar (tek/çift), büyük dosya (16 MiB) okuma, SHA-256.
3. VFS'e bağlama: `bagla ext2 <aygıt> /mnt/...`, `ls`/`cat` ext2 üzerinde; yazma girişimi anlamlı hata.

## B. Kabuk dili
4. Komut ikamesi `$(komut)` ve aritmetik `$((...))`.
5. İşlev tanımları betikte (`islev ad { ... }`), yerel değişkenler.
6. Burada-belge (`<<SON ... SON`) ve `&&`/`||` zincirleri.
7. `yardim <komut>`: her komut için kısa yardım; kılavuzdan üretilen tek kaynak (belge-kapı eşlemesi).

## C. Ağ
8. TCP sunucusu: aynı anda 32 yerel istemci (konak Python), adil hizmet, tablo boşalması.
9. UDP tabanlı basit sohbet uygulaması (iki konuk, QEMU soket ağı).
10. `ag istatistik`: arayüz başına paket/bayt/hata sayaçları; QMP ve pcap ile doğrulama.

## D. ARM depolama ve sürücüler
11. ARM'da virtio-blk yazma yolu ve FAT32 yazma (x86 ile parite).
12. ARM'da NVMe (QEMU `virt` + nvme) okuma.

## E. Açılış ve görünürlük
13. Açılış süresi: x86 self-host konuk kabuğa < 420 ms hedefi; profil (Dalga 26 profil aracıyla) + önce/sonra.
14. Açılış ekranı: aşama ilerleme çubuğu (ACPI, PCI, USB, diskler) ve hata durumunda kalıcı mesaj.

## F. Teslim
15. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
16. Sabotaj envanteri; iki ardışık tam takım; `codex27_ilerleme.md`, `codex27_bulgular.md`; draft PR.

## Ek havuz
1. `bul` için regex desteği (`stdlib/regex.kem` kullanılarak).
2. `duzenle`: satır numarası gösterme ve git (`:n`).
3. ext2 üzerinde sembolik bağlantıları izleme.
4. ARM'da `ping` ve `indir` paritesi.
