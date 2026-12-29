# Derleyici geçişinde ölçülen sınırlar

## Özellik sınırında G006

[Alıcı örneğinde](../../tests/kural169/ornek/temkin.kem) alanı
`Dizi<&tam32>` yapınca eski denetim kabul ediyor, güncel denetim G006
veriyor. Yöntem yalnız `*x` okuyor. Alan `Dizi<tam32>` olunca çağrı geçiyor
ve program 42 yazıyor. [Saklayan örnekte](../../tests/kural169/ornek/sinir.kem)
ise yerel adres gerçekten dizide kalabiliyor. Bu iki durumun
[kitaptaki ayrımı](../../belgeler/kitap/11-generic.md) yalnız bu şekiller
için ölçüldü.

## Ölçümün kapsamı

[Tablo](codex169_kurallar.tsv) yalnız `git diff 6e5d5c0c2..d2b48446e -- LOOP.md`
farkında geçen D-14xx ve D-15xx numaralarını içerir. Tekrarlanan kararlar
bir kez sayıldı. Bir kararda birden çok değişim varsa satırlar ayrıldı.
81 karar, 103 ölçüm ve bunların içinde 58 ayrı kabulden rete geçiş var.
İki uçta yalnız hız değişimi saptamak için zaman karşılaştırması yapılmadı.
Farkta bu aralığa ait yalnız hız kararı yok.

* `önce` için yalnız `/home/msyrt/Desktop/kc125/build/codegen` çalıştırıldı.
  Bu ikilinin kaynak sürümünü varsaymadım. `şimdi` bu ağacın `build/codegen` ikilisi.
  `--check` çıkış 0 kabul, 1 ret. `--checkdump` çıkışı kabul ölçütü olmadı.
* `ret` satırında dosya öneridir. Eski yazım için öneri parçasını bir kez
  değiştir. İmzası değişen iki bildirimde yalnız “Önerinin kullanımı”
  yorumundan önceki bölüm karşılaştırılır. Çok dosyalı programları
  `// dosya:` başlıklarından ayıran araç kitapla aynı.
  `kod` ilk tanı, `şimdi` bütün tanılar. 58 ret için 29 farklı kod ve 60 tanı var.
  L007 ardından L001 de geliyor. Döngülü yeniden yayım iki T002 veriyor.
* Diğer satırlarda `OK` tip denetimi, virgüllü kodlar ilk görülme sırasında
  farklı tanılar, `çıkış:metin` derlenip çalıştırılan program. Dikey çizgi
  satır sonudur. Negatif çıkış sinyal numarasının eksisidir. `check=`,
  `IR=` ve `clang=` hangi aşamanın durduğunu ayırır. İki uçta da
  `--llvm`, Clang ve aynı `build/kdl_runtime.o` kullanıldı. Değişken eski
  sonuçlar tek koşum örneğidir. Hedef sonuç kaynak programdan gelir.
* D-1465 için `--llvm` çıktısında `@dar` çağrısının bağımsız değişkeni,
  D-1470 için `--arayuz` çıktısında `UST` alanı karşılaştırıldı.
  D-1427'nin modül örneği iki uçta da 42 verdi. Ara sürümdeki yanlış
  reddi bu iki ikiliyle gözlemlemedim.
* `test/inceleme/5/m_g006_u.kem` önce 0, şimdi 1 ve iki G006
  (9 ve 10. satırlar). `test/moduller/d1258_alt.kem` önce 0, şimdi 1
  ve G006 (7. satır). İzlenen 51 `ornekler/**/*.kem` dosyasının tamamı
  iki ikiliyle ayrı ayrı `--check` denetiminden geçti.

Depo kökünde iki uçtaki retleri ve önerileri yeniden ölçmek için

```sh
python3 -IB tests/kural169/ornekler.py /home/msyrt/Desktop/kc125/build/codegen
make -j2 calistir_kural169
```

İlk komut yerel eski ikiliyi gerektirir. İkinci komut yalnız güncel ikiliyle
bütün satırları, kitap örneklerini, sürüm notunu ve bozmaları sınar.
Sayısal karşılıkların bağımsız hesabı için

```sh
python3 -c 'print(298 % 256, ((100 + 100) - 256) // 2, 1 << 40, (1 << 64) - 1)'
```

## Dil tanımıyla karşılaştırma

| Kararlar | Dayanak ve karar |
|---|---|
| D-1400…1411, D-1527, D-1532…1533 | [DT-TIP-007](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-007) ilk uyan kolu ve başvurunun tek katını, [DT-TIP-011](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-011) yükü ve adın tekliğini belirtir. DT-TIP-005 işlev bağlamasına yeniden atamayı yasaklar. DT-BEL-002 ve 006 tüketimi zorunlu tutar. |
| D-1412…1427, D-1480…1485 | [DT-TIP-006](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-006) alıcı, çift başvuru ve açık tip argümanını, [DT-TIP-010](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-010) her kullanımdaki sınırı ve imzayı belirler. DT-BEL-005'e göre başlık bekleyen çağrı dinamik dizi ister. Yöntem ve işlev değeri istisna sayılmadı. |
| D-1440…1448, D-1520…1526, D-1534…1535 | [DT-BEL-001](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-bel-001) yazma yolunu ve yaşam süresini, DT-BEL-004 ham okumayı, DT-TIP-013 metin içeriği eşitliğini belirler. DT-SOZDIZIM-001 ve 003'e göre okunmayan sabit paniğe yol açmamalı. |
| D-1460…1470 | [DT-TIP-002 ve 003](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-003) hedef genişliğini ve iç tipleri kapsar. 64 bitten doğrudan 8 veya 16 bite daraltma E004. 298'in alt baytı 42, tam değer kaybolur. DT-CAL-001 ve 002 sıfır böleni ve sınır dışı indisi durdurur. DT-TIP-008 şerit sayısının değerini belirler. |
| D-1500…1509 | [DT-MOD-001 ve 002](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-mod-002) en iç kapsam, dosya gizliliği ve iç modül ayrımını belirler. İşlev tutan alan da dışarıdan okunmak için açık olmalı. |
| D-1528…1531, D-1540 | DT-ES-002 gizli dala izin vermez. DT-TIP-009 sarıcıların iç tipine bakar. DT-TIP-012 doğrudan sonsuz boyu yasaklar. Eksik tip ve büyüyen argümandaki ayrıntılar aşağıda. |

