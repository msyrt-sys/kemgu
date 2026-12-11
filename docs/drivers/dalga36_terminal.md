# Terminal akışı

`drivers/ekran/vt.kem` bir UTF-8 bayt akışını `Konsol` ızgarasına işler.
İmleç hareketi, ekran ve satır silme, 16/256/24 bit renk, kalın ve ters
renk, kaydırma bölgesi, alternatif ekran, imleç kaydetme ve yükleme,
sekme ve OSC başlığı desteklenir. UTF-8 karakterleri birden fazla okuma
arasında tamamlanabilir.

```sh
make -f tests/drivers/Makefile.drivers calistir_dalga36_vt
```

Kapı kaydedilmiş aynı tam ekran akışını iki derleyici ve yerel `tmux`
ile oynatıp 32 × 8 hücrelik ızgaraları karşılaştırır.
