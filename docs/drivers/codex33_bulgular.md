# Dalga 33 bulguları

## x86 kabuk derleme belleği

- İlk `calistir_derleme_olcum` koşumunda öz derleyici tepe RSS
  364.280 KiB, sınır 360.816 KiB. C derleyicisi 75.968 KiB kullandı.
  Kayıt `build/d33-1-kapilar.log`.
- Yinelenen ve kullanılmayan içe aktarmaları azaltıp kalanları
  bağımlılık sırasına alırken 362.660 KiB ölçüldü.
  Kayıt `build/d33-1-olcum-3.log`.
- FSInfo imza denetimi BPB modülüne taşındı. Kabuktan tam imaj onarımı
  içe aktarımı kalktı. Ölçüm 358.052 KiB ile geçti.
  Kayıt `build/d33-1-olcum-4.log`.

## C33-001 · Çıplak işlevin işlev değeri ABI'si

```kem
çıplak işlev ilk(x: tam64) -> tam64 { ver x; }
işlev cagir(f: işlev(tam64) -> tam64) -> tam64 { ver f(42); }
işlev main() -> tam32 { eğer cagir(ilk)==42 { ver 0; } ver 1; }
```

`build/kemgu --check` ve `build/codegen --check` şekli kabul ediyor.
Her ikisinde `--llvm --mimari x86_64-none` çıktısı `ilk` için tek `i64`
girdi üretiyor. Dolaylı çağrı iki çıktıda da önce bölge işaretçisini,
sonra `i64` değeri aktarıyor. İlk masaüstü QEMU koşumunda bu çağrıyla
oluşan piksel adresi iki kullanıcı sürecinde de #PF üretti.
Geri çağırma normal `işlev` olunca iki kâhin geçti.
İlk konuk tanıları `build/d33-4-qemu.log` ve o kayıttaki çalışma dizinlerinde.
