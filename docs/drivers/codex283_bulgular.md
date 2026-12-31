# Dalga 283 · Birikmiş sistem bulguları

- FAT32'de 2.000 uzun ad okunuyor ve son dosyaya yazılabiliyor.
- Aynı boy ve zamandaki farklı belge içeriği iki mimaride de -116 veriyor.
- Sayfa bağlantısına tek geçici -105 eklenince çıkış 1'den 0'a indi.
- PC masaüstü 1.573.520 → 1.561.312 bayt. Tavana 11.552 bayt var.
- ARM64 PrintScreen hâlâ iki olay kaybediyor. Çekirdek düzeltmesi Claude'a kaldı.

## 1. Taban

Görev 067dc70f5, ebeveyn f577e24ab. 216–281 aralığında bulunan
63 bulgu belgesinden işletim sistemiyle ilgili kayıtlar ayrıldı.
224, 225 ve 272 için bu adda dosya yok. Sürüm geçmişindeki sınama
sonuçlarıyla bu dalda yeniden ölçülenler aşağıda ayrıdır.

| Kaynak | Bugünkü dayanak | Karar |
|---|---|---|
| C278-003 | ARM64 virtio klavyede Shift+PrintScreen iki kayıp üretti. avk_tus 99'u reddediyor. | [C283-001](codex283_yamalar/C283-001.md), Claude |
| C281 | fat32_sektor ve fat32_sektor_yaz içinde 128 sektör. 2.000 iki yuvalı ad için 251 gerekli. | Okuma, yazma ve uzatma birlikte |
| C268 | belge_veri_oku boy, tarih ve saati karşılaştırıyor. Aynı damgadaki farklı baytlar denetlenmiyor. | Önizleme ve tam okuma |
| C271-003 | Araçlar -105 için 20 kez bekliyor. Dosya aktarımı ve dinleme korunmuş. Sayfa alma ilk hatada duruyor. | İstekten önce bekle |
| C271-002, C268-001, Dalga 273 | 1 MiB üstü okumada olağan imleç var. Yazma akışı ve kopyalama ayrı. | Çekirdek akışı Claude |
| C259-003 | Dalga 262, 130 seri örnekte ortak satır düzenlemeyi doğrulamış. | Kapanmış |
| C259-004 | ARM64 av_yon_asama ayrı çekirdek yolu. | Araç seçimi ve hata yönlendirmesi Claude |
| C270, C274 | Kişisel ölçek kaydı var. Eski yazıcının yorumları koruma garantisi yok. | Ortak ayar uyumu ayrı iş |
| C248-001, C254-001, C261, C278-001/002, C281-001/002/003 | Önceki dalgalarda uygulanmış düzeltmeler | Mevcut masaüstü kapıları |
| Dalga 258 | ext2 indeksli dizin yazma ve üçlü dolaylı erişim | Ayrı tasarım gerekir |
| Dalga 229, 238, 247 | Üretim blok birleştirmesi ve akış maliyeti | Ortak çekirdek yolu kapsam dışı |
| C216-002/003, C235 | Sahiplik, kanal ve bölge ömrü | Claude |
| Dalga 227, 230, 236 | Kripto ve bağlantı tablosunun çekirdek yerleşimi | Claude |
| Dalga 241, 253 | Ayırıcıda saklanan blok, CR3 ve sayfa tablosu | Claude. 241'de ölçüm beklentisi zaten düzeltilmiş |
| C230-001 | Konuk derleyicisinin eski ELF yerleşim tanısı | Claude, bu koşumda sınanmadı |

## 2. Yeniden üretilenler

| Tanık | Önce | Sonra |
|---|---|---|
| [C283-001](codex283_yamalar/C283-001.md) | ARM64 Shift+PrintScreen basma ve bırakma kayboluyor | Değişmedi. Super+Shift+F12 ile 65 × 17 kesit alınabiliyor. |
| [C283-002](codex283_yamalar/C283-002.md) | ARM64'te 251, 256 ve 257 sektörün üçü de reddedildi | İlk ikisi okunuyor. 257 reddediliyor. Tam dizini taşıracak ekleme reddediliyor. |
| [C283-003](codex283_yamalar/C283-003.md) | PC masaüstü 656 bayt taşmış | Simge çiziminde gereksiz yapı kopyaları kaldırıldı. |
| [C283-004](codex283_yamalar/C283-004.md) | Yalnız sınır artırılınca ARM64'te iki denemede de bellek tükendi | Türkçe uzun ad için hedef bir kez çözülüyor. Tam çözümlemeyle 400.000 arama eşleşti. |
| [C283-005](codex283_yamalar/C283-005.md) | 65.537 baytlık metinde 0, 16.384 ve 65.536 konumlarındaki farkların üçü de kabul edildi | Üçünde -116, değişmeyende 0. Önizlemeden kalan son bayt da karşılaştırılıyor. |
| [C283-006](codex283_yamalar/C283-006.md) | İlk bağlantıda -105 ile sayfa alınamadı | En çok 20 × 250 ms bekle. Bekleme hatasını geçir. Diğer bağlantı hatalarında hemen dön. |

