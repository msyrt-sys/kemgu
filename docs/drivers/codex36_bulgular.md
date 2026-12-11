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

## C36-005. Öz derleyici `ifşa(dtam8)` sonrasında işaretli genişletiyor

İlk x86 ölçümünde bu sorun Poly1305 `clamp` sapması olarak görünmüştü.
Farkı yaratan kâhindeki onaltılık dönüşümdü. Baytı biçimlendirmeden önce
alt sekiz biti almakla iki derleyicide clamp aynı resmi sonucu verdi.
Hesaplama kaynakları değişmedi. Aşağıdaki yalın örnek, C ile `zext i8`
ve `rc=0`, öz ile `sext i8` ve `rc=1` üretir. C ve özün ARM64 LLVM
çıktısı yerel `clang` ve `build/kdl_runtime.o` ile bağlanır.

```kemgu
işlev genislet(v: sabitsüre<dtam8>) -> tam32 { ver ifşa(v) olarak tam32; }
işlev main() -> tam32 {
    eğer genislet(sabitsüre_olustur(133 olarak dtam8))==133 { ver 0; }
    ver 1;
}
```

C36-002/003'ün bağımsız tekrarı için aşağıdaki komutlar kullanılır.

```bash
for d in kemgu codegen; do
  for g in poly1305 aead; do
    python3 tests/drivers/kripto/dalga36_kripto_kahin.py \
      "build/dalga36/kripto-$d-$g" "build/$d" --grup "$g" --siki
  done
done
```

## C36-006. Eski HKDF `hkdf_extract` RFC 5869 özeti üretmiyor

`stdlib/kripto/anahtar.kem` içindeki `hkdf_extract` işlevini 13 bayt
`00..0c` tuz, 22 adet `0b` girdi ve önceden ayırılmış 32 bayt PRK ile
çağırın. RFC 5869 A.1 için beklenen PRK
`077709362c2e32df0ddc3f0dc47bba6390b6c73bb50f9c3122ec844ad7c2b3e5`.
Bare-metal C ve öz eşit `0b0a09080f0e0d0c03020100070b0b0b0b0b0b0b0b0b00000000000000000000`
döndürdü. V1 XOR iskeleti yerinde kaldı. Dalga 36'nın ayrı RFC 5869
arayüzü mevcut HMAC-SHA256'yı kullanır.

## C36-007. Öz LLVM `ifşa` içinde karşılaştırmayı CT007 ile reddediyor

```kemgu
işlev main() -> tam32 {
    değişken x: sabitsüre<dtam8> = sabitsüre_olustur(8 olarak dtam8);
    eğer ifşa(x==sabitsüre_olustur(8 olarak dtam8)) { ver 0; }
    ver 1;
}
```

İki `--check` turu geçti. C `--llvm --mimari x86_64-none` `rc=0`, öz ise
`CT007 3 16`, `rc=1` verdi. X25519 ifşa sınırı, sıfır ortak sır
karşılaştırmasını açık tipli `sabitsüre<mantıksal>` bir değişkene alır.

## C36-008. Mevcut ChaCha20 dışarıdan seçili içe aktarılamıyor

Aşağıdaki tek satırlı kaynak `chacha20_blok` için C ve öz LLVM'de
T041 verir. Mevcut `sifre.kem` işlevi birim içinde gizlidir.

```kemgu
kullan stdlib::kripto::sifre::{ chacha20_blok };
```

Rastgelelik aygıtı mevcut kripto birleştirme sözleşmesiyle bare-metal
konukta çalışır. Normal çekirdeğe VFS tanıtıcısı eklemek için hem bu
modül bağlantısı hem C36-004 çözülmeli. Yalnız zamanlayıcı kipinin
entropi miktarı bu dalgada ölçülmedi.
