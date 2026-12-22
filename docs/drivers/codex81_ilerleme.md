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
