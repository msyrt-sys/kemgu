# Dalga 31 ilerlemesi

## 1. Kullanıcı veritabanı

- `kullanici ekle <ad> <uid> <gid> <ev>`, `kullanici sil <ad>` ve
  `kullanici listele` açılış diskindeki veri bölümünün
  `/sistem/kullanicilar` dosyasını kullanır. Parola ayrı klavye isteminden
  alınır. Liste yalnız ad, uid, gid ve ev dizinini gösterir.
- İki x86 QEMU turu kısa parola, geçersiz kimlik, aynı uid, iki farklı tuz,
  silme ve yeniden açılışta kalıcılığı doğruladı. Python `hashlib` diskten
  okunan özetin tuz ve parola baytlarından hesaplandığını doğruladı.
- Saf sürücü kapısı iki derleyicide UTF-8 ev dizini, bozuk kayıt ve
  geçersiz kimlikleri sınadı. Tuz karma girdisinden çıkarılınca birim
  kapısı rc=1, QEMU kapısı rc=2 verdi. İki QEMU turu da bağımsız
  özet karşılaştırmasında kaldı. Kaynak geri alındı.
- Ortak yol çözümü değiştikten sonra `calistir_kem_os_arm` rc=0.
- `calistir_chatgpt_kopru` dil kartı ve 192 testle geçti.

## 2. Giriş ve süreç kimliği

- Kullanıcı dosyası bulunan x86 oturumu giriş isteminde açılır.
  `giris` parolayı ayrı klavye isteminden okur. `cikis` ortamı, takma
  adları, konsol geçmişini ve panoyu sıfırlar. Süreçler uid ve gid
  taşıyan dosya bağlamını ebeveynlerinden alır.
- İki x86 QEMU turu oturum öncesi komut reddini, yanlış parola ile
  bilinmeyen hesabın eşit hata davranışını, çıkış sonrası kilidi ve
  alt sürece kimlik kalıtımını doğruladı. `calistir_u045_tavan`
  943 dosyada sıfır T045 verdi. Bölüm 1 QEMU kapısı yeniden geçti.
- Yarım saniyelik gecikme kaldırılınca iki tur sırasıyla 10,09 ve
  10,28 ms ölçtü. İki kâhin de 400 ms alt sınırını reddetti.
  Kaynak geri alındı.

## 3. Ext2 sahiplik ve erişim kipi

- `sahiplik <uid:gid> <yol>` ve `kip <000-777> <yol>` ext2 inode
  niteliklerini günceller. VFS yol çözümünde dizin geçişini ve dosya
  işlemlerinde sahip, grup ve diğer izinlerini denetler. Ret,
  kullanıcı sürecine `-13` (EACCES) olarak döner.
- İki x86 QEMU turunda sahip, grup ve diğer okuma izinleri, yazma
  reddi, dizin geçişi, yeni dosyanın sahibi ve bir ext2 ELF'inin
  çalıştırma biti ölçüldü. Konak `debugfs stat` uid/gid ve kipleri
  doğruladı. İki imaj da `e2fsck -fn` ile temiz çıktı.
- Kip maskesi denetimi kaldırılınca birim kapısı rc=1, iki QEMU
  turlarının birleşik kapısı rc=2 verdi. Kâhin korunan dosyayı okumayı
  yakaladı. Kaynak geri alındı ve kapılar yeniden geçti.
- ARM açılış kapısı geçti. `calistir_u045_tavan` 945 dosyada sıfır
  T045 saydı. Derleyici farkı C31-001 bulgular dosyasında.

## 4. Tek komutluk yönetici yükseltmesi

- Grup 0 üyesi, `yonetici` ile bir yerleşik yönetim komutunu yükseltir.
  Komutun gerçek hesap adı, uid, zamanı ve adı
  `/sistem/yonetici.log` dosyasına yazılır.
- İki x86 QEMU turunda normal kullanıcı reddi ve yönetici başarısı
  ile aynı satırdaki sonraki komutun normal uid ile çalıştığı görüldü.
  Başarısız yükseltilmiş çağrıdan sonra da uid geri döndü.
- Kâhin üç günlük satırını doğrudan FAT imajından okudu. Zaman
  damgası sıfıra sabitlenince iki tur da kırmızı oldu. Kaynak
  geri alındı. Kapı-yüzey haritası 1736 dosyada geçti.

## 5. GPT oluşturma ve listeleme

