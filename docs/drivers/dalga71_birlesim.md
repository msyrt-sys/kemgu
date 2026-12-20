# Paralel dalları birleştirme

Entegrasyon betiğinde kaynakları birleştirdikten ve elle çözülen çakışmaları
indekse aldıktan sonra, birleşme commit’inden **önce** çalıştırın.

```sh
bash tools/kapi/birlesim_sonrasi.sh
git diff --stat
git diff --cached --stat
```

Betik çözümsüz Git kayıtlarında ve çift kapı desenlerinde durur. Çift desenin
iki konumunu da gösterir. İki dalın gerektirdiği kapıları tek satırda birleştirin,
önceliği kontrol edin ve betiği yeniden çalıştırın. Betik türevleri yeniler,
seçiciyi ve kayıtları doğrular. Dosyaları kendiliğinden indekse almaz.
Entegrasyon betiği yalnız incelenen değişiklikleri indekse alıp commit eder.

## İsteğe bağlı Git sürücüsü

Nitelik önerisini üretmek için aşağıdaki komutu kullanın.

```sh
bash tools/kapi/birlesim_sonrasi.sh --nitelikler
```

Çıktıyı gözden geçirip entegrasyon kopyasında `.git/info/attributes` içine
ekleyin. Takım genelinde kullanılacaksa aynı kurallar kök `.gitattributes`
için öneridir. Örneğin `/boot/kilavuz.dat merge=kemgu-uret`.
Tavan kaydı `tools/kapi/guvensiz.tsv` özellikle hariçtir. Artış otomatik
kabul edilmez. Her iki dalda elle düzenlenmiş çıktıları önce inceleyin.

```sh
git -c merge.kemgu-uret.driver=true merge --no-ff --no-commit "$dal"
bash tools/kapi/birlesim_sonrasi.sh
```

Sürücü çakışan türevin yerel kopyasını geçici olarak korur. Kaynakları
birleştirdikten sonra yenileme zorunludur. Betikte herhangi bir adım hata
verirse commit aşamasına geçmeyin. Kaynak çakışması varsa çözümden sonra
yenileme adımından devam edin. Hızlı ileri alma veya zaten birleşmiş dal
durumunda da tazelik denetimini çalıştırın.

## Yeni kayıtlar

- Dalganın tarifini `tests/drivers/mk/` altında ayrı bir `.mk` dosyasına yazın.
  Sıralı yükleme mevcut varsayılan hedefi ve önkoşul sırasını korur.
- `test/kapi_haritasi.d/` altında ayrı bir TSV kullanın. Dosya adı sırasına
  ve dosya içi sıraya göre ilk eşleşme kazanır. Özel kural genel desenden önce gelir.
  Tek bir sekmeyle ayrılmış desen ve boşlukla ayrılmış kapı adları kullanın.
- `make uretilenler_yenile` sonrasında `make calistir_uretilenler calistir_kapi_secici calistir_tarif_tasinabilir`
  çalıştırın. Windows yol ayracı için Python başlatıcısı `tools/kapi/konak.py` kullanılır.
