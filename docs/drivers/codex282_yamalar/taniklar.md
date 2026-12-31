# En küçük tanıklar ve yama kararları

Her örneği ayrı çalıştırın. Taban, görev commit'inin ebeveyni f577e24ab.
[Kapı](../../../tests/kusur282/kapi.py) bozmaları geçici dizinde gerçek
derleyicilere dönüştürüyor. Derlenmeyen bozma başarı sayılmıyor.

## C282-001 · Kullanılmayan ithal kapanış

```kem
kullan stdlib::paralel::*;
işlev main() -> tam32 { ver 0; }
```

`--llvm` beş dış lambda yayımlıyordu. cf6b90d01 ile konak biriminde
içe aktarılan kapanışlara iç bağlama verildi. [Tanık](../../../tests/kusur282/bag.py)
tek kapanışa indirir. Adresi döndürülen yakalamalı toplayıcının çağrısı
42, çağrısız sürüm 0 döner. Aynı kaynak doğrudan derlenince simge dışarıda kalır.

## C282-002 · Konum gerektirmeyen istek

```kem
// Türkçe
işlev ölç() {}
```

`--lsp` ile belgeyi açıp ilk konumda completion isteyin. Açılış maliyeti
çıkarıldığında ls_belge çağrısı 1 → 0, documentSymbol için 1 → 1.
af9632941 yalnız konum gerekmeyen dalı öne aldı. [Sayaç](../../../tests/kusur282/olcum.py)
aynı belge üzerinde istekli ve isteksiz oturumların farkını alır.

## C282-003 · Yerel okumanın üst düzey ada katılması

```kem
sabit say: tam32 = 1;
işlev f(say: tam32) -> tam32 { ver say; }
işlev g() -> tam32 { ver say; }
```

Son satırdaki say üzerinden rename isteyin. Önce üç satır,
c2a64dd4d sonrasında ilk ve son satır değişir. İmlecin gösterdiği ad
için bağlayan düğüm karşılaştırılır. Yeni adın yerel bir bağa yakalanacağı
istek reddedilir. [İstekler](../../../tests/kusur282/sunucu.py) parametre,
kapanış, ilk değer, blok, döngü, eşleşme kolu ve UTF-16 konumunu sınar.
Yerel bildirimleri yeniden adlandırma desteği eklenmedi.

## C282-004 · Eksik alan

```kem
yapı K { a: tam32; b: tam32; }
işlev f(k: K) { eşleş k { K { a } => {} } }
```

caac73437 ile T012 notunda K.b alanı ve desene ekleme önerisi var.
Kurucu için değer verme önerisi kullanılır. Tanı mevcut eksik alan
kararına bağlıdır.

## C282-005 · Özellik imzası

```kem
özellik P { işlev al(kendin) -> tam32; }
yapı S { v: tam32; }
uygula P için S {}
```

fb9a9278b ile T049 notu P.al yöntemini adlandırıyor. Yöntem varsa
ilk ayrışan bileşen yazılır. Fazla yöntem, alıcı, parametre sayısı,
tip parametresi sayısı, ek sınır, sıra ve dönüş tipi için
[ret ve onarım çiftleri](../../../tests/kusur282/tani.py) var.

## C282-006 · Eksik kol yolu

```kem
işlev f(x: seçimlik<mantıksal>) {
    eşleş x { hiç => {} değer(doğru) => {} }
}
```

4a521d516 ile M001 notu değer → yanlış yolunu gösteriyor.
Kapsama denetiminden dönerken başarısız dal kaydedilir. Birden fazla
yükte kardeş sütunları birbirinin çocuğu gibi göstermemek için
ortak kurucuda durulur.

## C282-007 · Tamamlama sözlüğü

C282-002 belgesine completion isteyin. Altı temel tip ayrı sayıldığında
29/46 anahtar sözcük var. [Öneri](C282-007.patch) ile 46/46.
`tools/belge/dil_uret.py` içindeki anahtarlar ile karşılaştırıldı.
`test/lsp_korpus/tamamlama.json` eski diziyi birebir istiyor. Bu beklenti
ve sözlük birlikte yenilenmeli. Deneme sürümü fazladan bir LSP testini
kırdığı için ürüne alınmadı.

## C282-008 · Yinelenen T040

```kem
kullan olmayan0;
kullan olmayan1;
```

`--checkdump` iki, `--llvm` dört satır. [Öneri](C282-008.patch)
ikinci eklemeyi kaldırıyor. Sıfır, bir, iki eksik modül ile LLVM
satırları 0/2/4 → 0/1/2. Her bağımsız konum korunuyor.
`tests/belge220/tani.py` içindeki tek_tani iki T040 bekliyor.
Bu sözleşmeyi güncellemeden yama uygulanmadı.

## C282-009 · Modülün iç adının nota sızması

```kem
// yan.kem
genel çeşit R { A, B }
// ayri.kem
genel çeşit R { A, C }
// ana.kem
kullan yan olarak m; kullan ayri olarak n;
işlev f(x: m::R) { eşleş x { m::R::A => {} } }
```

C282-006'nın ilk halinde M001 notu R$yan::B diyordu. 19371b641 ile
R::B yazıyor. C282-005 için de iki adaş P özelliğinde eksik, fazla ve
dönüşü farklı yöntemlerin notları artık iç eki taşımıyor. Aramada
kullanılan anahtar değişmedi. Kapı yalnız sunumdaki düzeltmeyi geri
alarak dört örnekte de $yan ekini arar.

## C282-010 · Donuk T020 yanıtı

```kem
işlev main() -> tam32 { ver "yanlış"; }
```

`python3 -B tools/lsp/kos.py --derleyici build/codegen` içinde tani_tip
iki sürümde de kalıyor. Açılış tanısının sonundaki
`  Bildirim: 1:18` satırı `test/lsp_korpus/tani_tip.json` içinde yok.
Kaynak konumu doğrulandı. Öneri, T020'nin bu ek satırını ilgili beklenen
message alanına eklemek. Mevcut sınama ve tanı korundu.
