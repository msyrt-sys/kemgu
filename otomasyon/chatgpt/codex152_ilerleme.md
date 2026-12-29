# Dalga 152 · Uzun kapılar

Yerel `codex/dalga152`, taban `50799fad`. Başlangıç 29.12.2026 05.50 TSİ.
Paylaşımlı ARM64 konakta x86_64 yazılım öykünmesi, bağımsız make çağrısı
başına bir iş, en çok iki QEMU. Hazır derleyici için yerel make
çağrılarında `-o selfhost/konak.kem` kullanıldı. Kurulum kapısı kendi
geçici klonunu boş build ve boş ev diziniyle kurar.

## A · Ölçüm

[Kaynak satırları, tekrar gerekçeleri ve ölçüm tablosu](../../docs/drivers/codex152_olcum.md).
İlk iki bağımsız soğuk çağrı aynı çekirdeği üretti. Kabuk14 ilk yarıda
iki ELF hazırlık çağrısı 592,93 sn sürdü. İkinci yarıda 44 isabetle
2,08 sn. İki yarının her birinde 5 açılış, 5 boşta gözlem ve 6.070
etkin saatli bekleme var. Kaynak-çocuk yarılarında toplam 10 açılış,
1.000 çocuk ve 2.010 CSV kaydı var.

### C152-001 · Konukta LLVM üretimi

`make -j1 -o selfhost/konak.kem calistir_bm_x86_boru` tabanda 202 sn
sonra çıkış 2 verdi. Dolu, zincir, yon, abi, betik, metin geçti.
Altıncı açılışta `/ev/bin/kemgu.elf --llvm /ev/veri/kat.kem > /ev/kat.ll`
için beklenen `KABUK_HAZIR` yerine `kemgu: kaynak okunamadi (sinir 1 MiB)`
geldi. `build/surec.k4XMQa/surec.fat` içindeki /VERI/kat.kem bağımsız
FAT okuyucusunda 91 bayt, SHA-256 değeri
`24c4fabfc5ac974b4473fe7e170f69b89f57bd708eb22dcf361d070bad04bea3`.

```kem
işlev kat(x: tam32) -> tam32 { ver x * 3 + 1; }
işlev main() -> tam32 { ver kat(14)-1; }
```

Bu, C147-001'in tekrarı. Dört vCPU'lu boru 157 sn, 5 açılış ve
6 senaryoyla geçti. Bu tarifte Dalga 54 çağrısı yok. Tek işlemcili
yolun sonraki aşamaları ölçülemedi. Derleyici ve kâhin beklentisi korundu.

USB imajından GPT'nin 133120–264191 sektörleri okununca da aynı dosya
çıktı. Konakta `build/codegen --llvm --mimari x86_64-none build/d152/kat.kem`
çıkış 0 ve main içeren 7.736 bayt IR üretti. Kök neden açık.

### Tabandaki diğer sonuçlar

* 25 kapıdan 22 geçti. 24 süreç kapısında 162 açılış, 6.027 sn toplam
  iş ölçüldü. Yuvarlanmış satırlarda açılış 1.539,1 sn, konuk 2.561,2 sn,
  gözlem 515,4 sn, imaj 82,8 sn. Hesap sıcak tekrarında 186 sn, 10/10.
* `kurulum_komutlari` temiz klonda derleme, 42, 21, LSP ve imajları
  geçti. Grafik ARM konuğunda Terminal 1 (72, 68) için 60 sn doldu.
  Çıkış 2. İki paket ve bir fiziksel USB adımını tarif bilerek atlıyor.
* `klavye16` PS/2 taşmasında (1600, 1600, 0, 0) verdi. Beklenti
  sıfırdan çok kayıp. Ölçüm kancasız tekrar da aynı savda çıkış 2.
* `make -j1 -o selfhost/konak.kem test_secili TABAN=50799fad`
  belge 9/9, türevler 65/65. `belge15_kahin.py:33` pencere
  görünürlüğü konak 35,918 sn, etkin 15,020 sn sonunda zaman aşımı,
  make 2. Bu taban davranışı Dalga 147 kaydında da var.
* `calistir_cekirdek_onbellek` tabanda 189 sn, çıkış 0.
  A ölçümleri 07.06'da tamamlandı. Ölçüm günlükleri `build/d152/a.*`,
  `sicak.*`, `secimA.log` ve `klavye.tekrar` altında.

