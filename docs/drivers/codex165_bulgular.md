# Dalga 165 · Yazma yolları, bağlam ve değerlendirme sırası

## Tanımın yanıtlaması gereken sorular

[1.0 tanımı](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md) sustuğunda
derleyicinin yanıtını beklenen değere çevirmedim. Dalga 163'teki 424
satırın 306'sı kabul, 118'i ret. Aşağıdaki her örnek
`python3 -B tools/matris163/kapi.py --kaynak <birleşim>` ile üretilebilir.
`--gozlem` her birini ayrı denetleyip kabul edilenleri iki kipte
çalıştırır. Sonuçlar `build/gozlem163-*/gozlem.tsv` içinde kalır.
Sayılar iki kipi bir kez sayar.

| Soru | Örnek birleşim | Adet | ARM64 gözlemi |
|---|---|---:|---|
| Değer parametresine yeniden atanabilir mi? | `parametre/tam64/ata` | 34 | Hepsi kabul, örnekte 9 |
| Tek ve iç içe desende yük adı yazılabilir mi? | `iç_yük/tam64/ata` | 68 | Hepsi kabul, örnekte 9 |
| Tur adı ya da alanı yazılabilir mi? | `tur/üçlü/alan_yaz` | 34 | Hepsi kabul, örnekte alan ölçüsü 257 |
| Yakalanan ada yeniden atanabilir mi? | `yakalama/tam64/ata` | 34 | Hepsi kabul, örnekte 9 |
| Lambda parametresi yazılabilir mi? | `lambda/tam64/ata` | 34 | Hepsi kabul, örnekte 9 |
| Generic değer parametresine atama serbest mi? | `generic/tam64/ata` | 32 | Hepsi kabul, örnekte 9 |
| Değer alıcısı kendine atama yapabilir mi? | `alıcı/tam64/ata` | 34 | Hepsi kabul, örnekte 9 |
| Dizi öğesinin alanına ve alt alanına yazılabilir mi? | `öğe/üçlü/alan_yaz` | 36 | Hepsi kabul, örnekte alan ölçüsü 257 |
| Sınırsız T üzerinde alan yazma somut tipe ertelenir mi? | `generic/üçlü/alan_yaz` | 16 | Hepsi T007 |
| Sınırsız T dönüşümünde somut tip yeterli mi? | `generic/tam8/olarak` | 16 | Hepsi E002 |
| T dizi olduğunda gövdede büyütülebilir mi? | `generic/dizi/büyüt` | 16 | Hepsi T001 |
| T mantıksal olduğunda ve, veya kullanılabilir mi? | `generic/mantıksal/ve` | 32 | Hepsi T004 |
| Karakter sıralamaya ve bölmeye katılır mı? | `yerel/karakter/sırala` | 38 | Hepsi T003 |

Yeni 51 belirsiz birleşim için iki soru daha var.

- DT-BEL-001 açık `&değişken d[i]` almayı yasaklıyor. Öğede yöntem
  çağrısının örtük alıcısı da bu kapsama girer mi?
  `alıcı_öğe/tam64/değiştir` dahil üçü T022.
- `bir()` hangi tiplerde hangi değeri üretir, beklenen tip `&` altına
  geçer mi? DT-YER-001 adı ve sonucu burada tanımlamıyor. 48 kaynağın
  34'ü kabul edildi. Üç tamsayı tipinde sekizer konum 1 verdi.
  `bağlam_başvuru/kesirli32/bir` iki kipte de dörtle ölçeklenince 0,
  diğer yedi konum 4 verdi. Yapı ve iç içe seçimlikte yalnız başvuru
  kabul edildi. Yapı komşuları ve iç desen tutmadı (−701 ve −702).
  Diğer 14 kaynak T001, T020 veya T013 aldı.

## Gözlenen beş kök

Kümeler gözlenebilen davranışa dayanıyor. Derleyici kaynağı incelenmedi.
[Açık tablosunda](../../tests/matris163/acik.tsv) her birleşim ve kip
için beklenen ve gelen çıktı ayrı. Aşağıdaki örnekler daha küçük
olduğu için bazı sayılar farklı. Her örnek ayrı bir dosya.

### C165-001 · Küresel alıcıda değişiklik kalmıyor

DT-TIP-006, DT-BEL-001 ve DT-BEL-004. Değişebilir alıcı aynı yere
başvurur. Üç birleşim, iki kipte de aynı fark. Küçük örnekte 37
beklenirken 9 yazılıyor. Matriste yöntemin içinden okunan yeni değer
doğru, çağrıdan sonraki küresel okuma eski. Aynı yöntemin yerel ve alan
alıcısında iki okuma da yeni değeri veriyor.

```kemgu
küresel değişken x: tam64 = 9;
uygula tam64 {
    işlev koy(&değişken kendin) { güvensiz { *kendin = 37; } }
}
işlev main() -> tam32 {
    güvensiz { x.koy(); yazdir_tam64(x); }
    ver 0;
}
```

### C165-002 · Çift başvuruda alan yazma

DT-BEL-001 ve DT-TIP-004. `*p` değişebilir yapı başvurusunu verir.
Aşağıda iki kipte de beklenen 37, gelen 13. Matrisin beş birleşiminde
alan, iç alan, kopya, ikinci başvuru ve art arda yazma etkileniyor.
-O2'de beşi eski değeri okudu. -O0'da alan, ikinci başvuru ve art arda
yazma SIGSEGV ile sonlandı. Kopyada özgün değer değişmedi, iç alanda
ayrıca komşu kontrolü −503 yazdı. Süreç hataları mimariye ve yerleşime
duyarlı olabilir. Açık tablosu bu değişikliği de bildirir. Aynı
başvurudan bütün yapıyı değiştirme ve yöntem çağrısı geçti.

