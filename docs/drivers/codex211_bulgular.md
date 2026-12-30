# Dalga 211 · Bütün program ligi

[Programlar](../../tests/lig211/) her çalıştırmada tek bir pozitif boy
alır ve bir ondalık tam64 satırı yazar. [Beklenen değerler](../../tests/lig211/beklenen.tsv)
iki dil ve ayrıca C11 UBSan koşusunun uyuştuğu 45 örnektir.
C, -DKISIT=restrict ile ikinci kez derlenir. İşaretçi almayan
Mandelbrot ve vezir için bu iki C kolu aynıdır.

Fannkuch dönüşü işaretli toplam × 1000 + tepe, sözcük sayımı
sözcük adedi × 10⁹ + ilk baytların toplamı, LZ77 dönüşü
paket boyu + açılan baytların ağırlıklı toplamıdır. Ters tamamlayanda
A,C,G,T sırasıyla 0,1,2,3. Dokuzlu baz dizileri doğrusal yoklama ile
sayılır. LU matrisi köşegen baskın, pivotlama yok. İki boyutlu
n-cisimde sekiz kütle vardır. Isı yayılımında sınır sabit, 80 adım.
Bütün işlerde girdi üretimi ve ayırma süreye dahildir.

## Tabanın sıcak döngüleri

[Taban](codex211_taban.tsv) ve [yan yana makine kodu](codex211_sicak.md)
aynı ikililerin iki ayrı koşusundan gelir. Aşağıdaki paylar büyük boyda
yürütülen **komut** oranıdır. CPU süresini komutlara orantılı dağıtmadım.
Örneğin bir bölme ile bir toplama farklı sayıda çevrim alabilir.
C kütüphanesine taşınan kopyada yalnız çağrı sayılır.

| İş | Bulgular |
|---|---|
| Ağaç | K'de B14 ve B15 seçimlik kuran yığın hareketleriyle birlikte %24,9. Gezinmede B2 boy ve B3 genişlik/veri okumaları %10,2. C doğrudan 20 baytlık düğüme gider. |
| N-cisim | Çift güncellemesi C %92,2, K %82,8. 672000 çiftte blok başına 66 ve 71 komut. İç Newton döngüsünün bölmeleri aynı. |
| Dijkstra | K'de çocuk ve ebeveyn için B42,43,46,48 ikişer komutluk sınır sınamaları %23,1. C doğrudan yığın yüklerini yapar. |
| Fannkuch | İki uçtan ilerleyen takasta K B49 ve B50 %17,8. C B23 tek blok. Kopyada C de kütüphane çağırıyor. |
| Floyd | Dört şeritli karşılaştırma ve koşullu saklama iki yanda aynı, ana blok %38,7 ve %37,6. K'nin tüm fazlası %2,8. |
| Isı | C iki yönde ayrı ayrı %47,2, K ortak gövdede %93,7. K toplamda daha az komut yürütüyor. Küçük boydaki farkı sınır denetimine yüklemek için kanıt yok. |
| LU | Sıcak gövde aynı 15 komut (%92,6 ve %90,4). K'nin dıştaki satır denetimleri ve kurulum dahil net fazlası %2,3. |
| LZ77 | İki kaynak baytının B21,22 sınır blokları %16,2. Girdi kurulumunda C ikişer bayt, K tek tek ilerliyor. |
| Mandelbrot | Aynı kaçış döngüsü. 362847688 ve 362847687 komut. Ölçülen küçük fark tek bir sıcak komuta bağlanamaz. |
| K-nükleotit | Maske sonrası iki ayrı tablonun boyu kanıtlanmıyor. B19,23,26 içindeki karşılaştırma ve dallar toplam 4839054 komut (%11,4). C iki eşitliği ccmp ile birleştiriyor. |
| Sanal makine | Eşleşme iki tarafta da karşılaştırma ağacı. 15138816 okumada K B16 boy karşılaştırması ve dalı %10,7. |
| Sözcük | Üretim %63,7 ve tarama %36,3 iki yanda da aynı sayıda komut. Süre farkı için kod yerleşimi ve yük ayrıştırılmadı. |
| Spektral norm | Dört şeritte sıra korunuyor. İlk çarpımda 31 yerine 34 komut, işaretli bölmede düzeltme. C'nin işaretli taşma varsayımını K'de kullanamayız. |
| Ters | K B18 ve B19 iki uç için 8388608 ek karşılaştırma ve dal (%10,6). C'nin terse yürüyen gövdesi 10 komut. |
| Vezir | Özyinelemeli çağrı başına bir bl, ana blok iki tarafta da 12 komut. K girişte bir komut daha kısa. Küçük boyda başlatma dahil. |