- `bolumle olustur` boş tablo alanlarına koruyucu MBR ve birincil
  ve yedek GPT kopyalarını yazar. Takılı dosya sistemli aygıtı,
  mevcut tabloyu ve çakışan bölümleri reddeder. `bolumle listele`
  iki kopyayı karşılaştırır.
- İki x86 QEMU turunda konak `sgdisk -p -v` ile bölüm aralıklarını,
  Python `zlib` ile iki başlık ve girdi tablosu CRC'sini doğruladı.
  Yedek başlığın diskteki CRC'si bozulunca listeleme hata verdi.
- Yazıcıda yedek başlık CRC'sinin bir biti terslenince saf sürücü
  kapısı rc=1, birleşik QEMU kapısı rc=2 verdi. Python kâhini
  iki diskte de hatalı CRC'yi yakaladı. Geri alma sonrası kapılar geçti.

## Ara tam takım 5

- Kaynak commit'i `03b89b0c`. `make -k -j10 --output-sync=target
  test_tumu_olcum` rc=0 verdi. **241 kapı, 19 dk 03 sn.**
- Kırmızı kapı, süre bütçesi aşımı veya yeni geçici dizin yok.
  Korpus içi koşullu atlamalar günlüğe yazıldı. ASan 134 geçti,
  49 kapsam atlaması bildirdi. Bare-metal yapı paritesi 42/42 geçti.
- Otomatik komut denetimi toplu silmeyi reddetti. İstenen 41
  geçici yol koşumdan önce `build` dışına taşındı.
  Ham ölçüm `build/d31-ara5.log` ve `build/d31-ara5.sonuc` içinde.

## 6. FAT32 ve ext2 biçimleme

- `bicimle fat32|ext2 <bolum>` veri bölümü içinde imzayı son
  aşamada yazar. ESP ve bağlı bölümler reddedilir. Ext2 biçimleyici
  4 KiB bloklu, en çok 128 MiB'lık tek grup oluşturur.
- İki x86 QEMU turunda `fsck.fat -n` ve `e2fsck -fn` imajları
  önce boşken, sonra konuk her birine dosya yazdıktan sonra denetledi.
  Bölümün önündeki işaret baytları korundu.
- Ext2 boş blok sayacı bir artırılınca birim kapısı rc=1 döndü.
  `e2fsck` ilk turda sayaç tutarsızlığını yazdığı halde rc=0 verdi.
  Kâhin düzeltme tanısını da denetleyince aynı sabotaj iki QEMU
  turunda kırmızı oldu. Kaynak geri alındı ve kapılar yeniden geçti.

## 7. İki VirtIO blok aygıtında RAID-1

- `ayna kur` iki eş kapasiteli PCI VirtIO blok aygıtının
  ilkinden ikinciye kopya çıkarır. Sonraki yazımlar etkin üyelerin
  her ikisinde kalıcılaştırılır. `ayna esitle` geri takılan üyeyi
  güncel kopyadan yeniden kurar.
- İki x86 QEMU turunda `device_del` ve `DEVICE_DELETED` ile
  gerçek PCIe aygıt çıkarma doğrulandı. Kalan üye ile okuma ve
  yazma sürdü. `device_add` ve eşitleme sonunda iki disk imajı
  beklenen baytlarla eşleşti.
- İkinci üyeye yazım kaldırılınca birim kapısı rc=1, QEMU kapısı
  rc=2 döndü ve konak ikinci imajdaki farkı gördü. Kaynak geri
  alındı. Güçlendirilmiş çıkarma kâhini yeniden geçti.

## 8. PNG görüntüleyici

- `goster` 8 bit RGB ve RGBA PNG'yi Dalga 28 DEFLATE
  okuyucusuyla açar. Beş satır süzgecini, parçalı IDAT'ı, yığın
  CRC'sini ve zlib Adler32 değerini işler.
- İki x86 QEMU turunda Python `zlib` ile üretilen PNG'lerin
  bütün GOP kareleri beklenen RGB ve alfa bileşimiyle eşleşti.
  Dalga 29 BMP piksel kapısı da iki derleyicide geçti.
- Yığın CRC denetimi kaldırılınca birim kapısı rc=1, QEMU kapısı
  rc=2 döndü. İki konuk da bozuk dosyayı çizim aşamasına aldı.
  Kaynak geri alındı ve kapılar yeniden geçti.

## 9. Görüntü küçültme ve kırpma

- `resim kucult` en yakın pikselle örnekler. `resim kirp` verilen
  dikdörtgeni kopyalar. Her iki işlem BMP ve PNG okur. PNG
  çıktısı alfayı saklar, BMP çıktısı siyah zeminle birleştirir.
- İki x86 QEMU turunda Python BMP ve PNG çıktılarının boyutlarını
  ve tüm piksellerini doğruladı. Büyük PNG yazımı dosya akışından
  geçti. Geçersiz dikdörtgen hedef dosya oluşturmadı.
- Kırpmanın yatay başlangıcı etkisiz bırakılınca birim kapısı
  rc=1, iki QEMU turunun birleşik kapısı rc=2 verdi. Bağımsız
  PNG okuyucusu yanlış pikselleri yakaladı. Kaynak geri alındı.

## 10. Betik izleme ve hata konumu

- `calistir -x` komutları fiziksel kaynak satırlarıyla yazar.
  `-e` ve betik içindeki `hata_durdur` ilk başarısız komutta
  durur. Kipler betik kapsamındadır. Ayraçlı satırda her
  komutun sonucu ayrı denetlenir.
- x86 C ve öz derleyici turları CRLF, yorum, boş satır,
  sözdizimi hatası ve tek satırdaki çoklu komut vakalarını
  geçti. Boru, dizi ve ARM kabuğu gerileme kapıları geçti.
- `hata_durdur` kipi açılmazsa iki QEMU turu da yasak
  devam satırını yakaladı (her tur rc=1). Kaynak geri alındı.

## Ara tam takım 10

- Kaynak commit'i `29752b27`. `make -k -j10 --output-sync=target
  test_tumu_olcum` rc=0 verdi. **240 kapı, 19 dk 00 sn.**
- Kırmızı kapı veya süre bütçesi aşımı yok. Koşum başında
  24 geçici yol `build` dışına taşındı. Ham ölçüm
  `build/d31-ara10.log`, `build/d31-ara10-zaman.tsv` ve
  `build/d31-ara10.sonuc` içinde.

## 11. Zamanlanmış işler

- `zamanla` bir işe numara ve monoton süre sonu atar.
  `listele` ve `iptal` oturumun iş kuyruğunu kullanır. İş,
  giriş bekleyen kabukta kaydedildiği dizinde bir kez yürütülür.
- İki x86 QEMU turunda konak saati 0,6 ve 3 saniyelik
  işleri ölçtü. Kâhin iptal, geçersiz süre, çalışma dizini
  ve son ortam değerinin dosyaya yazılmasını doğruladı.
- Süre sonu hemen dolmuş sayılınca her iki kâhin erken
  yürütmeyi yakaladı (rc=1). Kaynak geri alındı ve iki tur geçti.

## 12. Takma ad argümanları ve geçmiş araması

- Takma adlar `$1`–`$9` konumlarını ve `$#` sayısını açar.
  Yer tutucusuz takma adlar çağrı argümanlarını sona ekler.
