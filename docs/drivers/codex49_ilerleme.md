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
