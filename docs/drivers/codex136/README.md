# Derleyici iletileri (dalga 136)

Yazım kuralı [kural.md](kural.md) içindedir. Yeni bir tanı kodu ya da ileti eklenince aynı kurala uyar.

```sh
make -f tests/drivers/Makefile.drivers calistir_tani136   # tablo, sabit ekler ve örnek programlar
python3 -B test/tani136/sabotaj.py selfhost/codegen.kem   # kapının on bir bozuk iletiyi yakaladığını gösterir
```

İzlenen bütün programların iletilerini de denetlemek için:

```sh
mkdir -p build/oneri
python3 -B tools/belge/olc136.py build/codegen build/oneri/olcum.json
python3 -B tools/belge/tani136.py selfhost/codegen.kem --derleyici build/codegen --olcum build/oneri/olcum.json
```

`envanter.tsv`, `ekler.tsv` ve `bagimlilik.md` değişiklikten önceki durumun (638b0804) dökümüdür; satır numaraları
o sürüme aittir. `sure.tsv` süre ve bellek ölçümüdür.
