# Dalga 281 · Dosya yöneticisi

ARM64 QEMU'da ilk 40 günlük işin 38'i geçti. Son kapıda 58/58 geçti.
F5 ve F6, FAT32 ile ext2 arasında uzun Türkçe dosya adlarını ve içeriği korudu.
Dolu ve salt okunur hedeflerde doğru ileti çıktı, yarım dosya kalmadı.
2.000 dosya görünür oldu. Esc ile kesilen toplu iş, biten dosya sayısını gösterdi.
Üç turda kullanıcı komutu toplamı %6,37 düştü. x86_64 ELF'i 4.168 bayt büyüdü.

## Önce ve sonra

Taban `h0/k121` (e27680137), görev 7f7e7717a. İlk kırmızı sonuçlar, her
bölümün yeni sınamaları o bölümün düzeltmesinden önce koşularak alındı.

1. **Günlük işler.** İlk iki ret sıralamaydı. Ctrl+S geçerli listeyi artan
   UTF-8 bayt sırasına dizer ve eski seçim aralığını temizler. F1 kısayolu
   gösterir. 40/40 içinde iki yönde aralık seçimi, hedef çakışmasında yazmadan
   durma, pano, yeniden adlandırma, silmeyi iptal, çöp, Ctrl+Z ve F8 ile
   çöpten geri alma, ad ve içerik araması var.
2. **Bağlar arası aktarım.** Dört yeni işin tümü önce −18 döndürdü.
   [C281-001](codex281_yamalar/C281-001.md) ile F5 ve F6 iki yönde de
   geçti. Var olan bir hedefin üzerine yazılmaz. Taşımada hedef başarıyla
   yayımlanınca kaynak silinir. Kaynak silinemezse yeni hedef kaldırılır.
   Boş, ikili ve uzun Türkçe adlı dosyalar dahil sonuç 44/44.
3. **Hata sonrası.** Boş blok sayısı sıfır olan ext2'de “Disk dolu”,
   salt okunur ext2'de “Bölüm salt okunur” görüldü. Kaynağı silinemeyen
   taşımada yeni kopya kalmadı. Ardından yazılabilir bölüme kopyalama
   geçti. Mevcut hata eşlemesi yeterliydi. Sonuç 50/50.
4. **Büyük dizin.** [C281-002](codex281_yamalar/C281-002.md) ile 1.024
   girdide sessiz kesme kaldırıldı. 2.048'i aşan liste reddedilir.
   İzin veya uzantı süzgeci gerektirmeyen tam yollar seçim anında kurulur.
   Sonuç 51/55'ten 55/55'e çıktı. İlk 640×400 deneyinde eksiksiz liste
   açılışı 9.740.533'ten 8.822.450 komuta indi (%9,43).
5. **İlerleme.** [C281-003](codex281_yamalar/C281-003.md) ile ön denetimde
   ve küçük dosyalar arasında Esc okunur. 0/4 iken taşımadan vazgeçildi.
   1/4 iken ilk kopya korundu, “İşlem iptal edildi. Biten 1” görüldü.
   Sonraki kopya geçti. Sonuç 58/58.
6. **Kapı.** `calistir_dosya281` için süre sınırı 60 saniye. Kurulu
   masaüstü, yönetici girişi ve üç ext2 bağı aynı ARM64 açılışında çalışır.
   Önbelleksiz koşum 30,08 saniye sürdü. Yeni imajlar her koşumda `build/` altında geçici dizinde hazırlanır.

## Ölçüm ve ek turlar

Üç tur da 1280×800, TCG, tek sanal işlemci ve aynı 58 işi kullanır.
Dalga 207 eklentisi 116 işaret arasında masaüstü ELF adres aralığında
çalışan komutları sayar. Ölçüme kullanıcının hedef yolunu yazması ve
arayüz çizimi dahildir. Sayılar disk aktarım hızı ölçmez.
[58 işin ham değerleri](codex281_olcum.tsv) ilk tam işlevli sürüm
(f492974c2), ikinci tur (e5f4dd440) ve üçüncü tur (f2997358f) sırasındadır.

