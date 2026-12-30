# Dalga 222 · Geliştirici araçları
- 10.000 satırda etkin belgenin ilk tanısı 28,647 → 16,898 ms, beş tuş 13,417 → 7,135 ms oldu.
- Tek tuş ve ilk tamamlamada kalıcı hızlanma gösterilemedi. Yinelenen tamamlama 1,869 → 0,086 ms oldu.
- Biçimlemeden sonra ikinci yazımda, derleme durumunda ve başarılı LLVM çıktılarında fark yok.
- KEMGU sınama keşfi, yerel paket akışı, 46 sözcük ve [11 komutluk kılavuz](../../belgeler/araclar.txt) doğrulandı.

## Dil sunucusu

Taban 644a6c0e1. Dil sunucusu iki ölçümde de build/kemgu. Node.js istemcisi
üç belge açıyor. Etkin belge başlangıç listesinin sonunda. Her belgenin ilk
ve son satırı işlev, aradaki her on satırdan biri işlev, diğerleri yorum.
En az süreler üç yeni oturumda, aynı makinede CPU 7'de, milisaniye olarak
ölçüldü. Oturum açılışı süreç başlatmadan etkin belgenin T002 yayınına
kadar sürüyor. Tek tuş tanımsız ada bir harf ekliyor. Sonraki beş tuş adı
ölç() çağrısına çeviriyor. Bu kez boş tanı listesi gelmek zorunda.

| Satır | Açılış | Tek tuş | Beş tuş | İlk tamamlama | Aynı konum ve sürüm |
|---:|---:|---:|---:|---:|---:|
| 100 | 3,857 → 3,715 | 0,167 → 0,207 | 0,662 → 0,517 | 0,301 → 0,196 | 0,167 → 0,027 |
| 1.000 | 5,288 → 4,226 | 0,503 → 0,518 | 1,611 → 0,742 | 0,334 → 0,342 | 0,256 → 0,028 |
| 10.000 | 28,647 → 16,898 | 3,127 → 3,363 | 13,417 → 7,135 | 2,060 → 2,933 | 1,869 → 0,086 |

Tekrar için `taskset -c 7 node tests/arac222/gecikme.js`. Eski istemci
tamamlama kaydetmiyordu. Eski süreler için aynı betiğe ikinci argüman
olarak taban istemcisinin geçici bir kopyası verildi. Kopyaya yalnızca
`baslat()` öncesi aşağıdaki bağlantı eklendi. Böylece aynı sunucunun ham
öğeleri ölçüldü. Yeni ilk çağrı ayrıca VS Code öğelerini ve parçaları kurar.

```js
v.languages.registerCompletionItemProvider(dil, {
    async provideCompletionItems(d, p, iptal) {
        return (await oturum.sor(d, p, 'completion', {}, iptal))?.items;
    }
});
```

Paylaşılan makinede süreleri sınır olarak kullanmıyoruz. Etkin belge sıra
3'ten 1'e geçti. Beş tuşta inceleme 5'ten 2'ye, aynı sürüm ve konumda
iki tamamlama için sorgu 2'den 1'e indi. Tek tuş bekletilmez.
İstemci bekleyen ardışık eklemelerde UTF-16 sütunlarını kullanır.
Farklı belge, kayıt, sorgu ve tam metin öncesi kuyruğu boşaltır.
Sürüm 9'un, hemen arkasından gelen tam metnin 10 numarasını almadığı da
sınanır. Öncelik, kuyruk, önbellek, aralık ve sürüm bozmaları ayrı ayrı
rc=1 verdi.

TextMate grameri zaten 46 sözcüğü kapsıyordu. Yeni kapı anahtar_tip
tablosunu, --token çıktısını, vurgulamayı, tanımlayıcı sınırını ve 46
parçayı karşılaştırıyor. Dört bozma yakalandı. 17 eksik sunucu önerisi
ve ilk tamamlama için [C222-001](codex222_yamalar/C222-001.md) kaydı
ve [tek sorguluk örnek](codex222_yamalar/C222-001.py) var.
VSIX üye listesini korumak için parçalar istemcide oluşturuluyor.

