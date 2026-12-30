# Küçük tanıklar ve düzeltmeler

Örnekleri ayrı ayrı dosyaya yazıp `build/codegen --check dosya.kem` ile okuyun.
İnsan çıktısı için çıkış 1, `--checkdump` için çıkış 0 beklenir.
Kod ve konum dökümde kalır. Yamalar [derleyicide](../../../selfhost/codegen.kem) uygulandı.
Düzeltme çiftleri [kısa kapıda](../../../tests/tani269/cift.py) bulunuyor.

## C269-001 · Yazılamayan hedef

```kem
işlev yaz(r: &Dizi<tam32>) { r[0] = 7; }
```

T022 zaten dizi öğesine yazan okura bir dizi öğesi seçmesini söylüyordu.
Atama denetimindeki salt okunur dalı artık değiştirilebilir başvuru istiyor.
Parametreyi değer olarak almak da bu tanığı düzeltiyor.

## C269-002 · Adaş çeşit ve eksik tip çifti

`m.kem` ve `n.kem` dosyalarına sırasıyla `genel çeşit V { A }` ve `genel çeşit V { A, B }` yazın.

```kem
kullan m; kullan n;
işlev f() {
    değişken a = m::V::A;
    eşleş a { n::V::A => {} _ => {} }
}
```

T001 iki tipi de göstermiyordu. Desen denetimi artık sınanan tip ile
desendeki çeşidi birlikte veriyor. İletide modül adı korunuyor.
`n::V::A` yerine `m::V::A` yazın.

## C269-003 · Bildirimin yeri

```kem
işlev al(x: Dizi<tam32>) {}
işlev f(a: Dizi<metin>) { al(a); }
```

T001 zaten iki tipi gösteriyordu. Parametrenin beklenen tipinin nereden
geldiği yazmıyordu. Tanı eklerine yerel tip düğümünün konumunu da koyun.
Bu örnekte `Bildirim: 1:14` ilk Dizi adına gider. İki öğe tipini eşitleyin.

## C269-004 · Komşu harf ve alan adı

```kem
yapı Kare { kenar: tam32; }
işlev f(k: Kare) { k.kenra; }
```

T009 yalnız yazılan adı veriyordu. Komşu iki harfin yer değiştirmesi de
aranıyor. Tek görünür eşleşme varsa `kenar` öneriliyor. İki aday, gizli
alan ya da çok kısa ad için seçim yapılmıyor.

## C269-005 · Tek yanlış, iki tanı

```kem
yapı Kare { kenar: tam32; }
işlev f(){ değişken k = Kare { kenra: 1 }; }
```

T017 ve T012 iki tam başlık üretiyordu. Tek yanlış alanın önerisi gerçekten
eksik olan tek alansa T012 konumlu not olarak gösteriliyor. Başka alan da
eksikse ikinci başlık korunuyor. İki kipteki makine kayıtları değişmiyor.

## C269-006 · Yüklenemeyen modül

```kem
kullan kayip;
işlev f() { kayip::say(); kayip::oku(); yok(); }
```

T040 arkasında iki T016 yeniden modülü içe aktarmayı öneriyordu.
Yüklenemeyen yoldaki kullanımları ad, kod ve konumla kısa listeye taşıyın.
Bağımsız `yok` adı T002 olarak görünmeli. Modüle iki genel işlevi koymak
ve `yok` çağrısını kaldırmak iki ayrı düzeltmedir.

## C269-007 · Çift nokta ve yinelenen öğüt

```kem
işlev f(rr: &&tam32) { eşleş rr { 4 => {} _ => {} } }
```

T001 tam iki cümlelik açıklamayı genel tip kalıbına ekleyip iki nokta
ve üçüncü bir cümle basıyordu. Desen iletisini doğrudan gösterin.
`eşleş *rr` ile bir kat açın.