| İş | İlk | İkinci | Üçüncü | İlkten son tura azalma |
|---|---:|---:|---:|---:|
| Salt okunur hedefe yazma | 33.390.873 | 31.977.707 | 30.427.812 | %8,87 |
| FAT32 → ext2 taşıma | 33.250.452 | 31.964.515 | 30.524.198 | %8,20 |
| FAT32 → ext2 kopyalama | 32.730.273 | 31.574.080 | 30.260.976 | %7,54 |
| 58 iş toplamı | 783.740.767 | 760.024.637 | 733.779.328 | %6,37 |

En pahalı üç iş her iki tur öncesinde aynıydı. İkinci turda hedef
düzenlenirken yalnız istem satırı kuruldu (%3,03 toplam azalma).
Üçüncü turda çizim son canlı satırdan kodları doğrudan okudu ve
boşluk gliflerini atladı (%3,45 ek azalma). %3 altı farklar kazanç
sayılmadı. Son turda 2.000 girdiyi açma 15.573.774, End 2.780.947,
PgUp 2.701.002, PgDn 2.700.879, Home 2.821.312 komut tuttu.

Üretim x86_64 ELF'i 1.565.104 → 1.569.272 bayt. 6.000 baytlık büyüme
bütçesine 1.832, 1.572.864 baytlık imaj sınırına 3.592 bayt kaldı.
1.573.408 bayta çıkan iki aday elendi. Son sürümde istem ve tam
çizim ortak çağrı yolunu kullanıyor.

## Denetim ve tekrar

```sh
export KEMGU_208_IS=1 PYTHONDONTWRITEBYTECODE=1 KEMGU_HIZLANDIRICI=tcg
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_dosya281
KEMGU_ELF_ONBELLEK=0 /home/msyrt/sinirli.sh python3 -B tests/dosya281/dosya.py --olc
/home/msyrt/sinirli.sh python3 -B tests/dosya281/boz.py
```

Geçici test ELF'i olay bekleme noktasında tuşları verir. Zamanlayıcı
yenilemeleri kapalıdır. İki iptal noktasında test beklemeyi uzatır,
Esc virtio klavyeden gelir. PSF ile hedef istemi ve iki sayaç ekrandan
okunur. Sekiz RAMFB karesi iz tamponu ve satır kısaltma kapalı tam
çizimle bayt bayt karşılaştırılır.

QEMU kapandıktan sonra Python FAT okuyucusu iki tabloyu, FSInfo'yu,
adları ve içeriği inceler. Ayrıca `fsck.fat -n` koşar. Yazılabilir
ext2 imajları `e2fsck -fn` ve `debugfs rdump` ile denetlenir. Dolu
imajın blok ve inode sayıları ile dolgu içeriği korunur. Salt okunur
imaj başlangıçtakiyle bire bir aynıdır. Konakta `rdump` bazı sahiplik
bilgilerini geri yükleyemediğini bildirir. Kontroller adları ve baytları
kapsar, konak dosyalarının sahipliğini kapsamaz.

Beş kod bozması 13 reddi tetikledi. Aynı boyda bir FAT dosyasının
tek baytını değiştirme, ext2'den çıkarılan tek baytlık içeriği değiştirme
ve bir dosyayı silme bağımsız kontrolleri ayrı ayrı kırdı. Derleme
hatası ve zaman aşımı bozma başarısı sayılmaz.

## Kalan sınırlar

2.000 uzun adla ilk FAT denemesi 251 sektör gerektirdi. ARM sürücüsünün
128 sektör sınırı nedeniyle büyük dizin 126 sektörlük 8.3 adlarıyla
ölçüldü. Uzun Türkçe adlar ayrı aktarım işlerinde sınandı. Sıralama
Türkçe yerel alfabe kurallarını uygulamaz. Bölümler arası taşıma normal
dosyalarla sınırlı ve güç kesilirse her iki kopya da kalabilir.
Dosya sistemi biçimi ve kurtarma kuralları değişmedi. Yeni 58 iş ARM64,
mevcut PC regresyonu x86_64 üzerinde koştu. Kapı sonuçları ve süreler
[ilerleme kaydında](../../otomasyon/chatgpt/codex281_ilerleme.md).
