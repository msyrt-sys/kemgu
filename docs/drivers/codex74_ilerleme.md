# Dalga 74 — Yük altında kararlılık

Başlangıç 20.12.2026 11.24 TRT. Dal `codex/dalga74`, görev `b1afc0ca`, üst dal `de2709a2`.
Tek ara takım kullanıcı talimatıyla bölüm 10 sonrasında. Ölçümlü takımlar Spark kilidini paylaşır.

## 1. Üretici ve tekrar aracı

- Bağımsız tohumlu işlemci işçileri, bellek ve döngüsel G/Ç. Kilit, en çok 1180 sn hedef süresi, PID ve çıkış kaydı. İlk üç kırmızının günlükleri, tanı yolları, tüm turların rc ve süreleri JSON'da. Atlamalar başarı sayılmaz.
- Kart doğrulaması ve 5 birim testi geçti. Sahte hedeflerin dizin adlarıyla çakışmasını .PHONY ile giderdim. Tam sayı bölmesi mutasyonu %50 yerine 0 verdi, test_yari kırmızı (make rc 2), geri alma yeşil.
- Makefile doğrudan test_tumu seçtiği için kayıt ayrı hazırlık commit'i. Harita bloğu üretilen satırlardan önceki son sabit blokta. Kayıt (287), kapsam, yüzey (2118) ve seçici denetimleri rc 0.
