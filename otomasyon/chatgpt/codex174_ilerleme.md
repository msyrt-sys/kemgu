# Dalga 174 ilerleme

Taban `07125dffd`, yerel dal `codex/dalga174`. 29 Aralık, başlangıç 18.04 TSİ.
Paralel koşum eki gereği seçiciyi önce `python3 -B tools/kapi/kapi_secici.py --taban 07125dffd` ile denetliyorum. Tam takıma genişlediğinde yalnız ilgili kapıları çalıştırıyorum.

- 1 · 18.08 · NVMe/AHCI/USB hazır olma anı 40 µs senaryosunda 1000/1000/125 → 56/56/56 µs. Sabit 1000 geri konunca 1000/1000/1000, çıkış 3. Toplam vade ve COMRESET denetimleri geçti. Qtest önce ve sonra 6/6. Seçim 1 tam takım.
