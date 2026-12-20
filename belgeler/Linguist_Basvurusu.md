# KEMGU için Linguist başvuru hazırlığı

**Durum 20 Aralık 2026.** Hazırlık paketi depoda. Başvuru yapılmadı.
Ekip, bağımsız kullanımı henüz yeterli görmüyor. Depodaki dosya sayısı
bağımsız proje sayısını göstermez.

## Paket

`tools/linguist/languages.yml` taslağındaki `source.kemgu` adı
`tools/editor/kemgu.tmLanguage.json` ile aynı. ACE için düz metin önerildi.
Renk adayı `#137C86` koyu turkuazdır. Beyazla okunabilir karşıtlık
sağlar. Altı basamaklı renk YAML'de yorum olmaması için tırnak içindedir.
Yerel ağaçta Linguist'in tam dil listesi yok. Bu yüzden rengin benzersizliği,
diğer renklerle mesafesi ve `.kem` uzantısının başka dilde kullanılıp
kullanılmadığı çevrimdışı doğrulanamadı.

`tools/linguist/samples/KEMGU/` içindeki örnekler aşağıdaki kaynaklardan alındı.

| Dosya | Kaynak | Gösterdiği özellik |
|---|---|---|
| kem_pci_adres.kem | runtime/mimari/x86_64/kem_pci_adres.kem | Çekirdekte bit işlemleri ve tür dönüşümü |
| girdi.kem | drivers/ekran/girdi.kem | Sürücüde dizi ve sınır kontrolleri |
| lexer.kem | selfhost/lexer.kem içindeki bayt ve üç sınıflandırma işlevi | Türkçe adlar ve mantıksal ifadeler |
| cg_generic_cesit.kem | test/cg_korpus/cg_generic_cesit.kem | Tür parametresi, çeşit ve eşleş |

## Başvuru öncesi kontrol listesi

- [ ] Linguist'in güncel CONTRIBUTING metnindeki bağımsız ve herkese açık
  depo / kullanıcı eşiğini yeniden kontrol edin. Hazırlık için en az 200
  ayrı depo ve 50 farklı kullanıcıyı araştırma hedefi olarak alın.
  Bunlar çevrimdışı doğrulanmış kabul ölçütleri veya elde edilmiş sayılar
  değildir. Çatalları, tek sahibin kopyalarını ve örnek amaçlı depoları
  ayırın. Gerçek kullanımlara bağlantı ve sayım tarihi ekleyin.
- [ ] Hak sahibinin izin verici lisans kararını alın. `tools/editor/LISANS_KARARI.md`
  seçenekleri gösterir. Örnekler için de dağıtım iznini doğrulayın.
- [ ] Grameri lisans ve üretim tarifiyle erişilebilir bir depoda sabitleyin.
  Linguist'in o sürümündeki gramer ekleme aracıyla kaydedin. Kapsam adını ve
  gramer revizyonunu denetleyin.
- [ ] Güncel dil tablosunda `.kem` ve `#137C86` arayın. Uzantı paylaşılıyorsa
  iki dilin örnekleriyle ayırt ediciyi sınayın. Örn. `işlev` ve `değişken`
  birlikteliğinin yanlış pozitiflerini karşılaştırın. Paylaşım yoksa
  sezgisel kural eklemeyin.
- [ ] Linguist'in renk çakışma testini çalıştırın. Aday reddedilirse
  listedeki komşularından yeterince uzak yeni bir renk seçin. Dil kimliğini
  upstream aracıyla üretin. Taslakta sabit bir sayısal kimlik ayrılmadı.
- [ ] Örnekleri, gramer yüklemesini, sınıflandırmayı ve Linguist'in kendi
  testlerini birlikte doğrulayın. Bu adımlar bitmeden paket yayımlanmasın.

## README için öneri

> Git `a44eba0c8552` kaynak ağacında yerel ölçümle kodun %51,17'si
> KEMGU. İlk üç dil aşağıdadır.
>
> | Dil | Dosya | Bayt | Pay |
> |---|---:|---:|---:|
> | KEMGU | 2.097 | 9.239.797 | %51,17 |
> | C | 204 | 3.793.567 | %21,01 |
> | Python | 751 | 3.442.132 | %19,06 |

Depo kökünde `python3 tools/editor/dil_istatistik.py --ref a44eba0c8552`
ile tabloyu yeniden üretin. Güncel HEAD için `--ref` seçeneğini kaldırın.
Otomasyon için `--json` kullanın. Yüzdelerin paydası tanınan tüm kaynak
dillerinin toplam Git nesne boyutudur. Çalışma ağacındaki geçici değişiklikler
ve yerel satır sonu dönüşümleri sonucu değiştirmez.

Bu yaklaşık ölçüm uzantılara ve Makefile adına bakar. C başlıklarını ve
.inc dosyalarını C sayar. Test kodu dâhildir. Belge ve satıcı dizinleri,
üretilen tablolar, bilinen veri fikstürleri, gramer çıktıları ve Linguist
örnek kopyaları kapsam dışıdır. Dizinler ve özel istisnalar betikte
`HARIC` ve `URETILEN` olarak listelenir. Yeni bir üreteç eklenince listeyi
gözden geçirin. GitHub Linguist kendi sınıflandırma kurallarını kullanır.
README ve .gitattributes bu öneriyle değişmez.
