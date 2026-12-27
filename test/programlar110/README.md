# Dosya programları

Kökte `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_program110` boş ve dolu dosyaları çalıştırır.
`python3 -B tools/derleme/dilsinama110_program.py --olc` Linux'ta büyük girdileri beşer kez ölçer.
`python3 -B tools/derleme/dilsinama110_cekirdek.py` küçük döngülerin üçer ölçümünü yapar.

KEMGU ve C ikililerinin ilk argümanı girdi yoludur. Python için `python3 test/programlar110/es.py AD GİRDİ` kullanılır.
Satırlar UTF-8, LF veya CRLF. Depo ve sıkıştırıcıya ayrıca **ayrı bir çıktı yolu** verilir, önceki içeriği silinir.

| AD | Ortak örnek girdi ve kapsam |
|---|---|
| ifade | `a=max(2^3,abs(-5))` ve sonraki satırda `a%3`. İşaretli 64 bite sığan tamsayılar, ASCII ad, sıfıra doğru bölme. C eşinde en çok 1024 farklı ad ve 127 bayt/ad. |
| bicim | `.en 30`, `.gir 2`, `.hiza iki`, `.baslik Giriş`, `.cift Önsöz\|4`. Sonraki paragraflar kod noktasıyla sarılır. `+ `, `- `, `> ` önekleri, `.ham` ile `.son` arası ham metin. |
| depo | `put 4 12`, `add 4 1`, `get 4`, `del 4`, `list 0 9`, `sum 0 9`, `count 0 9`, `begin`, `rollback`, `commit`, `save`, `load`. Tek boşluk, tam32 anahtar ve tam64 değer. C eşinde en çok 8192 kayıt. |
| zamanlayici | `2 4 1 10` ile geliş, süre, öncelik ve son tarih verilir. Gelişler azalmadan sıralanır. FCFS, SJF, küçük öncelik, erken son tarih, iki ve beş birimli dönüşümlü paylaşım. |
| sikistir | İkili girdi. Açmak için çıktı yolundan sonra `ac`. K110 imzası, küçük uçlu 32 bit boy ve Adler-32, ardından düz ve tekrarlı paketler. |
| renk | KEMGU metninden numaralı HTML. Satır içi dizgiler ve iç içe blok yorumları tanınır. |

Eşler bu girdi altkümesinde karşılaştırılır. Tanılar ve kapsam dışındaki girdilerde davranış eşitliği iddia edilmez.
