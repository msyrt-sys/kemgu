# Dalga 150 · dilbilgisi ölçümü

29 Aralık 2026, İstanbul. Taban `c8d933c8`, dal `codex/dalga150`,
aarch64. Başlangıç 05.10. Paylaşımlı koşumda en çok iki make işi.
`python3 -B tools/kapi/kapi_secici.py --taban c8d933c8` ile seçim önce
yürütmeden okunur. Tam takım ve QEMU engeli seçimden önceliklidir.

## A · 05.15

- Yedi kontrol ile gerçek `--checkdump` çıktısı doğrulandı. Sınırlar
  `sinirli.kos` ile uygulanıyor. Üretilen programlar çalıştırılmıyor.
- EBNF'den türetme ve `--tablo` geçti. Tabanın boş sayı ve eksik
  assembly kurallarıyla 25 kırmızı, düzeltmeden sonra 404/404 dal,
  208/208 kaynak geçti. Ayrıntılar [bulgularda](../../docs/drivers/codex150_bulgular.md).
- Seçici `test_tumu` verdi. Doğrudan `make -j2 calistir_dil_tanimi`
  geçti. 8 araç testi, 137 çift, 278 hüküm, 40 kural, 117 doğrulama.

## B · 05.30

- `python3 -B -X utf8 tests/belge/gramer150.py --uzun` 8 dk 33 sn.
  5.248 izlenen dosyanın 4.885'i sözdizimi kabulü, 363'ü ret, iki
  yönde de 0 dosya farkı. 19 girişte bozuk bağımlılığın tanısı ayrıldı.
  `selfhost/codegen.kem` dahil. İlk taramanın kaçırdığı tek geçerli
  kaynak D-802'nin son virgül testiydi. Belge düzeltildi.
- 406 dal ve 209 ayrı tanık iki tarafta geçti. Altı ağaç deneyi,
  bloktan sonra noktalı virgül ve diğer sınırlar geçti. Tohum 150,
  4 × 750 değişik, beş farkın hepsi C150-008. Üç karar önerisi açık.
  Kısa koşum 17 sn, 200 değişik, sekiz dosya. Seçici yine tam takımdı.
- `calistir_chatgpt_kopru` 341,4 sn, kart ve 322 test geçti. 324
  doğrulama satırına kart ve önkoşuldaki biçim testi de dahil.

## C · 05.31

- Eski EBNF başlıkları korundu, altı fark grubu ve asıl belge bağlantısı
  eklendi. Dil tanımının cümleleri değişmedi. `dilkural129.py --yenile`
  gerekmedi. Editör raporu son tablo commit'inde.
- Taslağın kalıpları 30 sayıdan ikisini, üç ham metinden birini
  kaçırdı. Bellekte kesir kısmını gevşetmek farkı sıfırladı, kısa ham
  biçimi bozmak farkı ikiye çıkardı. Editör kaynağına yazılmadı.
- `calistir_editor_gramer` 18 test geçti, TextMate ile 5.248 kaynaktaki
  2.983.013 simgede sıfır fark. `calistir_belge_baglari` geçti.
  Seçici tam takım verdiği için doğrudan bölüm kapıları çalıştırıldı.

## D · 05.35

- `make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_gramer150`
  16,8 sn. Konak şemsiyesinin önkoşulu. Uzun ölçüm yalnız elle.
  Yerel make çağrılarında mevcut konak tanımı için
  `-o selfhost/konak.kem` kullanıldı. Tanıkların kalıcı tablosu
  silinen dalları da gösteriyor. Kaynak üretimi test sırasında
  izlenen dosyalara yazmıyor.
- İlk bozma turunda jokerin ek kontrolünü kaldırmak sessiz kaldı.
  EBNF'de joker zaten ilk seçenek. Geçici kopyanın boş Git
  listesinden doğan hata kanıt sayılmadı. Kısa kesit sabitlendi,
  sekiz dosya kopyalandı ve fazlalık kaldırıldı. Kayıtlı derleyici
  sonuçlarına karşı 5.248 dosya yeniden geçti. Önceki ve son
  tanıyıcı 3.000 değişiğin tamamında aynı yanıtı verdi.
- `python3 -B -X utf8 tests/belge/bozma150.py` sağlam kopya yeşil,
  14/14 gerçek ret. Her satırda kısa kapı yeniden çalıştı.

| No | Bozma | Yakalayan örnek veya tanı |
|---|---|---|
| 1 | Eşitliği çıkar | `değil a == b` |
| 2 | Olumsuzlama sözcüğünü değiştir | P038 |
| 3 | Dönüşüm tipini ada indir | `x olarak T < a` P319 |
| 4 | Sağa kaydırmayı çıkar | `a >> b` |
| 5 | İkili eksiyi çıkar | `a - b - c` |
| 6 | Tip parametresinde son virgülü çıkar | `f<T,>()` |
| 7 | Koşul bloğundan sonra noktalı virgül iste | P010 |
| 8 | Parametre listesine son virgül ekle | P012 |
| 9 | Çift kapanışı sola kaydırmada böl | `x << x` |
| 10 | Opak adının bağlamını kaldır | `yapı opak {}` |
| 11 | Koşulda yapıya izin ver | `eğer x {}` |
| 12 | Dizi tipindeki son virgülü sayma | `Dizi<&A,>` |
| 13 | Boş şablon denetimini kaldır | P267 |
| 14 | Tüketilmeyen son eki kabul et | `işlev f<>(){}` |

### Teslim denetimi

- `calistir_dil_tanimi`, `calistir_editor_gramer`,
  `calistir_belge_baglari`, `calistir_chatgpt_kopru` ve
  `calistir_kapi_kapsam` geçti. Sonuncusu 631/631 kayıt.
  İlk `calistir_uretilenler` bayat yüzey haritasını bildirdi.
  Harita yenilendikten sonra 65 dosya güncel ve `lint` yeşil.
  Günlüklerde atlama yok.
- `calistir_kapi_kayit` varsayılan çağrıda tabanda ve son ağaçta
  aynı nedenle kırmızı. C150-011. Dalga 144'ün tarifini
  `MAKEFILES=tests/drivers/mk/144-tampon.mk` ile ayrıca yükleyince
  kapı 955 kayıtla geçti. Bu ek, kalıcı dosyalara yazılmadı.
- A–D seçim önizlemeleri `test_tumu` verdi. Paralel koşum gereği
  `test_secili` üzerinden bu takım başlatılmadı. QEMU, tam takım,
  ağ erişimi, dal değişimi, birleştirme, push ve PR yok.
  Görev dosyasında D sonrasında ayrı ek havuz bulunmuyor.