## Kaynak biçimi

Konuk sistemin bicimle komutu metin şablonlarını işler. Yeni konak
biçimleyicisi derleyicinin --token bayt konumlarını kullanır. Yatay
boşluklar ve blok girintisi düzenlenir. Ham metin, iç içe yorum ve
boş satırlar korunur. Sözcüksel hata belirteci varsa girdi aynen döner.

Son tarama 5.718 izlenen dosyaya üretilen sınama aracını ekledi.
5.719 girdinin 2.237’sini biçimlendirdi. Başarıyla LLVM
üreten 3.433 dosyanın 1.435’i değişti. Geri kalan 2.286 dosyada ilk ve
ikinci derleme rc=1 verdi. Bunların 802’si biçim değişikliği aldı.
İkinci biçimlemede değişen dosya sayısı ve LLVM farkı sıfır.

`python3 -B tests/arac222/depo.py` izlenen her yolu build/ altında
kopyalar. Simgesel bağlar da içerikleriyle ölçülür. Her dosya diğer
modüller özgün haldeyken kendi göreli yolunda önce ve sonra derlenir.
Karşılaştırma gerçek LLVM standart çıktısının bütün baytlarını kapsar.
İki tarafta reddedilen dosyalarda dönüş kodu karşılaştırılır, hata
sütunları değişebilir. Kısa kapı yorum, boş satır, girinti, ikinci tur
ve 22 → 23 sabit bozmalarını da reddeder.

## Sınama ve paket

KEMGU aracı gerçek belirteç tablosunda üst düzey dene_ işlevlerini bulur,
çağrı kodunu üretir ve bekle ile ilk farklı UTF-8 baytını bildirir.
Tek dosya, kendi main işlevini içermeyen sınama kaynağıdır. Konak her
işlevi ayrı süreçte çağırır. Bildirilen nanosaniyelere süreç açılışı
girer, derleme girmez. 256 dönüşünün işletim sisteminde 0 görünmesini
önlemek için sıfır dışı tam32 değerleri çağrı içinde hataya çevrilir.

Yerel proje başına bir kutup.kem, ana.kem ve sinama.kem var.
Klasörler gerçek yollarıyla, kitaplıklar paket adıyla eşlenir.
Paket yöneticisi indirme yapmaz. Kullanılan ve kullanılmayan tüm
bildirilen kitaplıklar denetlenir. Üç aşamalı bağımlılığın yaprağındaki
42 → 43 değişikliği çalıştırılan programı ve sınama sonucunu değiştirdi.
Bozuk kaynak, yinelenen bildirim, eksik klasör, dış adres ve döngü
reddedildi. Döngülü ekleme eski bildirimi korudu.

## İkinci ve üçüncü tur

`taskset -c 7 python3 -B tests/arac222/olc.py` aynı işlemi beş kez
çalıştırır. İlk yüklemeyi ayırıp kalan dördünün en azını alır.
İlk turdaki en uzun üç kullanıcı komutu aşağıda. Değerler ms.

| Akış | İlk | İkinci | Üçüncü |
|---|---:|---:|---:|
| Proje sınaması | 134,995 | 100,488 | 63,259 |
| Dosya sınaması | 130,043 | 91,858 | 53,658 |
| Tek proje derleme | 85,670 | 37,815 | 43,887 |
| On paket derleme | ölçülmedi | 78,376 | 49,254 |

