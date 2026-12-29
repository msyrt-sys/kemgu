# Dalga 154 · Belge bulguları

Denetim tabanı `ab70cbbf`. [Envanter](codex154_envanter.tsv) ilk incelemedeki
sınıfı, son anlamlı değişikliğin tarihini ve commit kimliğini saklar.
Bu dalgada açılan dokuz yolun ilk kaydı `4a895bcb`. Onarım sonrasındaki
okuma sırası [belge dizininde](../../belgeler/README.md), koşum sonuçları
[ilerleme kaydında](../../otomasyon/chatgpt/codex154_ilerleme.md).

## C154-001 · Dil tanımında iki eski derleyici ifadesi açık

[1.0 tanımı](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md) satır 3'te C
önyükleyicisiyle ortak davranıştan, 1751'de iki derleyicinin iletilerinden
söz ediyor. [Yapım tarifi](../../Makefile#L140-L145) tohumu kullanıyor.
`build/kemgu`, `build/codegen` ikilisinin kopyası. Sözcükler ve tanı
iletileri için `tools/belge/dil_uret.py` ve `tools/belge/tani_dizini.py`
aynı KEMGU kaynağını okuyor. Tanımdaki 48 kabul ve 69 işaretli ret
beklendiği gibi sonuçlandı. Saptanan uyuşmazlık belgenin girişinde ve
tanı açıklamasında. Korunan dil tanımını ve derleyiciyi değiştirmedim.

## C154-002 · V1 modelinin uygulamayla bire bir eşleşmesi doğrulanmadı

[DRF teoremi](../../belgeler/KEMGU_DRF_Teoremi.md) satır 81 ve
[işlemsel anlam](../../belgeler/KEMGU_Operasyonel_Semantik.md) satır
422'deki `CP001..CP005` aralığı V1 varsayımıdır. Güncel
[tanı dizininde](../../belgeler/dil/tani.md) CP004, CP005 ve CP006 var.
Tarayıcı bu iki belgedeki eski aralığı ayrıca işaretler. Modeldeki
kuralı ve matematiksel içeriği korudum. Lean kaynaklarının ve yerel
bağların varlığını denetledim. Lean derlemesi, teoremlerin güncel
derleyiciye aktarımı ve önceki süre ölçümlerinin tekrarı bu kaydın dışında.

## C154-003 · Eski yolların tüketicileri

- Dil tanımı satır 25–27'deki yedi belge, Lean kaynaklarının başvurduğu
  mekanizasyon tanımı ve onarım planı, `tools/codex/dalga31_envanter.py`
  tarafından okunan sabotaj envanteri yerinde kaldı. Kanal ömrü, yetki
  ödüncü ve donanım yol haritası da mevcut günlük başvurularını koruyor.
  Bu 13 metnin ilk satırı geçerli kaynağı gösterir.
- `tools/kapi/belge_baglari.py`, `docs/drivers/codex85_belgeler.tsv`
  yollarının varlığını ve tarihsel ad istisnalarının hâlâ metinde
  bulunmasını ister. Altı eski adreste arşive yönlendirme var. Eski
  kılavuz ile kripto metni de arşivde. Eski adresleri kısa, güncel
  okuma rehberlerine açılıyor. Arşivde toplam 12 metin var.
- Ekran görüntüleri, yük tabloları ve ham donanım tanı kaydı envanterde
  veri olarak tutuldu. Ham kaydın ilk satırına Markdown eklenmedi.

## C154-004 · Seçim ve üretilen harita

Her bölümde `python3 -B tools/kapi/kapi_secici.py --taban ab70cbbf`
tam takımı seçti. Yeni envanter yollarının özel eşlemesi yok.
`make test_secili` aynı seçiciyi `--calistir` ile çağırdığından paralel
koşum eki uyarınca yalnız ilgili kapılar çalıştı. İlk kitap denemesini
durduran yüzey haritasında tabanda 384 kapı yazıyordu. Kayıt denetimi ve
üretici yeni kapıyla birlikte 386 buldu. Tek satır kapanışta yenilendi.

## Ölçümün sınırı

`python3 -B tools/belge/iddia154.py` her koşumda
`build/iddia154-*/iddialar.tsv` altında belge, satır, tür, aday, denetim
ve dönem bilgisi üretir. Tarihî örnekler raporda görünür, güncel kabul
sayısına katılmaz. İmza kaynakla eşleşir, gövde modül bağlamında sınanır.
Ret için çıkış kodu 1, beklenen tanı ve verilmişse satır aranır.

Sözcük ve sayı eşleşmeleri düz yazıyı da içerir. Kaynaktan hesaplanabilen
sözcük ve tanı sayımları karşılaştırılır. Bağlam işaretli sayılar bağımsız
ölçüm sayılmaz. Konuk komut adları ve seçenekler kaynakla karşılaştırılır.
Komut dizileri statik olarak çıkarılır. Özellikle donanım, disk ve ağ
talimatları yürütülmez. Derleme ürünleri, paket veya konuk yolları ve dış
adresler depodaki dosya sayımından ayrılır. Çalıştırılan kitap örneklerinin
çıktılarını kendi kapısı denetler. Bu çalışmada yeni bir derleyici kusuru
doğrulanmadı.
