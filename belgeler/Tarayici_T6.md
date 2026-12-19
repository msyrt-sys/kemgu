# Okuyucu T6

Okuyucu küçük sayfalarda yan yana yerleşimi, GET formlarını ve yalnız
klavyeyle gezinmeyi destekler. Sayfa sınırları 4096 bayt, 96 açılı
ayraç ve 512 bayt gömülü CSS olarak kalır. JavaScript çalıştırılmaz.

## Tek satırda yerleşim

```html
<div style="display:flex;width:144px">
  <span style="width:48px">Sol</span><div>Orta</div><div>Son</div>
</div>
<div style="height:16px;overflow:auto"><p>Bir</p><p>İki</p></div>
```

Yatay satırda önce piksel ve yüzde genişlikleri ayrılır. Kalan alan
genişliği belirtilmeyen çocuklar arasında paylaşılır. Sabit genişlikler
sığmazsa orantılı küçülür. Örnekte üç sütun da 48 pikseldir. Çok satıra
sarma, dikey flex ve ayrı büyüme katsayıları desteklenmez.

`position:relative` normal yerini korur. `position:absolute` en yakın
konumlu atanın iç kutusuna göre yerleşir ve kardeşler için yer ayırmaz.
`left` ve `top` işaretli piksel kaymalarıdır. Yüksekliği sınırlamak için
`height` kullanın. `overflow:hidden` taşan içeriği kırpar.
`overflow:auto` ile yukarı ve aşağı okları veya tekerlek, görünür ve o
yönde kayabilen ilk kutuyu dikey kaydırır. İç sınırda sayfa kayar.
Kırpma iç içe kutularda çizim ve tıklama için aynı sınırları kullanır.

![Üç sütun ve kaydırılan ikinci satır](../docs/drivers/dalga56_ekranlar/65_11_duzen.png)

## GET ve alanlar

Metin alanında yazın. Boşluk onay kutusunu değiştirir ve radyo düğmesini
seçer. Bir formda aynı adlı radyolarda son işaretlenen seçilir. Listede
oklar etkin seçenekler arasında dolaşır. Gönder düğmesini Enter, Boşluk
veya tıklama ile çalıştırın. `type=button` ve `type=reset` göndermez.
Sıfırlama eylemi uygulanmaz. T6 yalnız GET akışını genişletir.
Önceki HTTPS POST desteği ve parola kuralları korunur.

GET, eylem adresinin önceki sorgusunu değiştirir. Seçilmeyen kutular,
isimsiz veya devre dışı alanlar ve diğer düğmeler sorguya katılmaz.
Boşluk artı olur. Gerçek artı ve UTF-8 baytları yüzdeyle kodlanır.
Ekrandaki örnek `q=%C5%9E+%2Ba&x=on&r=b&s=%26&g=1` gönderir.

![Gönderimden önceki alanlar](../docs/drivers/dalga56_ekranlar/65_12_alan.png)

## Klavye ve odak

Tab ileri, Shift+Tab geri gider. Pozitif `tabindex` küçükten büyüğe
sıralanır ve 32767'de sınırlanır. Eşit değerler belge sırasını korur.
Sıfır, eksik ve geçersiz değerler sonda gelir. Negatif, tamamen gizli
veya devre dışı öğeler atlanır. Kaydırılabilen kutu odaklanan öğeyi
görünür kılar. Mavi halka alan veya bağlantının kenarlarını gösterir.
Enter bağlantıyı açar. Esc odağı bırakır.

![Gönder düğmesinde klavye odağı](../docs/drivers/dalga56_ekranlar/65_13_odak.png)

## Yeniden sınama

```sh
make -f tests/drivers/Makefile.drivers dalga65-konak dalga65-okuyucu
```

`DALGA65_KIP=duzen`, `alan` veya `odak` tek bir QEMU deneyini seçer.
Her kip C ve self-host derleyicileriyle çalışır. Beklenen pikseller
depodaki PSF glifleri ve Python ile çizilir, QMP görüntüsünün ilgili
bölgesiyle karşılaştırılır. Örnek PNG dosyaları yalnız belgeleme içindir.
Yerel sunucu ziyaret sırasını ve sorguyu ayrıca kaydeder.
