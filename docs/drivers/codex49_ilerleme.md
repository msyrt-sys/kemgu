# Codex Dalga 49 ilerleme kaydı

## 1. QEMU yük taraması

Tarama kök make takımının sınıf haritasından 172 kapı seçiyor.
İki TCG yük konuğu ve hedef aynı iki host CPU'suna sabitlenir.
Her turda ölçümlü tarifler ve QEMU başlatmaları tutulur.
`python3 -B tests/qemu/dalga49_yuk_test.py` ve
`python3 -B tests/qemu/yuklu_kahin_test.py` geçti. QEMU çalıştırma
kanıtını zorunlu tutan koşul kaldırıldığında aynı birim kapısı
sahte yeşili reddetti. Ham mutasyon günlüğü
`build/dalga49-01-mutasyon.log` altında.

İlk saha doğrulaması mevcut ARM64 smoke ve x86_64 Ring 3 kapılarıyla
yapıldı. Bunlar kendi özgün derleyici ve test matrislerini kullanır.
Tam taramanın kapsamı ve gerçekleşen tekrarlar CSV'de ayrı izlenir.

## 2. ARM64 SMP aşırı abonelik

İlk iki tarama turu 20 saniyede sırasıyla 13.157 ve 12.389 işte kaldı.
Sayaç kaybı yoktu. İki derleyiciyle üç eşli tanı turu geçti. Ayrı
kırmızı tanı turunda konuk ilerlemesi ve host koşulabilir beklemesi
ölçüldü. Bilet devrinin host zamanlamasına bağımlılığı C49-001'de kayıtlı.

## 3. Tekrar çalıştırılabilir yük hedefi

\`make -f tests/drivers/Makefile.drivers yuk-taramasi\` taramayı açar.
\`--listele\` konuk başlatmadan planı gösterir. Kılavuzda donanım
çekişmesi, bütçe oranı ve hedef seçimi açıklanıyor. Bu dalgada ayrı
yürütülen NIC matrisi taramaya dahil edilmiyor.
