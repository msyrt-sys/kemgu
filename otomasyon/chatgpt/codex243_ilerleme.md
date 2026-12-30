# Dalga 243 · yerel ilerleme

30 Aralık 2026, TSİ. Görev 43ef798ec, sabit taban f88e6c9c5. Paralel koşum ekindeki dar kapı kümesi geçerli. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

- 16.08 · 1. Ağırlığa göre ilk 30 kapı için tekil ölçümler başladı. Linux süreç ağacı, 40 ms örnek aralığı, taskset ve sinirli.sh. İlk ASan özeti 144 başarılı, 0 hata, 52 atlama, 4 izin ve 2 sızıntı muafiyeti. Temiz klon yönetici ve gerçek aygıt adımlarını dışarıda bıraktı.
- 16.10 · 1. İki olumlu sınama. Son konuk aralığını kapanışa taşıyan bozma ilk denemede eski içe aktarıma bağlı kaldı. Ayrı Python sürecinde doğru kopyayı yükleyince iş 11 yerine 4, kapanış 8 yerine 15 çıktı ve sınama kırmızı oldu. Seçici f88e6c9c5 üzerinde test_tumu önerdi, yürütülmedi.
- 16.11 · 2. ESP özel kopyası ve fsck dahil CPU 18 üzerinde saniye olarak ilk kurulum 0,11184. Paylaşımsız 0,10257 / 0,09767 / 0,09892. İsabet 0,05983 / 0,05781 / 0,05929. Yedi disk özeti aynı. İçerik ve seçenek değişimleri, kirli kopya ve bozuk paket denetlendi.
- 16.14–16.15 · 3. CPU 18,19 üzerinde aynı özel imajlarla ilk üç süreç senaryosu 19,948 / 25,620 sn, ortak açılış 11,744 / 11,758 sn. Her iki yolda beş gerçek program, aynı çıktılar ve çıkışlar, PID sırası açılış başına doğrulandı. İlk iki senaryonun sonunda ps -kaynak, pwd, ls /ram, son PID, boş çerçeve, ekran ve disk ölçümü. İmajda alan adını, süreçlerde turu, PID artışını veya çerçeve denetimini düşüren dört ayrı bozma kırmızı. Bölüm 2 ve 3 seçici önizlemesi tam takıma düştü.