Biçimleme tabanı 34,971 ms. Üçüncü turda tek proje ikinci turdan yavaş.
İlk proje sınaması üçüncü turda 161,205 ms sürdü. Kazanç yinelenen
işlemlerde. İkinci turda keşif aracı ve proje, üçüncü turda sınama
programı için son bağlama saklandı. Paket adı taraması onlu zincirde
10 süreçten 1'e düştü. LLVM her defasında yeniden üretilir. Bayraklar,
araç yolları ve dosya bilgileri, çalışma zamanı nesnesi, IR ve çıktı
özeti kontrol edilir. Bozuk kayıt kullanılamadı. Derlemenin ve
sınamaların yalnız güvenilen çalışma alanında çalıştırılması gerekir.

Kapanışta şablonla tekrar ölçülen en az süreler proje sınamasında
48,535 ms, tek dosya sınamasında 46,273 ms, tek proje derlemede
38,844 ms ve onlu zincirde 50,196 ms oldu. Bu sayılar makine yüküne
bağlı. İlk çağrı için aynı kazancı göstermiyor.

## Kapanış kapıları

Yalnız bu çalışma ağacı, make -j1 ve ARM64 ölçümünde tek QEMU kullanıldı.
Bağımsız kapılar için kök Makefile yanına ilgili alt mk verildi.
`make -j1 -f Makefile -f tests/drivers/mk/222-arac.mk calistir_arac222`
ile araç kapısı çalışır. Sürücü alt yapımında calistir_mmio_mock_test
üzerinden calistir_surucu_konak tarafından çağrılır. Paralel koşum eki
gereği test_secili, tam, geniş ve dayanıklılık takımları koşulmadı.

| Denetim | Ölçüm |
|---|---|
| calistir_arac222 | 12 birim testi, 5 istemci bozması, 4 sözlük bozması, kılavuz ve depo eşliği |
| calistir_lsp168 | 20.000 adım, 101 RSS örneği |
| calistir_uyg192 | ARM64 QEMU, 24 ölçüm, üç tur ve iki gerçek bozma |
| calistir_chatgpt_kopru | Kart ve 323 sınama geçti, atlama izi yok |
| calistir_belge154, calistir_belge_baglari | 390 örnek, 150 belge |
| calistir_sabotaj158 | 964 kayıt, 237 statik olarak çözülemeyen kayıt, 0 hata |
| calistir_kapi_kayit, calistir_kapi178 | 1.072 canlı satır, 1.024 kapı, 10 sınama ve 4 bozma |
| calistir_kapi_kapsam, calistir_tarif_tasinabilir | 631 çağrı kalıbı, 631 giriş, 187 dosya |
| calistir_uretilenler, lint | 65 güncel çıktı. lint için -f tests/drivers/Makefile.drivers kullanıldı |
| calistir_editor153, calistir_duzenleyici160 | VSIX yeniden üretim eşliği, kurulu istemci ve 11 Node testi |

İlk kapanışta belge envanterine iki kapsam dışı satır yazılmıştı.
Bu tablo yalnız kökteki ve belgeler altındaki Markdown dosyalarını kabul
ediyor. Dalga 222 envanteri bu nedenle yalnız başlık içeriyor. Kılavuz
kendi çalıştırma kapısında sınanıyor. Eski editör bozması iki satırla
eşleştiği için yeni yerel değişken yeniden adlandırıldı. Kök yüzey
tarayıcısı alt make içindeki aracı göremedi. KEMGU üreteci ve
karşılaştırıcı artık iki şablondan aynı derleme birimini kuruyor.
Üretilen birim de depo biçimleme ve LLVM eşliği taramasına açıkça ekleniyor.

Sabotaj envanteri yalnız kendi üreticisiyle yenilendi. Bir yeni aday ve
önceden kaymış iki lig680 satır numarası değişti. Yeni adayın iki bozması
dene_test.py içinde çalıştı. Sabotaj158 uyarısı eski geniş koşum kaydının
yokluğunu bildiriyor. Uyg192 önkoşulunda konuk üst bellek deneyi RAM
sınırından atlandı. Bu iki alanın doğrulanması bu koşumun dışında.
