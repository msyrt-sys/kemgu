264 ilk ret tanısının iletisi ve konumu eşleşti. 12 yardım satırı korundu.
VS Code'da tıklanabilir bildirim sayısı 0'dan 17'ye çıktı.
Sekiz yazım ve iki değişken düzeltmesinin tamamı uygulandıktan sonra temiz tanı geldi.
500 çağrıda başvuru ve yeniden adlandırma için gereken en az istek sayısı 504'ten 2'ye indi.
50.000 satırda tek tuş en az 54,938 ms sürdü. 260 yarım metin tam eşlik verdi.

# Dalga 275 · Düzenleyici desteği

## Tanı ve hızlı düzeltme

[Ölçüm aracı](../../tests/lsp275/tani.py) 239 listesindeki retleri modülleriyle
kurar. Her dosyada gerçek derleyicinin `--check` çıkış kodunu, ilk kodu
ve konumu tablodan denetler. İletiyi, varsa öneriyi, yardım satırını ve
bildirim yerini insan çıktısından alır. Dosya yolunu ve UTF-8 bayt sütununu
LSP'den bağımsız olarak çözer. Test gerçek kurulum paketinin sunucusunu ve
VSIX içindeki JavaScript'i çalıştırır. VS Code API'si için Node sınama
ortamı kullanıldı. Görsel pencere üzerinde elle deneme yapılmadı.

| İlk tanıda denetlenen | Önce | Sonra |
|---|---:|---:|
| Kod, tam ileti ve başlangıç konumu | 264/264 | 264/264 |
| Yardım satırı | 12/12 | 12/12 |
| Metin içinde bildirim | 17/17 | 17/17 |
| Aynı belgeye giden bağlantı | 0/17 | 17/17 |

İlk ölçümde yalnız ana dosyayı açınca 263 eşleşme görüldü. miras-ret
örneğinde ilk hata n.kem içindeydi. İki dosya açıldığında n.kem
için T002, ana.kem için T016 geldi. Kapı iki yayını ayrı doğrular.
Birincil aralığın sonu bir UTF-16 birim ileride. Bildirim bağlantısı
tek bir konumu gösterir. İleti metni korunur.

İstemcide daha önce hızlı düzeltme sağlayıcısı yoktu. Dalga 269'un
yedi ad örneği, bir yerel değişken, tek ve çok satırlı iki gövdede
eksik bildirim sınandı. Sunucunun önerdiği ad tam sözcüğün yerini
alır. Yalın atamada yalnız başa `değişken ` eklenir. Her düzenlemenin
metni ve konumu denetlendi, uygulandı ve boş yayın beklendi.
Belirsiz ad, kendi değerini kullanan atama, eşitlik, bileşik atama ve
yalnız okuma önerisiz kaldı. Eski sürüm, başka kaynak, kapalı belge ve
iptal de sınandı. Tanı biçimi değişirse örnekleri yeniden incelemek gerekir.

## Açık belgelerde gezinme

[Çok dosyalı deneme](../../tests/lsp275/gezin.js) sağlayıcı, nitelikli
çağrı, seçmeli aktarım ve aynı adlı bağımsız işlev içeren dört dosya açar.
İlk sürümde bildirim ve nitelikli çağrı bulunuyordu. Seçmeli aktarım
ve çağrısı eksikti. [C275-001](codex275_yamalar/C275-001.md) doğrudan
sunucu için örneği ve yama önerisini içerir.

Kurulum VSIX'i sunucunun simgelerinden ve anlamsal belirteçlerinden
yararlanır. Son testte bildirim, nitelikli çağrı, seçilen ad, işlevin
değer olarak kullanımı ve yalın çağrı olmak üzere beş konum var.
Bildirimi dışlayan sorgu dört konum döndürür. Yeniden adlandırma üç
belgeye uygulanınca hepsinde tanı temizlendi. Parametreyle gölgelenen
çağrı, yorum, dizgi ve bağımsız işlev korunur. Tüketicinin kullandığı
yeni ad reddedilir. Sorgu sırasında başka belge değişirse sonuç atılır.

Sınır açık ve aynı dizindeki dosyalardır. Seçmeli aktarım ve genel işlev
başlığı için tek satır varsayılır. Takma adlar, iç içe modül yolları,
karmaşık desenler ve kapalı dosyalar için tam çözüm yoktur. Çakışma
denetimi yorumdaki bir adı da sayabilir. Seçmeli aktarım desteği kurulu
sunucu ve uzantı çifti içindir. Başka LSP istemcilerinde C275-001 sürer.

## Yazarken süre ve bellek

