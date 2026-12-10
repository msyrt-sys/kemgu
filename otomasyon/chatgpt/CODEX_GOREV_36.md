# CODEX GÖREVİ 36 — Masaüstü hedefi 1. adım: seri konsollu donanım döngüsü · ağdan açılış · donanım raporu · terminal · şifreleme temelleri

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef artık TEK bir
gerçek x86_64 UEFI masaüstü makinede kullanılabilir masaüstü. Makine henüz seçilmedi; ölçütler: anakartta gerçek RS-232
COM portu (16550, 0x3F8), Intel kablolu ağ (e1000e/igb), Intel HDA ses, SATA/NVMe, değiştirilebilir M.2 WiFi yuvası. Gerçek
makine Spark'a USB-RS232 adaptör + null-modem kabloyla bağlanacak; açılış günlüğü ve kabuk seri porttan okunup sürülecek,
imaj ağdan açılışla (PXE/UEFI HTTP) verilecek. Bu dalga o döngüyü KURAR ve QEMU'da (pty seri + yerel TFTP/HTTP) uçtan uca
kanıtlar; ayrıca terminal öykünücüsü ve sonraki adımın (SSH, TLS) şifreleme temelleri. Tüm testler yalnız bu makinedeki QEMU
sanal makinelerinde ve QEMU'nun yerel sanal ağı / 127.0.0.1 üzerinde koşar; dış ağa ÇIKILMAZ. **Gerçek seri aygıtlara
(`/dev/ttyUSB*`, `/dev/ttyS*`) ve gerçek ağ arayüzlerine DOKUNMA**: aynı kod yolunu QEMU `-chardev pty` (`/dev/pts/N`) ve
yerel TFTP/HTTP sunucularıyla sına; gerçek donanım denemesini kullanıcı yapar.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex36_bulgular.md`'ye **C36-xxx**, en küçük tekrar üretimi + C/self
çıktısı), derleyici fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`,
`test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, **konağın gerçek
diskleri ve USB aygıtları** (imajlar yalnız `build/` altındaki dosyalardır; `dd`/`/dev/sd*` YASAK).
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.**

**Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME (kabuk `--llvm` 280.000, `--check` 140.000 KiB).
**Önceki laptop denemesinin gerçek donanım düzeltmeleri** (USBLEGSUP devri, xHCI BAR boyu, Stopped 26/27 olayları, eş zamanlı uçta wMaxPacketSize=0,
GPT yedek başlığı, COM1 yoklaması) main'de; bunları gerileme saymadan değiştirme.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex36_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 31-35 ile aynı — doğru uygulandı, sürdür)
- Bölümler sırayla; her bölüm: kapılar + sabotaj + ayrı commit + `codex36_ilerleme.md` notu. Özelliği gerçekten ekle.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`,
  sonuç `## Ara tam takım N` başlığıyla. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + sabotaj; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Yeni komut eklediğinde kılavuz ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga36`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Seri konsollu donanım döngüsü
1. Seri konsol: çekirdek günlüğü ve etkileşimli kabuk COM1'de (16550, 115200 8N1 varsayılan; hız/port ESP yapılandırma
   dosyasından), ekran olsun olmasın. Erken açılış (EFI koçanı, ExitBootServices öncesi/sonrası adımlar) seri porta yazılır;
   panik iletisi ve son günlük seri porta dökülür. Seri portta satır düzenleme, Ctrl-C, ANSI çıktı (C bölümü öykünücüsüyle
   uyumlu). COM yoksa (karalama yazmacı denetimi, D-866) sessizce atlanır — gerileme olmamalı.
2. Konak tarafı sürücü `tools/donanim/seri_kosucu.py`: bir tty yolu (gerçek ya da pty) alır, ham kipte açar (termios; pyserial
   yoksa standart kütüphane), açılış işaretini bekler, komut gönderir, çıktıyı zaman damgalı günlüğe yazar. Mevcut QEMU
   kâhinlerinin seri konuşma katmanı bu sürücüye taşınabilir olmalı: en az 5 mevcut kâhin (kabuk, dosyalar, ağ, süreç, panik)
   `--hedef pty:/dev/pts/N` ile QEMU `-chardev pty`ye karşı geçer. Gerçek aygıt yolu yalnız bir parametredir; ONU AÇMA.
3. Ağdan açılış: UEFI PXE (TFTP) ve UEFI HTTP Boot ile EFI koçanı + çekirdek imajı; `make ag_acilis_imaj` dizinini üretir;
   `tools/donanim/ag_acilis_sunucu.py` yalnız 127.0.0.1/QEMU user ağına bağlanan TFTP+HTTP sunucusu (gerçek kullanımda
   kullanıcı arayüzü seçer). Kâhin: QEMU OVMF `-netdev user,tftp=...,bootfile=...` ile açılış → seri porttan kabuk; HTTP Boot
   kipinde aynısı. Açılış süresi ölçülüp günlüğe yazılır.
4. `donanim rapor` komutu: PCI aygıt listesi (seg:bus:dev.fn, vendor:device, sınıf/alt sınıf/prog-if, BAR'lar ve boyları,
   MSI/MSI-X, kesme hattı), USB ağacı (VID:PID, sınıf, arayüz, uç), ACPI tabloları (imza, boy, OEM), bellek haritası özeti, CPUID
   (marka, aile/model, çekirdek), GOP kipleri, SMBIOS (üretici, model, BIOS sürümü). Çıktı seri porta ve isteğe bağlı USB
   veri bölümüne `/donanim.txt`. Kablosuz/ses/depolama/ağ denetleyicileri SINIFLA adlandırılır (02/00 Ethernet + bilinen
   Intel kimlikleri hangi sürücüye düştüğüyle; 02/80 ve 0d kablosuz; 04/03 HDA; 01/06 AHCI; 01/08 NVMe) — sürücü yoksa
   "sürücü yok" satırı. Kâhin: QEMU `-device` listesinden beklenen kimlikler; iki derleyici aynı çıktı.
5. ACPI S5 kapatma ve yeniden başlatma (ACPI reset register, sonra 0xCF9, sonra klavye denetleyicisi): gerçek bir laptopta
   "korunan harita dışında" hatası alınmıştı (`_S5_`'in olduğu DSDT bölgesi eşlenmemiş). Bellek haritasındaki ACPI
   NVS/Reclaim bölgelerini erişilebilir kıl; QEMU OVMF'de `kapat` ve `yeniden` → beklenen QMP olayı. Uzaktan yeniden başlatma
   döngünün parçasıdır: `seri_kosucu` `yeniden` komutundan sonra yeni açılışı bekleyebilmeli.

## B. Kablolu ağ ve DHCP
6. Gerçek Intel NIC çeşitleri: e1000e (I217/I218/I219) ve igb (I210/I211) için PCI kimlik tablosu, PHY bağlantı durumu,
   bağlantı hızı/çift yönlülük raporu; QEMU `e1000e` ve `igb` aygıtlarıyla kâhin (DHCP + yerel HTTP). Desteklenmeyen Intel
   ağ (I225/I226 igc) ve Realtek raporda "sürücü yok" olarak adlandırılır.
7. DHCP sağlamlığı: kira yenileme, varsayılan ağ geçidi ve DNS sunucusunu DHCP'den alma (Dalga 35 DNS istemcisi bunu kullanır),
   bağlantı kopup gelince yeniden DHCP. Kâhin: QEMU user ağında bağlantı aç/kapa (QMP `set_link`).

## C. Terminal
8. VT100/ANSI terminal öykünücüsü (çekirdekten bağımsız modül): CSI imleç hareketi (CUP, CUU/CUD/CUF/CUB), silme (ED, EL),
   SGR renkleri (16 + 256 + 24 bit, kalın, ters), kaydırma bölgesi (DECSTBM), alternatif ekran (1049), imleç kaydet/yükle,
   sekme, UTF-8 (Türkçe karakterler, bölünmüş bayt dizileri), OSC başlık. Kâhin: konakta Python `pyte` varsa onunla aynı
   ızgara; yoksa elle yazılmış beklenen ızgaralar + `tmux capture-pane` ile karşılaştırma (yalnız yerel). Vim/less benzeri bir
   tam ekran kaydını (dosyaya kaydedilmiş bayt akışı) oynatıp ızgara karşılaştırması.
9. Terminal penceresi masaüstünde (Dalga 33 terminal penceresi) bu öykünücüyü kullanır; kabuk çıktısı ANSI renkli `ls` ile;
   kopyala/yapıştır (seçim + orta tık/klavye kısayolu); kaydırma geçmişi (en az 1000 satır).
10. Klavye: Türkçe Q düzeni (ğ, ü, ş, ı, İ, ö, ç, AltGr ile @ # { } [ ] \ | ~), Ctrl+harf → denetim baytları (Ctrl-C/D/Z/L),
    ok/Home/End/PgUp/PgDn/F1-F12 → standart kaçış dizileri. Hem PS/2 hem USB HID. Kâhin: QEMU `sendkey` + ızgara.

## D. Şifreleme temelleri (SSH ve TLS için)
`stdlib/kripto/` mevcut: `karma.kem` (SHA-256, HMAC dolgusu, BLAKE3), `sifre.kem` (ChaCha20, Poly1305, AEAD),
`rastgele.kem`, `anahtar.kem`; ayrıca `drivers/blok/pbkdf2.kem` + `drivers/uygulama/ozet` (SHA-256). AYNI algoritmayı ikinci
kez YAZMA — önce var olanı kullan ve doğrula. Bu dalga için istisna: `stdlib/kripto/` altına YALNIZ YENİ dosya ekleyebilirsin
(mevcut stdlib dosyalarını DEĞİŞTİRME; içlerinde kusur bulursan C36-xxx olarak en küçük tekrar üretimiyle yaz, kendi
kodunda dolanma YAPMA). Yeni dosyalar `make calistir_stdlib_check`ten geçmeli.
11. Var olanların resmi vektörlerle doğrulanması: SHA-256 (FIPS 180-4), ChaCha20 ve Poly1305 ve AEAD (RFC 8439 §2.x tüm
    vektörleri), HMAC-SHA-256 (RFC 4231) — çekirdek içinde iki derleyiciyle + konak Python `hashlib`/`hmac` kâhini rastgele
    girdilerle. Sapma = C36 bulgusu.
12. Yeni: SHA-512 + HMAC-SHA-512 (FIPS 180-4, RFC 4231), HKDF-SHA-256 (RFC 5869).
13. Yeni: X25519 (RFC 7748 vektörleri + 1.000 tur yineleme vektörü) ve Ed25519 imza/doğrulama (RFC 8032 vektörleri). Gizli
    anahtar yollarında `sabitsüre<T>` disiplini (derleyici destekliyor; desteklemediği şekil bulursan C36-xxx).
14. Rastgelelik: RDRAND/RDSEED varsa (CPUID) + zamanlayıcı titremesi karışımı → ChaCha20 tabanlı DRBG; `rastgele` aygıtı.
    QEMU'da RDRAND'ın olduğu/olmadığı iki kip; sağlık denetimi (tekrar eden çıktı reddi). Mevcut `stdlib/kripto/rastgele.kem`
    xorshift/xoshiro GÜVENLİ DEĞİLDİR — anahtar üretiminde kullanma.

## E. Gerçek donanım deneme paketi
15. `belgeler/Gercek_Donanim_Seri_Dongu.md`: kablolama (USB-RS232 adaptör + null-modem, 115200 8N1), BIOS ayarları (COM1
    etkin 3F8/IRQ4, isteğe bağlı BIOS seri yönlendirmesi, ağdan açılış, Secure Boot kapalı), Spark'ta sunucuyu hangi arayüzde
    başlatacağı (kullanıcı çalıştırır), `seri_kosucu` ile ilk açılış, `donanim rapor`, kapılarla aynı kâhinlerin gerçek hedefe
    karşı nasıl koşulacağı, dönüşte hangi günlüklerin getirileceği. Her komut bir kapıda QEMU karşılığıyla sınanmış olmalı.
16. QEMU'da gerçek hedefe yakın yapılandırma: 4 vCPU, 4 GiB, OVMF, e1000e, AHCI disk, HDA aygıtı (sürücü yok satırı için),
    USB klavye/fare, pty seri, ağdan açılış; açılış → seri kabuk → `donanim rapor` → `ag durum` → yerel HTTP indirme → `yeniden`
    → ikinci açılış, tek kapıda, iki derleyiciyle.

## F. ARM
17. ARM'da terminal öykünücüsü ve şifreleme modülü paritesi (aynı vektörler).

## G. Teslim
18. Kullanıcı kılavuzu: "Seri konsol", "Ağdan açılış", "Terminal", "Donanım raporu" bölümleri; her örnek bir kapıda.
19. Sabotaj envanteri; iki ardışık tam takım; `codex36_ilerleme.md`, `codex36_bulgular.md`; draft PR.

## Ek havuz
0. Android USB paylaşımı (RNDIS; QEMU `usb-net` ile kâhin) ve CDC-NCM (tanımlayıcı/NTB vektörleriyle birim testleri).
1. SSH aktarım katmanı başlangıcı: sürüm dizgisi, KEXINIT, curve25519-sha256 anahtar değişimi — konakta yalnız 127.0.0.1'de
   koşan `sshd` YOKSA Python ile yazılmış en küçük SSH sunucu kâhini (paramiko varsa onu kullan; yoksa bulguya yaz, durma).
2. Terminal öykünücüsünde fare kipleri (1000/1006) ve parantezli yapıştırma (2004).
3. Seri port üzerinden ZMODEM ya da basit bir dosya aktarımı (günlük/rapor dosyalarını konağa almak için).