```kemgu
yapı K { sol: tam32; v: tam64; }
işlev main() -> tam32 {
    değişken x = K { sol: 31, v: 13 };
    değişken r = &değişken x;
    değişken p = &değişken r;
    (*p).v = 37;
    yazdir_tam64(x.v);
    ver 0;
}
```

### C165-003 · Sayısal literal başvuru altında hedef tipi almıyor

DT-TIP-001, DT-TIP-002, DT-TIP-009 ve DT-BEL-001. Bildirimdeki
`&tam64` hedefinin gösterdiği tip `tam64`. Aynı aileden 37 bu tipe
sığıyor. Beklenen kabul ve 37, gelen T001 (`&tam32`). Aynı fark
`tam8`, `dtam64` ve `kesirli32` (37.25) ile toplam dört birleşim.
Başvuru dışındaki yedi konumda değerler doğru. Ret, iyileştirmeden
önceki ortak denetimde oluşuyor.

```kemgu
işlev main() -> tam32 {
    değişken r: &tam64 = &37;
    yazdir_tam64(*r);
    ver 0;
}
```

### C165-004 · Başvuru altındaki hiç için geçersiz LLVM

DT-TIP-007, DT-TIP-009 ve DT-BEL-001. Altı birleşim. Açıkça
`seçimlik<T>` beklenen yerde `hiç` boş seçeneği verir. Aşağıda beklenen
çıkış 0. Denetim başarılı, her iki kipte clang
`use of undefined value '@hiç'` ile duruyor. `&[]`, `&değer(...)`
ve `&üret()` aynı konumda çalışıyor.

```kemgu
işlev main() -> tam32 {
    değişken r: &seçimlik<tam64> = &hiç;
    eşleş *r { hiç => { ver 0; } _ => { ver 1; } }
}
```

### C165-005 · Dosyada sabitsüre varken kısa devrede sabit okunuyor

DT-SOZDIZIM-001 ve DT-SOZDIZIM-003. Soldaki değer sonucu belirlediğinde
sağdaki sabit okunmaz. DT-ES-002'deki etiket bu ifadenin işleneni değil.
İki birleşim, iki kip. Beklenen çıkış 0, gelen sıfıra bölme paniği
(SIGABRT). Matris `yanlış ve b` ile `doğru veya b` örneklerinin ikisini
de içeriyor. Etiketsiz dosyada ve sağ yan işlev ya da yöntem olduğunda
kısa devre doğru.

```kemgu
sabit b: mantıksal = (1 / 0) == 0;
işlev main() -> tam32 {
    değişken v: sabitsüre<tam32> = sabitsüre_olustur(4);
    eğer yanlış ve b { ver 1; }
    ver 0;
}
```

### Tekrar

Küçük örneği `build/kucuk165.kem` adıyla kaydettikten sonra her kipi
aynı IR'den bağlamak için şu komutlar kullanılabilir. C165-003 için ilk
adım, C165-004 için bağlama adımı ret verir.

```bash
(
    set -e
    ulimit -v 2097152
    ulimit -c 0
    p=$(mktemp -d build/deneme165.XXXXXX)
    timeout 10 build/kemgu --check build/kucuk165.kem
    timeout 10 build/kemgu --llvm build/kucuk165.kem > "$p/a.ll"
    for kip in -O0 -O2; do
        timeout 10 clang "$kip" "$p/a.ll" build/kdl_runtime.o -pthread -lm -o "$p/a$kip"
        timeout 10 "$p/a$kip"
    done
)
```

## LLVM duyarlılığı

`make matris163_bozma` ilk dört araç kontrolünden sonra
[LLVM denemelerini](../../tests/matris163/llvm_bozma.py) çalıştırır.
Her özgün kaynak iki kipte yeşil olmalı. Yalnız `dene0` içinde tek
eşleşme değişir, yerel ikiz korunur. Yeniden bağlama ya da yürütme
hatası yakalama sayılmaz. Matrisin kendi karşılaştırması yeni bir
yanlış değer bildirmeli. Dokuz bozmanın dokuzu da iki kipte yakalandı.
Sessiz kalan yok.

| Üretilen IR'de değişiklik | Yakalayan birleşim | Gözlenen fark |
|---|---|---|
| Bütün yazmayı kaldır | `çift_değişir/tam64/bütün` | İki okumada 8589934631 yerine 9 |
| İlk yazmayı kaldır | `eşleş_başvurusu/tam64/iki_yaz` | Sonuç doğru, ara değer 29 yerine 9 |
| Geçici değerin yerine adresini al | `geçici/tam64/f` | 8589934631 yerine adres |
| Kopyaya adresi geçir | `tur_başvurusu/tam64/kopyala` | Eski değer 9 yerine adres |
| 32 bite daralt ve sıfırla genişlet | `alan_başvurusu/tam64/ikinci` | Üç okumada 39 |
| 8 bite daralt ve sıfırla genişlet | `yük_başvurusu/dtam64/bütün` | İki okumada 33 |
| İlk iki argümanın çağrı sırasını değiştir | `sıra/yalın/argüman` | Sonuç 123, iz 123 yerine 213 |
| İlk iki alanın çağrı sırasını değiştir | `sıra/etiketli/yapı` | Sonuç 123, iz 312 yerine 132 |
| Sağ komşuyu değiştir | `alıcı_alan/tam64/değiştir` | 47 yerine 46 komşu kontrolünde −501 verdi |
