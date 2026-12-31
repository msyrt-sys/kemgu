# Hata sözlüğü

İletinin başındaki kodu ara. Her başlığın ilk kutusu yanlış, ikincisi düzeltilmiş.
Her kutuyu ayrı bir klasörde **deneme.kem** adıyla kaydet. `// dosya:` varsa
her parçayı belirtilen adla aynı klasöre koy. `build/codegen --check --mimari arm64 deneme.kem`
ile denetle. `--check` yerine `--llvm` yazarsan ara kodu görürsün.
Her yanlış örnek `--check` ile yalnız bir tanı verir. `--checkdump` ile kodu,
satırı ve sütunu görebilirsin. Düzeltilmiş örnekte bu komut `OK` yazar.
Örnekler derleme birimidir. Giriş işlevi gerektirmezler. Aygıt ve
satır içi komut örneklerini çalıştırma.

Bir kodun başka nedenleri için [tanı dizinine](kitap/tani-dizini.md) bak.
**İlk tanı** notu varsa başlık ileti tablosunda kayıtlı olsa da
bu örneği daha erken bir denetim durduruyor. Bu ayrımı da sınadık.

## AS · Satır içi komut

### AS001

Satır içi komutun mimarisi hedefle uyuşmuyor. Mimari etiketini veya --mimari seçimini düzeltin.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: x86_64 şablon: "nop" } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" } } }
```

### AS002

Komut bu tipte bir değer alamaz. Kopyalanabilen basit bir değer kullanın.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" girdi("r", "x") } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" girdi("r", 1) } } }
```

## BL · Bölge

### BL001

Bölgeden alınacak öğenin tipi belirsiz. Hedefi *tam32 gibi bir işaretçi tipiyle bildirin.

**Yanlış**

```text
işlev f(y: yetki<Bellek>){ değişken p = bölge_al(y, 1); geri_al(y); }
```

**Düzeltilmiş**

```text
işlev f(y: yetki<Bellek>){ değişken p: *tam32 = bölge_al(y, 1); geri_al(y); }
```

### BL002

Bölge için argüman sayısı yanlış. bölge_al çağrısına bellek yetkisi ve öğe sayısı verin.

**Yanlış**

```text
işlev f(y: yetki<Bellek>){ değişken p: *tam32 = bölge_al(y); geri_al(y); }
```

**Düzeltilmiş**

```text
işlev f(y: yetki<Bellek>){ değişken p: *tam32 = bölge_al(y, 1); geri_al(y); }
```

## CP · Yetki

### CP004

Yetki için argüman sayısı yanlış. Kaynak ve izin değerlerini birlikte verin.

**Yanlış**

```text
işlev f(){ değişken y = yetki_olustur(1); geri_al(y); }
```

**Düzeltilmiş**

```text
işlev f(){ değişken y = yetki_olustur(1, 1); geri_al(y); }
```

### CP005

Aynı yetkiyi ikinci kez geri alamazsın. Yalnız bir kez tüket.

**Yanlış**

```text
işlev f(){ değişken y = yetki_olustur(1, 1); geri_al(y); geri_al(y); }
```

**Düzeltilmiş**

```text
işlev f(){ değişken y = yetki_olustur(1, 1); geri_al(y); }
```

### CP006

Ödünç yetki burada saklanabilir veya tüketilebilir. Yetkiyi yalnız ödünç alan bir işleme verin.

**Yanlış**

```text
işlev f(y: &yetki<Dosya>){ geri_al(y); }
```

**Düzeltilmiş**

```text
işlev f(y: &yetki<Dosya>){  }
```

## CT · Sabit süre

### CT001

Koşul gizli bir değere bağlı. Sağdaki karşılaştırmayı yalnız baştan açık veriyle kullan.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32>){ eğer x == 0 {} }
```

**Düzeltilmiş**

```text
işlev f(x: tam32){ eğer x == 0 {} }
```

### CT002

Gizli indis erişim yerini açığa çıkarır. Açık bir indis kullan ve sınırı denetle.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32>){ değişken d: Dizi<tam32> = [1]; d[x]; }
```

**Düzeltilmiş**

```text
işlev f(d: Dizi<tam32>, i: tam32){ eğer i >= 0 ve i < dizi_boyut(d) { d[i]; } }
```

### CT003

Gizli değer açık tipe geçemez. Hedefin tipinde sabitsüre etiketini koruyun.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32>){ değişken y: tam32 = x; }
```

**Düzeltilmiş**

```text
işlev f(x: sabitsüre<tam32>){ değişken y: sabitsüre<tam32> = x; }
```

### CT004

Bölme süresi gizli değere bağlı olabilir. Sağdaki örnek yalnız baştan açık veri için geçerli.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32>){ x / 2; }
```

**Düzeltilmiş**

```text
işlev f(x: tam32){ x / 2; }
```

### CT005

sabitsüre_olustur için argüman sayısı yanlış. Tek bir değer verin.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32>){ sabitsüre_olustur(); }
```

**Düzeltilmiş**

```text
işlev f(x: sabitsüre<tam32>){ sabitsüre_olustur(1); }
```

### CT006

Bu tip sabit süreli işleme uygun değil. İç tip olarak bir tamsayı seçin.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32>){ sabitsüre_olustur("x"); }
```

**Düzeltilmiş**

```text
işlev f(x: sabitsüre<tam32>){ sabitsüre_olustur(1); }
```

### CT007

'ifşa' gizli bir değer bekliyor. Yalnız açıklanmasına izin verilen sabitsüre değerini verin.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32>){ ifşa(1); }
```

**Düzeltilmiş**

```text
işlev f(x: sabitsüre<tam32>){ ifşa(x); }
```

### CT008

Kaydırma miktarı gizli. Miktarı açık bir parametre olarak al ve çağırırken 0…31 arasında tut.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32>){ x << x; }
```

**Düzeltilmiş**

```text
işlev f(x: sabitsüre<tam32>, i: tam32){ x << i; }
```

## DRF · Görev ve kanal

### DRF001

Görev için işlev bekleniyor. Parametresiz bir işlev veya kapanış verin.

**Yanlış**

```text
işlev f(){ eşleş görev_başlat(1) { tamam(g) => { görev_birleştir(g); } hata(m) => {} } }
```

**Düzeltilmiş**

```text
işlev f(){ eşleş görev_başlat(|| 1) { tamam(g) => { görev_birleştir(g); } hata(m) => {} } }
```

### DRF002

Birleştirilecek değer görev değil. görev_birleştir çağrısına görev<T> verin.

**Yanlış**

```text
işlev f(g: tam32){ görev_birleştir(g); }
```

**Düzeltilmiş**

```text
işlev f(g: görev<tam32>){ görev_birleştir(g); }
```

### DRF003

Gönderme hedefi kanal değil. Bir kanal veya gönderen ucu kullanın.

**Yanlış**

```text
işlev f(k: kanal<tam32>){ kanal_gönder(1, 1); }
```

**Düzeltilmiş**

```text
işlev f(k: kanal<tam32>){ kanal_gönder(k, 1); }
```

### DRF004

Alma kaynağı kanal değil. Bir kanal veya alan ucu kullanın.

**Yanlış**

```text
işlev f(k: kanal<tam32>){ kanal_al(1); }
```

**Düzeltilmiş**

```text
işlev f(k: kanal<tam32>){ kanal_al(k); }
```

### DRF005

Dondurulacak değer değiştirilebilir başvuru değil. 'dondur' çağrısına &değişken T verin.

**Yanlış**

```text
işlev f(){ değişken x = 1; dondur(x); }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 1; dondur(&değişken x); }
```

### DRF006

Kanalın öğe tipi belirsiz. Değişkeni kanal<tam32> gibi bir tiple bildirin.

**Yanlış**

```text
işlev f(){ değişken k = kanal_oluştur(1); }
```

**Düzeltilmiş**

```text
işlev f(){ değişken k: kanal<tam32> = kanal_oluştur(1); }
```

### DRF007

Alan ucundan gönderim yapılamaz. Gönderen ucunu veya kanalı kullanın.

**Yanlış**

```text
işlev f(k: kanal<tam32>){ kanal_gönder(alan(k), 1); }
```

**Düzeltilmiş**

```text
işlev f(k: kanal<tam32>){ kanal_gönder(k, 1); }
```

### DRF008

Göreve veya kanala başvuru aktarılamaz. Başvuru yerine değeri taşıyın.

**Yanlış**

