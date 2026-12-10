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

## C36-002. `poly1305_blok_birikim` RFC 8439 §2.5.2 ile uyuşmuyor

`--grup poly1305 --siki` kapısı, resmi ilk bloktaki alt 128 bitin
`fc839ce688ebdd4791ae649d84778cc8` olması gerektiğini ölçer. C ve öz,
XOR iskeletinden `01523800544565026040400840000608` döndü. Var olan
arayüzde son etiketi üreten Poly1305 işlemi eksik. Konak bağımsız
kütüphanesi tam örneğin `a8061dc1305136c6c22b8baf0c0127a9` etiketini verdi.

## C36-003. ChaCha20-Poly1305 AEAD etiketi RFC ile uyuşmuyor

`--grup aead --siki` kapısı §2.8.2 girdisinin ilk ChaCha bloğunu ve aynı
AAD ile bağımsız hesaplanan etiketini karşılaştırır. İlk 64 şifreli bayt
iki derleyicide eşleşti. Etiket `57728d89811f44e3449f0d1c25a3e95e`
olması gerekirken C ve öz `530809242484408b09862a1400e95480` döndü.
Mevcut AEAD işlevi tek ChaCha anahtar akışı bloğu ve Poly1305 iskeleti
kullanıyor. Tam RFC çok bloklu örneği için arayüz desteği açık.

## C36-004. x86 çekirdek bayrakları LFENCE intrinsic ile çakışıyor

Aşağıdaki komut `--mimari x86_64-none` ile C ve özün ürettiği `k.ll`
için Clang 18'de `Cannot select: intrinsic %llvm.x86.sse2.lfence` verir.

```bash
clang -target x86_64-unknown-none -ffreestanding -nostdlib \
  -mgeneral-regs-only -O2 -x ir build/dalga36/kripto-kemgu/k.ll \
  -c -o build/dalga36/lfence.o
```

Öz girdisi `build/dalga36/kripto-codegen/k.ll`. Vektörler, SSE2 hedef
özelliğini etkinleştiren ayrı bare-metal kapısında çalıştırıldı. Nesne
kodu LFENCE'leri korudu ve vektör yazmaçları içermedi. Normal çekirdek
bayrağıyla kripto entegrasyonu için bu çakışma çözülmeli.

## C36-005. Poly1305 dar dizi yazımı öz x86 konuğunda baytları bozuyor

`--grup poly1305 --siki` kâhininde `poly1305_r_clamp` için aynı resmi
anahtar öneki C'de `85d6be0854556d037c44520e40d50608` üretir. Öz x86
çıktısı `0000000854556d037c44520e40000608`. Dört elemanlı küçük atama
örneği ARM konakta farkı üretmedi. Tekrar üretimi x86 konuk kapısıyla
kayıtlıdır.

```bash
for d in kemgu codegen; do
  for g in poly1305 aead; do
    python3 tests/drivers/kripto/dalga36_kripto_kahin.py \
      "build/dalga36/kripto-$d-$g" "build/$d" --grup "$g" --siki
  done
done
```
