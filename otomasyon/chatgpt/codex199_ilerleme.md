# Dalga 199 ilerleme

30 Aralık 2026, 01.06, dal codex/dalga199, görev de7faaebe, taban
codex/dalga196 (6cac2dbc0). Tam, geniş ve dayanıklılık takımı yok.
Seçim için önce python3 -B tools/kapi/kapi_secici.py --taban codex/dalga196
ile yasak hedef kontrolü yapılıyor.

## 1 · Kıyas

01.10. Okunabilir vmlinuz sayısı sıfır. Statik ARM64 yalın TCP konuğu,
aynı kullanıcı ağı ve 196 sunucusu. CPU 12'de beş çift, 32 KiB ve 4 MiB
medyanları ms olarak yalın 1,947 ve 56,108, taban 1,214 ve 153,232.
QEMU özellikleri 0x30bf8024. Taban calistir_ag196 geçti, 16 bozma.
İlk modelde used hizası hatası boy denetiminde durdu. ARP yuvası
sarıldığında başlık artığı zaman aşımına yol açtı. İkisi de düzeltildi.

`make -j1 test_secili TABAN=codex/dalga196` C199-001 ile kırmızı.
Üretim değişikliği yokken uygulama132.py derlemesinde kullanıcı ELF'inde
kdl_metin_tam_gecerli dış sembolü bulundu. Kapsam dışı. Derleyici
kaynağına veya kullanıcı çalışma zamanına müdahale edilmedi.