## C169-001 · Alıcının saklama olasılığı

DT-BEL-001 yerel adresin kaçmasını ve kapanışın dışarıya başvuru
koymasını yasaklar. Sınırlı alıcı adresi saklayabilecek tipteyse
gövde yalnız okuyunca da G006 verileceği açık değil. Yukarıdaki
`temkin.kem` ölçümü için bu sınırlamanın ayrıca belirtilmesini öneriyorum.
`kurucu.kem` içinde de dizi öğesinin yöntemi yerine çağıranda hazırlanmış
değer dönünce G006 kalkıyor. Her sınırlı çağrı reddedilir diye genellenemez.

## C169-002 · Değişen tip argümanı

[DT-TIP-012](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-012)
dizi üzerinden sonlu boyu anlatıyor. [Örnekte](../../tests/kural169/ornek/agac.kem)
`K<A<T>>` yerine `K<A<seçimlik<T>>>` koyunca fiziksel boydan ayrı olarak
her adım yeni bir tip gerektiriyor. Önce kabul, şimdi T050. Bu iki
denetimin ayrı koşullar olarak belirtilmesini öneriyorum.

## C169-003 · Belirsiz yük

DT-TIP-004 boş dizi için bağlam ister. DT-TIP-007 ve 011, kurucuda
verilmeyen yükün desende kullanımı ile kullanılmamasını tam ayırmıyor.
`yuk.kem`, `ic_yuk.kem` ve `belirsiz.kem` eski biçimleri önce 0, şimdi 1
ve T014. Kitapta hata yükünün atıldığı başvuru örneği geçiyor. Kullanılan
yük ile tipi belirsiz başvuruya ne zaman açıklama gerektiği belirtilmeli.

## C169-004 · İzin genişliği

DT-BEL-003 devirde bit kümesini tarif ediyor. Sabit izin değerinin
0…65535 aralığı açıkça yazılmalı. `izin.kem` içinde −1 önce kabul,
şimdi CP004. Önerideki 3 yalnız bu örneğin maskesi.

## C169-005 · Gizli koşul ve sabit

DT-ES-002 ve 005 dal koşulunu açıklıyor. Gizli kısa devrenin sağında
panikleyebilen bir sabit ile gizli yükü literal desenle sınama da
anılmalı. `sabit.kem` ve `gizli.kem` eski biçimleri önce 0, şimdi 1
ve CT001. Açık koşulda atlanan sabit ise DT-SOZDIZIM-003'e göre okunmaz.

## C169-006 · G006 iletisinin birleşimi

[İleti kuralı](codex136/kural.md) dosya ve konum hariç 160 karakter
istiyor. Aşağıdaki dokuz satırlık örneği `build/temkin169.kem` olarak
saklayıp iki derleyiciyle `--check build/temkin169.kem` çalıştırınca
kc125 kabul (0), güncel ikili ret (1) veriyor.

```kemgu
özellik Al { işlev al(&kendin, x: &tam32) -> tam32; }
yapı S { d: Dizi<&tam32>; }
uygula Al için S { işlev al(&kendin, x: &tam32) -> tam32 { ver *x; } }
işlev yerel<Q: Al>(q: &Q) -> tam32 { değişken n = 42; ver q.al(&n); }
işlev main() -> tam32 {
    değişken s = S { d: [] };
    yazdir_tam(yerel(&s));
    ver 0;
}
```

Güncel çıktı

```text
hata[G006]: Yerel değişkenin adresi kapsam dışına çıkamaz. Adres yerine değeri kopyalayın.: Çağrılan işlev kendi yerelinin adresini 'S' kabına koyabilir. Başvuru saklamayan bir tip kullanın.
```

Önekten sonraki ilk satır 178 karakter. Aynı ölçü `sinir.kem` için 181,
`parametre.kem` için 200. Üçünde de iki açıklama `.:` ile birleşiyor.
Ayrıntılı olanın tek başına kullanılması yeterli. Derleyiciye dokunulmadı.

## C169-007 · Dizin nedenleri

Kitaptaki tanı dizini örnek barındırmıyor, derslere bağlantı veriyor.
Bağlantılar üretildiğinde her yeni ret kodunun dersini kapı denetliyor.
`tools/belge/tani_nedenleri.tsv` içinde CP005 için lineer varyant yükünün
atılması, T014 için eksik desen yükü ve G006 için sınırlı çağrının
ayrıntılı iletisi yok. Bunlar kodu değiştirmeden neden listesine eklenebilir.
DT-TIP-011 genel olarak L001 diyor, yetki yükü için ölçülen CP005 ayrımı
da belirtilmeli. Kaynak tablo ve dil tanımı bu dalganın dışında.