```text
işlev f(){ değişken n = 1; değişken r = &n; eşleş görev_başlat(|| *r) { tamam(g) => { görev_birleştir(g); } hata(m) => {} } }
```

**Düzeltilmiş**

```text
işlev f(){ değişken n = 1; değişken r = n; eşleş görev_başlat(|| r) { tamam(g) => { görev_birleştir(g); } hata(m) => {} } }
```

## E · Dönüşüm ve küresel değer

### E001

Dönüşüm tekkez<T> üretemez. Değeri tekkez_olustur ile sarın.

**Yanlış**

```text
işlev f(){ değişken x = 1 olarak tekkez<tam32>; imha(x); }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = tekkez_olustur(1); imha(x); }
```

### E002

Dönüşüm bu tipler arasında tanımsız. 'olarak' ile sayı veya karakter tipleri kullanın.

**Yanlış**

```text
işlev f(){ "1" olarak tam32; }
```

**Düzeltilmiş**

```text
işlev f(){ 1 olarak tam32; }
```

### E003

Dönüşüm tekkez<T> içindeki değeri çıkaramaz. Önce 'kullan' ile değeri alın.

**Yanlış**

```text
işlev f(x: tekkez<tam32>){ x olarak tam32; imha(x); }
```

**Düzeltilmiş**

```text
işlev f(x: tekkez<tam32>){ kullan(x); }
```

### E004

Tamsayıyı daraltmak hassasiyet kaybına yol açabilir. Daha geniş bir hedef tip seçin.

**Yanlış**

```text
işlev f(x: tam64){ x olarak tam8; }
```

**Düzeltilmiş**

```text
işlev f(x: tam64){ x olarak tam32; }
```

### E010

Küresel değişkene doğrudan erişilemez. Erişimi denetlenmiş bir güvensiz blokla sınırlayın.

**Yanlış**

```text
küresel değişken x: tam32 = 1; işlev f(){ { x; } }
```

**Düzeltilmiş**

```text
küresel değişken x: tam32 = 1; işlev f(){ güvensiz { x; } }
```

### E011

Küresel değişkenin tipi uygun değil. Basit bir değer veya ham işaretçi kullanın.

**Yanlış**

```text
küresel değişken x: metin = 0;
```

**Düzeltilmiş**

```text
küresel değişken x: tam32 = 0;
```

### E012

Sabit kendi değerine bağlı. Başlangıç değerini doğrudan yaz.

**Yanlış**

```text
sabit K: tam32 = K;
```

**Düzeltilmiş**

```text
sabit K: tam32 = 1;
```

### E013

Çıplak işlev bu işlevi çağıramaz. Yalnız çıplak veya dışarıda tanımlı işlevleri çağırın.

**Yanlış**

```text
işlev g(){} çıplak işlev f(){ g(); }
```

**Düzeltilmiş**

```text
çıplak işlev g(){} çıplak işlev f(){ g(); }
```

## G · Bellek ve kapsam

### G001

Ham bellek işlemi güvenli kapsamda kullanılamaz. Bellek erişimini denetlenmiş bir güvensiz blokla sınırlayın.

**Yanlış**

```text
işlev f(x: *tam32){ *x; }
```

**Düzeltilmiş**

```text
işlev f(x: &tam32){ *x; }
```

### G002

Satır içi komut güvenli kapsamda kullanılamaz. Komutu denetlenmiş bir güvensiz blokla sınırlayın.

**Yanlış**

```text
işlev f(){ satıriçi_asm { mimari: arm64 şablon: "nop" } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" } } }
```

### G003

Yığındaki dizi Dizi<T> olarak geçirilemez. Diziyi açık bir Dizi<T> tip belirtimiyle tanımlayın.

**Yanlış**

```text
işlev f(){ değişken d = [1]; dizi_ekle(d, 2); }
```

**Düzeltilmiş**

```text
işlev f(){ değişken d: Dizi<tam32> = [1]; dizi_ekle(d, 2); }
```

### G004

İşlev veya kapanış değişkenine yeniden değer atanamaz. Yeni değer için ayrı bir değişken tanımlayın.

**Yanlış**

```text
işlev f(){ değişken g = || 1; g = || 2; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken g = || 1; değişken h = || 2; }
```

### G005

İşaretçi yakalayan kapanış kapsam dışına çıkamaz. İşaret edilen değeri parametre olarak verin.

**Yanlış**

```text
işlev f(x: &tam32) -> işlev() -> tam32 { ver || *x; }
```

**Düzeltilmiş**

```text
işlev f(x: tam32) -> işlev() -> tam32 { ver || x; }
```

### G006

Yerel değişkenin adresi kapsam dışına çıkamaz. Adres yerine değeri kopyalayın.

**Yanlış**

```text
işlev f() -> &tam32 { değişken x = 1; ver &x; }
```

**Düzeltilmiş**

```text
işlev f() -> tam32 { değişken x = 1; ver x; }
```

### G42

Tip parametreli uygulamada yöntem kendi tip parametresini alamaz. Tip parametresini uygulamada tanımlayın.

**Yanlış**

```text
yapı K<T> { x: T; } uygula<T> K<T> { işlev g<U>(){} }
```

**Düzeltilmiş**

```text
yapı K<T> { x: T; } uygula<T> K<T> { işlev g(){} }
```

## L · Tüketim ve sözcükler

### L001

Lineer değer kapsam sonunda tüketilmedi. Kapsamdan çıkmadan değeri bir kez tüketin.

**Yanlış**

```text
işlev f(x: tekkez<tam32>){  }
```

**Düzeltilmiş**

```text
işlev f(x: tekkez<tam32>){ imha(x); }
```

### L002

Taşınmış değer yeniden kullanıldı. Son kullanımdan sonra taşıyın.

**Yanlış**

```text
işlev f(x: tekkez<tam32>){ imha(x); imha(x); }
```

**Düzeltilmiş**

```text
işlev f(x: tekkez<tam32>){ imha(x); }
```

### L004

Lineer değere başvuru alınamaz. Değeri doğrudan taşıyın.

**Yanlış**

```text
işlev f(x: tekkez<tam32>){ &x; imha(x); }
```

**Düzeltilmiş**

```text
işlev f(x: tekkez<tam32>){ imha(x); }
```

### L005

Lineer değer her dalda aynı biçimde tüketilmiyor. Her çıkış yolunda tam bir kez tüketin.

**Yanlış**

```text
işlev f(x: tekkez<tam32>){ eğer doğru { imha(x); } }
```

**Düzeltilmiş**

```text
işlev f(x: tekkez<tam32>){ imha(x); }
```

### L007

İşlem lineer bir değer bekliyor. Tüketme işlemini sıradan değerden kaldırın.

**Yanlış**

```text
işlev f(){ imha(1); }
```

**Düzeltilmiş**

```text
işlev f(){ imha(tekkez_olustur(1)); }
```

### L008

tekkez_olustur için argüman sayısı yanlış. Tek bir değer verin.

**Yanlış**

```text
işlev f(){ imha(tekkez_olustur()); }
```

**Düzeltilmiş**

```text
işlev f(){ imha(tekkez_olustur(1)); }
```

### L009

Karakter boş. Tek tırnakların arasına bir karakter yazın.

**Yanlış**

```text
işlev f(){ ''; }
```

**Düzeltilmiş**

```text
işlev f(){ 'a'; }
```

### L010

Tek tırnak içinde birden çok karakter var. Metin için çift tırnak kullanın.

**Yanlış**

```text
işlev f(){ 'ab'; }
```

**Düzeltilmiş**

```text
işlev f(){ 'a'; }
```

### L011

