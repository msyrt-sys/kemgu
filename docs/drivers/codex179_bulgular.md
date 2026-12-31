# Dalga 179 · Masaüstü ve süreç maliyeti

Taban `c33f5e2a8`. İlk ölçüm `make -j1 calistir_hizos173`, tekrar için
`make -j1 calistir_hiz179`. x86 ölçümleri tek vCPU'lu QEMU TCG konuğundan.
Komut sayıları konuk işini gösterir. Paylaşılan makinedeki süreler ve kesmeler
değişkendir. ARM deneyi yerel QEMU'da TCG ve varsa KVM kullanır.

## 1. Hasar ve kaydırma

| PS/2 olayı | Değişen piksel | Önce sunulan | Sonra sunulan | Son oran | Hedef |
|---|---:|---:|---:|---:|---:|
| İmleç | 26 | 98 | 28 | 1,08 | ≤ 2 |
| Sürükleme | 18.373 | 435.232 | 32.736 | 1,78 | ≤ 6 |
| Tuş | 217 | 12.544 | 512 | 2,36 | ≤ 4 |
| PgUp | 1.782 | 428.800 | 17.472 | 9,80 | ≤ 20 |

Pay ve payda 1280×800 ekranın ilk 776 satırına ait. Bir koşuda bağımsız
çubuk güncellemesi 30.720 piksel ekledi. Geçici konuk bu kesişimi ayrıca
sayıyor. Dört karede kalan alanın RGB baytlarının SHA-256 özeti tabanla aynı.
İmlecin iki kolunun kesişimi iki kez yazılır. Tuş ve imleçte komut sayısı
biraz arttı. Kazanç ekrana gönderilen veride.

Masaüstünde yüzde 100 ölçekte 8×8 karelerin tek rengi veya tam içeriği
RAM'de tutuluyor. Karışık renkli 1024 yuva sıra ile yenileniyor. 1280×776
için ek alan 394.504 bayt. Geçersiz etiket ve kısmi kare yeniden sunulur.
Ölçekli görünüm, eski terminal kipi ve yer ayrılamayan durum mevcut şerit
yolunu kullanır. Ekran belleğinden okuma yok.

Öndeki terminalde örtüsüz metin satırları yön gözetilerek RAM'den taşınır.
Eksik kaynak, seçim ve örtü durumunda yeniden çizilir. PgUp sırasında
`term_govde` 3.032.312 → 983.384 komut, olay bütünü 12.551.754 → 8.894.851.
Taşımasız deneme gövde sınırını aştı.

`tests/drivers/hiz179/kare.kem.in` gerçek iz, taşıma ve sunum işlevlerini
96×64 RAM ekranıyla sınar. Tohum 179 ile 521 sürükleme, 505 tuş, 518 imleç
ve iki yönde 504 kaydırma. Her olay sonunda her piksel bağımsız tam çizimle
karşılaştırılır. Karışık kare farkını yok sayınca çıkış 12. Bu 2048 olay
küçük konak modeline ait. Gerçek masaüstü QEMU'da ayrıca karşılaştırıldı.

İlk çizim sondası yeni sunum çağrısını izler. Yeni kodun ilk halinde
ölçüm eklenmiş ELF yükü 1.577.737 baytı bulunca ikinci açılışta önbellek
isabeti sıfır oldu. Çubuk etiketinde mevcut yazı tipi erişimiyle 8×16
glif adresi karakter başına bir kez okunuyor. Normal ELF 1.569.113 bayt,
sondalı ELF 1.569.625 bayt. Sınır 1.572.864 bayt. Sondalı sürümde
3239 bayt pay var. `calistir_ilk108` 20 açılışta ilk soğuk yükü
ve 19 isabeti doğruladı.

## 2. Temiz sayfalar

Dalga 174 sonrasında `memset` sayacı toplu `rep stosq` işini kapsamıyor.
Yeni sayaç `kxs_bellek_sifirla` çağrılarının sayfa toplamını alır. Aynı
`is.elf` için 3594 → 2317 sayfa, yüzde 35,53 daha az sıfır yazımı.
32 süreçte bölüm öncesi 89.552.399, sonrası 68.607.199 TCG komutu.

| Ayrılan alan | Önce | Sonra |
|---|---:|---:|
| Sayfa tabloları | 10 | 10 |
| PT_LOAD sayfaları | 3 | 3 |
| ELF aralarındaki eşlenmeyen alan | 1021 | 0 |
| Öbek | 2048 | 2048 |
| Koruma boşluğu | 256 | 0 |
| Yığın | 256 | 256 |

Ayırma ve iade aynı boyda. Kullanıcıya açılan her sayfanın tamamı, BSS,
son sayfa artığı ve yaprak tablolar temizlenir. `readelf -lW` ile üç yükün
dosya boyları 3549, 44 ve 0 bayt. Tümü dosyayla örtülen sayfa yok. Seyrek
dosyada blok okuması atlanabildiğinden yük boyundan hareketle temizlik
kaldırılmadı. Aynı sayfaya iki sıfırlama yapılmıyor. Üst üç tablo sayfası
temizlendikten sonra gözetmen girdileriyle tamamen dolduruluyor. Bu küçük
ek yazım korundu.

