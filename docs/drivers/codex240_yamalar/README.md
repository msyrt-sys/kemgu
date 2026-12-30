# Dalga 240 için küçük örnekler

`make calistir_masa240` aşağıdaki örnekleri konuk açmadan sınar. Gerçek konuk sonuçları [bulgularda](../codex240_bulgular.md) yer alıyor.

## C240-001 · Satır içine alınan piksel yazımı

```text
0000 <drivers.ekran.pencere.pnc_satir>:
  10: 89 04 99  movl %eax, (%rcx,%rbx,4)
```

Eski denetim ayrı bir simge aradığı için bu gövdeyi reddediyordu. Önerilen ve uygulanan onarım aynı ELF'nin satır çizicisini denetler. Yazmayı okumayla değiştirin veya bu gövdeye bir bölge çağrısı ekleyin. İkisi de reddedilmeli. Komşu işlevdeki çağrı sonucu değiştirmemeli.

## C240-002 · Sıcak çocuk bloğu

| An | Bit eşleminde boş | Hazır taban | Adet | Çocuk |
|---|---:|---:|---:|---|
| Önce | 36099 | 115052544 | 3594 | yok |
| Çalışırken | 36099 | 0 | 3594 | PID 3, durum 2 |
| Ctrl+C sonrası | 36099 | 115052544 | 3594 | yok |

Eski karşılaştırma ilk iki satırda aynı sayıyı görüyordu. Önerilen ve uygulanan onarım yalnız geçerli hazır bloğu ekler, canlı çocuğu ve iadeyi ayrıca denetler. İkinci satırda tabanı dolu bırakmak veya son satırda çocuğu tutmak hata vermeli.

## C240-003 · İki yeni glif yolu

Tek tuşla çizilen terminal hücresinde ilk tarama satırını, menüde hizalı tek harf çağrısını sayın. Boşluk sayılmamalı. Sıfır glifli `terminal` ve `menü aç` satırları ayrı ayrı reddedilmeli. Eski 22 olay ve yüzde 5 toplam bütçe korunur.
