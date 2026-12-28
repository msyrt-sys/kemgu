# Dalga 132 bulguları

## C132-001 · Başvuru ve ABI

yerlesik.md 65 basamak seçimini, 85 hata ve eksi sıfır sonucunu, 86 kabul
gramerini, 102 önek okumasını ve alt çizgi silmeyi belirtmiyor. 103 konak
kaynağını anlatıyor. 141–150 arasında C yardımcısı yazdir_kesirli yok.
Geçerlilik için C int32_t (0/1), LLVM i1 bildiriyor. Çıplak gövde i1 kullanmalı.

## C132-002 · Donanım ve çıplak çağrı sınırı

ARM mevcut gizli_rndr_var ve gizli_rndr ile çalışıyor. x86 sürücüsündeki
rastgele_x86_donanim_baytlari, Dizi döndüren normal işlev. Çıplak çağrı
E013, normal sarmalayıcı ise --tahliye ile i64(ptr) üretiyor. Gereken
i64(). Özel rx_sayi dışa açık değil. Bu yüzden mevcut rastgele_x86_kaynak
CPUID seçimi kullanıldı. Aynı donanımdan tek sözcüğü alan iki komut ve
CF denetimi çıplak girişte de var. Ayrı bir üreteç, saat veya sabit yedek yok.