L011 ham metin okuyucusunun iç denetimidir. Tırnak yoksa tarayıcı bu okuyucuya girmez. Bitişik `r#` yazımında [L013](#l013) kare işaretini gösterir. Açılışta ve kapanışta aynı sayıda `#` kullanın.

**İlk tanı** `L013`

**Yanlış**

```text
işlev f(){ r#; }
```

**Düzeltilmiş**

```text
işlev f(){ r#"a"#; }
```

### L012

Blok yorumu kapanmadı. Yorumun sonuna '*/' koyun.

**Yanlış**

```text
işlev f(){} /*
```

**Düzeltilmiş**

```text
işlev f(){} /**/
```

### L013

Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin.

**Yanlış**

```text
işlev f(){ !doğru; }
```

**Düzeltilmiş**

```text
işlev f(){ değil doğru; }
```

### L014

Metin kapanmadı. Satır bitmeden çift tırnak koyun.

**Yanlış**

```text
işlev f(){ "a
; }
```

**Düzeltilmiş**

```text
işlev f(){ "a"; }
```

### L015

Ham metin kapanmadı. Metni işlev içine alın. Son tırnaktan sonra baştaki kadar # koyun.

**Yanlış**

```text
işlev f(){}
r#"a"
```

**Düzeltilmiş**

```text
işlev f(){ r#"a"#; }
```

## LC · Kapanış

### LC001

Kapanış lineer bir değer tüketiyor. Kapanışı yalnız bir kez çağrılacağı yerde kullanın.

**Yanlış**

```text
işlev g(h: işlev() -> tam32){} işlev f(x: tekkez<tam32>){ g(|| kullan(x)); }
```

**Düzeltilmiş**

```text
işlev g(h: işlev() -> tam32){} işlev f(x: tekkez<tam32>){ değişken n = kullan(x); g(|| n); }
```

## LR · Lineer saklama

### LR002

Lineer değer burada saklanamaz. Değeri ayrı bir ada bağlayıp bir kez tüketin.

**Yanlış**

```text
işlev f(){ değişken d = [tekkez_olustur(1)]; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken d = [1]; }
```

## M · Varyantlar

### M001

Seçeneğin boş olduğu kol eksik. `hiç` durumunu da karşıla.

**Yanlış**

```text
işlev f(x: seçimlik<tam32>){ eşleş x { değer(n) => {}  } }
```

**Düzeltilmiş**

```text
işlev f(x: seçimlik<tam32>){ eşleş x { değer(n) => {} hiç => {} } }
```

### M002

Varyant bu çeşitte yok. Çeşit tanımındaki bir varyant adını kullanın.

**Yanlış**

```text
çeşit C { A(tam32) } işlev f(){ C::B(1); }
```

**Düzeltilmiş**

```text
çeşit C { A(tam32) } işlev f(){ C::A(1); }
```

### M003

Varyant yükündeki değer sayısı yanlış. Her yük tipi için bir değer yazın.

**Yanlış**

```text
çeşit C { A(tam32) } işlev f(){ C::A(); }
```

**Düzeltilmiş**

```text
çeşit C { A(tam32) } işlev f(){ C::A(1); }
```

### M004

Varyant yükünün tipi yanlış. Çeşitte belirtilen tipte bir değer verin.

**Yanlış**

```text
çeşit C { A(tam32) } işlev f(){ C::A("x"); }
```

**Düzeltilmiş**

```text
çeşit C { A(tam32) } işlev f(){ C::A(1); }
```

## MM · Aygıt belleği

### MM001

Aygıt çağrısında argüman sayısı yanlış. Okuma için yetki ve adres, yazma için ayrıca değer verin.

**Yanlış**

```text
işlev f(y: yetki<MMIO>){ mmio_oku32(y); geri_al(y); }
```

**Düzeltilmiş**

```text
işlev f(y: yetki<MMIO>){ mmio_oku32(y, 0); geri_al(y); }
```

### MM002

Aygıt belleği yetkisi eksik. İlk argümana yetki<MMIO> verin.

**Yanlış**

```text
işlev f(y: yetki<Dosya>){ mmio_oku32(y, 0); geri_al(y); }
```

**Düzeltilmiş**

```text
işlev f(y: yetki<MMIO>){ mmio_oku32(y, 0); geri_al(y); }
```

### MM003

Aygıt adresi tamsayı değil. İkinci argümana tamsayı verin.

**Yanlış**

```text
işlev f(y: yetki<MMIO>){ mmio_oku32(y, "x"); geri_al(y); }
```

**Düzeltilmiş**

```text
işlev f(y: yetki<MMIO>){ mmio_oku32(y, 0); geri_al(y); }
```

## P · Sözdizimi

### P000

P000 ayrıştırıcının yedek iletisidir. Bu örnekte [P071](#p071) bloğun sonunda eksik olan `}` işaretini bildirir.

**İlk tanı** `P071`

**Yanlış**

```text
işlev f(){
```

**Düzeltilmiş**

```text
işlev f(){}
```

### P001

Burada bir tanım bekleniyor. Deyimleri bir işlevin içine taşıyın.

**Yanlış**

```text
1;
```

**Düzeltilmiş**

```text
sabit n: tam32 = 1;
```

### P010

Burada bir ifade bekleniyor. Eksik değeri veya işleci denetleyin.

**Yanlış**

```text
işlev f(){ 1 + ; }
```

**Düzeltilmiş**

```text
işlev f(){ 1 + 2; }
```

### P011

Tip eksik. Buraya tam32 gibi bir tip yazın.

**Yanlış**

```text
işlev f(x: ){}
```

**Düzeltilmiş**

```text
işlev f(x: tam32){}
```

### P012

Parametrenin adı eksik. Tipten önce bir ad yazın.

**Yanlış**

```text
işlev f(: tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: tam32){}
```

### P013

Parametrenin tipi ayrılmamış. Ad ile tip arasına ':' koyun.

**Yanlış**

```text
işlev f(x tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: tam32){}
```

### P014

İşlevin adı eksik. 'işlev' sözcüğünden sonra bir ad yazın.

**Yanlış**

```text
işlev (x: tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: tam32){}
```

### P015

İşlevin parametre listesi başlamadı. İşlev adından sonra '(' koyun.

**Yanlış**

```text
işlev fx: tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: tam32){}
```

### P016

İşlevin parametre listesi kapanmadı. Son parametreden sonra ')' koyun.

**Yanlış**

```text
işlev f(x: tam32{}
```

**Düzeltilmiş**

```text
işlev f(x: tam32){}
```

### P017

İşlevin gövdesi başlamadı. İmzadan sonra '{' koyun.

**Yanlış**

```text
işlev f(x: tam32);
```

**Düzeltilmiş**

```text
işlev f(x: tam32){}
```

### P018

Yapı alanının adı eksik. Tipten önce alan adını yazın.

**Yanlış**

```text
yapı S { : tam32; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; }
```

### P019

Alanın tipi ayrılmamış. Alan adı ile tip arasına ':' koyun.

**Yanlış**

```text
yapı S { x tam32; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; }
```

### P020

Alan bildirimi bitmedi. Alan tipinden sonra ';' koyun.

**Yanlış**

```text
yapı S { x: tam32 }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; }
```

### P021

Yapının adı eksik. 'yapı' sözcüğünden sonra bir ad yazın.

**Yanlış**

```text
yapı  { x: tam32; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; }
```

### P022

Yapı gövdesi başlamadı. Başına '{' koyun.

**Yanlış**

```text
yapı S  x: tam32; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; }
```

### P023

Yapı gövdesi kapanmadı. Sonuna '}' koyun.

**Yanlış**

```text
yapı S { x: tam32;
```

**Düzeltilmiş**

```text
yapı S { x: tam32; }
```

### P024

Tip parametresi listesi boş. Bir parametre ekle veya ayraçları kaldır.

**Yanlış**

```text
işlev f<>(){}
```

**Düzeltilmiş**

```text
işlev f<T>(){}
```

### P025

Tip parametreleri kapanmadı. Listeyi '>' ile bitirin.

**Yanlış**

```text
işlev f<T(){}
```

**Düzeltilmiş**

```text
işlev f<T>(){}
```

### P030

Sabitin adı eksik. 'sabit' sözcüğünden sonra bir ad yazın.

**Yanlış**

```text
sabit : tam32 = 1;
```

**Düzeltilmiş**

```text
sabit x: tam32 = 1;
```

### P031

Sabitin tipi ayrılmamış. Ad ile tip arasına ':' koyun.

**Yanlış**

```text
sabit x tam32 = 1;
```

**Düzeltilmiş**

```text
sabit x: tam32 = 1;
```

### P032

Sabitin değeri ayrılmamış. Değerden önce '=' koyun.

**Yanlış**

```text
sabit x: tam32  1;
```

**Düzeltilmiş**

```text
sabit x: tam32 = 1;
```

### P033

Sabit bildirimi bitmedi. Sonuna ';' koyun.

**Yanlış**

```text
sabit x: tam32 = 1
```

**Düzeltilmiş**

```text
sabit x: tam32 = 1;
```

### P034

Küresel bildirim eksik. 'küresel' sözcüğünden sonra 'değişken' yazın.

**Yanlış**

```text
küresel x: tam32 = 1;
```

**Düzeltilmiş**

```text
küresel değişken x: tam32 = 1;
```

### P035

Küresel değişkenin adı eksik. 'değişken' sözcüğünden sonra bir ad yazın.

**Yanlış**

```text
küresel değişken : tam32 = 1;
```

**Düzeltilmiş**

```text
küresel değişken x: tam32 = 1;
```

### P036

Küresel değişkenin tipi ayrılmamış. Ad ile tip arasına ':' koyun.

**Yanlış**

```text
küresel değişken x tam32 = 1;
```

**Düzeltilmiş**

```text
küresel değişken x: tam32 = 1;
```

### P037

Küresel değişkenin ilk değeri ayrılmamış. Değerden önce '=' koyun.

**Yanlış**

```text
küresel değişken x: tam32  1;
```

**Düzeltilmiş**

```text
küresel değişken x: tam32 = 1;
```

### P038

Küresel değişken bildirimi bitmedi. Sonuna ';' koyun.

**Yanlış**

```text
küresel değişken x: tam32 = 1
```

**Düzeltilmiş**

```text
küresel değişken x: tam32 = 1;
```

### P039

'çıplak' iki kez yazılmış. Birini kaldırın.

**Yanlış**

```text
çıplak çıplak işlev f(){}
```

**Düzeltilmiş**

```text
çıplak işlev f(){}
```

### P040

İçe aktarma yolu eksik. 'kullan' sözcüğünden sonra modül adını yazın.

**Yanlış**

```text
kullan ;
```

**Düzeltilmiş**

```text
kullan stdlib::dizi;
```

### P041

İçe aktarma yolu yarım kaldı. '::' işaretinden sonra bir ad yazın.

**Yanlış**

```text
kullan stdlib::;
```

**Düzeltilmiş**

```text
kullan stdlib::dizi;
```

### P042

İçe aktarma bitmedi. Sonuna ';' koyun.

**Yanlış**

```text
kullan stdlib::dizi
```

**Düzeltilmiş**

```text
kullan stdlib::dizi;
```

### P043

İçe aktarılacak ad eksik. Listeye modülden bir ad yazın.

**Yanlış**

```text
kullan stdlib::dizi::{:};
```

**Düzeltilmiş**

```text
kullan stdlib::dizi::{ilk};
```

### P044

İçe aktarma listesi kapanmadı. Son addan sonra '}' koyun.

**Yanlış**

```text
kullan stdlib::dizi::{ilk;
```

**Düzeltilmiş**

```text
kullan stdlib::dizi::{ilk};
```

### P045

Modülün yeni adı eksik. 'olarak' sözcüğünden sonra bir ad yazın.

**Yanlış**

```text
kullan stdlib::dizi olarak ;
```

**Düzeltilmiş**

```text
kullan stdlib::dizi olarak d;
```

### P046

`boş` ve `uygula` ayrılmış sözcüklerdir. Değişkene veya işleve başka bir ad verin. Örneğin `işlev uygula()` yerine `işlev calistir()` yazın.

**Yanlış**

```text
işlev f(){ değişken boş = 0; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken boy = 0; }
```

### P050

'dışa' sonrasında tanım eksik. Bir işlev, yapı veya sabit bildirin.

**Yanlış**

```text
dışa ;
```

**Düzeltilmiş**

```text
dışa işlev f(){}
```

### P051

'genel' sonrası geçersiz. İşlev, yapı, çeşit, sabit veya seçili ya da yıldızlı 'kullan' yazın.

**Yanlış**

```text
genel ;
```

**Düzeltilmiş**

```text
genel işlev f(){}
```

### P060

Modülün adı eksik. 'modül' sözcüğünden sonra bir ad yazın.

**Yanlış**

```text
modül  {}
```

**Düzeltilmiş**

```text
modül m {}
```

### P061

Modül gövdesi başlamadı. Başına '{' koyun.

**Yanlış**

```text
modül m }
```

**Düzeltilmiş**

```text
modül m {}
```

### P062

Modül gövdesi kapanmadı. Sonuna '}' koyun.

**Yanlış**

```text
modül m {
```

**Düzeltilmiş**

```text
modül m {}
```

### P070

Blok başlamadı. Başına '{' koyun.

**Yanlış**

```text
işlev f(){ iken yanlış } }
```

**Düzeltilmiş**

```text
işlev f(){ iken yanlış {} }
```

### P071

Blok kapanmadı. Sonuna '}' koyun.

**Yanlış**

```text
işlev f(){
```

**Düzeltilmiş**

```text
işlev f(){}
```

### P072

Tip 128 işaretçi katmanıyla derinlik sınırına ulaşıyor. Örnekte tek katman bırakıyoruz.

**Yanlış**

```text
işlev f(x: ********************************************************************************************************************************tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: *tam32){}
```

### P073

Bu yazımda 999 toplama işleci tek bir ifade ağacına sığmıyor.
Bir terimi çıkarınca program derleniyor. Sabit toplamı önceden hesapla.

**Yanlış**

```text
işlev f(){ 1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+
1+1+1+1+1+1+1+1+1; }
```

**Düzeltilmiş**

```text
işlev f(){ 1000; }
```

### P080

Değişkenin adı eksik. 'değişken' sözcüğünden sonra bir ad yazın.

**Yanlış**

```text
işlev f(){ değişken  = 1; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 1; }
```

### P081

Değişkenin ilk değeri ayrılmamış. Değerden önce '=' koyun.

**Yanlış**

```text
işlev f(){ değişken x  1; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 1; }
```

### P082

Yerel değişken bildirimi bitmedi. Sonuna ';' koyun.

**Yanlış**

```text
işlev f(){ değişken x = 1 }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 1; }
```

### P090

Dönüş deyimi bitmedi. Sonuna ';' koyun.

**Yanlış**

```text
işlev f() -> tam32 { ver 1 }
```

**Düzeltilmiş**

```text
işlev f() -> tam32 { ver 1; }
```

### P100

Atama bitmedi. Sonuna ';' koyun.

**Yanlış**

```text
işlev f(){ değişken x = 0; x = 1 }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 0; x = 1; }
```

### P101

İfade deyimi bitmedi. Sonuna ';' koyun.

**Yanlış**

```text
işlev f(){ yazdir_tam(1) }
```

**Düzeltilmiş**

```text
işlev f(){ yazdir_tam(1); }
```

### P110

Parantez içindeki ifade bitmedi. İfadeden sonra ')' koyun.

**Yanlış**

```text
işlev f(){ (1; }
```

**Düzeltilmiş**

```text
işlev f(){ (1); }
```

### P120

Alan adı eksik. Noktadan sonra bir alan adı yazın.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(s: S){ s.; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(s: S){ s.x; }
```

### P121

Dizi indisi kapanmadı. İndisten sonra ']' koyun.

**Yanlış**

```text
işlev f(d: Dizi<tam32>){ d[0; }
```

**Düzeltilmiş**

```text
işlev f(d: Dizi<tam32>){ d[0]; }
```

### P122

Çağrı kapanmadı. Argüman listesinden sonra ')' koyun.

**Yanlış**

```text
işlev f(){ yazdir_tam(1; }
```

**Düzeltilmiş**

```text
işlev f(){ yazdir_tam(1); }
```

### P123

Ad yolu yarım kaldı. '::' işaretinden sonra bir ad yazın.

**Yanlış**

```text
modül m { genel işlev g(){} } işlev f(){ m::(); }
```

**Düzeltilmiş**

```text
modül m { genel işlev g(){} } işlev f(){ m::g(); }
```

### P124

Modüldeki tipin adı eksik. Yolu modül::Tip biçiminde yazın.

**Yanlış**

```text
modül m { genel yapı S {} } işlev f(x: m::){}
```

**Düzeltilmiş**

```text
modül m { genel yapı S {} } işlev f(x: m::S){}
```

### P125

Tip argümanlarından sonra çağrı eksik. '::<T>' sonrasına '(' koyun.

**Yanlış**

```text
işlev g<T>(){} işlev f(){ g::<tam32>; }
```

**Düzeltilmiş**

```text
işlev g<T>(){} işlev f(){ g::<tam32>(); }
```

### P130

Yapı değerinde alan adı eksik. Değeri alan: değer biçiminde yazın.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(){ S { : 1 }; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(){ S { x: 1 }; }
```

### P131

Yapı alanının değeri ayrılmamış. Alan adı ile değer arasına ':' koyun.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(){ S { x 1 }; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(){ S { x: 1 }; }
```

### P132

Yapı değeri kapanmadı. Son alandan sonra '}' koyun.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(){ S { x: 1 ; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(){ S { x: 1 }; }
```

### P133

'imha' çağrısı kapanmadı. Değerden sonra ')' koyun.

**Yanlış**

```text
işlev f(x: tekkez<tam32>){ imha(x; }
```

**Düzeltilmiş**

```text
işlev f(x: tekkez<tam32>){ imha(x); }
```

### P140

Kapanışın parametre listesi bitmedi. Listeyi '|' ile kapatın.

**Yanlış**

```text
işlev f(){ değişken g = |x: tam32 x; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken g = |x: tam32| x; }
```

### P150

Dizi kapanmadı. Son öğeden sonra ']' koyun.

**Yanlış**

```text
işlev f(){ [1; }
```

**Düzeltilmiş**

```text
işlev f(){ [1]; }
```

### P151

Yetki çağrısı kapanmadı. Argümanlardan sonra ')' koyun.

**Yanlış**

```text
işlev f(y: yetki<Dosya>){ geri_al(y; }
```

**Düzeltilmiş**

```text
işlev f(y: yetki<Dosya>){ geri_al(y); }
```

### P200

Özelliğin adı eksik. 'özellik' sözcüğünden sonra bir ad yazın.

**Yanlış**

```text
özellik  {}
```

**Düzeltilmiş**

```text
özellik A {}
```

### P201

Özellik gövdesi başlamadı. Başına '{' koyun.

**Yanlış**

```text
özellik A }
```

**Düzeltilmiş**

```text
özellik A {}
```

### P202

Özellik içinde yöntem bekleniyor. Bildirime 'işlev' ile başlayın.

**Yanlış**

```text
özellik A { x }
```

**Düzeltilmiş**

```text
özellik A {}
```

### P203

Özellik gövdesi kapanmadı. Sonuna '}' koyun.

**Yanlış**

```text
özellik A {
```

**Düzeltilmiş**

```text
özellik A {}
```

### P210

Uygulama gövdesi başlamadı. Başına '{' koyun.

**Yanlış**

```text
yapı S {} uygula S }
```

**Düzeltilmiş**

```text
yapı S {} uygula S {}
```

### P211

Uygulama içinde yöntem bekleniyor. Tanıma 'işlev' ile başlayın.

**Yanlış**

```text
yapı S {} uygula S { x }
```

**Düzeltilmiş**

```text
yapı S {} uygula S {}
```

### P212

Uygulama gövdesi kapanmadı. Sonuna '}' koyun.

**Yanlış**

```text
yapı S {} uygula S {
```

**Düzeltilmiş**

```text
yapı S {} uygula S {}
```

### P213

Varyant deseni kapanmadı. Yükten sonra ')' koyun.

**Yanlış**

```text
çeşit C { A(tam32) } işlev f(x: C){ eşleş x { C::A(n => {} } }
```

**Düzeltilmiş**

```text
çeşit C { A(tam32) } işlev f(x: C){ eşleş x { C::A(n) => {} } }
```

### P214

Yapı deseninde alan adı eksik. Baştaki fazla virgülü kaldırın.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(s: S){ eşleş s { S { , x } => {} } }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(s: S){ eşleş s { S { x } => {} } }
```

### P215

Yapı deseni kapanmadı. Son alanın ardına '}' koyun.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(s: S){ eşleş s { S { x => {} } }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(s: S){ eşleş s { S { x } => {} } }
```

### P220

Eşleşme kolunda ok eksik. Desenden sonra '=>' yazın.

**Yanlış**

```text
işlev f(){ eşleş 0 { _  1; } }
```

**Düzeltilmiş**

```text
işlev f(){ eşleş 0 { _ => 1; } }
```

### P221

Eşleşme kolu bitmedi. Sonuna ';' koyun.

**Yanlış**

```text
işlev f(){ eşleş 0 { _ => 1 } }
```

**Düzeltilmiş**

```text
işlev f(){ eşleş 0 { _ => 1; } }
```

### P230

Eşleşme gövdesi başlamadı. Başına '{' koyun.

**Yanlış**

```text
işlev f(){ eşleş 0  _ => 1; } }
```

**Düzeltilmiş**

```text
işlev f(){ eşleş 0 { _ => 1; } }
```

### P231

Eşleşme gövdesi kapanmadı. Sonuna '}' koyun.

**Yanlış**

```text
işlev f(){ eşleş 0 { _ => {}  ver; }
```

**Düzeltilmiş**

```text
işlev f(){ eşleş 0 { _ => {} } ver; }
```

### P240

Güvensiz işlem açıklamasının adı eksik. Köşeli paranteze bir ad yazın.

**Yanlış**

```text
işlev f(){ güvensiz [: "yerel"] {} }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz [not: "yerel"] {} }
```

### P241

Güvensiz işlem açıklamasında ayraç eksik. Addan sonra ':' koyun.

**Yanlış**

```text
işlev f(){ güvensiz [not "yerel"] {} }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz [not: "yerel"] {} }
```

### P242

Güvensiz işlem açıklamasının metni eksik. Gerekçeyi çift tırnak içinde yazın.

**Yanlış**

```text
işlev f(){ güvensiz [not: 1] {} }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz [not: "yerel"] {} }
```

### P243

Güvensiz işlem açıklaması kapanmadı. Metinden sonra ']' koyun.

**Yanlış**

```text
işlev f(){ güvensiz [not: "yerel" {} }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz [not: "yerel"] {} }
```

### P260

Satır içi komut bloğu başlamadı. Başına '{' koyun.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm  mimari: arm64 şablon: "nop" } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" } } }
```

### P261

Mimari adı eksik. İlk mimari satırındaki sayı geçersiz. Yalnız geçerli mimariyi bırakın.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: 5
mimari: arm64 şablon: "nop" } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" } } }
```

### P262

Satır içi komut bölümünde ayraç eksik. Bölüm adından sonra ':' koyun.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari arm64 şablon: "nop" } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" } } }
```

### P263

Bozulan yazmaç kısıtı metin olmalı. Yazmaç adını `~{x0}` biçiminde çift tırnak içine al.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" bozulan(1) } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" bozulan("~{x0}") } } }
```

### P264

Girdi bölümü kapanmamış. Sonuna sağ parantez koy.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" girdi("r", 1 } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" girdi("r", 1) } } }
```

### P266

Satır içi komutun mimarisi eksik. 'mimari:' ile hedefi belirtin.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm {  şablon: "nop" } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" } } }
```

### P267

Satır içi komutun şablonu eksik. 'şablon:' ile komut metnini belirtin.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64  } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" } } }
```

### P268

Çevrim sayısı geçersiz. 'çevrim:' sonrasına negatif olmayan bir tamsayı yazın.

**Yanlış**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" çevrim: -1 } } }
```