Üç tek bayt farkına ek olarak konuk gerçek FAT dosyasına `ilk` yazdı.
İlk okuma kapanınca aynı yola `son` yazıldı. İlk ve yeni damga eşitken
iki konuk da -116 verdi. Eski önizlemenin son baytındaki tek fark,
metin sonundaki NUL ve ikili verinin 255 değerindeki son baytı da
sınandı. Bu kontrollerin her biri hatalı sonuçta kapıyı durdurur.

Dizin bütçesi 128 KiB oldu. Dosya sınırları aynı. Belirsiz uzun adlar için
ortak FAT çözücüsü kullanılıyor. Karşılaştırma sınaması, Dizin 212'nin
on diliminde 100.000 rastgele ve bozuk dizini gezdi. Ayrı yazma planı
sınaması 2, 8 ve 128 sektörlük kümelerle hem son geçerli genişlemeyi
hem de bir sonraki genişlemenin reddini denetliyor.

Tam belge açılışında yol tekrar açılıp içerik 16 KiB parçalarla okunuyor.
Ek disk okuması var. Dosya boyunda ikinci bir tampon gerekmiyor. Son kontrol
sonrasındaki bir yazmayı veya iki okumada da aynı karışımın alınmasını
bu yöntem saptayamaz. Atomik görüntü için dosya sistemi desteği gerekir.

## 3. ARM64 ve x86_64

Tek vCPU, TCG ve ayrı FAT imajları kullanıldı. Kabukta komutun yankısı,
çıkış kodu ve uygulamanın çıktısı denetlendi. PC kabuğunun PID satırı
doğrulandıktan sonra çıkarıldı. İki çıktı hem bağımsız beklentiyle hem
birbiriyle karşılaştırıldı. Konuk kapandıktan sonra Python okuyucusu
FSInfo, iki FAT kopyası, zincir uzunlukları, adlar ve içeriği denetledi.
2.000, 2.046 ve 2.047 iki yuvalı ad için bir sektörlük kümelerde sırasıyla
251, 256 ve 257 sektör gerekiyor. Sonuç sırasıyla 2.000, 2.046 ve hata.

Soket sınamasında geçici derleme her konuğun FAT imajındaki tek işareti
silerek ilk bağlantıyı düşürdü. Sonraki bağlantı olağan TCP ve HTTP yolunu
kullandı. İki konuk da 127.0.0.1'deki eşten beklenen sayfayı aldı.
Bozuk bekleme koşuluyla ikisi de çıkış 1 verdi. Gerçek ağ tanığı GET
yolunu kapsıyor. Okuyucunun gövde yazımı bağlantı kurulmasından sonra
başlıyor. Var olan dosya ve sunucu denemelerine yeni bütçe eklenmedi.

## 4. Kalan işler, küçükten büyüğe

1. **Küçük, Claude.** ARM64 avk_tus içinde 99'u E0 37'ye çevirip
   bırakmayı ve kesiti doğrula. Konukta olay ortak sürücüye ulaşmıyor.
2. **Orta.** Eski kişisel ayar yazıcısında yorum ve bilinmeyen anahtar
   korumasını, sonra ARM64 hata yönlendirmesini ayrı sınamalarla incele.
   Yönlendirme çekirdek işi, Claude.
3. **Orta, Claude.** Soket ve halka ömrünü kapatma sonrasında ölç.
   -105 beklemesi zaman kazandırır, asıl tahsis sorunu açık.
4. **Büyük, Claude.** Belge sürümü ve atomik okuma, 1 MiB üstü akış
   yazımı, blok birleştirmesi ve 256 sektör üstündeki FAT dizinleri için
   parçalı erişim. Sınırı yeniden artırmadan önce geçici bellek ölçülmeli.
