# Dalga 36 bulguları

## Başlangıç ağacı

`545216b9` görevi, `0503d02f` Dalga 35 dalının üstündeydi. Yerel
`origin/main` (`d2698e85`) ile başlangıç dalı arasında 59 dosya farkı
vardı. Dalga 36 katkıları görev commit'i üstünden izlenir.

## C36-001. İç içe alana boş dizi ataması, öz LLVM T014

`test/kullanici/masaustu.kem` içindeki `satir_iptal(&değişken t.duzen);`
çağrısını bir kopyada yalnız `t.duzen.kodlar=[];` ile değiştirip
`build/dalga36/c36-satir.kem` olarak kaydedin. İki derleyicide ayrı çalıştırın.

```bash
for d in kemgu codegen; do
  python3 tests/qemu/surec_elf.py "build/dalga36/c36-satir-$d.elf" \
    --kaynak build/dalga36/c36-satir.kem --derleyici "build/$d"
done
```

C `--check` ve LLVM üretimini tamamladı, ELF çıktı. Öz `--check` geçti,
`--llvm --mimari x86_64-none` `T014 1774 36` ve `rc=1` verdi. Yalın iki
küçük yapıyı kurup aynı iç içe atamayı yapmak iki derleyicide de geçti.
Bu nedenle tekrarlama yalnız tek satır değiştirilmiş gerçek uygulamayla
kanıtlandı. Uygulamadaki iptal işlemi dizi tipini açıkça belirten satır
editörü işlevine taşındı.