- `gecmis ara` kaydı özgün sıra numarasıyla gösterir.
  `!-n` sondan sayar, seçilen komut geçmişte kendi metnini korur.
  C ve öz derleyici QEMU turları geçersiz sayıları da sınadı.
- Sondan seçim zorla son kayda kaydırılınca iki kâhin de
  `!-3` çıktısındaki yanlış komutu yakaladı (rc=1).
  Kaynak geri alındı ve iki tur yeniden geçti.

## 13. Düzenleyicide onaylı değiştirme ve çoklu geçmiş

- `Ctrl+H` ile bütün eşleşmeler tek adımda veya her eşleşme
  ayrı onaylanarak değiştirilebilir. Esc komut alanındaki
  `u N` ve `y N` mevcut 64 adımlık geçmişi kullanır.
- İki x86 QEMU turunda GOP kareleri arama imlecini, atlanan
  ve onaylanan sonuçları, iki adımlı geri alma/yinelemeyi ve
  iptali doğruladı. Bağımsız FAT okuyucusu kaydı doğruladı.
  Mevcut pano birim kapısı da geçti.
- H tuşu değiştirme yapacak şekilde bozulunca iki kâhin de
  ilk atlamadaki piksel farkını yakaladı (rc=1). Kaynak geri
  alındı ve iki tur yeniden geçti.

## 14. GOP yılan oyunu

- `yilan` x86 kullanıcı ELF'i olarak çalışır. Yön tuşları
  yılanı döndürür. Yem uzunluğu ve skoru artırır. Duvar veya
  gövde çarpması yeni bir oyun başlayana kadar hareketi durdurur.
