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

## Günlük ve şablon

`make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_std113`
iki yeni aracı ve C eşlerini de derler. Her ikisi tek dosya yolu alır.
Girdi NUL içermeyen UTF-8 metnidir. LF, CRLF ve sonlandırılmamış son satır kabul edilir.

`gunluk` için bir satır örneği aşağıda. İlk beş sütunu tek boşlukla ayır.
Düzey DEBUG, INFO, WARN veya ERROR olabilir. Hizmet adında boşluk olmaz.
Süre 1–6 basamaklı milisaniyedir. İleti boş olamaz. Boş ve # ile başlayan
satırlar sayılmaz. Hatalı kayıtları ayrı sayar.

```text
2024-02-29 23:59:59 INFO arama 20 istek tamamlandı
2024-02-29 23:59:59 ERROR arama 45 işlem durdu
```

Çıktıda geçerli ve bozuk kayıt sayısını, dört düzeyin sayılarını, en yoğun
saati ve en uzun isteğin satırını bulabilirsin. Eşitlikte en erken saat ve
ilk satır seçilir. Hizmet satırında ad, adet, hata sayısı, aşağı yuvarlanmış
ortalama ve en yüksek süre yer alır.

`sablon` ilk bölümde her adı son atanan değere bağlar. Adlar ASCII harf veya
alt çizgiyle başlar, sonraki baytlarda rakam da kullanılabilir. Sınır 64 bayt.
Aşağıdaki örnek `<p>Ayşe &amp; Ali</p>` üretir.

```text
ad=Ayşe & Ali
---
{{#ad}}
<p>{{ad}}</p>
{{/ad}}
```

`{{ad}}` HTML metin içeriği için beş özel işareti kaçışlar. `{{&ad}}` ham metin
içindir. Eksik ad boş metin verir. Bölüm etiketleri ve `{{!yorum}}` tek başına
bir satır kaplar. `{{^ad}}` boş veya eksik değerde açılır. İç içe 64 bölüm
kullanabilirsin. İlk hatada önceki çıktı korunur, `!satır_numarası` yazılır
ve program 3 döndürür. Eksik ayraç veya kapanış dosya sonunu izleyen satırda bildirilir.
