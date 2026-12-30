# Dalga 232 ilerleme kaydı

Başlangıç 30 Aralık 12.39 TSİ. Görev commit’i 6f1a5b87f, kitaplık tabanı 699d706f7. Seçici için ilk commit, ölçüm için aynı kitaplık kullanıldı. Paralel çalışma eki gereği tam, geniş ve dayanıklılık takımları yok.

1. 12.45 · 90 satırdan C/son < %103 olan 40 satır nedenleriyle sıralandı. `make -j1 test_secili TABAN=6f1a5b87f` geçti. Beş hedef, BELGE15 OK, 178 komut, 1037 kayıt, atlama yok.
2. 12.46 · İlk 15 satırda küme için üç aday tek geçişte, tabloda kapasite maskesi, kısa tekrarda dörtlü tahsis, orta tekrarda ve kısa listede büyüyen tampon, ikinci sözlük baytı ve kısa sayı öneki. Üç boyda 30 satır ölçüldü. Küme 1,26 / 1,90 / 1,98 kat. Kısa zincirin ayrı sarma döngüsü (5,98 → 6,03 ns), iki mantıksal biriktirici ve 4–32 karşılaştırmalı üyelik denemeleri elendi. Lig 215 dizi, metin, JSON eşliği 4096’şar tur geçti. Dört stdlib dosyası için seçici yalnız tam takımı döndürdü. Paralel koşum eki gereği bu durumda seçili komut yerine bölüm kapıları kullanılıyor.
