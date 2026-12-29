# Dalga 157

Taban `84f463e8`, başlangıç 07.39 TSİ. Paralel koşum eki gereği tam takım yok.
Seçici tam takıma düşerse yalnız izinli kapılar çalıştırılır.

1. 07.41 — 11 kimlik, H5.3 için iki yol. İlk `make -j1 test_secili TABAN=84f463e8` belge kapısını geçti, üretilen yüzey haritası bayat (rc 2). Yenileme kapanışta.
2. 07.51 — İmaj damgası, dosya/SOL/Unix soketi, ağ yankısı ve devam günlüğü. NVMe'siz OVMF kaydının izinli 542 satırı fikstür oldu. İki test geçti. Kopyada commit denetimini kaldırınca eski imaj testi kırmızı. Seçili rc 2, aynı üretilen tablo.
3. 07.52 — USB kaynağı, klavye ve fare gözlemleri isteğe bağlı ve süreli. Üç test geçti. Cevapsız fareyi geçti sayan değişiklik kırmızı. Seçili rc 2, aynı tablo.
4. 07.53 — Başlangıç ve bitiş örnekleri ile ara sayaçlar denetlendi. Dört test geçti. Yalnız son örneği okuyan sabotaj kırmızı. Seçili rc 2, aynı tablo.
5. 07.54 — 21 GOP adımı masa120.karar ile denetleniyor. 5 dk prova ve yapay 480 dk seri dizisi dahil altı test geçti. Eğilim kuralı kaldırılınca her turda bir sayfa kaybı testi kırmızı. Seçili rc 2, aynı tablo.
6. 07.55 — Günlükten özet ve altı sütunlu öneri bayt eşitliği doğrulandı. Yedi test geçti. Sabotaj kopyasına önce başlık dosyası taşınmamıştı, düzeltilince prova korumasını kaldırma 5 != 1 ile kırmızı. Seçili rc 2, aynı tablo.
7. 07.56 — İlk iki OVMF provası sıralı, USB 19/0, ikinci makinede NVMe 5/0 okuma/yazma. İmaj karmaları değişmedi. İki TCP yankısı doğru. M120 süreleri 306918 ve 314491 ms. 12 test geçti, kopan bağlantıyı başarılı sayma kırmızı. Seçili rc 2, aynı tablo.
8. 07.57 — Sürücü alt yapımı ile calistir_g6_157 12/12 (0,850 sn). Kayıt 964 kapı, kapsam 631/631. Uzun hedef yalnız dayanıklılık sınıfında. Seçili rc 2, aynı tablo.

Ek doğrulama 08.10 — `a71ac7bc4` temiz imajı ile `calistir_g6_157_uzun` 2/2 (07.57.38–08.10.05). 26+26 tur, 1092 karşılaştırma. Son kodla iki günlük de aynı sonuçları verdi. Yarım JSONL olayını kurtarma, parçalı SOL ve QEMU izinden fiziksel öneri çıkarmama eklendi. 15 test geçti. Tüm günlüğü kesme önce bozuk başlık hatası verdi, ek bayt eşitliği denetimiyle doğrudan kırmızı. Sanal kip korumasını kaldırma da kırmızı. Geçici öneri `durum.fiziksel` ile okundu.

9. 08.25 — [Bulgular](../../docs/drivers/codex157_bulgular.md) ve teslim denetimi. Ek havuz listelenmemişti. Üç ek test, fiziksel kayıt okuyucusu ve iki gerçek görüntünün piksel farkı ayrıca doğrulandı. Fikstüre altı sanal donanım işareti de alındı.

## Kapılar ve teslim

- Her bölümde `make -j1 test_secili TABAN=84f463e8` kullanıldı. İlk sekizinde harita bayattı. Tabanın 386 sayısına karşı üretici daha yeni kapı eklemeden 388 buldu. Kapanışta `make -j1 uretilenler_yenile` yalnız üretilen kapı haritasını değiştirdi. Sayılar 389 kısa ve 46 uzun kapı. Ayrı son commit bu haritaya ayrıldı.
- Yenileme sonrası seçili koşum belge15'te, `make -k -j1 test_secili TABAN=84f463e8` tekrarı belge15, S13 ve H2.2'de kırmızı (rc 2). İki görüntüde de 1478 piksel farkı, S13'te O0 ve O2 doğru sayı, H2.2'de tek satırlık eski kayıt. C157-006…008. Bu yollar kapsam dışında. `build/kabul157.diff` yalnız inceleme için üretildi. Testler ve hedef belgesi değiştirilmedi.
- Seçili koşumda `calistir_chatgpt_kopru` kart + 322 test, belge kapısı, kapı seçici, kayıt ve G6 geçti. `build/bol9tekrar.log` içinde atlama yok.
- `make -k -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_g6_157 calistir_kabul155 calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` son tekrarı 08.24.42–08.25.07. 15/15 (0,997 sn), kabul155 20/21, kayıt 964 kapı, kapsam 631/631, 65 güncel türev ve lint uyarısız. Yalnız kabul155 rc 2'ye neden oldu. `build/tes157.log` içinde atlama yok.
- İki tekrarlanabilir özet `build/g6_kosu/a71ac7bc4af00c41da68b413a87ef0a927ce9298/` altında, NVMe'siz oturum `usb/` içinde. Provalarda fiziksel öneri dosyasının yalnız başlığı var. Fiziksel donanım, dış ağ, tam takım, dal değişimi, birleştirme, rebase, push ve PR yok.
- Yaklaşık 46 dakika. Kapsam 13 yol. Görev dosyası aynı. Yeni dil veya derleyici değişikliği yok.
