# Dalga 123 · Uygulama sırası

Taban `8d7ac1c1`. Her yama tek başına da uygulanır. Hepsi yalnız
`selfhost/codegen.kem` dosyasını hedefler. İzlenen derleyiciye uygulanmadılar.
Satır sayıları `git apply --numstat` çıktısıdır.

| Sıra | Öneri | Eklenen | Silinen | Risk ve denetim |
|---|---|---:|---:|---|
| 1 | [Yükleme nedeni](T123_1.md) | 29 | 8 | Orta. Ertelenen tanının yolu ve satırı ile farklı dosyalarda aynı konum. |
| 2 | [İkincil tanılar](T123_2.md) | 55 | 2 | Yüksek. Yıldızlı içe aktarmada bir yazım hatası da toplu satıra girer. Kod, ad ve konum kalır. |
| 3 | [Özel iletiler](T123_3.md) | 33 | 10 | Düşük. Kurucu ve koşul biçimlerini diğer sözdizimi hatalarından ayır. |
| 4 | [UTF-8](T123_3b.md) | 21 | 2 | Orta. İnsan çıktısının sayısı değişir, makine çıktısı korunur. |
| 5 | [Yakın ad](T123_4.md) | 59 | 1 | Orta. Eşit uzaklık, gölgeleme ve kapsam sonu öneriyi etkiler. |
| 6 | [Tip çifti](T123_5.md) | 48 | 16 | Orta. Bazı ret yollarında bileşik tip tekrar okunur. |
| | Toplam | 245 | 39 | |

## Karar ve maliyet

Her tekil yama ve altısının birleşimi iki kuşakta aynı IR'yi verdi.
4.875 dosyada tabana göre hiçbir döküm farkı yok. Buna standart hata da dahil.
Birleşik ikilide insan çıktısı için 56 örnek ve ilk denemelerin 39 satırı geçti.

Kabukta her çiftte taban ile önerinin sırası dönüşümlü. Yüzdeler ayrı ayrı
medyanların oranından hesaplandı. CPU kullanıcı ve çekirdek sürelerinin toplamı,
RSS her sürecin tepe belleği. Tekil ölçümlerde beşer çiftte en büyük artış
geçen sürede %0,03, CPU'da %0,65, RSS'de %0,21 oldu. T123_1 ve birleşik
denemede iki taraf da `-O2 -flto`, diğer tekil denemelerde iki taraf da `-O1`.

| Birleşik çift sayısı | Mantıksal CPU | Geçen süre | CPU süresi | RSS |
|---:|---:|---:|---:|---:|
| 5 | 19 | −%1,46 | −%1,09 | +%0,04 |
| 21 | 19 | +%2,03 | +%1,89 | +%0,04 |
| 41 | 19 | −%0,03 | +%0,58 | +%0,18 |
| 41 | 6 | +%1,53 | +%0,48 | +%0,18 |
| 100 | 19 | +%0,65 | +%0,17 | +%0,12 |

Son ölçümde iki ikili de 50 kez önce çalıştı. Geçen süre 326,69 → 328,82 ms,
CPU süresi 322,18 → 322,74 ms, tepe RSS 89.744 → 89.856 KiB.
Bu dizi %1 bütçesine uydu. 21 çiftte iki süre, 6 numaralı işlemcide 41 çiftte
geçen süre sınırı aştı. Paylaşılan konakta bu farkın kaynağı ayrıştırılamadı.
Araç artık üç ölçümü de yazıyor ve herhangi biri sınırı aşarsa hata veriyor.

## Yeniden ölçmek için

Depo kökünde, en az 10 GiB kullanılabilir bellekle, tek seferde bir kopya
çalıştırın. Aşağıdaki betiği `systemd-run --user --scope -p MemoryMax=2G bash`
içinde çalıştırın. Hazır `build/codegen`, LTO nesnesi ve konağa ait
`selfhost/konak.kem` gerekiyor. Yeni dizin kullanmak bayat ikiliyi engeller.

```bash
set -eu
mkdir -p build/oneri
d=$(mktemp -d build/oneri/T123_ortak.XXXXXX)
cp -R selfhost "$d/"
for n in 1 2 3 3b 4 5; do
    p=docs/drivers/codex123/T123_$n.patch
    git apply --check "$p"
    git apply --directory="$d" "$p"
done
build/codegen --llvm --tahliye "$d/selfhost/codegen.kem" > "$d/1.ll"
clang -O2 -flto -x ir "$d/1.ll" -x none build/kdl_runtime_lto.o -o "$d/cg"
"$d/cg" --llvm --tahliye "$d/selfhost/codegen.kem" > "$d/2.ll"
cmp "$d/1.ll" "$d/2.ll"
t=tools/derleme/tani123.py
python3 -B "$t" build/codegen "$d/taban.json"
python3 -B "$t" "$d/cg" "$d/yeni.json" --taban "$d/taban.json"
python3 -B "$t" "$d/cg" --ornekler --oneri 1 2 3 3b 4 5
python3 -B "$t" "$d/cg" --tablo
python3 -B "$t" "$d/cg" --boz --taban "$d/taban.json"
python3 -B "$t" "$d/cg" --kapsam --taban "$d/taban.json"
taskset -c 19 python3 -B "$t" "$d/cg" --kabuk test/bm_x86_uefi_harness.sh --tekrar 100
```

`--kapsam` sayımı için ilk ölçümde yeni örnekler eklenmeden önceki taban
kullanıldı. Şimdiki ağaçta T123_5 örnekleri de pay ve paydaya girer.
[İlk deneme tablosu](ILK.md) aynı satırdaki aynı kodu bir kez sayar.
