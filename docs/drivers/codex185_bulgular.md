# Dalga 185 · ARM64 kitaplık ölçümleri

## 1. İşlemci ve dil sınırı

`make -f Makefile -f tests/drivers/mk/185-hiz.mk calistir_hiz185` hem
sayaçlı hem yalın programı çalıştırır. `llvm-objdump -d --disassemble-symbols=serit185`
yalın clang -O3 ikilisinde iki `ldr q`, `dup`, `mul`, `cmgt`, `and`, `add`,
`addv`, `sminv`, `smaxv` ve `str q` gösterdi. Seçim burada maskelenmiş
çarpıma dönüştü. Üç sınır dalı ve panik çağrısı kaldı. Bir görev kanaldan
sonucu aldı. Bir başlatma ve bir birleştirme sayıldı. Çıktı -17, 7, 2, -11, 3.

Aşağıdaki bağımsız gövdelere `işlev main() -> tam32 { ver 0; }` ekleyip
`build/kemgu --check build/deney.kem` ile sınadım. Her biri 1 döndü.
Bunlar hızlandırmada karşılaşılan mevcut kısıtlar.

**C185-001** · Şeritleri topluca işaret genişletme dönüşümü E002 verdi.

```kem
işlev gen(v: vektör<tam32, 4>) -> vektör<tam64, 4> { ver v olarak vektör<tam64, 4>; }
```

**C185-002** · Doğrudan şerit permütasyonu için denenen ad T002 verdi.

```kem
işlev kar(v: vektör<tam32, 4>) -> vektör<tam32, 4> { ver vektor_karistir(v, 1, 0, 3, 2); }
```

**C185-003** · Dizi salt okunsa da göreve taşınınca ikinci okuyucu L002 alıyor.

```kem
işlev oku(a: Dizi<tam32>) -> tam32 { ver a[0]; }
işlev hesap(a: Dizi<tam32>) -> tam32 {
    eşleş görev_başlat(|| oku(a)) {
        tamam(g) => { değişken b = oku(a); ver b + görev_birleştir(g); }
        hata(_) => { ver oku(a); }
    }
}
```

## 2. Matris ve görev sahipliği

`mat_carp` önce biçimleri doğrular. En az 8 × 32 × 16 boyda her iki
mutlak üst sınırı tam64'te hesaplar. Çarpımları en çok 2^62'dir.
Çarpım 2147483647 / n sınırını geçmezse hiçbir kısmi toplam taşamaz.
128 × 16 sağ panel 8 KiB tutar. Bir yüklemeyi dört satır paylaşır.
Kalan sütunlar tek tek hesaplanır. Geniş yolda ilk üç terimin tam64'ü
aştığı, sonra birbirini götürdüğü durum da doğrulandı.

`stdlib/paralel.kem.in` isteğe bağlı KEMGU kaynak modülüdür.
`tests/hiz185/kapi.py` geçici .kem kaynağına ekleyerek derler. Genel
imza kümesi değişmedi. Yeni .kem modülü için gereken test/stdlib,
tests/stdlib/kahin.py ve tools/belge/sozlesme.tsv kaydı kapsam dışında.
Bu yüzden yeni girişler kurulu stdlib ithalatına eklenmedi.

**C185-004** · Diziyi döndüren görevde bölge geri alınmıyor. Örnek

```kem
işlev main() -> tam32 {
    eşleş görev_başlat(|| [40, 2]) {
        tamam(g) => { değişken d: Dizi<tam32> = görev_birleştir(g); ver d[0] + d[1]; }
        hata(_) => { ver 1; }
    }
}
```

`build/kemgu --llvm` çıktısında başlatma bayrağının en düşük biti kapalı.
Çalışma zamanı kaçan dizinin ömrü için işçi bölgesini koruyor. Satır
bölüşümünü bu nedenle yalnız açık seçimle kullanın. Tekrarlı uzun ömürlü
süreçlerde bu yolun bellek maliyeti birikir. Her alt görev ilk matrisin
kendi satırlarına ve ikinci matrisin ayrı kopyasına sahip. Başlatılamazsa
aynı iş yerelde tamamlanır.
