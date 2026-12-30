# Dalga 267 · H7 sürücü konak süresi

31 Aralık 2026, İstanbul. Başlangıç 00.03. Dal `codex/dalga267`, görev 88267896b, taban `h0/k121` (0cb08bb52).
Son paralel koşum eki geçerli. Seçimi `python3 -B tools/kapi/kapi_secici.py --taban h0/k121` ile önizledim. Yalnız görev ve kapanış kapılarını çalıştırdım. Tam, geniş ve dayanıklılık takımları çalışmadı. Makine sınırı nedeniyle en çok iki make işçisi, aynı anda tek QEMU kullandım.

- [x] 1. Süre ve işlemci. 00.04’te başlayan `make -k -j1 calistir_surucu_konak` 702,08 sn, 00.15’te başlayan `-j2` 449,10 sn. Her ikisi de 77/77 tarif, çıkış 0. Alt hedefler [taban tablosunda](../../docs/drivers/codex267_once.tsv). En uzun üç seri iş Araç 222, dil kuralı 134 ve Paket 263.
- [x] 2. 00.27–00.29. İlk denemede henüz oluşturulmamış 267 dosyasının erken yüklenmesi make’i durdurdu. Bağlantıyı sonraki adıma taşıdım. İki işçiyle ayrı ayrı Araç 222 59,29 sn, Lig 215 24,88 sn, hedef131-kanit 9,26 sn, Kesirli 132 14,06 sn. Tümü geçti. Dört parçada 1.448 + 1.448 + 1.447 + 1.447 girdi ve sıfır fark, altı grupta 35 bozma, uzun ve ASan kipleri korundu. Bir parça silme, 2.048’i 2.047 yapma ve ASan’ı uzun koşuyla değiştirme kopyada kırmızı. İlk iki seçim harita kaydı öncesi tam takıma genişledi, çalıştırılmadı.
- [x] 3. 00.29. Lig 215 aynı iki işçiyle önbelleksiz 24,88 sn, boş depoyla 18,22 sn, sıcak 6,19 sn. Her seferinde 35 kırmızı, 90 ölçüm. Soğuk ve sıcak koşu sonunda 55 nesne. JSON ve metnin 23 ayrı ikilisinde üç yolun SHA-256 değerleri eşit. Anahtardan IR veya bayrak kaldırma, damgayı ayırma ve isabeti kapatma kopyada kırmızı. Harita tamamlanmadan seçici tam takım önerdi.
- [x] 4. 00.30. Önbellek kapalıyken iki işçiyle Lig 198 13,92 sn ve 19 bozma, Lig 202 15,75 sn ve 20 bozma. Tek ve çift sıradaki girdiler ayrı geçici dizinlerde, aynı yarıyı iki kez seçme kırmızı. Beş panik kapısı toplam duvar süresi 18,59 sn. Çıkış, stderr, yazma sırası ve zaman aşımı beklentileri aynı. Harita öncesi seçici yine tam takım önerdi.
- [x] 5. 00.31’de başlayan iki işçili soğuk koşu 428,29 sn. 00.38’de başlayan sıcak seri 530,02 sn, 00.46’da başlayan sıcak iki işçi 326,86 sn. [Son ölçümler](../../docs/drivers/codex267_sonra.tsv) 94 tarif içeriyor. Beş koşuda da 5.790 girdi aynı dört sonuç kümesinde, 320 KIRMIZI işaretinin metni ve çokluğu aynı, atlama yok. Makine paylaşımı yüzünden `-j4` ve `-j8` uygulanmadı. Seçim tam takıma genişledi.
- [x] 6. 00.52. `calistir_konak267` 0,19 sn, sekiz sınama geçti. Ayrı kopyada 12 bozma 12 kez kırmızı. Harita ve işaret ettiği dosyalar commit edildikten sonra `calistir_kapi_kayit` ve `calistir_kapi178` geçti. Seçici artık 17 hedef önerdi. Bunların arasında iki SSH kapısı da bulunduğu için son paralel koşum ekindeki kapı listesiyle devam ettim.
- [x] Ek havuz. 00.52’de başlayan ikinci turda Araç 222, Dil kuralı 134 ve Paket 263 sırasıyla 55,97, 34,99 ve 31,93 sn, 00.54’te başlayan üçüncü turda 55,75, 34,84 ve 30,83 sn sürdü. Altısı da geçti. [Bulgular ve ölçüm yöntemi](../../docs/drivers/codex267_bulgular.md).

## Kapanış

00.56–00.58. İlk geçişte `calistir_sabotaj158` bir eksik envanter satırı, `calistir_uretilenler` iki bayat harita bildirdi. İkinci hata `lint` önkoşulunu da durdurdu. `python3 -B tools/sabotaj/denetle.py --yaz` ve `make -j1 uretilenler_yenile` ile yeniledim. 25 sürücü satırında yalnız yeni kapı eklendi. Üç üretilen dosya en son ayrı commit’e ayrıldı.

Aşağıdaki son koşuların tümü çıkış 0 verdi. Kök make ile `-j2` kullandım. `calistir_kapi178` ve `lint` için ayrıca `-f Makefile -f tests/drivers/Makefile.drivers` verdim. Şemsiyenin beş koşusu yukarıda yer alıyor.

| Kapı | Duvar (sn) |
|---|---:|
| `calistir_konak267` | 0,21 |
| `calistir_takim243` | 2,03 |
| `calistir_kapi_kayit` | 2,80 |
| `calistir_sabotaj158` | 1,87 |
| `calistir_kapi178` | 2,74 |
| `calistir_kapi_kapsam` | 0,78 |
| `calistir_uretilenler` | 3,98 |
| `calistir_belge_baglari` | 0,91 |
| `calistir_tarif_tasinabilir` | 0,05 |
| `calistir_chatgpt_kopru` | 41,50 |
| `lint` | 5,69 |

Kayıt kapısı yenilemeden önce de sonra da geçti. Üretilen 65 dosya güncel. Sabotaj envanteri 1.196 kayıt, 467 çözülemeyen aday ve sıfır hata bildirdi. Geniş takımın ölçüm kaydı olmadığı için yerleşim ve yaş doğrulanamadı. Koşum sınırı nedeniyle geniş takım başlatılmadı. `lint` uyarısız geçti.

Ham günlüklerden üretilen 154 önce ve 282 sonra satırı commit edilen TSV dosyalarıyla bayt bayt aynı. 240 nesnenin damgası doğrulandı. Derleyici kusuru gözlenmedi. `-j4` altında dört dakika hedefi ve `-j8` karşılaştırması ölçülmeden kaldı.