5. **Ayrı projeler.** ext2 yazma kapsamı, sahiplik, kripto, çekirdek
   ayırıcısı, adres çevirisi ve sayfa tabloları. Son beşi Claude'a ait.

## 5. Masaüstünde kullanılmayan kod

Üretim girdileriyle oluşturulan nesne ve son x86_64 ELF dosyası
`llvm-nm -S` ile karşılaştırıldı. `tests/kusur283/boy.py` aynı
ölçümü yineler. Bağlayıcının elediği 308 metin simgesinin en büyük
onu iki ölçümde de aynı. Baytlar nesnedeki boydur.

| Sıra | Simge | Bayt |
|---:|---|---:|
| 1 | drivers.uygulama.ozet.ozet_sha256_blok | 4.585 |
| 2 | runtime.kem_kesirli.ks_coz | 1.489 |
| 3 | drivers.ps2.klavye_tr.klavye_ham_bayt | 1.144 |
| 4 | memmove | 1.023 |
| 5 | runtime.kem_kesirli.ks_bicim | 972 |
| 6 | kem_arac_kayit | 968 |
| 7 | kdl_dosya_ac | 862 |
| 8 | drivers.ag.bayt.ag_kopyala | 852 |
| 9 | kdl_dosya_parca_oku | 832 |
| 10 | drivers.ag.bayt.ag_saglama | 796 |

Bu 13.523 baytın son imaja katkısı zaten sıfır. Ortak tanımlar korundu.
İmajda kalan masa_parca_simge yolunda gereksiz kopyaları kaldırınca
simge 13.775 → 1.314 bayta, ELF 1.573.520 → 1.561.232 bayta indi.
1.572.864 tavanına göre açılan 11.632 baytın yarısı 5.816 bayt.
Belge değişiklikleri sonrasında net 80 bayt kullanıldı. Son ölçüm
x86_64 için 1.561.312, ARM64 için 1.379.320 → 1.371.272 bayt.
Bunlar dosya boyu, çalışma süresi kazanımı değil.

## 6. Kapı ve ek ölçüm turları

`make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kusur283`
üretim imajlarını hazırlıyor, PC boyunu denetliyor ve sektör sınaması ile
iki konuğu ortak 60 saniyelik sürede çalıştırıyor. Ek tanıklar
`tests/kusur283/soket.py` ve `tests/kusur283/boz.py` ayrı çalıştırılır.

Yalıtılmış üç yüklemenin her birinde 262.145 bayt, aynı içerik ve aynı
beklenen sonuç kullanıldı. Birinci tur yeni doğrulamalı sürüm, ikinci
tur hizalı sekiz baytlık karşılaştırma, üçüncü tur büyük metni doğrudan
son yerine okuma. Kısa ve hizasız okumada bayt yolu korunuyor. Sayaç
say115 ile kullanıcı ELF adres aralığında çalışıyor. Çekirdek ve disk
maliyeti sayıya dahil değil. Karışık dizin sınaması bu üç işe eklenmedi.

| Konuk ve iş | İlk | İkinci | Üçüncü | İlkten azalma |
|---|---:|---:|---:|---:|
| ARM64 önizleme ve tam açma | 10.558.694 | 6.888.971 | 3.842.137 | %63,61 |
| ARM64 metin | 10.033.711 | 6.363.988 | 3.300.768 | %67,10 |
| ARM64 ikili | 4.017.003 | 347.280 | 347.283 | %91,35 |
| x86_64 önizleme ve tam açma | 12.238.169 | 8.535.747 | 5.476.518 | %55,25 |
| x86_64 metin | 11.598.433 | 7.896.011 | 4.804.004 | %58,58 |
| x86_64 ikili | 3.980.061 | 277.639 | 277.667 | %93,02 |

İkili işte son iki tur arasındaki fark %3 altında, kazanım sayılmadı.
Son geçiş düzeltmesinden sonra eşitlik denetimi de okuyucu içinde.
Ayrı bozma sınaması ölçülen işin dışına alındı. Son koşumda ARM64
sırasıyla 3.776.793, 3.300.864, 347.381 ve x86_64 sırasıyla
5.394.771, 4.804.064, 277.721 komut verdi. Üçüncü turdan farkların
tamamı %3 altında. Bu tablo ilk doğrulamalı sürüme göredir. Doğrulamasız tabanla hız
karşılaştırması yapılmadı.
