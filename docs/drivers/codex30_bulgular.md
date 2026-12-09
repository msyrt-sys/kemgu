# Dalga 30 bulguları

## Ölçüm ortamı

- Etkin çalışma ağacı `kc30`, başlangıç commit'i `de4d9efd`.
- C ve self-host ikilileri yerel Makefile hedefleriyle hazırlandı.
  Dil kartı doğrulaması iki derleyicide geçti.
- Ağ kapıları yerel UNIX soketleri veya yalnız loopback arayüzü açık
  ağ ad alanları kullandı. Test günlükleri `build/` altında tutuldu.

### DHCP çapraz kâhini

- `DALGA30_DNSMASQ=1` ile C ve self-host turlarının her birinde ayrı ve
  yetkisiz kullanıcı/ağ ad alanı açıldı. Yalnız o alandaki QEMU TAP
  arayüzüne bağlanan dnsmasq aynı OFFER ve ACK adres/maske alanlarını üretti.
- Arayüz envanteri `ip -j link show` ile alındı. `/sys/class/net` bu
  makinede üst ağ ad alanının görünümünü taşıdığı için güvenilir değildi.

## C30-001 — Yapı seçimliklerinin dizisi bozuk LLVM IR üretiyor

Aşağıdaki örneği çalışma ağacındaki `build/d30-secimlik-probe.kem`
yolunda C ve self-host ile çalıştırdım.

```kem
yapı S { n: tam32; }
işlev main() -> tam32 {
    değişken xs: Dizi<seçimlik<S>> = [hiç];
    dizi_yaz(xs,0,değer(S {n:1}));
    eşleş dizi_al(xs,0) { hiç=>{ver 2;} değer(v)=>{ver v.n-1;} }
}
```

`build/kemgu --llvm` ve `build/codegen --llvm` çıkış kodu 0.
`sürücü --llvm build/d30-secimlik-probe.kem > dene.ll` çağrısından sonra
`clang -x ir dene.ll -c -o dene.o` her iki çıktıda da 1 döndü.
C çıktısında `use of undefined value '@değer'`, self-host çıktısında
`insertvalue { ptr, ptr } undef, ptr @hiç, 0` satırında `expected ',' as
start of index list` tanısı var. Sanal konsol dizisinde doluluk bir yapı
alanı olarak saklandı.

## GOP geçmişi ve yazılımsal tuş tekrarı

Ara takım 10'daki `calistir_x86_erken_gop` üç kez yeniden koştu.
Return kodları sırasıyla 2, 0 ve 2. `origin/main` üzerindeki
`0b5838cf` ile alınan tek başına ölçüm de rc=2 verdi.

1280×800 çekiminde tek `x` basışından sonra hedef modelle 240 piksel
farkı vardı. Aynı çekim `xx` girişiyle modellenince fark sıfırdı.
Tam ekran geçmiş çizimi sırasında fiziksel bırakma raporu
işlenmeden tuş tekrar süresi dolabiliyordu. Geçmiş çiziminden
sonra yalnız izlenen tuş için ilk tekrar penceresi yeniden başlatıldı.

Düzeltme ile 800×600 ve 1280×800 GOP geçmişi ve RGBX RAMFB
kapıları C ve self-host ile geçti. Mevcut PS/2 ve USB tekrar
hızı denetimi de iki derleyicide geçti.
