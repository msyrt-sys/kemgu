On bölümde on programın çıktısı ve on hatalı programın on bir tanı başlığı doğrulandı.
On iki uygulama için 32 girdi ve 60 hatalı komut satırı sınandı.
Yalnız 127.0.0.1 üzerinden 12 TCP aktarımı ve ayrıca bir eksik dosya denendi.
Aynı 36 bozmanın yakalanma sayısı üç turda 26, 32 ve 36 oldu.
Üç tanı için küçük örnek ve yama önerisi hazırlandı. Derleyici değiştirilmedi.

# Dalga 252 · Kılavuzdan çalışan programa

[On bölüm](../../belgeler/kilavuz/README.md) ·
[Uygulamalar](../../belgeler/kilavuz/uygulamalar.md) ·
[Karşılıklar](../../belgeler/kilavuz/karsiliklar.md) ·
[Koşum günlüğü](../../otomasyon/chatgpt/codex252_ilerleme.md)

## Önce ve sonra

Tabanda kitap ve atölye örnekleri vardı. Bu dalgada tek sipariş
üzerinden dilin on konusunu izleyebileceğin bir yol eklendi. Her
bölümde önce çıktı, sonra hatalı bir program, derleyicinin gerçek
iletisi ve düzeltme var. Yedinci bölümde iki dosya ayrı ayrı yazılır.
T041 ve ardından gelen T002 birlikte karşılaştırılır. Konum satırları
geçici dosya yolları içerdiğinden tanı karşılaştırması sıralı ileti
başlıklarını kapsar.

[Kapı](../../tests/kilavuz252/kapi.py) olumlu örneklerde tip denetimi,
LLVM üretimi, Clang ile bağlama, çıkış kodu, standart çıktı ve boş
standart hata arar. Retlerde tip denetimi 1 ile bitmelidir.
[Uygulama tablosu](../../belgeler/kilavuz/uygulamalar.md) doğrudan sınama
girdisidir. Bir örneği ya da beklenen çıktıyı ikinci dosyaya kopyalamak
gerekmez. Linux ARM64 üzerinde son doğrudan koşum 2,191 sn sürdü.
60 sn bütçe içinde kaldı. Paylaşılan makinedeki süre farklarından
hızlanma sonucu çıkarmadım.

## En az hata yakalayan üç örnek

[Betik](../../tests/kilavuz252/boz.py) her uygulamanın üç geçici
kopyasını ayrı ayrı derler. Her değişimin kaynakta bir kez yer alması
gerekir. Derleme hatası veya zaman aşımı yakalama sayılmaz. Aşağıdaki
sayılar yalnız aynı 36 bozma için geçerlidir. Birinci turda tabloda
bulunan 24 girdi ve duyuru yazıcısının dört ağ girdisi kullanıldı.

| Uygulama | İlk | İkinci | Üçüncü | Ayırt eden ek girdi |
|---|---:|---:|---:|---|
| tepsi | 1 | 3 | 3 | 0 bardak |
| kasa | 1 | 3 | 3 | +2 ve +0 |
| fis | 1 | 3 | 3 | İptal ve ilk numara |
| mutfak | 1 | 1 | 3 | 0 bardak |
| pay | 2 | 2 | 3 | Tek kişi |
| teklif | 2 | 2 | 3 | 2,1,3 |
| saat, kuyruk, duyuru, raf, stok, tabela | 18 | 18 | 18 | İlk örnekler yeterliydi |
| **Toplam** | **26** | **32** | **36** | **8 ek girdi** |

Örneğin 17 bardak için fazladan bir bardak eklenmesi tepsi sayısını
değiştirmiyor. Sıfır bardakta ise bu yanlış yuvarlama bir tepsi veriyor.
Aynı girdi, sıfırı reddeden değişikliği de yakalıyor. İlk turdaki
eşitlikte bölüm sırasını kullandım. Üçüncü tur için sıralamayı ikinci
turun sonuçlarından yeniden çıkardım.

Ayrı bir denemede 60 hatalı komut satırından dokuzu kabul edildi.
Boş dizide raf döngüsü hiç çalışmıyor, üç metin programı da LF ve CR
karakterlerini çıktıya taşıyordu. Ortak modül satır sonlarını eliyor,
raf da boş metni ayırmadan reddediyor. Aynı 60 denemenin tümü artık
bir satır açıklama ve çıkış 1 veriyor.

## İletiler ve kalanlar

- [C252-001](codex252_yamalar/C252-001.md) · T020, seçimlik değer beklenirken kullanılan sonuç kurucusunu açıklamıyor.
- [C252-002](codex252_yamalar/C252-002.md) · T009 eksik alanı ve yapıyı adlandırmıyor.
- [C252-003](codex252_yamalar/C252-003.md) · L002 ikinci imha için de taşıma öneriyor.

Üçü de ileti bulgusudur. Yanlış derleme gözlenmedi. Kılavuz tanı
metnini birebir izlediğinden öneriler uygulanırsa örneklerdeki ileti
başlıkları da gözden geçirilmeli.

Ağ örneğinde Python tek iletilik bağlantıyı açıp kapatır. KEMGU
başlığı üretir ve alınan sabit dosyayı doğrular. Bu okuma biçimi
dosyanın işlem sırasında değişmediğini varsayar. Kalıcı bağlantıda
çerçeveleri ayırma ve genel amaçlı UTF-8 doğrulama ölçülmedi.

Sabotaj158 dinamik kopya değişimini aday olarak gösteriyor. Betik
eşleşme sayısını ve derlenmiş kopyanın davranışını ayrıca denetler.
Geniş takım çalıştırılmadığından yerleşim kaydı için uyarı var.

## Teslim

İstenen 11 kapanış hedefi geçti. Son seçimin ilk sekiz hedefi de
geçti. ChatGPT köprüsü kart ve 323 testi, QEMU 8 kaynak ve 178
komutu doğruladı. Dokuzuncu hedef olan konak şemsiyesi,
[C252-004](codex252_yamalar/C252-004.md) nedeniyle Onarım241'de durdu.
Başlangıç kopyası da aynı hatayı verdi. Öneri yalnız kopyada sınandı.
