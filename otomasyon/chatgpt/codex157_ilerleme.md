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
