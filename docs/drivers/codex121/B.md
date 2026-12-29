# B · Döngüye özel alan birikimi

H0/H4. Yerel adın br_ekle ve kdl_metin_biriktir yolundaki dört alanlı
yuvayı döngü önünde sıfırla. İlk ekleme eski metni kopyalar.
Yalnız yerel yapı değeri, aynı alan, değişmeyen ek, sayaç ve iki atama.
Başka bir okuma, çağrı veya iç içe döngü varsa eski yol korunur.
anlik() 12. turdaki değeri saklıyor. Dizi gözü ve kapanış hızlandırılmadı.

Yedi çift, her ölçü sekiz süreç ortalaması. Kullanıcı ms en az/ortanca.
n=2048, 4n=8192. Taban → yama.

| Konum | n | 4n |
|---|---|---|
| Alan | 0,497/0,501 → 0,190/0,230 | 4,510/5,634 → 0,054/0,160 |
| Göze | 0,358/0,519 → 0,492/0,604 | 3,608/5,074 → 4,846/5,850 |
| Kapanış | 0,115/0,258 → 0,108/0,367 | 4,358/4,473 → 4,345/5,191 |

Tabanda ilk üç bayt ve her turda dört bayt için toplam 3n+2n(n+1)
bayt kopyalanır. n → 4n tepe KiB alan 10104 → 141196,
göze 10152 → 141144, kapanış 10164 → 141144. Yamalı alan 1624 → 1680.
PGM resmi 5,179/6,339 → 0,124/0,178 ms, 173136 → 1592 KiB.
Gözede ve kapanışta gövde değişmedi. Süre farkından kazanç çıkarmadım.
IR2=IR3, 3531 denetim eşit. ASan altında üç konum, eski ad ve sınır 5/5.
