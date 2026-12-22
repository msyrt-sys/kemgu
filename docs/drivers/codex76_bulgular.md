# Dalga 76 · H6 ölçüm notları

## Derleyici

İki derleyicide aynı piksel ve protokol beklentileri kullanıldı.
En küçük tekrar üretimiyle doğrulanmış bir C76-xxx derleyici ayrışması
bulunmadı. Derleyiciye ve Dalga 75 araçlarına değişiklik yapılmadı.

## Deney sınırları

- İmzalı KEMRAM1 bağlanırken alınan ELF özeti elle açılışta da
  denetlenir. İmzalanmış ayar yalnız otomatik açılışı etkinleştirir.
  1.0 uygulamaları aynı süreçte pencereler açar.
- QEMU std VGA ile üç BGR kipinde adım tam genişlikti. Dolgulu
  adımın kanıtı iki derleyicide çalışan adres ve satır birim testidir.
- Dört SHA-256, üstten alta, satır içinde soldan sağa RGB baytlarının
  özetidir. Dolgu, alfa ve saat alanı hesaba katılmaz. QMP testi ayrıca
  1024×744 gövdenin her pikselini sınar. Günlük denetimi açılış
  görüntüsüne, oynatma denetimi adım adım değişen görüntülere aittir.
- QMP süreç tablosu yerleşimi x86_64 bağlamında 272 bayt, durum +160,
  CR3 +192, giriş +256. Yeni kullanıcı ELF penceresinde ilk on sayfa
  tablolar içindir. Ayırıcının canlı bayt sayısı üst sınır ile başlangıç
  farkından serbest bloklar çıkarılarak hesaplanır. H5 saat, TCP,
  hata, tepe ve eğim sınırlarını uygular. Masaüstü turu ayrıca tam
  bir canlı süreç ister. Seri hatta bildirilen sabit 8 MiB eşleme,
  kullanım eğilimini tek başına göstermez.
- Kısa deneme iki derleyicide 32 turdur. Uzun deneme
  `make calistir_x86_masaustu_dayanim_uzun` ile konak saati üzerinden
  sekiz saat sürer ve kök takım dışındadır. Kısa denemeler sekiz saat
  veya fiziksel donanım kabulü sayılmaz.

## Claude için G6 sırası

Aşağıdakiler devir içindir. Bu dalda G6, AMT ve fiziksel PXE sunucusu
kullanılmadı. Mevcut imzalama düzeninin anahtar yolu, sürüm numarası,
sunucu, açılış günlüğü ve seri bağlantı yolu açıkça sağlanmalıdır.

1. Depo kökünde güncel derleyicilerle boş bir hazırlık dizininde
   çekirdeği ve masaüstünü üretin. `MASA.CFG` tam üç bayttır.

```bash
set -eu
hedef=$(mktemp -d build/h6.XXXXXXXX)
mkdir -p "$hedef/rd/KEMGU"
UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$hedef/cekirdek" \
  UEFI_DERLEYICI=build/kemgu UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
  bash test/bm_x86_uefi_harness.sh
python3 -B tests/qemu/surec_elf.py "$hedef/rd/KEMGU/MASAUSTU.ELF" \
  --kaynak test/kullanici/masaustu.kem --derleyici build/kemgu
printf 'ac\n' >"$hedef/rd/KEMGU/MASA.CFG"
python3 -B tools/g6/imaj.py "$hedef/cekirdek/k.elf" "$hedef/pxe" \
  --anahtar "${ANAHTAR:?}" --surum "${SURUM:?}" --sunucu "${SUNUCU:?}" \
  --ramdisk "$hedef/rd"
```

2. Mevcut G6 açılış prosedürüyle aynı üretimden KEMGU.EFI,
   KEMGU.KGU ve KEMGU.RD kullanın. İlk tam kare ve dört özetten sonra
   açılış kaydını sonlandırın. Donanım kontrollerini atlamayın.
3. Kabuk boşta, masaüstü açıkken seri bağlantıyı tek okuyucuya
   bırakın. Bağlantı bir seri aygıt yolu veya `unix:/...` biçimindedir.

```bash
python3 -B tools/g6/masaustu_denetle.py "${ACILIS_GUNLUGU:?}"
python3 -B tools/g6/masaustu_oyna.py --baglanti "${SERI_YOL:?}" \
  --gunluk "$hedef/oynatma.jsonl"
```

4. Oynatıcı kaydı kapatır. Konsola dönmek için `masaustu kapat`
   yazın ve sürecin çıkışından sonraki KABUK_HAZIR satırını bekleyin.
   Sonraki metin kabuğu denemesi için MASA.CFG olmadan yeniden
   imzalanan imajı kullanın.

## 1.0 sonrası

Ek uygulamalar ve görsel tema değişiklikleri bu çalışmaya alınmadı.

## Önerilen LOOP metni

H6 için x86 PXE imzalı RAM diskinden isteğe bağlı masaüstü açılışı,
ilk kare bildirimi ve GOP bölge özetleri eklendi. İki derleyicide
QMP ile USB ve seri pencere turu, altı uygulama ve kısa dayanım
ölçülüyor. Donanım kabulü için Claude G6 açılış günlüğünü ve
seri oynatmayı doğrulamalı. Uzun oturum sonucunu ayrıca kaydedin.

## Ölçüm sırası

Son tam takımın kilit bekleyişi 81 dk 18 sn oldu. Paylaşılan
makinedeki kilit korunarak sıra beklendi. Oynatıcıda Unix seri
bağlantısı QEMU’nun tek baytlık yazımlarına yetecek gönderim
tamponuyla kuruldu. Seri günlükte eksik görülen bir SHA-256
alanı test hatasıdır. Araç bu durumda ikinci özeti kabul etmez.

İlk tekil kapı öncesinde 75 dakika içinde boş bir aralık olmadı.
4513 saniye sonunda çekişme 13 iken ARM denemesi başladı.
Bekleme sırasında ek havuz denemeleri build/ içinde ayrı imajlarla
yürütüldü. Tam takım yeniden başlatılmadı.

Son takımda eşiği aşan iki hedef tekil olarak geçti. ARM paralellik
oranı 1,831, x86 konak medyanları 510,5 ve 582,9 ms. İlk iki
tam takımın sonuçları ilerleme kaydında ayrıca tutuldu.

## Ek havuzun ölçüm sınırları

ARM64 virt için hazır bildirimi ve RAMFB özetleri ilk çizimin
ardından PL011’e yazılır. Çubuksuz kip üç, oturum kipi etkin
pencereyle dört bölge üretir. QEMU’da 640×400 doğrulandı.
x86 geçişlerinde her açılışta aynı gövde ve dört özet sınanır.
H5 ölçütü kabuk ve masaüstüne ayrı ayrı uygulanır. Kullanıcı
tahsisleri 50 geçişin tamamında sabit kalmalıdır.
