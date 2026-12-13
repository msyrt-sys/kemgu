# Dalga 43 bulguları

## C43-001 — Öz derleyici piksel yazarken geçici bölge açıyor

```kemgu
işlev yaz(adres: tam64, deger: tam32) -> tam32 {
    güvensiz {
        değişken p: *tam32=adres olarak *tam32;
        *p=deger;
    }
    ver deger;
}
işlev main() -> tam32 { ver 0; }
```

`build/kemgu --check --mimari x86_64-none` ve `build/codegen --check --mimari x86_64-none` örneği kabul ediyor. Aynı mimari için `--llvm` çıktılarında `yaz` gövdelerinin ilgili satırları aşağıda.

```llvm
; C
store volatile i32 %6, ptr %5
%7 = load i32, ptr %1
ret i32 %7

; Öz
%3 = call ptr @kdl_bolge_olustur()
; ...
store volatile i32 %8, ptr %7
%9 = load i32, ptr %1
call void @kdl_bolge_serbest(ptr %3)
ret i32 %9
```

Eski çizim yolu, `pnc_satir_parcasi` içindeki döngüden bu işlevi piksel başına çağırıyordu. `term_gorunum` ve `konsol_gecmis_hucre` IR'ında da öz derleyici ek bölge çağrıları üretiyor. Görünen aralıkları birleştiren çizim, gizli piksellerin çağrılarını ortadan kaldırıyor. Geriye kalan piksel yazma ve kırpma sınırı güncelleme işlevleri geçici bölge kullanmadan çalışıyor.

Ham IR ve örnek `build/dalga43/c43-001*` altında. Aşama ölçümleri [ilerleme kaydında](codex43_ilerleme.md).
