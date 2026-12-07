# Dalga 23 · ilerleme

Başlangıç 7 Aralık 2026, 07.40 TRT. Çalışma ağacı `codex/dalga23`.
Taban `e5a7902b`, görev metni `6cf36792`. Konak aarch64, 20 işlemci.
QEMU 8.2.2. ARM konukları için KVM erişimi doğrulandı. x86_64
konukları TCG ile çalışıyor.

`make -j10` ve ölçüm önkoşullarını hazırlayan ayrı derleme rc=0 verdi.

## Bölüm 1 · yük altında QEMU taraması

18 ayrı Python CPU işçisi altında ağ, USB, SMP ve zamanlama
grupları eşzamanlı çalışıyor. Grup içinde kapılar ve tekrarlar
ardışık. Seçilen 24 kapının her biri üç kez ölçülüyor.
Grup üst sınırları sırasıyla 8.088, 6.744, 7.164 ve 3.768 saniye.
Ham günlükler ve koşum başına işçi sayısı `build/dalga23/` altında.

VARSAYIM: İlk tarama, ağdaki önceki iki aralıklı kapıyı ve
USB, SMP, zamanlama, QMP senaryolarını örnekliyor. Mevcut bütçe
tablosundaki ilgili kapıların tamamını seri olarak üçer kez
çalıştırmanın üst sınırı dört saati aşıyor.

- İlk tarama 72 tur, 70 yeşil karar ve dış sınırla kesilen iki
  açılış ölçümü. Ağ, USB, x86 SMP ve ARM KVM sonuçlarında
  sürücü kâhini kırmızısı görülmedi.
- Ayrık yük ölçümünde açılış C ve self-host için 3/3'er,
  IPv4 parça 3/3 yeşil. Olayı yoksayan sarmalayıcı
  sabotajı rc=1 ve `sakin_tekrar=0` ile yakalandı.
- Tekrar komutu `python3 tests/drivers/dalga23_yuk.py build/dalga23/son`.
  Planın üst sınırı 14.061 sn. Bölüm süresi yaklaşık 49 dk.
