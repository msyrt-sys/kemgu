| İş | Önce | Sonra | C |
|---|---:|---:|---:|
| bol_metin | 47.544 / 62.628 | 36.751 / 53.020 | — |
| say | 58.108 / 1.824 | 23.756 / 1.828 | — |
| indeks | 81.122 / 28.868 | 40.666 / 28.860 | — |
| son_indeks | 81.734 / 64.868 | 20.052 / 28.868 | — |
| bul_tum | 80.362 / 64.804 | 57.319 / 64.860 | — |
| JSON kaçışı | 26.869 / 26.084 | 12.762 / 13.980 | — |
| Dizin | 141.322 / 10.148 | 59.665 / 12.216 | — |
| Yazma (NUL yok) | 376.337 / 13.984 | 134.728 / 26.628 | — |
| Yazma (0…255) | 376.632 / 13.984 | 142.787 / 26.468 | — |
| Akım deneyi | 1.318.461 / 1.496 | 45.366 / 1.656 | 730.850 / 1.496 |

## A · H0 ve H4

Hücreler kullanıcı ve sistem CPU toplamı (µs) / tepe RSS (KiB). Nokta binlik ayırıcıdır.
Çizgi ayrı C karşılığı ölçülmediğini gösterir. H0'ın derleyici süreleri için bir kabul sonucu çıkarılamaz.
`python3 -Bu tools/derleme/olcum113.py` Linux wait4, izinli ilk çekirdek, clang -O2,
dönüşümlü beş koşunun ortancası. Derleme hariç, süreç açılışı ve girdi hazırlığı dahil.
İki yazma işinde 4 MiB okuma ve aynı veriyi üç defa yazma var. Metin kopyalarının bölge
ömrü boyunca kalması belleği artırıyor. 64 KiB sınırı tek dönüşümün tamponunadır.
Dizin için de tek bayt dizisi ek yer tutuyor, her adın sonunda tekrar strlen çağrılmıyor.

42 KEMGU dosyasında dosya ve metin çağrılarını taradım. Bayt yazma döngüsü yalnız
ikili_yaz ve kopyala'nın ortak yardımcısında. satir_yaz zaten metni bir defada yazıp LF ekliyor.
oku_satirlar tüm dosyayı bir kere alıyor. kirp ve yer_degistir doğrudan yerleşik.
bol, degistir_ilk ve kes_arasi değişen yolları kullanıyor. Çok baytlı arama KMP'de kaldı.
JSON kaçışı her adımda önek taramasını ve küçük ara metinleri kaldırıyor.
Regex motorunun durum geçişleri ve UTF-8 doğrulama anlamı değişmedi.

### C113-001 · Dosya yerleşikleri

`dosya_oku` NUL sonlu metin döndürüyor. C'deki dosya_oku_byte ve dosya_yaz_byte
derleyicide çağrılabilir yerleşikler değil. Satır sonunu aşan okumayı paylaşılan
tutamaçta geri veremeyiz. ikili_oku ve satir_oku bu nedenle olduğu gibi kaldı.

- Öneri `dosya_parca_oku(h: DosyaTutamacı, hedef: Dizi<dtam8>, en: tam32, satır: mantıksal) -> tam32`.
  En çok en bayt ekler. en pozitif olmalı. NUL sıradan bayt. Satır kipinde ilk LF dahil,
  sonrasını tüketmez. Pozitif sayı ilerleme, -1 veri almadan EOF, -2 hata (dizin dahil).
  Kısmi okumada hatayı kaybetme. Satırdaki NUL, son CR, kapanış ve eksik son LF kararları
  mevcut sarmalayıcıda kalır. Yalnız özel açılmış dosyada toplu yol kullanılmalı.
  Paylaşılan tutamaçta eski tek bayt çağrıları ve kilit aralıkları korunmalı.
- C113-002 için `dosya_parca_yaz(h: DosyaTutamacı, veri: Dizi<dtam8>, baş: tam32, boy: tam32) -> tam32`.
  Aralığı taşmasız denetle, NUL dahil tam bayt sayısını kullan, yazılan sayıyı veya hatada -1 döndür.
  Kısa yazma ve son boşaltma hatasını çağıran denetler. Bugün NUL içermeyen her 64 KiB'ye
  kadar aralık tek çağrı, NUL'lar tek tek yazılıyor. Tüm ikili içeriği tek çağrıda göndermek bu nedenle açık.
- Akım satırında 67.108.867 bayt, üç tur. Önce çalışma zamanı bayt çağrısı, sonra
  ayrı özel FILE üzerinde 64 KiB fread, C sütunu aynı FILE deneyi tek bayt fread.
  Bayt sayısı, toplam ve LF sayısı aynı. Bu kaba üst sınır, diziye ekleme ve satır
  ayırma maliyetlerini içermez. Çalışma zamanı değiştirilmedi.
