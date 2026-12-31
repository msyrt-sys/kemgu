# Dalga 220 · H8 · 22 bölüm, 66 çözümlü alıştırma
Kitabın 155 programı ve 72 ret örneği geçti. README ile 156 program çalıştı.
235 tanının 231'i doğrudan üretildi. 235 düzeltme ARM64 nesnesine dönüştü.
417 işlev için 45 kaynak derlendi. 13 şablon çağrısının sonucu doğrulandı.
İlk program 42 ve 21 verdi. Kapanış kapıları geçti. Seçimli koşumu C220-005 durdurdu.

## Önce ve sonra

30 Aralık 2026 · Linux ARM64 · `codex/dalga220` · taban `e19e1e199`.
Görev dosyasının bulunduğu `31142629b` korundu.
[İlerleme ve kapılar](../../otomasyon/chatgpt/codex220_ilerleme.md) ·
[Eklenen sekiz belge](codex220_belgeler.tsv).

| Bölüm | Başlangıç | Teslim |
| --- | --- | --- |
| 1. Kitap | 18 ders, 54 çözüm, README ile 139 koşum | 22 ders, 66 çözüm, 156 koşum, 72 ret, 0 sınanmayan parça |
| 2. Sözlük | İleti dizini, her kod için zorunlu bir çift yoktu | 235 gerekçe ve iki kaynak kutusu, üç kip, 235 nesne |
| 3. Başvuru | İmza, sözleşme ve ayrı sınama kaynakları | 38 kaynak dosyasında 417 işlev, iki şablonda 13 işlev. Her satırda anlam, maliyet, panik ve çağrı |
| 4. İlk gün | Temiz klon provası 6 ve 3 değerlerini koddan alıyordu | Ek sınama değişikliği ve iki çıktıyı metinden okuyor. Boş dizinde ilk derleme ve dil sunucusu geçti |
| 5. Sadelik | 16. derste 20 sözcüklü bir cümle, ilk ders dizininde yeni derslerle birlikte beş eksik | 28 metinde en çok 18 sözcük, 26 kısaltma, altı sayı, 20 karar ve 69 iş bağlantısı |
| 6. Davranış | Tablo kaydı ile örneğin verdiği tanı ayrı izlenmiyordu | Dört erken tanı, bir sayaç sorunu, bir çift bildirim ve bir arka uç sınırı kaydedildi |

Cümle taraması ilk okuma yolundaki düz yazıyla sınırlı. Başlıklar ve
çizelgeler kısaltma taramasına girer. Kod çitleri söz sayısına katılmaz.
Masa turunda 17 tuş adımını kılavuzlarla karşılaştırdım. Kabuğun
iki yanıtı QEMU'da sınanan 36 komutluk dökümden geliyor. Altı uygulamanın
her adımını tek tek grafik oturumda yürüttüğüm anlamına gelmez.

## Ek havuz

İlk turda ölçülen üç eksik ikinci ve üçüncü turu belirledi.

- Sözlükte tek tanı veren örnek sayısı 225'ten 235'e çıktı.
  Üçüncü turda ilk nesne üretimi 234/235 verdi. P263 düzeltmesindeki
  yazmaç kısıtı düzelince 235/235 oldu. Toplama zinciri 998 işleçte,
  çeşit 256 varyantta kabul ediliyor. Bir fazlası reddediliyor.
- Başvuru kapısı önce çağrıların nerede olduğunu denetliyordu.
  İkinci turda 45 kaynağı derledi. Üçüncü turda iki şablonun 13 çağrısını
  çalıştırdı. Ağ içeren bağlı kaynaklar yalnız derlendi.
- Masa turunda denetlenen tuş adımları 6'dan 17'ye çıktı. Son turda
  kısaltma kapsamı 23'ten 26'ya, dizinden erişilen ders sayısı 17'den
  22'ye çıktı. Çözümlerin sırası da sınandı.
- `belge220` içinde 37 bozma beklenen nedenle reddedildi. Kitapta 3,
  tanılarda 9, başvuruda 9, kurulumda 3, sadelikte 13.

## Kalanlar

- [C220-001…004, 006 ve 007](codex220_yamalar/tanilar.md) · L011 yerine L013,
  P000 yerine P071, T015 yerine P013, T023 yerine P001 geldi.
  T040 ara kod kipinde iki kez bildiriliyor. Yazmaç kısıtı metin
  olsa bile nesne üretimi başarısız olabiliyor. Derleyiciye dokunmadım.
- [C220-005](codex220_yamalar/sayac.md) · `test_secili` içindeki konak
  grubunda `calistir_hiz185` 81 yerine 83 saklama sayıyor. Bağımsız
  koşumda da aynı sonuç var. Sayacı ve kabul koşulunu değiştirmedim.
- Geniş koşum kaydı olmadığı için yerleşim doğrulanmadı.
  Sabotaj envanterinde 972 kaydın 245'i statik olarak çözülemedi.
  Bunların dokuzu yeni dolaylı çağrı adayı. Bu sayılar başarılı
  bozma sayısına eklenmedi.
- Tam, geniş ve dayanıklılık koşumları başlatılmadı. Entegrasyon
  Claude'a ait. Fiziksel açılış, paket kurulumu ve Windows provası yok.
  Bu çalışma tek başına H8 sürüm onayı vermez.
