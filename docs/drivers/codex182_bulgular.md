# Dalga 182 · takım ölçümü

`python3 -B tools/kapi/takim182.py ~/kemgu_benim/takim/ham.txt` ile okunan tarihsel döküm 1.518 satır. İlk başlangıçtan son bitişe 3.681,60 saniye, satırların toplamı 14.597,17 saniye. HTTP111 ile oturum104 rc=1. Süreleri hesaba dahil ettim. Bir tarifin içinde çalışan alt make de satır yazabildiğinden bu toplam işlemci süresi değildir.

## Ölçüm yöntemi

Sıralama tek tarifin duvar süresine göre. Örneğin sürüm143 iki satırda 28,33 ve 175,02 saniye sürüyor. Her kapıyı bir kez seçmek için sıralamada 175,02 kullanılıyor. Yerelde ARM64 üzerinde GNU time ile duvar, kullanıcı, sistem ve en yüksek RSS ölçülüyor. Çok satırlı tarifte süreler toplanıyor ve en büyük RSS alınıyor. RSS tek süreç tepesidir, eşzamanlı bellek toplamı değildir. Konuk bellek bütçesi ayrıca hesaplanıyor.
