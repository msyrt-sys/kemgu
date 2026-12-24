# Dalga 86 bulguları

## C86-001 · Alan referansında farklı LLVM temsili (H3)

Önem orta. Dizi içeriği değişiyor, alanın kendisine yeni değer atanmıyor. Görevdeki
IR eşitliği varsayımı yapı alanına referansta geçerli değil. Kaynakları ayrı ayrı
`build/kemgu --llvm ornek.kem` ile derleyip ilet gövdesini karşılaştır.

```kemgu
yapı Alan { xs: Dizi<tam32>; }
yapı Durum { alan: Alan; }
işlev yaz(a: &Alan) { dizi_yaz(a.xs,0,1); }
işlev ilet(d: &değişken Durum) { yaz(&d.alan); }
işlev main() -> tam32 { ver 0; }
```

İkinci sürümde `&Alan` ve `&d.alan` yerlerine `&değişken Alan` ve
`&değişken d.alan` koy. Beklenen aynı IR. İkisi de rc 0. İlkinde alan
load, alloca, store ile geçici yapıya kopyalanıyor. İkincisinde getelementptr
sonucu doğrudan geçiyor. Bu, dizi tanıtıcıları paylaşıldığında da görülebilen
bir temsil farkı. Alanı yeniden atayan genel durumda adres ve kopya farklı
davranabilir. Derleyici değiştirilmedi.

UEFI kabuk çekirdeğinde `UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem
bash test/bm_x86_uefi_harness.sh` ile doğrudan alan geçişi önceki
`aea5e61b2b9c69e4a50c0dae568cdbe573f13fe6271c9e1cd349d775f3e97feb` yerine
`9eede9ef1cbab889ce94752d590cc3cd4419bed6f7806089a2521c264dc6f9ee` üretti.
IR farkı yalnız blok_hmac_hesap ve blok_hmac_temizle içinde.

## Taban kapısı

x86 PVH kapısının UART denetimi yardımcı işleve taşınan port erişimini görmüyor.
Taban ve değişiklik sonrası aynı hata. Entegrasyon sırasında Dalga 84 sonucuyla karşılaştır.
Açık yerel yapı kopyalarıyla üçüncü derlemede de karma farklıydı
(`e66ae472201153dc242264170fd14c02a4e278227c42b4ecff7e235417af1162`).
Bu deneme geri alındı. Doğrudan değişken alan referansı korundu.