Linux aarch64 üzerinde taskset ile işlemci 8'e sabitlendi. Her boyda
yeni süreç, beş açış, her açışta x yerine y ile T002 ve geri almada boş
yayın. Her tuştan sonra ilk işleve giden tam aralık denetlendi.
Süreler gönderim öncesinden JSON yanıtı çözümlenene kadar en az / ortanca
ms. RSS, her yanıttan sonra sunucu ve alt süreçlerinde okunan değerlerin
toplamının en yükseğidir. Paylaşılan sayfalar iki kez sayılabilir.
Bu değer anlık bellek zirvesini veya VS Code'un belleğini göstermez.

| Satır | Sunucu | Açış | Tuş | Geri al | Tanım | RSS MiB |
|---:|---|---:|---:|---:|---:|---:|
| 1.000 | Yerleşik | 1,407 / 1,486 | 1,083 / 1,112 | 1,081 / 1,093 | 0,373 / 0,386 | 7,0 |
| 1.000 | Kurulum katmanı | 1,728 / 1,792 | 1,226 / 1,244 | 1,162 / 1,173 | 0,123 / 0,158 | 20,2 |
| 10.000 | Yerleşik | 13,840 / 14,838 | 9,937 / 10,742 | 10,299 / 10,739 | 3,945 / 5,046 | 32,1 |
| 10.000 | Kurulum katmanı | 16,234 / 17,272 | 10,350 / 10,810 | 11,659 / 12,511 | 0,170 / 0,212 | 47,0 |
| 50.000 | Yerleşik | 74,863 / 76,409 | 54,479 / 55,140 | 54,990 / 56,435 | 21,752 / 23,925 | 163,5 |
| 50.000 | Kurulum katmanı | 89,332 / 90,519 | 54,938 / 55,721 | 57,875 / 59,820 | 0,182 / 0,509 | 190,7 |

Kurulum katmanında en pahalı üç işlem 50.000 satırda açış, geri alma ve
tuştu. İkinci turda en az 85,381 / 56,582 / 51,692 ms, üçüncüde
84,549 / 55,860 / 51,255 ms ölçüldü. Aynı sunucu kodu çalıştı.
Bu oynamalar hız kazancı sayılmadı. Dizin ve ikinci sürecin açış
maliyeti sürüyor. İstemcideki gezinme iyileştirmeleri aşağıda ayrı ölçüldü.

## Yarım metin ve ek turlar

Beş örnekte 260 önek, 251 tanılı yayın, 780 sorgu, 260 tam metin
karşılaştırması ve tam yenileme olmadan 520 silme ve yazma geçti.
İç içe yorum, emoji, ham metin, seçimlik ve yapı kurma denendi.
Son geçerli metinde tanı yoktu ve iki başvuru doğru yerdeydi.

[Ek deney](../../tests/lsp275/ek.js) her sorgudan önce tüketici sürümünü
değiştirir. 500 çağrı, bir aktarım ve bir bildirim var. İlk tur yeni
seçmeli aktarım desteğinin ilk çalışan halidir. Taban bu sonucu veremiyor.
Her hücre beş tekrardaki en az ms ve en az LSP istek sayısını gösterir.

| İşlem | İlk tur | İkinci tur | Üçüncü tur |
|---|---:|---:|---:|
| Tanım | 3,499 / 3 | 3,966 / 2 | 2,070 / 1 |
| Başvuru | 416,755 / 504 | 9,622 / 3 | 7,535 / 2 |
| Yeniden adlandırma | 400,570 / 504 | 6,115 / 3 | 5,412 / 2 |

İkinci turda gölge adayı bulunmayan çağrılarda tek tek tanım sorgusu
kaldırıldı. Değişmeyen modülün simgeleri saklandı. Üçüncü turda ilk
sorguda da aynı gölge kontrolü uygulandı, mevcut aralıklar kümede arandı.
İlk tanımda simgeler için ek bir istek gerekir. Gölge adayı varsa
sunucuya tek tek danışma maliyeti kalır. Süreler yüklü konakta değişir.
Kısa kapı 40 çağrıda sonuçla birlikte istek sayılarını da denetler.

## Tekrarlama

```bash
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lsp275
/home/msyrt/sinirli.sh taskset -c 8 python3 -IB tests/lsp275/olcum.py
/home/msyrt/sinirli.sh taskset -c 8 python3 -IB tests/lsp275/ek.py
```

[İlerleme ve kapılar](../../otomasyon/chatgpt/codex275_ilerleme.md)
ile [belge envanteri](codex275_belgeler.tsv) ayrı tutuldu.
