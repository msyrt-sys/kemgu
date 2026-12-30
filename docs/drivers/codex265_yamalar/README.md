# C265-001 · Seyrek satırda erişilemeyen hızlı kopya

[On satırlık örnek](C265-001.kem.in) için taban ve son derleyicide
aşağıdaki komutla aynı IR elde edildi.

```sh
/home/msyrt/sinirli.sh build/kemgu --llvm docs/drivers/codex265_yamalar/C265-001.kem.in > build/c265.ll
```

`satir` içinde %11 ve %36 aynı i yuvasının arada yazma olmadan
64 bite işaretli genişletilmiş değerleri. %37 = %36 + 1. %40,
%37 ≤ %11 soruyor. Bu değerler tam32'den geldiği için toplama
64 bitte sarmaz. %40 daima yanlış, %41 ile seçilen bb0 erişilemez.
34 işteki seyrek çarpımda aynı ilişki %64 üzerindedir.
Bu bir hız kaybı. Yanlış sonuç ya da eksik panik gözlemedim.

## Ayrı incelemeye öneri

`mon_sor` başlangıç indisini sol tarafın ilk değeriyle karşılaştırıyor.
`i < n` altında `x[i+1]` için aynı ispat geçmez. Ayrı bir sınır
denetimi çalışmasında sabit ofsetin alt ve üst ucunu 64 bitte
hesaplayıp son geçerli indisin boydan küçük olduğunu ve kaynak
aritmetiğin sarmadığını ayrıca kanıtmak gerekir. Olumsuz örnekler
için n elemanlı ve n+1 elemanlı dizileri, sıfır turu ve en büyük
tam32'yi ayırmak gerekir. Bu dalgada kapıya dokunulmadı.

## C265-002 · Altın sonuç aracı yorumdaki girişi program sayıyor

`tools/altin/sonuc.py` içindeki `kaynaklar`, stdlib/temel ve
test/ornekler için kaynakta “işlev main()” dizgisinin bulunmasını
yeterli sayıyor. Aşağıdaki iki satır aynı ayrımı gösterir.

```kem
/// işlev main() -> tam32 { ver 42; }
işlev f() -> tam32 { ver 0; }
```

Tabandaki denetli, karsilastir, matematik ve sayisal modüllerinde
sırasıyla 2, 1, 2, 2 örnek yorumda. Hiçbirinde giriş simgesi yok.
İki derleyicinin IR çıktıları dört dosyada birebir aynı.
`python3 -B tools/altin/sonuc.py --derleyici build/codegen --yenile --isci 1`
bağlamada dört kez “undefined reference to main” veriyor.

Öneri, kaynak seçimini yorum ve metinleri ayıran sözcük akışında
gerçek bir üst düzey işlev tanımına bağlamak. Araç testinde salt yorum,
metin içinde giriş adı, boşluklu gerçek tanım ve hem yorum hem tanım
bulunan kaynak ayrı ayrı sınanmalı. Araç ve kitaplık görev kapsamı dışında.