**Düzeltilmiş**

```text
işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" çevrim: 1 } } }
```

### P269

Çıktının hedefi eksik. Değişken adından önce '&' koyun.

**Yanlış**

```text
işlev f(){ değişken x = 0; güvensiz { satıriçi_asm { mimari: arm64 şablon: "mov $0, #0" çıktı("=r", x) } } }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 0; güvensiz { satıriçi_asm { mimari: arm64 şablon: "mov $0, #0" çıktı("=r", &x) } } }
```

### P310

'seçimlik' tipinde açılı ayraç eksik. Tip adından sonra '<' koyun.

**Yanlış**

```text
işlev f(x: seçimlik tam32>){}
```

**Düzeltilmiş**

```text
işlev f(x: seçimlik<tam32>){}
```

### P311

'seçimlik' tipi kapanmadı. Sonuna '>' koyun.

**Yanlış**

```text
işlev f(x: seçimlik<tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: seçimlik<tam32>){}
```

### P312

'sonuç' tipinde açılı ayraç eksik. Tip adından sonra '<' koyun.

**Yanlış**

```text
işlev f(x: sonuç tam32, metin>){}
```

**Düzeltilmiş**

```text
işlev f(x: sonuç<tam32, metin>){}
```

### P313

Sonuç tipinin ayracı eksik. Değer ve hata tipleri arasına ',' koyun.

