# D · Son birimden atıfsız sürücü işlevlerini çıkarma

H0. Kabuk aynı zamanda test/ornekler içindeki en büyük program.
Üçüncü bağımsız girdi için sonraki en büyük main sahibi kem_os.kem,
ek denetim için 18_fonksiyon_dili.kem kullanıldı. İlk üçü kendi
harness sıralarıyla birleştirildi. Boy metin IR'ının bayt sayısıdır.

| Girdi | Taban | Çift generic | Atıfsız gövde | Atıfsız metin | Yama sonrası |
|---|---|---|---|---|---|
| Kabuk | 12841904 | 0 | 207 · %3,231 | 83 · %0,001 | 12563361 · −%2,169 |
| Masaüstü | 6173027 | 0 | 172 · %7,845 | 83 · %0,001 | 5604648 · −%9,207 |
| ARM OS | 9936335 | 0 | 331 · %6,530 | 83 · %0,001 | 9152925 · −%7,884 |
| Dil | 100645 | 0 | 1 · %0,155 | 165 · %0,164 | 100645 |

İlk sayım tek geçişte hiçbir IR atfı olmayanları sayar. Dört girdide
$ adlı örnek yok. D.kem içindeki iki generic çağrı tek ayni$i32 üretti.
Yama yalnız açıkça kapalı ilan edilen son birimde drivers. önekli
doğrudan ve geçişli atıfsız gövdeleri ayıklar. Adresi alınanlar kalır.
Başka nesnenin bu adları çağırabildiği veya asm'nin ad oluşturduğu
birime uygulanmamalı. KEMGU IR yazımına bağımlı. Varsayılan yol değişmez.
Kazanç masaüstü ve ARM için. Kabukta tek başına önerilmez.

LLVM verify iki tarafta geçti. clang -O0 nesne text baytları kabuk
4926461 → 4867181, masa 2434033 → 2326081, ARM 2659330 → 2512130.
Bağlı imaj veya önyükleme ölçülmedi. ASan D.kem 42 ve sınır 5/5.
