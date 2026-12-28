# Dalga 139 · H6

Taban `1f77e80c`, dal `codex/dalga139`. Başlangıç 28 Aralık 23.41 TSİ.
Yalnız yerel QEMU ve build altındaki imajlar. Paralel koşum eki geçerli.

## A · Ortak düzen

- 23.46 · Değişiklik öncesi `olc_masa135` ARM64 KVM üzerinde geçti. Dar
  pencere ve iki başlık, 22 olayda RGB eşitliği, 100 turda ilk ve son
  2.095.616 piksel ve 311 glif. ARM64 kullanıcı ELF boyu 1.202.432 bayt.
- 23.47 · `calistir_masa139` ile 64 metin çifti en az 5,169 ve 12
  yüzey çifti en az 3,486. Mavi seçim, hata çizgisi, araç çizgisi, ipucu,
  hata yazısı ve serbest renk bozması doğru nedenle reddedildi.
  Kullanıcı ELF birleşik kaynağında eksik PNC_KENAR içe aktarımı
  giderildikten sonra x86_64 tip kapısı geçti.
- `python3 -B tools/kapi/kapi_secici.py --taban 1f77e80c` tam takımı
  seçti. Paralel koşum eki nedeniyle `test_secili` yürütülmedi.

## B · On iki madde

- 29 Aralık 00.05 · Çerçeve, araçlar, başlat menüsü, görev çubuğu,
  simgeler ve altı uygulamanın içerik düzeni değişti. Çizim ile fare aynı
  araç ve kutu koordinatlarını kullanıyor. Kısayol renkleri dahil 72 metin
  çifti en az 5,169. Altı renk bozması reddedildi.
- 117 ARM64 ilk denemede on sekiz pencere kapatıldıktan sonra geri yükleme
  tıklamasını kaçırdı. Sekmeleri yalnız geçerli masadaki açık kimliklere
  göre sıralayınca 18 pencere, fare ve klavye geçti. Birleşik kaynak tip
  kontrolü geçti. Seçici yine tam takıma yöneltti, çalıştırılmadı.

- 00.06 · `calistir_masa_eslik117` iki mimaride geçti. Kopyalama, taşıma,
  çöp, geri alma, UTF-8, resim, klavye, fare ve kapanıştaki FAT denetlendi.
- 00.16 · `calistir_x86_pencere100` on pencere ve yüz açıp kapama boyunca
  39.700 boş çerçeve ile geçti. `calistir_x86_klavye100` altı uygulamada geçti.
  Çöp, yardım ve ağ araçları görünür sayfaya göre değişiyor. Etiketler
  geçici çizim bölgesinden pencere oturumuna taşındı.
- 00.18 · Köprüde pencere89 denemesinin 9. adımı y=535, yükseklik=216
  vererek 744 pikseli aştı. Eski 160 piksel yüksekliğindeki pencereyi yatay
  büyütürken diğer eksen artık korunuyor. Her iki pencere testi ve altı
  genişlikteki 9.744 pikselin düğme/kapatma sınaması geçti.

## C · Ölçek, maliyet ve bellek

- İlk geçişte 1366×768 yapılandırması ayar çözücüsünden geçmediği için
  %200 isteği etkisiz kaldı. GOP kipini doğrudan doğrulayıp ayar dosyasına
  yalnız ölçeği koydum. Dar görev yöneticisinde sığmayan sayaç başlıklarını
  kaldırdım. Kutuda sözcük kaydırmayı, 2× yazıda imleç çizgisini düzelttim.
- 00.20 · `tests/qemu/ekran139.py --kaydet` ile 144 GOP karesi geçti.
  Dört çözünürlük, iki ölçek, dokuz sahne ve iki boyut. Masa ve menü
  sahnelerinde açık pencere yok. En dar boyut 256×216. Her karede
  denetlenen en düşük metin karşıtlığı 5,169. Kayıt ve kapsam kapıları geçti.
- 00.21 · `kapi_secici.py --taban 1f77e80c` tam takımı seçti.
  Paralel koşum ekine uyarak yalnız ilgili kapılara devam ettim.
