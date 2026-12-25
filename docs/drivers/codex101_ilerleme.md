# Dalga 101 · İlerleme

- A · Taban a49e41cb doğrulandı. İki IR üretildi, AP denetimi 110 işlev, 0 bulgu. 514 ad tarandı. [Envanter ve sınırlar](codex101_bulgular.md).
- Makinede iki QEMU, LLVM ve derleyici hazırdı. Kök bootstrap hedefi yok. Başlangıç nesneleri -j2 ile kuruldu. Paralel koşum eki gereği tam takım yok. test_secili içte -j10 kullandığından bölüm kapıları doğrudan çağrılıyor.

- B · `python3 -B tests/qemu/dalga101.py` ve `python3 -B tests/qemu/dalga101_sabotaj.py` geçti. Sırasıyla ARM64 / x86_64, 16/16 kesme, 0/0 fark, iç içe IRQ ve sistem çağrısı girişinde 1504/1328 bayt. İki ardışık görevde boyama 848/760 bayt. Alt sınır ezildiğinde iki konuk da beklenen panikte durdu. Geri yükleme bozulunca 4/33 sözcük farklı. Sınır denetimi bozulunca her iki konuk da üçüncü görevi paniksiz tamamladı.
