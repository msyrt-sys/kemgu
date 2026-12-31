# Kitaptan sonra üç program

Depo kökünde Bash kullan. Önce derleyiciyi ve çalışma zamanı nesnesini
hazırla. Sonra üç dosyayı ayrı ayrı derle.

```bash
make -j2 build/kemgu build/kdl_runtime.o
for ad in mozaik sandik sudoku; do
    build/kemgu --check "examples/okur/$ad.kem" || break
    build/kemgu --llvm "examples/okur/$ad.kem" > "build/$ad.ll" || break
    clang -O1 "build/$ad.ll" build/kdl_runtime.o -pthread -lm -o "build/$ad" || break
done
```

## [Mozaik](mozaik.kem)

`build/mozaik '#../.##' sağ ayna` resmi saat yönünde çevirir.
Sonra sol ve sağ kenarları yer değiştirir. Çevre hesabı deliklerin
kenarlarını da sayar. Çapraz komşuların ortak kenarı yoktur.

```text
#.
.#
.#
alan 3
çevre 10
```

`/` satır ayırır. En çok 32 × 32 kare ve 16 işlem ver. `sol` saatin
tersine döndürür. `ters` dolu ve açık kareleri değiştirir.
`büyüt` dolu karenin dört komşusunu boyar. `aşındır` dört komşusu da
dolu olan boyalı kareleri tutar. `kenar` yalnız bu iç kareleri siler.
Çerçevenin dışı açıktır.

## [Sandık](sandik.kem)

`build/sandik ABC AC BA C CB` üç aday ve dört pusulayla başlar.
İlk pusula önce A’yı, A elenirse C’yi seçer. Her turda geçerli oyların
yarısından çoğunu alan kazanır. Kazanan yoksa en az oy alan elenir.
Bu örnekte son sırayı paylaşanlardan listede daha sağdaki elenir.
Tercihi kalmayan pusula tükenir.

```text
A=1 B=1 C=2 tükenen=0
elenen B
A=2 C=2 tükenen=0
elenen C
A=2 tükenen=2
kazanan A
```

Adaylara A–Z arasından 2–12 farklı harf ver. 1–256 pusula kullan.
Her pusula en az bir aday içermeli. Bir pusulada aday tekrarlanamaz.

## [Sudoku](sudoku.kem)

`build/sudoku '1.3..4..2..3.3.1'` dört satırı tek metin olarak alır.
Noktalar eksik rakamlardır. Her satır, sütun ve 2 × 2 kutu 1, 2, 3 ve
4’ü birer kez içerir. Birden çok çözüm varsa yalnız hepsinde aynı kalan
rakamları görürsün. Öbür kareler nokta kalır.

```text
çözüm 1
1234
3412
2143
4321
```

`123....4........` ile çözümü olmayan bir başlangıç dene.
`11..............` ise ilk satırda aynı rakamı iki kez verdiğinden
aramadan önce reddedilir.

Üçünde de geçersiz girdi `HATA` ile başlayan bir satır üretir.
[Bağımsız denetimi](../../tests/orta145/okur.py) ek girdilerle çalıştırmak
için `python3 -B tests/orta145/okur.py --ek` kullan.