**Yanlış**

```text
işlev f(x: sonuç<tam32 metin>){}
```

**Düzeltilmiş**

```text
işlev f(x: sonuç<tam32, metin>){}
```

### P314

'sonuç' tipi kapanmadı. Sonuna '>' koyun.

**Yanlış**

```text
işlev f(x: sonuç<tam32, metin){}
```

**Düzeltilmiş**

```text
işlev f(x: sonuç<tam32, metin>){}
```

### P315

İşlev tipinin parametre listesi başlamadı. 'işlev' sonrasına '(' koyun.

**Yanlış**

```text
işlev f(x: işlev) -> tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: işlev() -> tam32){}
```

### P316

İşlev tipinin parametre listesi kapanmadı. Tiplerden sonra ')' koyun.

**Yanlış**

```text
işlev f(x: işlev(tam32 -> tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: işlev(tam32) -> tam32){}
```

### P317

İşlev tipinin dönüş oku eksik. Dönüş tipinden önce '->' yazın.

**Yanlış**

```text
işlev f(x: işlev()  tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: işlev() -> tam32){}
```

### P318

Tip argümanı listesi boş. Açılı ayraçlara en az bir tip yazın.

**Yanlış**

```text
işlev f(x: Dizi<>){}
```

**Düzeltilmiş**

