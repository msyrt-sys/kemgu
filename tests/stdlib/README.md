# Konakta standart kütüphane kabulü

Depo kökünde, Python 3.10+ ile çalışır. Python yanında Clang ve ASan gerekir.
Kriptografik uyumluluk örneklerinde bağımsız kitaplıklar kullanılır. Eksik bağımlılık hatadır.

```sh
python3 -m pip install --target build/kahin90 blake3 cryptography PyNaCl
PYTHONPATH=build/kahin90 make -f Makefile -f tests/drivers/mk/90-stdlib.mk stdlib90
```

`sozlesme90` envanteri ve ek çağrıları sınar. `kahin90` adım, uç değer,
bölge ömrü ve toplu karşılaştırma kapısıdır. Tek modülde tekrar için
`python3 -B tests/stdlib/kahin.py arama` kullanılabilir. Tohum 902026.
Her modül için seçilmiş en az bir işlem karşılaştırılır. Kilit ve semaforda
geri çağrı, bariyerde tek katılımcıyla tekrar kullanım ölçülür. Yarış ve
çok katılımcılı bekleme mevcut eşzamanlılık kapılarının konusudur.
Ağ için geçersiz bağlantı noktaları ve ayrı bir yerel TCP alışverişi kullanılır.

`adim.py` kurulum dışındaki KEMGU dallarını ve dönüşlerini sayar. C içindeki
bayt kopyalarını ve bellek ayırma süresini ölçmez. `omur.py` canlı bölge
kapasitesini ölçer. ASan adres hataları için açıktır, süreç kapanışındaki
küresel tahsisler için sızıntı denetimi kapalıdır.
