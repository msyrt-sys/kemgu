# Dalga 240 · Masaüstü kapıları

30 Aralık 2026, 16.05 (TSİ). Başlangıç `9fcc9054f`, ebeveyn `f88e6c9c5` (h0/k119-onar).
Kapsam denetiminde ilk commit'ten sonraki fark esas alındı. Görev dosyası değişmedi.

- 16.07 · 89 kırmızı. Açık ve kapalı ELF üzerinde yeni denetim geçti. Her ikisinde satır simgesini silme, bölge çağrısı ekleme ve 32 bit yazımı kaldırma kırmızı.
- 16.08 · 100 kırmızı. Dört ayrı çocuk (PID 3–6) aynı fiziksel kökle çalıştı. Boş bit sayısı 36099. Hazır blok ve süreç tablosu denetime eklendi.
- 16.09 · 139 kırmızı. ARM64 üçüncü görüntü özeti geçti. Bütçede terminal 256 piksel, 0 glif. Hücre ve menü yollarına sayaç eklendi.
- 16.13 · Kılavuz, 12 nice işçisiyle 36 komut ve iki imajda geçti. Masa240 yedi birim sınamasında yeşil.

Paralel koşum eki gereği geniş, tam ve dayanıklılık takımları çalıştırılmadı.
`test_secili` için ilk seçim `tests/qemu/dalga43_profil.py` nedeniyle tam takımdı.
Seçiciye çalıştırma izni vermeden önce `python3 -B tools/kapi/kapi_secici.py --taban f88e6c9c5` kullanıldı.