```text
işlev f(x: Dizi<tam32>){}
```

### P318b

Dizi için tip sayısı yanlış. Dizi<T> içinde tek bir tip belirtin.

**Yanlış**

```text
işlev f(x: Dizi<tam32, tam32>){}
```

**Düzeltilmiş**

```text
işlev f(x: Dizi<tam32>){}
```

### P319

Tip argümanları kapanmadı. Listeyi '>' ile bitirin.

**Yanlış**

```text
işlev f(x: Dizi<tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: Dizi<tam32>){}
```

### P330

'tekkez' tipinde açılı ayraç eksik. Tip adından sonra '<' koyun.

**Yanlış**

```text
işlev f(x: tekkez tam32>){ imha(x); }
```

**Düzeltilmiş**

```text
işlev f(x: tekkez<tam32>){ imha(x); }
```

### P331

'tekkez' tipi kapanmadı. Sonuna '>' koyun.

**Yanlış**

```text
işlev f(x: tekkez<tam32){ imha(x); }
```

**Düzeltilmiş**

```text
işlev f(x: tekkez<tam32>){ imha(x); }
```

### P340

'sabitsüre' tipinde açılı ayraç eksik. Tip adından sonra '<' koyun.

**Yanlış**

```text
işlev f(x: sabitsüre tam32>){}
```

**Düzeltilmiş**

```text
işlev f(x: sabitsüre<tam32>){}
```

### P341

'sabitsüre' tipi kapanmadı. Sonuna '>' koyun.

**Yanlış**

```text
işlev f(x: sabitsüre<tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: sabitsüre<tam32>){}
```

### P350

'yetki' tipinde açılı ayraç eksik. Tip adından sonra '<' koyun.

**Yanlış**

```text
işlev f(x: yetki Dosya>){ imha(x); }
```

**Düzeltilmiş**

```text
işlev f(x: yetki<Dosya>){ imha(x); }
```

### P351

'yetki' tipi kapanmadı. Sonuna '>' koyun.

**Yanlış**

```text
işlev f(x: yetki<Dosya){ imha(x); }
```

**Düzeltilmiş**

```text
işlev f(x: yetki<Dosya>){ imha(x); }
```

### P352

'vektör' tipinde açılı ayraç eksik. Tip adından sonra '<' koyun.

**Yanlış**

```text
işlev f(x: vektör tam32, 4>){}
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){}
```

### P353

Vektörün şerit sayısı ayrılmamış. Tip ile sayı arasına ',' koyun.

**Yanlış**

```text
işlev f(x: vektör<tam32 4>){}
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){}
```

### P354

Vektörün şerit sayısı geçersiz. İkinci argümana doğrudan bir tamsayı yazın.

**Yanlış**

```text
işlev f(x: vektör<tam32, doğru>){}
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){}
```

### P355

'vektör' tipi kapanmadı. Sonuna '>' koyun.

**Yanlış**

```text
işlev f(x: vektör<tam32, 4){}
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){}
```

### P360

'görev' tipinde açılı ayraç eksik. Tip adından sonra '<' koyun.

**Yanlış**

```text
işlev f(x: görev tam32>){ görev_birleştir(x); }
```

**Düzeltilmiş**

```text
işlev f(x: görev<tam32>){ görev_birleştir(x); }
```

### P361

'görev' tipi kapanmadı. Sonuna '>' koyun.

**Yanlış**

```text
işlev f(x: görev<tam32){ görev_birleştir(x); }
```

**Düzeltilmiş**

```text
işlev f(x: görev<tam32>){ görev_birleştir(x); }
```

### P362

'kanal' tipinde açılı ayraç eksik. Tip adından sonra '<' koyun.

**Yanlış**

```text
işlev f(x: kanal tam32>){}
```

**Düzeltilmiş**

```text
işlev f(x: kanal<tam32>){}
```

### P363

'kanal' tipi kapanmadı. Sonuna '>' koyun.

**Yanlış**

```text
işlev f(x: kanal<tam32){}
```

**Düzeltilmiş**

```text
işlev f(x: kanal<tam32>){}
```

## RT · Gerçek zaman

### RT001

Gerçek zamanlı işlev bellek ayırıyor. Belleği önceden ayırıp işleve verin.

**Yanlış**

```text
gerçekzamanlı işlev f(){ değişken x: Dizi<tam32> = [1]; }
```

**Düzeltilmiş**

```text
gerçekzamanlı işlev f(){ değişken x = 1; }
```

### RT002

Gerçek zamanlı döngünün sınırı belirsiz. Yineleme sayısına sabit bir üst sınır koyun.

**Yanlış**

```text
gerçekzamanlı işlev f(){ iken yanlış {} }
```

**Düzeltilmiş**

```text
gerçekzamanlı işlev f(){ eğer yanlış {} }
```

### RT003

Gerçek zamanlı çağrı kendine dönüyor. Özyinelemeyi sınırlı bir döngüyle değiştirin.

**Yanlış**

```text
gerçekzamanlı işlev f(){ f(); }
```

**Düzeltilmiş**

```text
gerçekzamanlı işlev f(){ ver; }
```

### RT004

Çağrılan işlev gerçek zamanlı değil. Süresi sınırlı bir gerçek zamanlı işlev çağırın.

**Yanlış**

```text
işlev g(){} gerçekzamanlı işlev f(){ g(); }
```

**Düzeltilmiş**

```text
gerçekzamanlı işlev g(){} gerçekzamanlı işlev f(){ g(); }
```

### RT005

Çağrının süresi hesaplanamıyor. Çağrı hedefini ve süre sınırlarını denetleyin.

**Yanlış**

```text
gerçekzamanlı işlev f(g: işlev() -> tam32){ g(); }
```

**Düzeltilmiş**

```text
gerçekzamanlı işlev f(g: işlev() -> tam32){ 1; }
```

### RT006

'gerçekzamanlı' iki kez yazılmış. Birini kaldırın.

**Yanlış**

```text
gerçekzamanlı gerçekzamanlı işlev f(){  }
```

**Düzeltilmiş**

```text
gerçekzamanlı işlev f(){  }
```

### RT007

Satır içi komutun süresi eksik. 'çevrim:' ile üst sınırı belirtin.

**Yanlış**

```text
gerçekzamanlı işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop"  } } }
```

**Düzeltilmiş**

```text
gerçekzamanlı işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" çevrim: 1 } } }
```

## T · Tip ve ad çözümü

### T001

Tipler uyuşmuyor. Değerin tipini denetleyin.

**Yanlış**

```text
işlev f(){ değişken x: tam32 = "x"; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x: tam32 = 1; }
```

### T002

Ad bu kapsamda tanımlı değil. Yazımı denetleyin veya adı içe aktarın.

- Döngüyü bitirmek için `kır;` yazdıysanız devam koşulunu `iken` satırına taşıyın. Örneğin `iken i < n ve d[i] != 34` ile kapanış tırnağına kadar ilerleyin.
- `kullan stdlib::ag::{dinle};` yazdıysanız [ağ modülünün](../stdlib/ag.kem) sunduğu adları denetleyin. `baglan` istemci bağlantısı açar. Modülde `dinle` yoktur.

**Yanlış**

```text
işlev f(){ x; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 1; x; }
```

### T003

İşlem sayı gerektiriyor. Tamsayı veya kesirli bir değer kullanın.

**Yanlış**

```text
işlev f(){ doğru + 1; }
```

**Düzeltilmiş**

```text
işlev f(){ 1 + 1; }
```

### T004

Mantıksal değer bekleniyor. Doğru ya da yanlış üreten bir ifade yazın.

**Yanlış**

```text
işlev f(){ değil 1; }
```

**Düzeltilmiş**

```text
işlev f(){ değil doğru; }
```

### T005

