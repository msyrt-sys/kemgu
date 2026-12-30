# Dalga 228 · Kapsam dışında kalan üç bulgu

İlgili denetçiler ve kaynaklar e8e6b8111 tabanıyla aynı. Aşağıdaki
öneriler izlenen kaynaklara uygulanmadı.

## C228-001 · Paralel programlama bağlantısı

`make -j1 -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154`
159 belgeyi bağlantı denetiminden geçiriyor. Ardından belge dizininde
`belgeler/paralel_programlama.md: dizin kayıt sayısı 0` ile duruyor.
En küçük denetim depo kökünde aşağıdaki çıktının sıfır olmasıdır.

```sh
git show e8e6b8111:belgeler/README.md | grep -c '(paralel_programlama.md)'
```

Öneri, `belgeler/README.md` içinde Programcı bölümüne şu satırı eklemek.

```md
- [Paralel programlama](paralel_programlama.md)
```

Bellekte yalnız bu satır eklendiğinde `dizin_hatalari` boş döndü.
`python3 -B tests/belge154/sabotaj.py` ayrıca 26 bozuk örneği yakaladı.

## C228-002 · Görüntüleyici tuşlarını denetleyen eski koşul

`python3 -B tests/drivers/kilavuz137/belge.py` çağrısı
`İşleyici eksik Sol/Sağ` ile duruyor. Lint'in bu önkoşulu iki
tuşun hemen ardından bloğun açılmasını bekliyor. En küçük örnek şöyle.

```python
iz = "kod!=331 ve kod!=333 { ver; }"
kosul = "kod!=331 ve kod!=333 ve kod!=327 ve kod!=335 ve kod!=329 ve kod!=337 { ver; }"
assert iz in kosul
```

Öneri, denetçinin `KOD[("sol sag","Sol/Sağ")]` değerini
`test/kullanici/masaustu.kem` satır 6294'teki altı tuşlu koşulla
eşlemek. Bu değişiklik yalnız bellekte uygulandığında 14 sayfa,
178 komut ve 34 tuş geçti, 12 bozma yakalandı.

## C228-003 · Adaş işlevde çağrı ve tanım parametre sayısı farklı

`make -j1 calistir_chatgpt_kopru` sırasında
`tests/drivers/ortak/utf8_test.kem` 139 ile kapanıyor. Aynı çıktı
tek dosya koşumunda ve 64 MiB yığınla da alındı. Tahliye açık ve
kapalı doğrudan çalıştırmaların ikisi de SIGSEGV verdi. Modül listesi
yalnız `drivers/ortak/utf8.kem` ve `drivers/ortak/bayt.kem`.
Geçici kopyada yerel `bayt_esit` işlevi ve çağrıları
`utf8_bayt_esit` adını alınca tam dosya sıfırla döndü.

Aşağıdaki on satırlık örnek iki dizinin ilk öğesini
karşılaştırıyor. İkisi de 65, beklenen çıkış 0. ARM64'te sonuç 1.
Yalnız yerel ad değişince 0. Asıl ayırt edici kanıt üretilen IR'dır.

```sh
f=$(mktemp --suffix=.kem build/C228-003.XXXXXX)
cat > "$f" <<'KEM'
kullan drivers::ortak::bayt::{ bayt_sifir };
işlev bayt_esit(a: Dizi<dtam8>, b: Dizi<dtam8>) -> mantıksal {
    ver a[0] == b[0];
}
işlev main() -> tam32 {
    değişken a: Dizi<dtam8> = [65];
    değişken b: Dizi<dtam8> = [65];
    eğer bayt_esit(a,b) { ver 0; }
    ver 1;
}
KEM
/home/msyrt/sinirli.sh bash otomasyon/chatgpt/dogrula.sh "$f"
build/kemgu --llvm "$f" | grep -E '(define |call ).*bayt_esit'
rm -f -- "$f"
```

```llvm
define i1 @drivers.ortak.bayt.bayt_esit(ptr %a0, ptr %a1) {
define internal i1 @bayt_esit(ptr %rho, ptr %a0, ptr %a1) {
  %9 = call i1 @bayt_esit(ptr %7, ptr %8)
```

Öneri, çağrı sırasında gizli bölge parametresini belirleyen kararı
çözümlenen işlev kimliğine bağlamak. Başka modüldeki adaşın çıplak
çağrı kuralı yerel işleve taşınmamalı. Regresyon denetimi aynı adı
taşıyan bu iki tanımı birlikte derleyip yerel çağrının ilk argümanı
olarak bölgeyi ve ardından iki diziyi aldığını doğrulamalı.
