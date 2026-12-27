# Dalga 91 bulguları

Tohum 91 ile 26.100 farklı türevden 3.419'u iki kipte de reddedildi. Üç tanı dizisi aynı özel ad çakışmasına indirgendi. Kalan 22.681 türevin ve 3.419 ayrık adlı kontrolün çıkış kodları ve standart çıktıları özgün programlarla uyuştu.

| Sınıf | Farklı türev |
|---|---:|
| Geçerli program reddi | 3.419 |
| Denetleyici kabulü sonrası clang reddi | 0 |
| Çalışma sırasında çökme veya süre aşımı | 0 |
| Farklı çıkış veya çıktı | 0 |
| Derleyici çökmesi veya süre aşımı | 0 |

## C91-001 · İki dosyanın özel yapı adları çakışıyor

**Kapandı (D-1044, kapı kaydı D-1120).** [Dil tanımında DT-MOD-001](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-mod-001) bir dosyanın çağıranın özel adlarını devralmadığını belirtir. DT-MOD-002 uyarınca üyeler varsayılan olarak özeldir. DT-TIP-004 uyarınca seçilen alan ilgili yapıya aittir. Aşağıdaki iki dosya arasında yalnızca açık işlev ve bir tam32 değeri geçiyor.

`test/ornekler/01_merhaba.kem` girdisinin 42 dönüşünden küçültülen `kok.kem`

```kemgu
kullan b;
yapı K { sol: tam32; }
işlev main() -> tam32 {
    değişken q = K { sol: 42 };
    ver b::ilet(q.sol);
}
```

Aynı dizindeki `b.kem`

```kemgu
yapı K { sag: tam32; }
genel işlev ilet(p: tam32) -> tam32 {
    değişken q = K { sag: p };
    ver q.sag;
}
```

`build/kemgu --llvm <dizin>/kok.kem` ve `build/kemgu --llvm --tahliye <dizin>/kok.kem` ile kabul, ardından çıkış 42 ve boş stdout beklenir. İkisi de 1 ile döndü. Yalnız b içindeki iki K adını B yapınca düz, tahliyeli ve sıfır eşikli çalıştırmalar 42 ve boş stdout verdi.

### Üç geçerli ret örneği ve kural denetimi

Sıklıklar türev başına bir kez sayıldı. Tanılar sıralı ve tekrarlı gösterildi. Üç biçim de iki dosyalık örnekte ayrıca doğrulandı.

| Biçim | Türev | Tanılar | Dil tanımına göre neden geçerli |
|---|---:|---|---|
| 0 · Üstteki tek alanlı yapılar | 1.172 | T009 ×2, T012, T017 | DT-MOD-002 ve DT-TIP-004 gereği iki özel K kendi alanıyla kurulur. `q.sol` kökte, `q.sag` b içinde geçerlidir. |
| 2 · Kökte sol önüne `u: tam32;`, kurucuya `u: 3,` ekle | 1.146 | T009 ×2, T012, T017 ×2 | DT-MOD-001 gereği b, kökün iki alanlı K adını devralmaz. DT-TIP-004 uyarınca b içinde yalnız sag vermek yeterlidir. |
| 1 · b içinde sag önüne `u: tam32;`, kurucuya `u: 3,` ekle | 1.101 | T009 ×2, T012 ×2, T017 | DT-MOD-002 ve DT-MOD-003 gereği `kullan b;` özel K yapısını köke açmaz. DT-TIP-004 uyarınca kökte yalnız sol vermek yeterlidir. |

### İlk 20 tekil kaydın incelemesi

Düz, tahliye ve ASan tekrarlarını türev numarasına göre birleştirip tek kök içinde üretim sırasını kullandım. Her örnekte önce diğer adımları çıkardım. İki özel bildirim kaldı, ayrık adlı kontrol özgün programın sonucunu verdi. İlk 20 içinde stdout boştu. 74 numarada Fibonacci sonucu 55, diğerlerinde dönüş 42 idi.

| Biçim | Sıfır tabanlı numara ve özgün ifade |
|---|---|
| 0 | 1 sabit, 2 döngü toplamı, 4 kalan, 16 ve 42 işaretli toplama, 47 çıkarma, 91 ve 93 bölme, 129 işlev çağrısı, 135 ve 147 döngüyle EBOB, 151 kalan, 156 yerel toplam |
| 2 | 110 sabit, 120 kalan, 124 işlev çağrısı, 133 işlevle EBOB |
| 1 | 35 aritmetik öncelik, 74 Fibonacci, 116 sonuç açma |

[Yeniden üretim ve kapsam](codex91_ilerleme.md) · [Dönüşüm matrisi](codex91_kapsam.tsv)
