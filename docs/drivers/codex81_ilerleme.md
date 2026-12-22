# Dalga 81 · H2 dil tanımı

AArch64 Linux, başlangıç 22.21 TSİ. Taban b39c4ad8, görev 1b4e48dd.
Başlangıçta sıfır bayt olan build/codegen ayrıldı. Mevcut LLVM çıktısı ve
çalışma zamanı ile make yeniden bağladı. İlk T001 denetimi iki derleyicide
de 2. satır 5. sütunda, --check rc 1, --checkdump rc 0.

## A · Kimlikler ve önceki belgeler

22.21–22.37. İlk kuralın iki örneği iki derleyicide geçti.
DT-TIP-001 → DT-TIP-X01 ve beklenen T001 satırı 2 → 3 ayrı ayrı
rc 1 verdi. İki değişiklik de geri alındı. make test_secili TABAN=b39c4ad8
759 sn, rc 0. Belge, BELGE15 ve kitap geçti. ATLANDI yok.

## B · Kaynaklardan doğrulanan içerik

22.38–22.49. EBNF, öncelik, tipler, ad çözümü, bellek, eşzamanlılık,
zaman niteleyicileri, panikler ve yerleşikler eklendi. İki --token
dökümü, C ve KEMGU normal imzaları eşleşti. Üretimde 46 sözcük, 131
yerleşik veya özel işlem ve 217 tanı satırı. İleti ayrışmaları
codex81_bulgular.md içinde. Dil denetimi 37 kural, 148 doğrulama geçti.
Yinelenen ES-003 ve DRF007 satırı 4 → 2 ayrı ayrı rc 1. Üç üretilen
tabloda ilk hücreyi sırayla bozmak üçünde de güncellik hatası verdi.
Geri yüklemeden sonra yeniden denetlendi. Beş panik deneyi iki
derleyicide de SIGABRT ile bitti. C81-006 ileti farkı kaydedildi.

make test_secili TABAN=67852b74 rc 0, 637 sn. Belge, kitap ve iki
BELGE15 koşumu geçti. ATLANDI yok. Seçici çalışırken aynı hedeflerin
kapsamındaki ek örnekler tamamlandı ve dil kapısı ayrıca çalıştırıldı.
