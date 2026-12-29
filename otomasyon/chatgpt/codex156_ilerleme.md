# Dalga 156 · Yerel ilerleme

Taban `40901f7377016876e755b8c6df089d934128cce2`, 29.12.2026, TSİ.
Paralel koşum eki ve görev gereği en çok -j2, QEMU ve tam takım yok.
Seçim için her adımda `python3 -B tools/kapi/kapi_secici.py --taban 40901f73`
ile önce hedefler okunur. Yasak hedefi çağıracak test_secili yürütülmez.

- [x] 1 · 07.37–07.40. Taban kabul155 21/21. Kayıtlı 58 satırda
  3 karşılandı, 37 açık, 15 ölçülmüyor, 3 karar. On beşinin boşluk ve
  kaynakları bulgulara yazıldı. Seçici belge15 ile QEMU çağırıyor.
- [x] 2 · 07.40–07.50. Bölüm 1 belge_kapisi 9/9. C arşivinin
  ortak kabukta iki 7'li tekrarında en küçük süreler ve en büyük
  RSS'ler ilk kümede bulundu. İlk derleme_olcum
  C oranları 0,64990 / 0,99606 / 0,52586 / 1,02060, dört sert sınır
  geçti. Ayrı iş birimi ölçümü 4,000 ve 2,333 ile kırmızı (rc 2,
  sabit False), dolayısıyla takım kanıtı olarak kullanılmadı.
  Üç birim testi geçti. Dört eşiği birer birim aşma, yabancı tür,
  eksik ve çift kayıt yakalandı. Seçim bu bölümden itibaren test_tumu.
- [x] 3 · 07.50–07.53. 7/7 test, dokuz inceleme hükmü ayrı ayrı
  bozuldu. DRF tanığı, cümle, olumlu örnek, kapanış ve Hız bozumu
  yakalandı. İlk çıktı çiti bozumu önce cümle karmasında yakalandı,
  ardından olumlu blok tek başına çıkarılıp örnek denetimi doğrulandı.
  Açık görevler Sırada dışında da bulunuyor. Seçim test_tumu.
- [x] 4 · 07.53–07.55. 11/11 test. Eksik CI işi, farklı commit,
  çift kimlik, taşınmış etiket, atlanan birleşme ve tek açılış
  reddedildi. Dış kayıt eklenmedi. Seçim test_tumu. İkinci derleme
  koşusunda da C sınırları 4/4, önceki iş birimi 4,167 ve 2,222 ile
  kırmızı. Tohum karması sabit kontrol kaydıyla farklı.
- [x] 5 · 07.55–07.56. 12/12 test. Anahtar kapısı 46/46. D-492
  çıkarımı 41, eski C ve bugünkü tablo 46, kümeler eşit. Değişik
  sözcük dizini yakalandı. H2.2 eşik 41 ve karar bekliyor.
  Seçim test_tumu.
- [x] 6 · 07.56–07.58. 846 erişilebilir tariften sentetik --takim
  günlüğü. İlk denemede kirli tools/kabul H8.8'i bayat gösterdi.
  Örnek sayısına metin içi açıklama da girmişti, dil okuyucusuyla
  117 gerçek blok sayıldı. Seçim test_tumu. Köprü rc 0, kart + 322
  test, 324 doğrulama satırı, 0 atlama.
- [x] 7 · 07.58–08.01. Bölüm 6 temiz commit ile 14/14 ve 11
  otomatik kapanış. kabul155 genişletildi. Ek iki test doğrudan
  dört aşımın üst hata listesine gittiğini ve ABI sayacının gerçek
  hatayı örtmediğini denetler. Bellekte 12/12 ayrı kod bozumu
  yakalandı. İlk üretilenler denetiminde test/ornekler dizin adı
  tüm güncel örnekleri ölçüm girdisi gibi gösterdi. Yalnız birleştirilen
  dosyaları açmak T040 verdi. Arşiv kabuğunun kendi dizinini ithallerle
  açınca iki kip de 0, LLVM 12.517.923 bayt. Seçim test_tumu.
- [x] Ek doğrulama · 08.01–08.04. Görev 156 ayrı ek havuz vermiyor.
  İki korpusta açık karşı örneği doğrudan denedim. Eksik G listesi
  de reddedildi. Kayıt, kapsam, üretilenler ve lint rc 0. Taban ölçeri
  aynı kabukta rc 0. C için üçüncü 7'li tekrar daha düşük süre verdi,
  21 ham çiftin tümü saklandı. Yeni kimlikle derleme_olcum rc 0,
  C-SON-SERT 4/4, tohum 0,873 ve 0,873, ölçek 3,83 ve 3,88.
  Önceki başarısız iki deneme üstte tutuldu. Seçim test_tumu.
- [x] 8 · 08.04–08.06. Hedefin kayıtlı tablosu --kayitli --md
  çıktısından üretildi. 58 maddede 4 karşılandı, 45 açık, 0 bayat,
  5 ölçülmüyor, 4 kullanıcı kararı. Dış koşu beyanı yok. Kabul
  günlüklerinde 12 sabotajın başarı satırı da zorunlu. Son kabul155
  4,59 sn duvar, 1,25 + 0,41 sn CPU, 18 + 21 test, 12/12 kod bozumu.
  Tek başına kapı çıktısının kanıt okuyucusundan geçtiği de doğrulandı.

## Kapanış

29 Aralık 2026, yaklaşık 29 dk. Yerel komutlar ve sonuçlar aşağıda.
Var olan selfhost/konak.kem dosyasına yazmamak için kök make çağrılarında
`-o selfhost/konak.kem` kullanıldı.

- `make -j2 -f tests/drivers/Makefile.drivers calistir_kabul155` rc 0.
- `make -j2 calistir_derleme_olcum` son koşu rc 0. İlk iki kırmızı
  ve sabit kontrolün devre dışı kalması yukarıda açıklandı.
- `make -j2 calistir_chatgpt_kopru` rc 0, 322 test ve kart.
- `make -j2 calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint`
  rc 0. 140 belge, 961 kapı ve 94 gerekçeli istisna, 631/631 çağrı,
  65/65 güncel türev, 0 yenileme. Atlama yok. Lint içindeki yapay
  sızıntı ve imleç deneylerinde kırmızı beklenen sonuçtur.
- Dalga tabanı 40901f73. Yalnız izinli 17 yol, son commit yalnız
  hedef belgesinin tablosu. Seçim test_tumu olduğu için çalıştırılmadı.
  Tam takım, QEMU, dış ağ, fiziksel makine, push, PR ve birleşme yok.
  C156 derleyici bulgusu yok.