Dizi indisi tamsayı değil. İndis olarak bir tamsayı kullanın.

**Yanlış**

```text
işlev f(){ değişken d = [1]; d[doğru]; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken d = [1]; d[0]; }
```

### T006

Bu değer çağrılamıyor. Parantezden önce bir işlev adı veya kapanış kullanın.

**Yanlış**

```text
işlev f(){ değişken x = 1; x(); }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = || 1; x(); }
```

### T007

Bu alıcıda alana erişilemiyor. Alıcının tipini denetleyin.

**Yanlış**

```text
işlev f(){ değişken x = 1; x.n; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 1; x; }
```

### T008

Bu değerin indisi yok. Köşeli parantezin soluna bir dizi yazın.

**Yanlış**

```text
işlev f(){ değişken x = 1; x[0]; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = [1]; x[0]; }
```

### T009

Alan bulunamadı. Alan adını ve yapının tanımını denetleyin.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(s: S){ s.y; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(s: S){ s.x; }
```

### T010

Argüman sayısı yanlış. Çağrıdaki değerleri parametrelerle eşleştirin.

**Yanlış**

```text
işlev f(){ yazdir_tam(); }
```

**Düzeltilmiş**

```text
işlev f(){ yazdir_tam(1); }
```

### T011

Tip bulunamadı. Tipin adını ve içe aktarma yolunu denetleyin.

**Yanlış**

```text
işlev f(x: Yok){}
```

**Düzeltilmiş**

```text
işlev f(x: tam32){}
```

### T012

Yapıda eksik alan var. Her alana bir değer verin.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(){ S {  }; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(){ S { x: 1 }; }
```

### T013

Dizide farklı tipte öğeler var. Bütün öğeler için aynı tipi kullanın.

**Yanlış**

```text
işlev f(){ [1, doğru]; }
```

**Düzeltilmiş**

```text
işlev f(){ [1, 2]; }
```

### T014

Tip belirlenemedi. Değişken adından sonra iki nokta ve tip yazın.

**Yanlış**

```text
işlev f(){ değişken x = hiç; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x: seçimlik<tam32> = hiç; }
```

### T015

T015 ileti tablosunda yer alır. Bu örnekte ayrıştırıcı [P013](#p013) ile eksik iki noktayı gösterir. İkinci `|` işaretinden önce parametrenin tipini yazın.

**İlk tanı** `P013`

**Yanlış**

```text
işlev f(){ |x| x; }
```

**Düzeltilmiş**

```text
işlev f(){ |x: tam32| x; }
```

### T016

Modül bulunamadı. Modülün adını ve dosya yolunu denetleyin.

**Yanlış**

```text
işlev f(){ m::f(); }
```

**Düzeltilmiş**

```text
modül m { genel işlev f(){} } işlev f(){ m::f(); }
```

### T017

Bu alan yapıda tanımlı değil. Yapıya eksik alanı ekleyin.

**Yanlış**

```text
yapı S {} işlev f(){ S { y: 1 }; }
```

**Düzeltilmiş**

```text
yapı S { y: tam32; } işlev f(){ S { y: 1 }; }
```

### T020

Döndürülen değer işlevin dönüş tipine uymuyor. 'ver' ile bildirilen tipte bir değer döndürün.

**Yanlış**

```text
işlev f() -> tam32 { ver "1"; }
```

**Düzeltilmiş**

```text
işlev f() -> tam32 { ver 1; }
```

### T021

Koşul mantıksal değil. Doğru ya da yanlış üreten bir karşılaştırma yazın.

**Yanlış**

```text
işlev f(){ eğer 1 {} }
```

**Düzeltilmiş**

```text
işlev f(){ eğer doğru {} }
```

### T022

Atama hedefi yazılabilir değil. Bir değişken, değiştirilebilir alan veya dizi öğesi seçin.

**Yanlış**

```text
yapı S { x: tam32; } işlev g(r: &S){ (*r).x = 1; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev g(r: &değişken S){ (*r).x = 1; }
```

### T023

T023 ileti tablosunda yer alır. Dosya düzeyinde `ver` yazınca ayrıştırıcı [P001](#p001) ile bir tanım ister. Dönüşü işlevin içine taşıyın.

**İlk tanı** `P001`

**Yanlış**

```text
ver;
```

**Düzeltilmiş**

```text
işlev f(){ ver; }
```

### T024

Bu ad zaten kullanılıyor. Bildirimlerden birinin adını değiştirin.

**Yanlış**

```text
işlev f(){ değişken x = 1; değişken x = 2; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x = 1; x = 2; }
```

### T026

Bu tip adı daha önce tanımlanmış. Tipe başka bir ad verin.

**Yanlış**

```text
yapı S {} yapı S {}
```

**Düzeltilmiş**

```text
yapı S {} yapı B {}
```

### T027

Döngünün kaynağı dizi değil. 'için' döngüsüne Dizi<T> tipinde bir değer verin.

**Yanlış**

```text
işlev f(){ için n: 1 {} }
```

**Düzeltilmiş**

```text
işlev f(){ için n: [1] {} }
```

### T028

Bit işlemi tamsayı gerektiriyor. İşlecin yanında tamsayı kullanın.

**Yanlış**

```text
işlev f(){ 1 & doğru; }
```

**Düzeltilmiş**

```text
işlev f(){ 1 & 1; }
```

### T030

Tip gereken özelliği sağlamıyor. Tip için özelliği 'uygula' ile tanımlayın.

**Yanlış**

```text
özellik P {} işlev g<T: P>(x: T){} işlev f(){ g(1); }
```

**Düzeltilmiş**

```text
özellik P {} uygula P için tam32 {} işlev g<T: P>(x: T){} işlev f(){ g(1); }
```

### T031

Özellik bulunamadı. Sınırdaki adı ve kapsamını denetleyin.

**Yanlış**

```text
işlev f<T: P>(){}
```

**Düzeltilmiş**

```text
özellik P {} işlev f<T: P>(){}
```

### T040

Modül yüklenemedi. İçe aktarma yolunu ve dosyayı denetleyin.
Bu örnekte `--llvm` aynı konumu iki kez bildirir. Tek dosya eksik.

**Yanlış**

```text
kullan bulunmayan;
```

**Düzeltilmiş**

```text
// dosya: deneme.kem
kullan m;
// dosya: m.kem
genel işlev g(){}
```

### T041

Bu ad modül dışına kapalı. Modülün 'genel' olarak sunduğu bir ad kullanın.

**Yanlış**

```text
// dosya: deneme.kem
kullan m; işlev f(){ m::g(); }
// dosya: m.kem
işlev g(){}
```

**Düzeltilmiş**

```text
// dosya: deneme.kem
kullan m; işlev f(){ m::g(); }
// dosya: m.kem
genel işlev g(){}
```

### T042

Aynı ad birden çok modülden geliyor. Modülü modül::ad biçiminde belirtin.

**Yanlış**

```text
// dosya: deneme.kem
kullan a::*; kullan b::*; işlev f(){ g(); }
// dosya: a.kem
genel işlev g(){}
// dosya: b.kem
genel işlev g(){}
```

**Düzeltilmiş**

```text
// dosya: deneme.kem
kullan a::*; kullan b::*; işlev f(){ a::g(); }
// dosya: a.kem
genel işlev g(){}
// dosya: b.kem
genel işlev g(){}
```

### T043

Sayı hedef tipe sığmıyor. Daha geniş bir tip veya daha küçük bir sayı kullanın.

**Yanlış**

```text
işlev f(){ değişken x: tam8 = 128; }
```

**Düzeltilmiş**

```text
işlev f(){ değişken x: tam8 = 127; }
```

### T044

Çağrıdaki tip sayısı yanlış. '::<T>' içindeki tipleri işlevin tip parametreleriyle eşleştirin.

**Yanlış**

```text
işlev g<T>(){} işlev f(){ g::<tam32, tam32>(); }
```

**Düzeltilmiş**

```text
işlev g<T>(){} işlev f(){ g::<tam32>(); }
```

### T045

Alan dışarıya kapalı. Yapının sunduğu bir yöntem veya genel alan kullanın.

**Yanlış**

```text
// dosya: deneme.kem
kullan m::{S}; işlev f(){ S { x: 1 }; }
// dosya: m.kem
genel yapı S { x: tam32; }
```

**Düzeltilmiş**

```text
// dosya: deneme.kem
kullan m::{S}; işlev f(){ S { x: 1 }; }
// dosya: m.kem
genel yapı S { genel x: tam32; }
```

### T046

Dış dosyadan gelen a modülü ile yerel a çakışıyor. Yerel modülü yeniden adlandır.

**Yanlış**

```text
// dosya: deneme.kem
kullan ara; modül q { modül a { sabit K: tam32 = 2; } } modül a { sabit K: tam32 = 1; }
// dosya: ara.kem
kullan a;
// dosya: a.kem
genel sabit K: tam32 = 3;
```

**Düzeltilmiş**

```text
// dosya: deneme.kem
kullan ara; modül q { modül a { sabit K: tam32 = 2; } } modül b { sabit K: tam32 = 1; }
// dosya: ara.kem
kullan a;
// dosya: a.kem
genel sabit K: tam32 = 3;
```

### T047

İşlev değer döndürmeden bitebiliyor. Her çıkış yoluna 'ver' ekleyin.

**Yanlış**

```text
işlev f() -> tam32 {  }
```

**Düzeltilmiş**

```text
işlev f() -> tam32 { ver 0; }
```

### T048

Tip argümanı sayısı yanlış. Bildirimdeki her tip parametresi için bir tip yazın.

**Yanlış**

```text
yapı K<T> { x: T; } işlev f(x: K<tam32, tam32>){}
```

**Düzeltilmiş**

```text
yapı K<T> { x: T; } işlev f(x: K<tam32>){}
```

### T049

Yöntem özelliğin imzasına uymuyor. Alıcıyı, parametreleri ve dönüş tipini denetleyin.

**Yanlış**

```text
özellik P { işlev g(&kendin) -> tam64; } yapı S {} uygula P için S { işlev g(&kendin) -> tam32 { ver 1; } }
```

**Düzeltilmiş**

```text
özellik P { işlev g(&kendin) -> tam32; } yapı S {} uygula P için S { işlev g(&kendin) -> tam32 { ver 1; } }
```

### T050

Tip kendi içinde sınırsız büyüyor. Araya Dizi<T> veya başvuru koyun.

**Yanlış**

```text
yapı S { x: S; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; }
```

### T051

`main` içeren deneme.kem kendini içe aktarıyor. Döngüyü kaldır.

**Yanlış**

```text
kullan deneme; işlev main() -> tam32 { ver 0; }
```

**Düzeltilmiş**

```text
işlev main() -> tam32 { ver 0; }
```

### T052

Çeşitte 257 varyant var. En çok 256 varyant bildir veya ayrıntıyı yükte taşı.

**Yanlış**

```text
çeşit C {
A0, A1, A2, A3, A4, A5, A6, A7, A8, A9, A10, A11,
A12, A13, A14, A15, A16, A17, A18, A19, A20, A21, A22, A23,
A24, A25, A26, A27, A28, A29, A30, A31, A32, A33, A34, A35,
A36, A37, A38, A39, A40, A41, A42, A43, A44, A45, A46, A47,
A48, A49, A50, A51, A52, A53, A54, A55, A56, A57, A58, A59,
A60, A61, A62, A63, A64, A65, A66, A67, A68, A69, A70, A71,
A72, A73, A74, A75, A76, A77, A78, A79, A80, A81, A82, A83,
A84, A85, A86, A87, A88, A89, A90, A91, A92, A93, A94, A95,
A96, A97, A98, A99, A100, A101, A102, A103, A104, A105, A106, A107,
A108, A109, A110, A111, A112, A113, A114, A115, A116, A117, A118, A119,
A120, A121, A122, A123, A124, A125, A126, A127, A128, A129, A130, A131,
A132, A133, A134, A135, A136, A137, A138, A139, A140, A141, A142, A143,
A144, A145, A146, A147, A148, A149, A150, A151, A152, A153, A154, A155,
A156, A157, A158, A159, A160, A161, A162, A163, A164, A165, A166, A167,
A168, A169, A170, A171, A172, A173, A174, A175, A176, A177, A178, A179,
A180, A181, A182, A183, A184, A185, A186, A187, A188, A189, A190, A191,
A192, A193, A194, A195, A196, A197, A198, A199, A200, A201, A202, A203,
A204, A205, A206, A207, A208, A209, A210, A211, A212, A213, A214, A215,
A216, A217, A218, A219, A220, A221, A222, A223, A224, A225, A226, A227,
A228, A229, A230, A231, A232, A233, A234, A235, A236, A237, A238, A239,
A240, A241, A242, A243, A244, A245, A246, A247, A248, A249, A250, A251,
A252, A253, A254, A255, A256
}
```

**Düzeltilmiş**

```text
çeşit C { Alt, Üst(tam32) }
```

### T053

Bu tipte eşitlik karşılaştırması yapılamıyor. Karşılaştırılabilir bir öğe seçin.

**Yanlış**

```text
yapı S { x: tam32; } işlev f(a: S, b: S){ a == b; }
```

**Düzeltilmiş**

```text
yapı S { x: tam32; } işlev f(a: S, b: S){ a.x == b.x; }
```

### T054

Aynı yere iki başvuru veriliyor ve biri değiştirilebilir. Birini kaldırın ya da ayrı bir değer verin.

**Yanlış**

```text
işlev g(a: &değişken tam32, b: &değişken tam32){} işlev f(){ değişken x = 1; değişken y = 2; g(&değişken x, &değişken x); }
```

**Düzeltilmiş**

```text
işlev g(a: &değişken tam32, b: &değişken tam32){} işlev f(){ değişken x = 1; değişken y = 2; g(&değişken x, &değişken y); }
```

## V · Vektör

### V001

Vektör şeridinin tipi geçersiz. Sayısal veya mantıksal bir tip seçin.

**Yanlış**

```text
işlev f(x: vektör<metin, 4>){}
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){}
```

### V002

Vektörün şerit sayısı geçersiz. 2, 4, 8, 16, 32 veya 64 şerit seçin.

**Yanlış**

```text
işlev f(x: vektör<tam32, 3>){}
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){}
```

### V003

Vektörler uyuşmuyor. Şerit tiplerini ve sayılarını eşitleyin.

**Yanlış**

```text
işlev f(a: vektör<tam32, 8>, b: vektör<tam32, 4>){ a + b; }
```

**Düzeltilmiş**

```text
işlev f(a: vektör<tam32, 4>, b: vektör<tam32, 4>){ a + b; }
```

### V004

Tek bir değer vektörle birlikte kullanılamaz. Değeri vektor_doldur ile şeritlere yayın.

**Yanlış**

```text
işlev f(x: vektör<tam32, 4>){ x + 1; }
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){ x + x; }
```

### V005

Kesirli vektörlerde kalan işlemi tanımsız. '%' için tamsayı şeritler kullanın.

**Yanlış**

```text
işlev f(x: vektör<kesirli32, 4>){ x % x; }
```

**Düzeltilmiş**

```text
işlev f(x: vektör<kesirli32, 4>){ x * x; }
```

### V006

Kesirli vektörlerde bit işlemi tanımsız. Tamsayı şeritler kullanın.

**Yanlış**

```text
işlev f(x: vektör<kesirli32, 4>){ x & x; }
```

**Düzeltilmiş**

```text
işlev f(x: vektör<kesirli32, 4>){ x + x; }
```

### V009

İndirgeme işlemi vektör bekliyor. Çağrıya tek bir vektör verin.

**Yanlış**

```text
işlev f(x: vektör<tam32, 4>){ vektor_topla(1); }
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){ vektor_topla(x); }
```

### V010

Seçim maskesi geçersiz. İlk argümana mantıksal şeritli bir vektör verin.

**Yanlış**

```text
işlev f(x: vektör<tam32, 4>){ vektor_sec(x, x, x); }
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){ vektor_sec(vektor_esit(x, x), x, x); }
```

### V011

Yüklenecek şerit sayısı belirsiz. Hedef değişkenin tipini vektör<T, N> biçiminde yazın.

**Yanlış**

```text
işlev f(d: Dizi<tam32>){ değişken v = vektor_yukle(d, 0); }
```

**Düzeltilmiş**

```text
işlev f(d: Dizi<tam32>){ değişken v: vektör<tam32, 4> = vektor_yukle(d, 0); }
```

### V020

Şerit okumak için ilk argüman vektör olmalı. Tek bir sayıdan şerit seçemezsin.

**Yanlış**

```text
işlev f(x: vektör<tam32, 4>){ vektor_eleman(1, 0); }
```

**Düzeltilmiş**

```text
işlev f(x: vektör<tam32, 4>){ vektor_eleman(x, 0); }
```
