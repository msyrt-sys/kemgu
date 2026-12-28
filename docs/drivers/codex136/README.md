# Tanı önerisini sınama

Taban 638b0804. İzlenen derleyici olduğu gibi kalır. Çalışma dizini depo
köküdür. Linux üzerinde Python 3, Clang, Git, build/codegen, üretilmiş
selfhost/konak.kem, build/kdl_runtime_lto.ll ve build/kdl_runtime_lto.o
kullanılır. Ölçüm için GNU time gerekir.

## Bugünkü derleyici

Kök Makefile değiştirilmedi. Sürücü alt yapımında
calistir_surucu_konak → calistir_mmio_mock_test → calistir_tani136
yoluyla yalnız envanter denetimi çalışır.

```sh
make -j2 -f tests/drivers/Makefile.drivers calistir_tani136
python3 -B tools/belge/tani136.py selfhost/codegen.kem
```

İlk komutun geçmesi, ikinci komutun yazım ihlallerini göstererek
başarısız olması beklenir. Envanteri yeniden çıkarmak için önce
`python3 -B tools/belge/olc136.py build/codegen build/oneri/taban.json`
ile ölçüm alınır, sonra `python3 -B tools/belge/envanter136.py --yaz`
çalıştırılır. Ölçüm dizini önceden oluşturulmalıdır.

## Öneri

| Yama | İçerik |
|---|---|
| p.patch | Ayrıştırma ve sözdizimi |
| t.patch | Tipler, dönüşümler ve eşleşme |
| g.patch | L, LC, LR, G, CP, CT, DRF, RT, BL |
| k.patch | Satır içi komut, aygıt erişimi ve vektörler |
| altin.patch | İnsan çıktıları, CLI, LSP ve C mirası beklentileri |
| belge.patch | Nedenler, dil ve kitap dizinleri |
| girdi98.patch | İleti ve konum okuyucusunun beklentileri |
| kural.patch | Kural işaretleyicisinin kaynak eşleşmeleri |

Her derleyici yaması tek başına tabana uygulanır. Birlikte uygulanırken
komşu satırlar aynı tablodadır. Araç önce her yamanın tam bağlamını
tabanda denetler. Sonra yalnız yeni kopyada örtüşen bağlamı daraltır.
`--yalniz-uygula` seçeneğiyle sadece kaynak kopyası hazırlanabilir.

```sh
python3 -B tools/belge/oneri136.py p
python3 -B tools/belge/oneri136.py t
python3 -B tools/belge/oneri136.py g
python3 -B tools/belge/oneri136.py k
python3 -B tools/belge/oneri136.py hepsi
```

Her çağrı ilk satırda build/oneri altında yeni dizinini bildirir.
Tekil tekrarlar hızlı derlenir. Birleşik tekrar -O2 ve LTO kullanır.
İki aşamanın LLVM çıktıları eşit olmalıdır. Her izlenen programda
--checkdump çıktısı bayt düzeyinde karşılaştırılır. Ayrıca --check
başlıklarının kod sırası ve T022 yan çıktısının sayısı korunur.
İnsan iletilerinin kendisi ayrı denetlenir.

Aşağıdaki komutlarda D birleşik çağrının bildirdiği dizindir.
Örnekte bu koşumun dizini ve ölçüm çekirdeği kullanıldı. Başka bir
makinede taskset için erişilebilir bir çekirdek seçilir.

```sh
D=build/oneri/SONUC
make -j2 -f tests/drivers/Makefile.drivers calistir_tani136 TANI136_ONERI="$D"
python3 -B test/tani136/sabotaj.py "$D/selfhost/codegen.kem"
python3 -B tools/belge/yan136.py "$D/cg"
taskset -c 9 python3 -B tools/belge/sure136.py "$D/cg"
```

yan136.py bütün yamaları yeni bir geçici kökte uygular. Gerekli modülleri
de kopyalar. Beklentileri yeniden üretmeden sınar. Kitap dizinini
geçici kökte bir kez üretip önceki haliyle karşılaştırır.

envanter.tsv kısa metinleri, ekler.tsv değişken ekleri ve diğer basım
yollarını gösterir. Kodlu dil tanıları önerinin konusudur. CLI yardım
satırları, protokol hataları, LLVM yorumları ve çalışma zamanı iletileri
envanterde ayrıca gösterilir. Bu çıktılar dil tanısı gibi değiştirilmedi.
