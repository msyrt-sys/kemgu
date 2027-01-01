Kurulu ARM64 denemesi için sekiz ayrımı ve yedi bölümlük tek bir okuma yolunu belgeledik.
Gerçek masaüstünde yedi bağlantı, geri dönüş ve iki arama sonucu doğrulandı.
Dört pencerenin tüm RGB baytları yeni bir açılışta tekrar elde edildi.
Aynı 18 bozmada metin denetimi üç turda 9, 15 ve 18 hata yakaladı.
x86_64 üretim ELF'i 1.573.520 baytta kaldı. Eski başvuruda iki düzeltme bekliyor.

# Dalga 285 · KEMGU-OS ile bir oturum

[Kılavuz](../../belgeler/oturum/oku.htm) ·
[Ekranlar](../../belgeler/oturum/README.md) ·
[Farklar](codex285_farklar.md) ·
[Koşumlar](../../otomasyon/chatgpt/codex285_ilerleme.md)

## Önce

USB denemesi, kurulu ARM64 sistemi ve grafik Terminal için ayrı
başvurular vardı. USB örneğindeki geçici yol bu ARM64 imajında
bulunamadı. Dosyanın üzerine yazma girişiminde grafik pencere
“Hedef zaten var”, seri kabuk `HATA var` dedi. Beklenen iletileri
birbirinin yerine kullanmak gerçek bir değişikliği gizlerdi.

## Sonra

Linux'ta [açılış hedefi](../../tests/drivers/mk/285-kilavuz.mk)
geçici bir FAT diskine üretim masaüstünü ve kılavuzun kendisini
koyar. Ağ kartı yoktur. İlk bölümdeki komut GTK penceresini açar.
Dosyalar'dan oku.htm dosyası açılınca Metin tarayıcı yerel
bağlantıları ve metin aramasını kullanır. Kılavuzu okurken yapılan
işlemler için internet veya gerçek disk gerekmez.

[Üreteç](../../tests/kilavuz285/yardim285.py) seri kabuğun kullandığı
başvurudan pwd yanıtını alır. HTML'deki kısa satırlar Super+F1
metninin sonunda, ilk iki satır grafik Terminal'in yardımında da
yer alır. Dosyalar F1 için pano tuşları aynı HTML adımından gelir.
Yalnız bu ortak bölüm üretilir. Eski genel başvurunun geri kalanı
kendi üreticisinde kalır. Tüm metinler için tek kaynak sağlandığı
sonucu çıkarılamaz.

[Kapı](../../tests/kilavuz285/kapi.py) ARM64 TCG altında tek
konukta çalışır. Klavye girdilerini virtio ile yollar. Ekranı PSF
hücreleriyle ve pencere pikselleriyle ölçer. Aramayı önce küçük
harfle, sonraki eşleşmeyi büyük harfle başlayan sözcükte doğrular.
Girişten sonra grafik oturumu kapatır. Seri istemde yanıtları
satır satır karşılaştırır. PSCI kapanışından sonra FAT bilgilerini,
notun değişmediğini ve kılavuzun baytlarını denetler.

## Üç tur

[Bozma betiği](../../tests/kilavuz285/boz285.py) her değişimi sağlam
metnin yeni bir kopyasına bir kez uygular. Aşağıdaki sayılar
QEMU açılmadan önceki metin denetimi içindir. Görsel denetim
bu hesaba katılmadı.

| Üçer örnek | İlk | İkinci | Üçüncü |
|---|---:|---:|---:|
| Tuş, komut ve yardım | 9 | 9 | 9 |
| Bağlantı | 0 | 2 | 3 |
| Seri yanıt | 0 | 3 | 3 |
| Arama | 0 | 1 | 3 |

İkinci tur eksik hedefi buldu. Var olan başka bir başlığa
yönlendiren bağlantı geçti. Üçüncü turda başlık ve bağlantı
birlikte denetlendi. Aramada ikinci eşleşmenin kaybı ve fazladan
eşleşme de yakalandı. Seri çıktı artık yanında bulunduğu komutla
karşılaştırılıyor. Süreler performans kazancı olarak yorumlanmadı.

Dört PNG kopyasının her birinde tek bit değişimi reddedildi.
Terminal yardımında son komutu veya kabuğun tanıdığı bir adı
tek taraflı değiştiren iki ek deneme de reddedildi. Son kapı
hazır ARM64 üretim ELF’i ile 4,05 sn sürdü. Ayrı x86_64
başvuru denetimi sekiz kaynağı, 178 komutu ve 30 konuyu geçti.

## Tekrar

Depo kökünde hazır derleyiciyle çalıştır. İlk hedef çekirdeği
hazırlar. İkinci satır sağlam örneği ve bozmaları tek başına dener.

```sh
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kilavuz285
/home/msyrt/sinirli.sh python3 -B tests/kilavuz285/boz285.py
```

Metin veya görünüm kasıtlı olarak değiştiğinde aşağıdaki komutlar
izlenen çıktıları yeniler. Olağan kapı bu dosyalara yazmaz.

```sh
python3 -B tests/kilavuz285/yardim285.py --yaz
KEMGU_HIZLANDIRICI=tcg KEMGU_ELF_ONBELLEK=1 /home/msyrt/sinirli.sh python3 -B -u tests/kilavuz285/kapi.py --kare-yaz
```

## Kalanlar

- [C285-001](codex285_yamalar/C285-001.md) eski yardımda kalan pano
  ve menü adlarını kaydeder. Derleyici kusuru gözlenmedi.
- Ekranlar 1280 × 800, Türkçe Q ve ilk uygulama kısayollarıyla
  alındı. Saat ve anlık yükü içeren görev çubuğu pencere
  karşılaştırmasına katılmadı.
- Yeni HTML deneme diskindedir. Mevcut USB yayınlarına dosya eklenmedi.
  Yeni oturum ARM64 üzerinde sınandı. x86_64 boy ölçümü üretim
  masaüstü ELF'i içindir. HTML çekirdeğe gömülmedi.
