# CODEX GÖREVİ 26 — Uzun dalga: başarım profili (gerçek kazanç) · gerçek donanım hazırlığı · ARM USB/ekran · uzun koşu kararlılığı · uygulamalar

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler yalnız
bu makinedeki QEMU sanal makinelerinde ve 127.0.0.1 üzerinde koşar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex26_bulgular.md`'ye **C26-xxx**), derleyici fikstürleri (`test/moduller`,
`test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`, `test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex26_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit (`SURUCU/ALTYAPI/KABUK(codex): Dalga 26 bölüm N — ...`) +
  `codex26_ilerleme.md` notu. **Özelliği gerçekten ekle**; kaynak değişikliği gerekiyorsa yap.
- **Her 5 bölümde bir ARA TAM TAKIM ZORUNLU ve ilerleme notuna sonucu yazılır** (Dalga 25'te atlandı, sonradan koşuldu —
  tekrarlama). Önce `build/*.??????` ve `build/kemgu-py.*` artıklarını sil.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç. Aralıklı kırmızıyı tek başına 3× koş.
- En sonda draft PR (`gh pr create --draft --base main`); auto-merge açma, ready yapma.

## A. Başarım — önce profil, sonra kazanç (Dalga 25'te TCP/FAT32/kabuk kazancı ölçülemedi)
1. Konuk içi örnekleme profili: zamanlayıcı kesmesinde RIP/PC örnekle, işlev adına eşle (ELF sembolleri), `profil` kabuk komutu ve konak tarafında rapor betiği. x86 ve ARM.
2. TCP 64 MiB aktarımının profili: zamanın nereye gittiğini tablo olarak yaz; en büyük kalemi iyileştir; önce/sonra 3× ölçüm, ≥%15 kazanç hedefi (tutmazsa nedenini yaz).
3. FAT32 64 MiB okuma ve kabuk `cp` için aynısı.

## B. Gerçek donanım hazırlığı (x86)
4. QEMU `q35` ve `pc` makine türlerinde, farklı CPU modelleriyle (`-cpu` birkaç seçenek) açılış matrisi.
5. `nec-usb-xhci` denetleyicisiyle USB klavye/depo matrisi (qemu-xhci'ye ek).
6. NVMe birden çok kuyruk çifti; kuyruk derinliği ölçümü.
7. ACPI kapatma ve yeniden başlatmanın q35 üzerinde QMP ile doğrulanması; `kapat` sonrası QEMU çıkış durumu.
8. Tanı imajı: açılışta donanım özetini (`donanim`, `pci`, `usb`, `acpi`) USB belleğe otomatik yazan kip; kılavuz.

## C. ARM
9. ARM'da USB (QEMU `virt` + `qemu-xhci`): klavye ve depolama.
10. ARM'da ekran (QEMU `ramfb` ya da virtio-gpu basit çerçeve tamponu) ve konsol.

## D. Uzun koşu kararlılığı
11. 1000 kez süreç başlat/bitir, 1000 dosya oluştur/sil, 1000 TCP bağlantı aç/kapa döngüleri: heap, çerçeve ve tablo sayıları sabit (sızıntı yok). x86 ve ARM.
12. 30 dakikalık karışık iş yükü (kabuk betiği) — çekirdek düşmez, sayaçlar raporlanır (kapı süre bütçesine sığacak kısaltılmış biçim + uzun biçim belge).

## E. Uygulamalar
13. `dosyalar`: iki panelli gezinme, kopyala/taşı/sil, onay.
14. `hesap`: ondalık ve parantezli ifade, geçmiş.
15. `saat`: alarm ve geri sayım.
16. `paket`: yerel HTTP deposundan kurulum (127.0.0.1), imza yerine SHA-256 listesi.

## F. Teslim
17. Kullanıcı kılavuzu ve donanım kılavuzu güncellemesi (her örnek bir kapıda koşulur).
18. Sabotaj envanteri; iki ardışık tam takım; `codex26_ilerleme.md`, `codex26_bulgular.md`; draft PR.

## Ek havuz
1. Kabuk: `geçmiş` komutu ve `!n` tekrar.
2. Ekran: yazı tipi ölçeği (2×) seçeneği.
3. Ağ: `ping` istatistik özeti (min/ort/maks).
4. ARM açılış süresi ölçümü kapısı.