- İki x86 QEMU turunda QMP klavyesi ve PPM kareleri ilk
  durum, ters dönüşün reddi, yem, yön değişimi, duvar çarpması
  ve yeniden başlamayı doğruladı. Birim kapısı gövdeye
  çarpmayı da sınadı.
- Skor artışı kaldırılınca birim kapısı ve iki GOP kâhini
  rc=1 döndü. Kaynak geri alındı ve kapılar yeniden geçti.

## 15. AC97 ses tonu

- `ton <Hz> <ms>` 48 kHz, 16 bit PCM üretir ve mevcut
  AC97 çıkış halkasını kullanır. Birim kapısı örnek sayısı,
  işaretli tepe değerleri ve geçersiz sınırları doğruladı.
- İki x86 QEMU turunda WAV FFT tepe değerleri iki frekansta
  750,00 ve 1599,61 Hz oldu. 250 ve 375 ms isteklerde etkin
  kayıt süreleri sırasıyla 243–247 ve 366–374 ms aralığında.
- Faz artışı ikiye katlanınca birim kapısı rc=1 döndü ve
  her iki WAV kâhini 750 Hz yerine 1500 Hz ölçtü (rc=1).
  Kaynak geri alındı ve kapılar yeniden geçti.

## Ara tam takım 15