## B · Kısaltma

* [x] Çekirdek önbelleği. Soğukta aynı anahtara gelen iki süreçten
  ikincisi kilit altında tekrar bakıyor. `flock` varsa ilk iki onaltılık
  haneye göre en çok 256 kilit var. Önek çakışması iki ayrı derlemeyi
  sıraya sokabilir. Sıcak isabette kilit yok. `flock` yoksa önceki
  atomik yayın ve tek istekli sınama sürüyor. Tam araç sürümleri,
  clang, ld.lld ve derleme betiği baytları, argüman sınırları da
  anahtara girdi. Eski kayıtlar ilk kez yeniden üretilecek.
* [x] 07.10 · `calistir_cekirdek_onbellek` 189 → 181 sn, çıkış 0.
  UEFI çift istekte bir üretim, bir isabet. ham.ll, k.ll, k.o ve k.elf
  bayt bayt aynı. Panik, ekran, kapalı önbellek ve geçersiz kılma
  sınamaları da geçti. Ayrı süreçlerde yalnız bu iki kilit çağrısını
  etkisizleştirince iki gerçek üretim oldu ve kapı çıkış 2 verdi.
  8 sn farkı tahmine katmadım. Asıl kazanım aynı anda soğuk başlayan
  iki işin ikinci derlemesini önlemek.
* [x] Kaynak-çocukta 201 bekleme aynı UART bildirimini kullanıyor.
  Her uyanışta önceki koşul yeniden sınanıyor. 15/5/15 sn sınırları,
  etkin saat, ilerleme ve bildirim yoksa 10 ms yoklama korunuyor.
  Boşta gözlem, tuş basma ve süreç çıkışı süreleri değiştirilmedi.
* [x] VARSAYIM · İmajı paylaşmak için güvenilir kapsam tek kâhin çağrısı.
  EFI, çekirdek ve sıralı program adlarıyla baytları bu çağrıda sabit.
  Farklı çağrı aynı yola yazsa da yeni kalıp kurulur. Her tura özel
  USB/NVMe/SATA dosyaları, OVMF değişkenleri, seri, soketler ve ölçüm
  dizini var. İlk ESP kurulumda, diğerleri kopyadan okunup fsck ile
  denetleniyor. Hiçbir oturum birleştirilmedi. İki işçi sınırı yalnız
  11 bağımsız tarifte etkin. `SUREC_TUR_ISCISI=1` ile tek işçi,
  make komut satırında `SUREC_ORTAK_IMAJ=0` ile eski imaj yolu seçilir.
* [x] Tek işçili imaj deneyi, üç kez beş tur. İlk uygulamada gerçek
  EFI ve ELF ile beş kurulum 6,12 / 3,71 / 4,15 sn, kalıptan beş tur
  2,79 / 2,12 / 2,29 sn. 45 dosyanın boyu ve SHA-256 özeti, her dizide
  baştan üretilmiş karşılığıyla aynı. Özet süresi bu ölçümün dışında.
* [x] `calistir_surec_turlari152` 5/5, 6,405 sn. Aynı yolda girdiler
  tek tek değiştirildi. İki işçi buluşmasında özel disklerin yazıları
  ayrık kaldı. Ayrı geçici modül kopyalarında sabit bağ, işçi hatasını
  yutma, son turu düşürme, açık bildirimi yok sayma ve sonraki ESP
  denetimlerini atlama ayrı ayrı unittest çıkış 1 verdi.
* [x] Bellek tablosunda 11 kapıya iki adet 256 MiB konuk yazıldı.
  `calistir_kapi_butcesi` ilk denetimde tabandaki iki fazla kaydı
  buldu. 59e608c0 ile üst hedeflere taşınan iki tampon144 kaydı
  çıkarıldı, x86 sürücü kabuğunda dördüncü iş de hesaba katıldı.
  Yeniden denetim 334 sınıflandırılmış hedef, 250 bellek kaydı,
  58 testten biri ShellCheck bulunmadığı için atlandı. Lint geçti.
* [x] 07.17 · `calistir_chatgpt_kopru` kart ve 322 test geçti.
  B için `python3 -B tools/kapi/kapi_secici.py --taban 50799fad`
  çıktısı `Seçim: test_tumu`. Paralel koşum kuralı gereği bu seçimi
  çalıştırmadım. İlgili kapıları doğrudan çağırdım.
