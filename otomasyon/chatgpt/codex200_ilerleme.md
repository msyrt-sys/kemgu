# Dalga 200 ilerleme

30 Aralık 2026, codex/dalga200. Taban codex/dalga197 (2253ceebc), görev d6d9b6917.
Saatler TSİ. Tek QEMU ve en çok iki make işi. Paralel koşum ekine göre
tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

## 1. Harita

01.39–01.46. Önce 186, 193 ve 197 kâhinleri ve ölçüm kuralları okundu.
Üçer tur KVM, TCG ve Linux. On iki ayrı pencere, borudan türetilen geçiş
ve istem ölçüldü. Dört görüntü özeti üç ortamda Python hesabına eşit.
İlk PC deneyi sanal kart olmadan 31 döndü. E1000 ile dışa kapalı kullanıcı
ağı kuruldu, çift yalnız 127.0.0.1 UDP kullanır. Kaydırmayı bir satırdan
dörde çıkarınca 1386339448 → 1637519494 ile eski resimden ayrıldı.

Kendi kapısı ARM ve x86 TCG'de 12'şer pencere ve 4'er resimle geçti
(hazır ARM imajıyla 13,60 sn). İlk seçici önizlemesi eşlemesiz dosyalar
için test_tumu istedi. Harita eklendi. Paralel koşum ekindeki dar liste
uygulandı, test_secili'nin geniş şemsiyeleri çalıştırılmadı.
