# Dalga 243 · yerel ilerleme

30 Aralık 2026, TSİ. Görev 43ef798ec, sabit taban f88e6c9c5. Paralel koşum ekindeki dar kapı kümesi geçerli. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

- 16.08 · 1. Ağırlığa göre ilk 30 kapı için tekil ölçümler başladı. Linux süreç ağacı, 40 ms örnek aralığı, taskset ve sinirli.sh. İlk ASan özeti 144 başarılı, 0 hata, 52 atlama, 4 izin ve 2 sızıntı muafiyeti. Temiz klon yönetici ve gerçek aygıt adımlarını dışarıda bıraktı.
- 16.10 · 1. İki olumlu sınama. Son konuk aralığını kapanışa taşıyan bozma ilk denemede eski içe aktarıma bağlı kaldı. Ayrı Python sürecinde doğru kopyayı yükleyince iş 11 yerine 4, kapanış 8 yerine 15 çıktı ve sınama kırmızı oldu. Seçici f88e6c9c5 üzerinde test_tumu önerdi, yürütülmedi.
- 16.11 · 2. ESP özel kopyası ve fsck dahil CPU 18 üzerinde saniye olarak ilk kurulum 0,11184. Paylaşımsız 0,10257 / 0,09767 / 0,09892. İsabet 0,05983 / 0,05781 / 0,05929. Yedi disk özeti aynı. İçerik ve seçenek değişimleri, kirli kopya ve bozuk paket denetlendi.
