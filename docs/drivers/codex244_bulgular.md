# Dalga 244 · Linux'ta ilk saat

- ARM64 Linux arşivi 66 dosya ve 50 kitaplık modülü içeriyor.
- İki üretim bayt bayt aynı. Kurulum için depo ve make gerekmiyor.
- Boş evde 17 adım geçti. İki dosyalı proje kaldırma sonrasında da 27 ve 36 yazdı.
- İki ek turda ilk denemelerin kaçırdığı altı bozmanın altısı da yakalandı.
- Tabanda da görülen iki hata [belge154](codex244_yamalar/C244-001.md) ve [HIZ175](codex244_yamalar/C244-002.md) kapılarında kaldı.

## Yerel üretim

Depo kökünde aşağıdaki iki hedefi ayrı ayrı çalıştır. İlki arşivi
`build/` altında bırakır. İkincisi iki yeni arşivi geçici dizinlerde üretir.
Geliştirici için Git ve make, yalıtım için Landlock, istemci deneyi için
Node.js gerekir. Node.js yoksa bu alt deney atlama bildirir.
Son kullanıcı [paket kılavuzunu](../../tools/kurulum/Kurulum.md) izler.

```sh
make -j1 -f tests/drivers/Makefile.drivers paket244
make -j1 -f tests/drivers/Makefile.drivers calistir_kurulum244
```

## Önce ve sonra

| Alan | Taban | Ölçülen sonuç |
|---|---|---|
| Arşiv | 143 üreticisi dil ve iki konuk imajını birlikte kuruyor. Listede 42 stdlib modülü var. | Sadece dil için iki ayrı çalışma zamanı derlemesi, 49 stdlib modülü ve kütüphane/dizi.kem. Zaman, sahip ve sıralama denetlendi. |
| Kullanıcı dizini | 143 kurucusunda özet, kilit ve kurtarma var. | Aynı kurucu pakette. Boş hedefi kaldırdı. Mevcut dosya, kırık bağ, düzenlenmiş örnek ve ek not korundu. |
| Clang | Başlatıcı yalnız komutun varlığına bakıyordu. | Yok, 14, çözümlenemeyen sürüm, geçersiz çıkış kodu, 15 sınırı ve eksik LLD. Derleme ve bağlama gerçek 18.1.3 ile. |
| İlk saat | Tek dosya ve ayrı kitap dersleri. | README, 12. ve 14. derslerden örnekler. Kitaplıktan 1 ve 3, projeden 27 ve 36. |
| VS Code | 143 paketindeki VSIX. | Aynı VSIX, kullanıcı ayarı, varsayılan yolda gerçek sunucu ve istemci. Türkçe metinde UTF-16 konumu, T002 ve düzeltme. |
| Kapı | Ayrı kısa Linux kurulum deneyi yoktu. | Konak şemsiyesinden erişilen 60 saniye sınırlı kapı. |

`belgeler/KURULUM.md` zaten var. Yalnız harf büyüklüğü farklı bir
dosya bazı dosya sistemlerinde aynı yola yazılır. Bu yüzden kılavuzun
kaynağı araçların yanında. [İlk gün](../../belgeler/Ilk_Gun.md)
buraya bağlanıyor. Arşivde kılavuzun adı `Kurulum.md`.

## Ek havuz

Seçim ölçüsü, çalışan fakat yanlış davranan paketin yakalanmasıydı.
İlk turda üç alanın her biri yeni karşı örneği kaçırdı. İkinci turda
aynı üç bozmada 0/3'ten 3/3'e çıkıldı. Üçüncü turda aynı alanlarda
üç yeni bozma önce 0/3, sonra 3/3 verdi.

| Alan | İkinci tur | Üçüncü tur |
|---|---|---|
| Biçim | Girdiyi aynen yazan komut. Bozuk biçimden beklenen metne ve 21 çıktısına geçiş ölçüldü. | Her biçimi onaylayan denetim. Yazmadan önce ret, sonra kabul ölçüldü. |
| Araç | 15'i de reddeden eşik. Sürüm taklidiyle sonraki LLD denetimine erişim ölçüldü. | 18 yazıp hata dönen sorgu. Hata kodu yok sayılınca kapı düştü. |
| Düzenleyici | İstemcinin sunucu yerine yardımı açması. VSIX içindeki JavaScript doğrudan çalıştırıldı. | Düzeltilmiş metin yerine hatalı metin gönderen istemci. İkinci tanı listesinin boş olması arandı. |

## Teslim ölçümü

Arşiv 1.794.649 bayt. Üretim ve kapı birlikte 7 saniye sürdü.
İki üretimde de aynı 66 üye ve aynı 50 modül doğrulandı.
Kurulum kapısında atlama yok. İki ek tur dahil 21 bozma yakalandı.
[İlerleme notu](../../otomasyon/chatgpt/codex244_ilerleme.md) kapıların
sonuçlarını, arşiv özetini ve seçili koşumu içeriyor.

## Kalanlar

Aynılık aynı konak, aynı derleyici girdisi ve aynı araç sürümleri için ölçüldü.
Başka bir dağıtım, glibc sürümü veya x86_64 konak denenmedi. Clang 15 paket
alt sınırı olarak seçildi. Gerçek 15 ile bağlama ölçülmedi. VS Code penceresi
yerine mevcut düzenleyici testinin olay arayüzü kullanıldı.
Arşiv yayımlanmadı. İmza ve lisans kararı alınmadı.
