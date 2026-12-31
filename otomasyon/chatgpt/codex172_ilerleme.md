# Dalga 172 · H0 ölçüm günlüğü

29 Aralık 2026, başlangıç 17.49 (+03). Taban `e02080020`, dal `codex/dalga172`.
Kök Makefile, derleyici, çalışma zamanı ve görev metni değişmedi.
Paralel koşum eki gereği en çok iki make işi, QEMU ve tam takım yok.
Bölüm seçim komutu `make -j2 test_secili TABAN=e02080020`.
Önce seçicinin çalıştırmasız çıktısı denetlendi. 318 geniş kapının bağımlılık
grafiğini okuyan seçici testi geniş takımı çalıştırmıyor.

| Bölüm | Kanıt |
|---|---|
| 1 | 17.55 · 22 çift, iki tohumla küçük örnekler eşit. Dosya ilk denemede yanlış dizinde açıldı, 8192 baytlık girdiyi özel çalışma dizinine taşıyınca eşitlendi. |
| 2 | 17.57 · Clang 18.1.3, üç kipte 66 derleme. Düz C ve denetimli C aynı kaynaktan. |
| 3 | 17.57 · 132 küçük pozitif koşu, 66 geçersiz boyut reddi, SHA-256 için ayrıca hashlib. 198 büyük örnekte eşit çıktı, en kısa kullanıcı zamanı 61,759 ms. |
| 4 | 17.57 · En küçük süre ve en büyük RSS ayrı örneklerden alınabilir. Doğrudan Python wait4 küçük işlere 10664 KiB yazdığı için küçük C başlatıcıyla yeniden ölçüldü. İkili boyu stat ile. |
| 5 | 18.07 · K/C > 1,3 olan sekiz işte IR karşı deneyleri geçti. En büyük fark 456,812 ms. |
| 6 | 18.08 · 13 mikro işin küçük ve tam sonuçları Python ile eşit. En pahalı on işlem bulgularda. |
| 7 | 18.16 · 22 iş için 44 ayrı tavan. İlk seri 1/20 yanlış kırmızı, doğrulamayı genişletince ikinci seri 0/20. Yedi karar testi geçti. |
| 8 | 18.16 · Tek sayfa özet, 66 satır ayrıntı ve yeniden ölçüm komutları. |
| 9 | 18.09 · Üç bozuk IR derlendi, sonuç değişmedi, oran kapısı üçünde de kırmızı. Karma tablosunda sessiz kalan çift denetim genel kapta yakalandı. |
| 10 | 18.19 · Teslim kapıları geçti. Hız kapısı derleme dahil 30,87 sn. Yerel kapsam ve çıktı tabloları doğrulandı. |

## Kapılar ve sınırlamalar

Bölüm 1–9 için seçici dokuz kez geçti. Bu sırada geçici harita yalnız
kayıt ve seçici kapılarını seçti. İşlerin kendileri ayrı ölçüldü.
Konak bağlantısını ekledikten sonraki ek seçili koşuda köprü ve senaryo
geçti, üretim denetimi kapı sayısının 403'ten 404'e çıkması yüzünden
kırmızı oldu. Kapanışta araçla yalnız `belgeler/KAPI_YUZEY_HARITASI.md`
yenilendi. Üretim ve seçici denetimleri tekrar geçti. Son harita
`calistir_surucu_konak` üzerinden yeni işi seçer. Belgelerle son seçime
QEMU gerektiren `calistir_bm_x86_belge15` de girdiği için bu seçimin
tümü çalıştırılmadı. Paralel koşum ekindeki teslim kapıları ayrı çalıştı.

- `make -j2 -f Makefile -f tests/drivers/mk/172-hiz.mk calistir_hiz172`
  geçti. Yedi karar testi, 22 iş, 0 kırmızı. Depo doğrulayıcısında ayrıca
  22/22 küçük program, `calistir_chatgpt_kopru` içinde kart ve 322 test geçti.
- `calistir_kapi_kayit`, `calistir_kapi_kapsam`, `calistir_kapi_butcesi`,
  `calistir_uretilenler`, `calistir_kapi_secici`, `calistir_tarif_tasinabilir`
  geçti. 981 kapı kayıtlı, 65 türev güncel. Bütçe kapısındaki 58 koşucu
  testinin biri shellcheck bulunmadığı için atlandı. Ağdan indirme yapılmadı.
- `calistir_sabotaj158` geçti. 818 kayıtta 94 çözülemeyen, 0 hata.
  Envanter zaten günceldi. Yerleşim uyarısı için gereken geniş koşumun
  kaydı yok. Geniş takım, dayanıklılık ve tam takım bu koşumun dışında.
- `calistir_belge_kapisi`, `calistir_belge_baglari` ve
  `make -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154`
  geçti. Genel envanter denetimi kökteki ve `belgeler/` altındaki Markdown
  dosyalarını istiyor. İlk deneme dört yerel satırı fazlalık saydı.
  Bu kapsamda yeni genel belge olmadığı için `codex172_belgeler.tsv`
  yalnız başlık içeriyor. [Dört yerel kayıt](../../docs/drivers/codex172_yerel.tsv)
  ve bağlantıları ayrıca doğrulandı.
- `make -j2 -f tests/drivers/Makefile.drivers lint` ve tabana göre
  `git diff --check` geçti. Derleyici kusuru görülmedi. Görevde ayrıca
  tanımlanmış ek havuz yok. İkinci 20 tur ve bağımsız küçük kâhinler
  ek doğrulama olarak yapıldı. Yaklaşık 30 dakika, yalnız yerel commit.
