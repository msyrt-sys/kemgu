# Dalga 182 · yerel koşum

Başlangıç 29 Aralık 2026 20.04 TRT, ARM64. Sabit taban `fde3b687e` (görev), ebeveyn `af92eeb50`. Hareketli entegrasyon dalıyla değil görevin commit'iyle karşılaştırılıyor. Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımlarını çalıştırmıyorum. Seçici önce yürütmesiz inceleniyor.

1. Döküm ve ölçüm. 1.518 tarif, 3.681,60 sn duvar, iki hata. İlk 40 farklı hedef en uzun tek tarif sırasıyla seçildi. İki okuyucu testi ile kapı kaydı geçti. Yalıtık kopyada ters zaman aralığını kabul ettim, `test_bozuk` rc=1. Yerel ölçümün ayrı tarif ve bağımsız make günlükleri `build/182/once` altında. Sonuç tablosu bulgu belgesinde. İlk seçimin 11 hedefi arasında ARM imajını aynı yola yazan alt yapımlar var. Ölçümle çakıştırılmadı.
