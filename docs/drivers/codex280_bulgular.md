- Kurulu Linux arşiviyle depo dışında 48 kılavuz komutu çalıştı.
- Araç, kitaplık ve çok modüllü program derlendi. Alıcı altı dosyadan yeniden kurdu.
- On beş yanlış kullanım reddedildi. Son çalışan program korundu.
- Tek bir giriş değişince bir, paylaşılan modül değişince iki ikili derlendi.
- Aynı dokuz hesap hatasının sırasıyla üçü, altısı ve dokuzu yakalandı.

# Dalga 280 · İlk proje

[İlk projeni kur, sına ve paylaş](../../belgeler/Ilk_Proje.md) ·
[İlerleme ve ölçümler](../../otomasyon/chatgpt/codex280_ilerleme.md) ·
[Kapı](../../tests/proje280/kapi.py)

## Önce ve sonra

Tabanda kurulum örnekleri ve depo içinde çalışan araçlar vardı.
Linux ilk saat arşivinde derleme ve çalıştırma var. Kurulu komutun
proje şablonu, sınama koşucusu veya belge üreticisi yok. Yeni
kılavuzda şablonun kendisi bulunuyor. GNU make bağımlılıkları izliyor,
KEMGU sınamaları çıkış koduyla sonucu bildiriyor, grep ve cut genel
işlevlerin açıklamalarını Markdown'a aktarıyor. Arşiv aynı kaldı.

Depo kökünde aşağıdaki komutu çalıştır. Paket hazırlığı yerel üreticiyi
kullanır. Her denemede yeni bir arşiv, yeni bir ev ve yeni bir çalışma
dizini oluşturulur. Landlock ile aynı yoldan depo Makefile dosyasının
okunamadığı doğrulanır. Derleyici ve çalışma zamanı kurulu paketten
gelir. Projeleri kurmak için ağ veya Git gerekmez.

```sh
make -j1 -f tests/drivers/Makefile.drivers calistir_proje280
```

| Proje | Programın sonucu | Sınamanın kapsadığı değerler |
|---|---|---|
| Komut satırı | 17 ürüne 3 koli | 17, 0 ve 7 ürün |
| Kitaplık | 2 koliye 19 lira | 2, 0 ve 166667 koli |
| Sevkiyat | 19 ürüne 33 lira | 19, 18 ve 25 ürün |
| Alıcı | 33, yerel değişiklikten sonra 26 | Aynı sınamanın yeniden çalışması |

Paylaşım arşivinde tam dört kaynak, bir yapım tarifi ve API belgesi
aranır. Her üye göndericinin dosyasıyla karşılaştırılır. Alıcı ayrı
dizinde tüm ürünleri yeniden oluşturur. Ayrıca pakette hazır gelen
indirim örneği 27 ve 36 yazdı. Bu örneğin sınaması ve genel imza
denetimi projelerin ortak tarifinden bağımsız.

## Yanlış kullanım

- Araçta eksik, boş, negatif, harfli, yedi basamaklı, çift ve satır
  sonlu argümanlar çıkış 1 ve tek satır kullanım iletisi verdi.
  Gerçek komut satırında 0, 1, 6, 000007 ve 999999 da denendi.
- Kurulu komutta eksik kaynak, eksik çıktı seçeneği, kaynak üstüne
  yazma ve dizin hedefi reddedildi. Kaynak değişmedi.
- Eksik modül, özel işlev, tanımsız ad ve yanlış dönüş tipi için
  sırasıyla T040, T041, T002, T020 geldi. Konumları iki çağrıda da
  doğrulandı. Her başarısız derlemeden sonra eski ikilinin baytları
  karşılaştırıldı. Sonunda ikili yeniden çalıştırıldı.

## Artımlı derleme

İki çalıştırılabilir dosya düzeyinde ölçtüm. Değişiklik yokken önceki
iki ürün de korundu. Yalnız ana program veya sınama kaynağı değiştiğinde
iki derleme yerine bir derleme yeterli oldu. Koli veya fiyat modülü
değiştiğinde iki derleme de gerekliydi. Her deneme aynı başarılı
durumun ayrı bir kopyasından başladı. Eşit zaman damgalarını önlemek
için önce kaynakları, sonra ürünleri geçmişe tarihledim. Değiştirdiğim
tek dosyayı güncel zamanla yazdım.

GNU make izindeki derleme satırları, ürünlerin değişim zamanları,
baytları, iki programın davranışı ve güncel belge birlikte denetlendi.
Modülün sözleşmesini değiştirdiğimde önceki beklentiyi taşıyan sınama
gerçekten 1 verdi. Tek bir ikilinin içindeki modüllerin ayrı nesnelere
derlenmesi ölçülmedi. Paylaşımlı konaktaki süreleri hız kazancı olarak
yorumlamadım.

## Ek havuz

İlk turda üç proje de birer hata buldu. Aynı dokuz değişikliği ikinci
ve üçüncü turda yeni girdilerle tekrar derledim. Her hücrede üç
değişiklikten yakalananların sayısı var.

| Sınama | İlk | İkinci | Üçüncü | İkinci ve üçüncü turda ayırt eden girdiler |
|---|---:|---:|---:|---|
| Koli | 1 | 2 | 3 | 0 üründe fazla koli, 7 üründe eksik koli |
| Fiyat | 1 | 2 | 3 | 0 kolide yanlış taban, 166667 kolide kesilen basamak |
| Sevkiyat | 1 | 2 | 3 | 18 üründe gereksiz koli, 25 üründe beşinci kolinin ücreti |

Örneğin yanlış tarife, taban 7 lira ve koli başına 6 lira aldığında
iki koli yine 19 tutuyor. Sıfır koli için 5 yerine 7 verdiği anda
ikinci turdaki sınama bunu yakalıyor. Kapı dokuz bozuk kopyayı da
sıfırdan derler. Derleme hatası, zaman aşımı veya beklenmeyen sinyal
başarılı bir yakalama sayılmaz.

## Kalanlar

- [C280-001](codex280_yamalar/C280-001.md) eksik modülün derlemede çift bildirilmesi.
- [C280-002](codex280_yamalar/C280-002.md) kurulu komutun yanlış kullanım iletisinde biçimleme seçeneğinin eksikliği.
- [C280-003](codex280_yamalar/C280-003.md) eksik çıktı dizininde kullanıcıya geçici dosya adının gösterilmesi.
- Kılavuz Linux için. Yeni akış ARM64 üzerinde sınandı. Başka bir
  makineye dosya gönderilmedi. Alıcı aynı konakta ayrı bir dizindir.
  Şablon açıkça listelenmiş yerel modüller ve tek satırlı açıklamalar
  kullanır. Derleyici sürümü veya kaynak zamanları geriye giderse
  kılavuzdaki tam yeniden yapım adımı gerekir.

## Kapanış ölçümü

Proje kapısı 60 saniye sınırında 8,60 saniye sürdü. Ek değişiklik
yokken 4,39 ms, ana girişte 191,77 ms, sınama girişinde 236,30 ms,
fiyat değişiminde 418,35 ms, koli değişiminde 386,15 ms ölçüldü.
[Kılavuzun 48 adımı ve çıktıları](../../otomasyon/chatgpt/codex280_ilerleme.md#kılavuzun-son-koşumu)
ayrı ayrı kaydedildi.

Paket263 iki QEMU konuğunu çalıştırdı. Konakta qemu-user yoktu.
x86_64 Linux derleyicisinin ELF biçimi ve yanlış konakta kurulumun
reddi denetlendi. Bu derleyiciyle program çalıştırma açık kaldı.