PID 39 önce BSS'ye, son öbek ve ilk yığın sayfasına işaret koydu. PID 40
aynı fiziksel tabanda (17874944) üç sıfır okudu. Boş çerçeve sayısı her
çıkışta geri geldi. Geçici çekirdekte son öbek sayfasını atlayınca ikinci
süreç 32 ile çıktı. Eski toplu silme de sayfa bütçesini aştı.

## 3. Metin konsolu

Aynı 65.536 baytlık yankı sırasında `ekran_kod` 36.393.401 → 3.530.327,
tur bütünü 51.249.711 → 13.166.720 komut. Önceki kayıt 9 milyonluk glif
sınırına takıldı. PSF boşluğu gerçekten boşsa aynı arka renkteki bitişik
hücreler satır başına bir dolguya iner. Seri ve panik yolları aynı kaldı.

Renk geçişi, temiz satır, adım dolgusu, kırpma ve boyalı boşlukta üç RAM
örneği hücre çizimiyle birebir eşit. Birleştirmeyi kapatınca çıkış 8.
`calistir_bm_x86_ekran` beş açılışta 640×480 pikseli doğruladı.

## 4. Dilim, boş çekirdek ve tablet

- x86_64 için `llvm-objdump` çıktısında `kxs_bir_dilim` ve
  `kxs_smp_isci` ayrı sayılır. Her birinde CR0/CR4 yazımı 4 → 0,
  FXSAVE64 2 → 1 ve FXRSTOR64 2 → 1. Önceki çekirdek denetimi geçemedi.
  Başlangıçta kurulan CR bitleri korunur. Genel yazmaçlarla derlenen
  çekirdeğe dönünce x87 ve MXCSR varsayılanları yüklenir. Kesme
  çerçevesi aynı kaldı. XMM15 bir uyku boyunca korundu ve yeni PID
  sıfır gördü. TCG sürelerinden donanım hızlanması çıkarılmadı.
- ARM64 işçileri önce kuyruk maskesini okur. İş seçimi hâlâ kilit
  içindedir. BSP vekil çağrılarını yoklar. Kuyruğu boş AP, kilit
  bırakılırken veya bitiş yayımlanırken gönderilen olayı bekler.
  Dört vCPU ve tek işte iki boş AP'nin kilit girişleri 2032 ve 8864
  → 0 ve 0. Önceki döngü bu denetimi geçemedi. Deney AP1'in eski
  olayını tüketir, boş kontrolden sonra BSP'nin işi yayımlayıp kilidi
  bırakmasını bekler ve ancak sonra ürünün WFE komutuna girer.
  TCG ve KVM üzerinde işçi maskesi 2, iki vekil işlem, çıkış 0.
  WFE geçiş sayısı uyunan süreyi göstermez. Yük altında paralel asal
  hesaplarının sonucu doğruydu. Hız oranı için kapı OLCULEMEDI bildirdi.
- VirtIO tabletin dört olayı Dalga 176'dan beri bir bildirimle
  iade ediliyor. Aynı kâhin bölünmüş SYN, geçersiz kimlik ve 16 bit
  sarma durumlarını da sınar. Olay başına ek zil çıkış 65 verdi.
  Ürün yolunda ikinci bir değişiklik yapılmadı.

## 5. C170-001

Tek vCPU'da `kas_adet` sıfır kalabiliyor. SVC 91 bir işlemci bildirirken
SVC 94 işlemci 0 için -22 döndürüyordu. Ortak sayı hesabıyla iki çağrı
uyumlu. 1 ve 4 vCPU'da her geçerli işlemcinin 64 ve 80 baytlık kayıtları
0 döndürdü. Bekçi değerleri korundu. Negatif sıra, üst sınır ve kısa
tampon -22, geçersiz adres -14. Eski çekirdek 1 vCPU denetimini geçemedi.

`calistir_masa109` her iki ARM topolojisinde GOP ile 39 kare ve 156 bölgeyi
eşleştirdi. Canlı yüzdeler ayrıca denetlendi. Bu uzun karşılaştırma kısa
179 kapısının dışında kaldı.

## C179-001 · Dil tanımındaki ret etiketi T044 bekliyor

`calistir_belge154` içinde `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md`
satır 731'deki örnek aşağıdaki üç satırdan oluşuyor.

```kemgu
yapı S { n: tam32; }
uygula S { işlev oku<T>(&kendin, x: T) -> tam32 { ver kendin.n; } }
işlev al(rr: &&S) -> tam32 { ver rr.oku::<tam32>(1); }
```

Örneği `build/d179/C179-001.kem` olarak kaydedip her satırdaki komutu çalıştır.

| Komut | Çıkış | Tanı |
|---|---:|---|
| `build/kemgu --check build/d179/C179-001.kem` | 1 | T007 |
| `build/codegen --check build/d179/C179-001.kem` | 1 | T007 |
| `build/kurucu --check build/d179/C179-001.kem` | 1 | T044 |

D-1572 değişikliği (`5418d4666`) tanımın açıklamasını güncelledi.
Çift başvuruda açık tipli çağrının tanısı T007. Satır 730'daki
`<!-- ret T044 satir=3 -->` etiketi önceki davranışı bekliyor.
Bu uyuşmazlık dalga tabanında da var. Dil tanımı, sınamanın beklentisi
ve derleyici kaynakları değiştirilmedi.
