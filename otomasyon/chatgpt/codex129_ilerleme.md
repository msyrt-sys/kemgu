# Dalga 129 · H2 ve H8

Taban `1ff89938`, aarch64, 28 Aralık 2026. Deneyler kullanıcı scope'unda 2 GiB sınırla, derlemeden önce en az 10 GiB MemAvailable denetlenerek yürütüldü. Kök ve sürücü yapımları en çok iki iş kullanıyor. Tam takım ve QEMU yok.

- A1 · Taban dil kapısı 15,17 sn, 8 birim testi, 40 DT, 117 doğrulama, 137 çift ve dört modül geçti. 315 cümlenin 204'ü için önceki kanıt, 111'i için boşluk bulundu. Herhangi bir alt önermeyi doğrudan sınayan örnek varsa cümle önceki gruptadır. Başvuru cümleleri dahil, açık kararlar ve onay bekleyen uyumluluk taslağı hariç. `#` bölümdeki bir tabanlı örnek, `k` korpus nokta numarasıdır. Adlı kontroller bağlantı, imza, tanı, sözcük, EBNF ve komut satırı denetimleridir.
- A2 · `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_dilkural129` geçti. Bellekte ilk cümle silinince ve değişince 001.01, sonrasına eklenince 001.02 kırmızı. Kayıt 934 kapı, kapsam 631/631. Seçiciyi `--taban 1ff89938` ile önizledim. Genel Markdown deseni QEMU kullanan `calistir_bm_x86_belge15` seçiyor. Görevdeki QEMU yasağı ve paralel ek gereği bölümlerde seçili takım yerine kendi kapıları uyguluyorum.