- Kaynak commit'i `c7bf2747`. `make -k -j10 --output-sync=target
  test_tumu_olcum` rc=0 verdi. **240 kapı, 18 dk 56 sn.**
- Kırmızı kapı veya süre bütçesi aşımı yok. Koşum başında
  24 geçici yol `build` dışına taşındı. Ham ölçüm
  `build/d31-ara15.log`, `build/d31-ara15-zaman.tsv` ve
  `build/d31-ara15.sonuc` içinde.

## 16. ARM sanal konsol, ISO/ZIP ve DHCP/DNS paritesi

- PL011 üzerinden dört sanal konsol seçilir. Çalışma dizini,
  ortam, son durum ve RAMFB ekranı konsol başına saklanır.
  VirtIO üzerinde ISO9660/Joliet salt okunur bağlanır.
- İki ARM QEMU turunda kâhin RAMFB piksellerini, xorriso
  dosya çıktısını, Python ZIP CRC ve FAT baytlarını ölçtü.
  FAT üzerinde büyük harfli ZIP uzantısı ASCII katlamayla tanınır.
- Yerel UNIX dgram eşi DHCP OFFER/ACK ve istemci yenilemesi,
  DNS A/AAAA/NXDOMAIN ve istemci sorgusunu telden denetledi.
  DHCP sunucu cevabı kesilince iki tur OFFER beklerken kırmızı
  oldu (rc=1). Kaynak geri alındı ve iki tur yeniden geçti.
- x86 ATAPI ve ZIP yazma, ARM IPv6 ve önceki TCP/HTTP/kabuk
  gerileme kapıları geçti.

## 17. ARM kullanıcıları ve ext2 izinleri

- ARM ve x86 aynı hesap veritabanını, parola doğrulayıcıyı,
  denetim günlüğünü ve ext2 değişiklik izinlerini kullanır.
  PL011 parolayı yankılamaz. Oturum çıkışı sanal konsol
  karelerini, ortamı ve bekleyen işleri temizler.
- İki ARM QEMU turunda yanlış parola ve bilinmeyen hesap
  gecikmesi, kullanıcı yönetimi, yönetici yükseltmesi ve
  arka plan kabuk işinin uid/gid aktarımı doğrulandı.
  Kâhin yeni hesabın SHA-256 kaydını ve 18 denetim satırını
  FAT'tan okudu.
- ARM ext2 kapısı okuma, yazma, dizin geçişi ve betik
  çalıştırma için EACCES vakalarını sınadı. `debugfs stat`
  kalıcı kip ve sahipliği, `e2fsck -fn` dosya sistemini doğruladı.
- ARM işine zorla uid 0 verilince iki kâhin de yanlış
  `onplan` çıktısını yakaladı (rc=1). Kaynak geri alındı.
  Dört x86 hesap/izin gerileme kapısı da geçti.

## 18. Kullanıcı kılavuzu ve Dalga 31 takım kapısı

- Kılavuzdaki 18 Dalga 31 örnek bloğu, komutların tam
  satırlarını çalıştıran QEMU kâhinlerine bağlı. Kılavuz
  denetimi bütün dalgalarda 72 blok ve 68 kâhin buldu.
- `make -f tests/drivers/Makefile.drivers test_dalga31`
  15 x86, 2 ARM ve 10 birim kapısını iki derleyiciyle çalıştırır.
  QEMU yardım çıktısını ve kılavuz eşlemesini de denetler.
- Kılavuzun geçici kopyasındaki `nvme0` örneği `nvme99` oldu.
  Konak denetimi tam komut satırını kâhinde bulamadı (rc=1).

## 19. Sabotaj envanteri ve iki ardışık tam takım

- İlk 18 bölümün uygulanan sabotajları ve kırmızı sonuçları
  `belgeler/KEMGU_OS_Sabotaj_Envanteri.md` içinde.
  Envanterin geçici kopyasından 16. bölüm çıkarılınca sıra
  denetimi eksik satırı yakaladı.
- Görev başlangıcı `fff1914d` üzerinden değişen dosyaların
  tamamı Dalga 31 görev kapsamına uydu.
- İlk tam takım `affa9830` üzerinde **240 kapı, 19 dk 06 sn,
  rc=2** verdi. `calistir_kapi_yuzey` ve `calistir_kapi_secici`
  yeni ARM/x86 sürücü bağımlılıkları yüzünden eski üretilmiş
  eşlemeleri reddetti. İki harita yeniden üretildi ve iki
  kapı tek başına geçti. Ham rapor `build/d31-d19-tam1.log`.
- Düzeltilen `4e0a567a` üzerinde iki ardışık
  `make -k -j10 --output-sync=target test_tumu_olcum` koşumu
  geçti. Her birinde **240 kapı, rc=0**, kırmızı veya süre
  bütçesi aşımı yok. Duvar süreleri 18 dk 49 sn ve 18 dk 47 sn.
  Ham ölçümler `build/d31-d19-yesil1.log` ve
  `build/d31-d19-yesil2.log` ile ilgili TSV dosyalarında.
- `make -f tests/drivers/Makefile.drivers drivers_test` geçti.

## Ek 1. Parola değiştirme ve hesap kilidi

- `parola` eski parolayı doğrular, yeni parolanın tekrarını
  alır ve yeni tuzu ortak FAT veritabanına yazar. Beş hatadan
  sonra yalnız ilgili hesap 30 saniye kilitlenir. Denemeler
  açılışa ait monoton saatle izlenir.
- İki x86 ve iki ARM QEMU turunda yeni özet Python hashlib
  ile eşleşti. Parola istemleri gizli kaldı. Kilitli hesap
  doğru parolayla reddedilirken diğer hesap açıldı. x86
  kapısı süre sonunda doğru parolanın kabulünü de doğruladı.
- Eşik altıya çıkarılınca beş hatadan sonra giriş açıldı.
  C ve öz derleyici kâhinleri iki mimaride de kırmızı oldu.
  Kaynak geri alındı.

## Ek 2. PNG paleti ve 16 bit örnekler

- PNG renk tipi 3, 1/2/4/8 bit paketli indeks ve tRNS
  alfası kullanır. RGB, RGBA, gri ve gri-alfa 16 bit
  örnekleri destekler. Saydamlık anahtarı 16 bit örnekle
  eşleşir. GOP rengi ve alfa üst bayta indirgenir.
- Python zlib kâhini iki x86 QEMU turunda dört palet ve
  dört 16 bit renk tipini, beş filtreyi ve bozuk PLTE
  biçimlerini denetledi. Aynı üst baytlı iki piksel farklı
  saydamlıklarıyla karşılaştırıldı.
- Palet indeksi sıfıra sabitlenince iki GOP kâhini de
  ilk palet görüntüsünü reddetti (rc=1). Kaynak geri alındı.

## Ek 3. RAID-1 arka plan eşitlemesi

- `ayna esitle 0 arka` boş beklemede en çok 16 sektör
  kopyalayan adımlar başlatır. `ayna durum` hedefi, biten
  sektörleri ve toplamı gösterir. Hedef son adıma kadar
  etkin maskeye katılmaz.
- İki x86 QEMU turunda gerçek PCIe çıkarma ve takmadan
  sonra 4096 sektör eşitlendi. Konak daha önce kopyalanan
  sektörün yazımını iki imajda hemen gördü. İleri bir
  sektördeki yazım daha sonra kopyalandı. İki imaj sonunda
  bayt bayt eşleşti. Okuma tamponu üye başına yeniden kullanılır.
- Arka planda kopyalanmış sektörün ikinci yazımı kaldırılınca
  iki QEMU turu da hedefte eski veriyi gördü (rc=1).
  Kaynak geri alındı.

## Ek 4. Kullanıcı evinde yılan rekoru

- Yılan uygulaması en yüksek skoru `$HOME/.yilan-rekor`
  dosyasına yazar ve bir daha açıldığında okur. Yeni oyun
  sıfır skorla başlarken kayıtlı rekor ekranda kalır.
- İki x86 QEMU turunda FAT okuyucusu skoru Ada'nın evinde
  buldu. Bora'nın ekranı ayrı rekor gösterdi. Konuk yeniden
  açıldığında Ada'nın GOP karesinde rekor geri geldi.
- Dosyaya yazım yerine başarı kodu dönülünce iki FAT
  karşılaştırması da boş kaydı reddetti (rc=1). Kaynak geri alındı.

## Ek 5. GPT ve ext2 büyütme

- `bolumle buyut` boş komşu sektörleri bağlı olmayan veri bölümüne
  ekler. Yedek ve birincil başlıkları ve girdi tablosu CRC'lerini
  tazeler. Kısmi yazım hatasında önceki kopyaları geri yükler.
- `ext2_buyut` bağlı olmayan temiz ext2'yi mevcut tek grubun sınırına
  kadar büyütür. Yeni blokların bitlerini boşaltır, grup ve süper
  blok sayaçlarını yazar. Bu sınır 4 KiB bloklarda 128 MiB'dır.
- Her iki x86 QEMU turu 32.768 sektörü 65.536'ya, 4.096 ext2
  bloğunu 8.192'ye çıkardı. Python ve `sgdisk` her iki GPT'yi,
  komşu bölümü ve GUID'leri denetledi. `e2fsck -fn` temiz geçti.
  `debugfs` eski ve yeni dosya baytlarını okudu. Bağlı bölüm,
  çakışma ve aynı boyut istekleri reddedildi.
- Grup boş blok sayacı bir artırılınca `e2fsck -fn` iki turda
  da 7.925 kayıtlı bloğa karşı 7.924 blok saydı (rc=1).
  Kaynak geri alındı.

## Ek havuz sonrası derleme ölçümü

- İlk ek havuz tam takımı `a8eec371` üzerinde **240 kapı,
  19 dk 41 sn, rc=2** verdi. Tek kırmızı kapı
  `calistir_derleme_olcum` oldu. x86 kabuğunun öz derleyici
  tepe RSS değeri 367.316 KiB, mevcut sınır 360.816 KiB idi.
  Üç yalıtılmış ölçüm 367.620, 367.484 ve 367.492 KiB verdi.
- GPT oluşturma ve büyütme aynı disk yazım ve geri alma yolunu
  kullanıyor. Ext2 büyütme mevcut üstveri işlem modülüne taşındı.
  Büyük x86 bağımlılıklarını sona almak ve yinelenen içe
  aktarımları birleştirmek, öz derleyicinin kaynak kopyalarını azalttı.
- Üç yalıtılmış ölçüm 357.700, 357.540 ve 357.556 KiB ile
  geçti. Ölçüm eşiği 360.816 KiB. Ham sonuçlar
  `build/d31-son-tam.log` ve `build/d31-rss-son-{1,2,3}.log` içinde.

## Son doğrulama

- Kaynak `2cb6ec59` üzerinde `make -k -j10 --output-sync=target
  test_tumu_olcum` **240 kapı, 19 dk 01 sn, rc=0** verdi.
  Kırmızı kapı, süre bütçesi aşımı ve yeni geçici dizin yok.
  Derleme kapısı öz derleyicide 357.412 KiB ölçtü. Ham ölçüm
  `build/d31-duzeltme-tam.log` ve `build/d31-duzeltme-tam-zaman.tsv` içinde.
- `test_dalga31` 18 x86 ve iki ARM QEMU kâhinini ve 10 birim
  kapısını C ve öz derleyiciyle geçti. Dokuz yeni birim testi
  ve 20 yeni QEMU kâhini eklendi. Sürücü alt takımı,
  kapı haritaları ve tam takımın sıfır uyarı kapısı geçti.
- 19 bölüm ve beş ek tamamlandı. Tümüne ait 24 sabotaj
  envanterde. Görev başlangıcı ile teslim arasındaki 72 dosya
  Dalga 31 kapsamına uyuyor. Son ölçüm, görev commit'inden
  5 saat 08 dakika sonra tamamlandı.
