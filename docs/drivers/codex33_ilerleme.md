# Dalga 33 ilerleme kaydı

Taban `38351a48`, dal `codex/dalga33`. QEMU ve OVMF yerel kurulumdan
kullanıldı. Konak paylaşım dosyaları testin kendi çalışma dizininde üretildi.

## 1. 9P2000.L okuma ve listeleme

- `bagla 9p k33 /paylasim` etiketi modern VirtIO PCI yapılandırmasından
  doğruluyor. `ls`, `cd`, `cat` ve `bagla 9p-ayir /paylasim`
  kök kullanıcıya açık. Başına tek istek alan kuyruk üç sayfa kullanıyor.
- C ve öz derleyici, ayrı QEMU konuklarında aynı 4 KiB üstü konak dosyasını
  bayt bayt okudu. Yanlış etiket, ikinci bağlantı, eksik bileşen ve
  yazma reddi ile ayırıp yeniden bağlama geçti. Ana makinedeki dosya korundu.
- Birim kapısında sürüm ve bağlanma ile kısa veya hatalı yanıtlar sınandı.
  Kayıtlar `build/d33-1-birim.log` ve `build/d33-1-qemu.log`.
- Sabotajda sonraki okuma ofseti bir bayt ileri alındı. Her iki QEMU
  kâhini aynı `cat` örneğini reddetti. Kaynak geri alındı.
  Kayıt `build/d33-1-sabotaj.log`.
- Derleme ölçümü imaj onarımı içe aktarımı ayrılınca 358.052 KiB ile
  360.816 KiB sınırının altında geçti. T045 973 dosyada 0 ihlal saydı.

## 2. 9P yazma, oluşturma, silme ve yeniden adlandırma

- `yaz` dosyayı oluşturur veya kısaltıp yeni baytları yazar. `mv` aynı
  paylaşım içinde, `sil` dosya üzerinde çalışır. Konak salt okunur bağda
  yazmayı reddeder. Kökün silinmesi ve bağlar arası taşıma reddedilir.
- İki ayrı QEMU konuğunda konak kâhini ilk yazımı, kısaltmayı, alt dizine
  taşınan dosyanın baytlarını, silindikten sonraki durumu ve salt okunur
  paylaşımın korunmasını doğruladı. Kayıt `build/d33-2-qemu.log`.
- Sabotajda yazılan baytlar sıfırlandı. Her iki kâhin ilk konak bayt
  karşılaştırmasında durdu. Kaynak geri alındı. Kayıt `build/d33-2-sabotaj.log`.
- Derleme kapısı öz derleyicide 359.160 KiB ile geçti.
  Kayıt `build/d33-2-olcum.log`.

## 3. Çoklu G/Ç bekleme

- Mevcut 85 numaralı çağrı korundu. `bekle_coklu` artık bütün istek
  maskelerini sonuç alanlarına yazmadan doğruluyor. Geçersiz son kayıt
  önceki sonuçları değiştirmiyor.
- Tek yankı sunucusu iki TCP istemcisini kabul etti. Ortak bekleme
  listesinde iki soket, bir boru ve ön plan klavyesi doğrulandı.
  Hazır kayıt yokken 40 ms sınırı sonunda sıfır döndü. İki derleyicide konak
  TCP kâhini gelen baytları ve istemci uçlarını karşılaştırdı.
  Kayıt `build/d33-3-qemu.log`.
- Sabotajda sonuçlar her kayıt doğrulanır doğrulanmaz yazıldı. İki
  konuk da bozulmuş sonuç alanı nedeniyle 41 ile çıktı. Kaynak geri
  alındı. Kayıtlar `build/d33-3-sabotaj-{kemgu,codegen}.log`.
- ABI v2 denetiminde 62 çağrı doğrulandı. Öz derleyici derleme ölçümü
  359.012 KiB. Kayıt `build/d33-3-olcum.log`.

## 4. GOP pencere yöneticisi

- `baslat masaustu` iki çerçeveli pencere açıyor. Fare tıklaması odağı
  değiştiriyor, başlık sürükleniyor, kırmızı düğme pencereyi kapatıyor.
  Son pencere kapandığında `Esc` kabuğa dönüyor.
- Birim kapısı odak, ekran kenarına kırpma, kapatma ve geçersiz boyutları
  sınadı. Gerçek QEMU screendump kâhini iki derleyicide her durumun
  640×384 pikselini karşılaştırdı. Fare bırakmasını doğrulayan bir
  kare eklendikten sonra üç ayrı çift tur geçti.
  Kayıtlar `build/d33-4-geri-{1,2,3}.log`.
- Odak ataması kaldırılınca iki QEMU kâhini ilk odak karesini reddetti.
  Kaynak geri alındı. Kayıt `build/d33-4-sabotaj.log`.

## 5. İki terminal oturumu

- `baslat masaustu terminal` iki kabuk oturumu açıyor. Dizin, satır
  düzenleyici, geçmiş, çıktı ve çalışan çocuk kimliği pencere başına ayrı.
  `calistir` çıktı borusunu bekliyor ve ELF çıktısını çağıran pencereye yazıyor.
- İki QEMU konuğunda çalışma dizini ve geçmiş ayrımı, geçersiz dizin ve
  çocuk çıktısı GOP karesinden doğrulandı. Her tuşta tüm kareyi çizmek
  yerine yalnız düzenlenen satır çizilince üç ayrı çift tur geçti.
  Kayıtlar `build/d33-5-dogrulama-{1,2,3}.log`.
- Sabotajda odaktaki dizin diğer oturuma kopyalandı. Her iki QEMU
  kâhini birinci terminalin `pwd` çıktısını reddetti. Kaynak geri
  alındı. Kayıt `build/d33-5-sabotaj.log`.
- Ekran kapısında önceki uygulamanın fare konumu korunuyordu. Terminal
  senaryosu konumu QMP ile başlangıca alıyor. T045 976 dosyada 0 ihlal
  saydı. Kayıtlar `build/d33-5-entegre-geri.log` ve `build/d33-5-t045.log`.
