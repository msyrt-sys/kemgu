# Dalga 161 · çevrimdışı kabul kaydı

Taban `0dc571f57`, dal `codex/dalga161`. Başlangıç 29.12.2026 09.14 TSİ.
Yalnız yerel Git geçmişi ve dosyalar. Tam, geniş ve dayanıklılık takımları
entegrasyona bırakıldı.

- [x] 1 · Beş kanıtın üreticisi, alanları ve geçerlilik koşulları
  tools/kabul/README.md içinde. Dış tabloya iki sütun eklendi. Fiziksel
  tablo değişmedi. Üç kayıt testi geçti. Kapı ve seçici bağı baştan kuruldu.
  09.19 · `make -j2 test_secili TABAN=0dc571f57` 147 sn, rc=2.
  Köprü kart + 322 test, kayıt 967 kapı, kanıt 3/3, sıfır atlama.
  Seçicinin önkoşulu üretilen yüzey haritasının bayatlığını yakaladı.
  Üretilen tablolar kapanışta tek commit ile yenilenecek.
- [x] 2 · 09.20 · JSON, açıklamalı etiket, G157 açılışı, PXE+USB ve G6
  takım özeti. Varsayılan çıktı öneri. 6/6 test geçti. Sonraki bölüm
  koşumlarında `make -j1 test_secili TABAN=0dc571f57` kullanıldı.
  Bu bölümde 13 sn, rc=2, aynı harita önkoşulu.
- [x] 3 · 09.21 · 9/9 test. İlk denemede serbest UART satırı G157'ye
  None aktardı. Satır konumunu koruyarak düzeltildi. İptal, tek sistem,
  yabancı depo, eksik imaj, sahte kabuk, hata ve atlama örnekleri reddedildi.
  Seçili koşum 12 ve 9 sn, rc=2, yalnız bekleyen harita.
- [x] 4 · 09.23 · 12/12 ve önceki 12 bozma geçti. D-984 sonrası
  ilk ebeveyn geçmişinde baş, ara ve uç eksikleri tam kimlikle ayrılıyor.
  Sabit eşik seçilmedi. Seçili koşum 11 sn, rc=2, bekleyen harita.
- [x] 5 · 09.24 · 15/15. Kayıtlı raporda 1 karşılandı, 50 açık,
  3 bayat, 0 ölçülmüyor, 4 kullanıcı kararı. Beş boş kanıt açık.
  Yerel origin/main güncellendiği için canlı listede 33 eksik birleşme
  vardı. Seçili koşum 10 sn, rc=2, aynı harita.
- [x] 6 · 09.25 · 16/16, 3,94 sn. Kılavuzdan alınan üç komutun
  önizleme, yazma ve yineleneni reddetme yolları ayrı geçici depoda
  sınandı. Seçili koşum 12 sn, rc=2, yüzey ve sürücü haritaları bekliyor.
- [x] 7 · 09.26 · 17/17 ve 4/4 bozma, 4,63 sn. Her bozmada yalnız
  beklenen sınamanın son hata satırı doğrulandı. Seçili koşum 10 sn,
  rc=2, bekleyen iki harita.
  - Commit denetimi kaldırıldı → depoda olmayan commit kabul edildi
  - Sonuç yok sayıldı → iptal edilen koşu kabul edildi
  - Bayatlık kapatıldı → bayat CI kabul edildi
  - Eksik birleşme gizlendi → eksik birleşme gizlendi
- [x] 8 · 09.40 TSİ · Kapanış. Yeni kapı doğrudan `test_tumu` ve
  `kapi_sinifi_diger` önkoşulu. QEMU veya ağ kullanmıyor. Tek başına
  5,04 sn, 18 sınama ve 4 bozma geçti. Kabul155'e bir boş rapor
  sınaması da eklendi. [Bulgular](../../docs/drivers/codex161_bulgular.md).

## Son doğrulama

- `make -j2 test_secili TABAN=0dc571f57` 551 sn, rc=0. Yedi hedef,
  sıfır atlama. `calistir_chatgpt_kopru` kart ve 322 test geçti.
  x86_64 QEMU belge kapısı 8 kaynak, 178 komut, 30 konu geçti.
- `make -j2 calistir_kanit161 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_kapi_secici calistir_kapi_yuzey`
  28 sn, rc=0. 967 kapı, 631 çağrı kalıbı, 65 güncel dosya.
  Bütçenin 58 koşucu sınamasında tek atlama var. ShellCheck kurulu değil.
- `make -j2 -f tests/drivers/Makefile.drivers calistir_kabul155`
  5,69 sn, rc=0. 156 için 18 sınama ve 12 bozma, 155 için 22 sınama geçti.
- `make -j2 -f tests/drivers/Makefile.drivers lint` 17,88 sn, rc=0.
- `durum.py --takim tools/kabul/takim.txt --json` çıktısındaki
  33 eksik birleşmenin tümü bağımsız `git log --first-parent --merges`
  ile aynı. Yerel origin/main ucu `6e5d5c0c2`. Eşik boş. Kayıtlı
  Markdown tablosu hedef belgesine eşit. Beş ölçütün tamamı kayıt bekliyor.
- Taban farkında 19 izinli dosya. Fiziksel kayıt değişmedi, dış
  kayıtta yalnız başlık var. Görev dosyası değişmedi. Üretilen iki
  harita ve kabul tablosu ayrı kapanış commit'inde. Toplam yaklaşık
  26 dakika. Görev dosyasında ayrı ek havuz tanımlanmamış.
