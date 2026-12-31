# Dalga 233 · H7 süre ölçümü
Ağırlığı en yüksek 30 kapının 28’i geçti. Disk ve konak sürücü kapıları hata verdi. Dört evrenin tahminleri ve çıkış kodları [ölçüm tablosunda](codex233_evre.tsv).
İki işçide 87 koşuluk kanal kapısının en kısa süresi 26,243 saniyeden 14,418 saniyeye indi.
ARM sıcak bağlama deneyi 8 yerine 4 komut, on seri istem deneyi 90 yerine 20 okuma kullandı.
Tam takım çalıştırılmadı. Bu sonuçlardan tüm takımın hızlanma oranı çıkarılamaz.

## Eşli ölçümler

| İş | Önce | Sonra | Korunan sonuç |
|---|---:|---:|---|
| ARM LLVM sıcak tekrar, CPU 19 | 0,819 sn | 0,237 sn | Aynı seçeneklerle beş ELF'in SHA-256 özeti eşit |
| 10 seri istem, CPU 19 | 0,817 sn | 0,766 sn | Her istemde tam çıktı ve son satır |
| `calistir_bellek_bitti`, bir ve iki işçi | 26,243 sn | 14,418 sn | İki çalıştırıcı, 16 kanal komutu, toplam 87 koşu |
| 640×480, 12 kabuk karesi, CPU 18 | 0,0855 sn | 0,0446 sn | RGB özeti aynı |
| 1024×768, 12 kare | 0,1847 sn | 0,0919 sn | RGB özeti aynı |
| 1280×800, 12 kare | 0,1828 sn | 0,1147 sn | RGB özeti aynı |

Paylaşımlı makinede duvar sürelerinin en küçüğünü kullandım. Komut ve okuma sayıları zamanlayıcı yükünden daha az etkilenir. %3 altı süre farkını kazanç saymadım. Kanal satırı tüm kapıyı, diğerleri ilgili işi ölçer. İlk iki satır ve son sürümün piksel ölçümü için tek komut yeterli.

```bash
/home/msyrt/sinirli.sh taskset -c 19 python3 -B tests/takim233/kiyas.py
```

Kanal deneyi için aynı işlemci çifti üzerinde sırayla `make -j1 calistir_bellek_bitti` ve `make -j2 calistir_bellek_bitti` çalıştırılır. İlk turda CPU 16,17, sonraki ikisinde 18,19 kullanıldı. Tek işçi 26,480, 26,598 ve 26,243 sn, iki işçi 14,564, 14,650 ve 14,418 sn. İki çalışma zamanının sekiz sınaması kendi içlerinde sıralı kaldı. Engellenmesi gereken gönderme için üç saniye ve 124 çıkış kodu değişmedi.

## Ölçüm yöntemi

Taban `h0/k119-onar` (699d706f7). Görev dosyasının commit'i d9dddc847. `test/olcum/agirlik182.tsv` dördüncü sütuna göre azalan sırada okunur. Eşitlikte dosya sırası korunur. Ağırlık eski bir makine ölçümüdür. Tekil kapı süresiyle farkı hızlanma olarak yorumlanmamalı. İşlemci ve bellek ağırlıklarını bu tek makineye göre yeniden yazmadım.

```bash
export KEMGU_208_IS=1 SUREC_TUR_ISCISI=1
ad=calistir_bm_x86_kabuk
/home/msyrt/sinirli.sh taskset -c 12,13 python3 -B tools/kosucu/evre233.py "$ad" make -j1 "$ad"
```

Örnekleyici Linux süreç ağacına yaklaşık 40 ms arayla bakar. Her aralığı yalnız bir kez yazar. Öncelik sırası aşağıdadır.

1. Derleyici, assembler veya bağlayıcı görünürse derleme.
2. Dosyaya yönlendirilmiş bir UART'ın ilk baytı gelene kadar açılış. Standart çıktının `build/` içindeki düzenli bir dosyaya yönlendirildiği durum da izlenebilir.
3. `sleep` görülürse veya ağaç ve CPU sayaçları değişmemişse bekleme.
4. Diğer aralıklarda denetim. Bu sütunda kâhinle birlikte konuk işi, imaj hazırlığı ve örnekleme gideri de olabilir.

Bu yöntem işlemci zamanı ya da konuk içi kesin evre sınırları vermez. Kısa işlemler örnekler arasına sığabilir. PTY ve yönlendirilmemiş seri çıktıda açılış ayrılamaz. Sıfır, o evrenin örneklenmediği anlamına gelebilir. İlk kayıt grubunda yalnız dosya tipi UART izlendi. İşlem sayacı sarmalayıcıları da görebildiği için konuk sayısını sonuç ölçütü olarak kullanmadım. Sütunlar saniye cinsinden, üç basamağa yuvarlandı. Çıkış 2, make'in hata verdiğini gösterir.

`calistir_masa139` ve `surum143_prova` için `-f Makefile -f tests/drivers/Makefile.drivers` kullanıldı. Önceden başarıyla kurulan ortak ARM önkoşulu uygun kapılarda `D84_ARM_HAZIR=1` ile yeniden kullanıldı. Ana denemeler `-j1` ile, sınırlı işlemci kümelerinde yürütüldü. Eşli ölçümlerin dışındaki kapılarda farklı yükler ve farklı önbellek durumları vardır.

## Uygulama ve bozma denetimleri

- **ARM üretimi.** Aynı deneyin geçici deposunda ham ve süzülmüş LLVM dosyaları ile C nesneleri paylaşılır. Araç, kaynak, bağımlılık, süzgeç, seçenek ve C ön işlem çıktısı anahtara dahildir. Kilit ve damga yarım ya da bozuk ürünü engeller. Objcopy yalnız özel kopyaya yazar. Dış assembler girdisinde C paylaşımı kapalıdır. Farklı kaynak, başlık, bayrak, bozuk damga ve iki eşzamanlı üretici sınandı.
- **Soğuk maliyet.** İlk derlemede iki ek ön işlem çağrısı var. Eski seçeneklerle ilk deneme 92,142 → 99,337 sn, sıcak tekrar 0,751 → 0,495 sn. Soğuk kazanç iddiası yok. Son seçeneklerle eşli kıyasta tek soğuk kurulum 78,524 sn. İki sıcak kol aynı clang nesne deposunu kullanıyor. Sıcak kazanç tüm ARM kapısına yayılmamalı. EFI COFF nesnesinin beşinci baytı değiştiği için o paylaşım denenip bırakıldı.
- **Seri bildirim.** Bölünmüş istemin tamamı beklenir. Ayrı eş hatası seri dosyasını değiştirmediğinden o yolda yoklama sürer. Erken süreç çıkışı ve eş hatası korunur. Kıyas, gerçek komut denetleyicisine 75 ms gecikmeli on yanıt verir.
- **Ekran.** Kabuk kâhini renkleri 32 bitlik dizide tutar. Yerel bayt sırasındaki kanal indisleriyle karşılaştırır. Üç kanal, yüksek bayt, toplam hata sayısı ve ilk farklı konum sınanır. Ters bayt sırası bozması renk sınamasını düşürür.
- **İşçiler.** Kanal kapısının 2 CPU payı, 1.024 MiB iş payı ve uzun metin için 1.100 MiB ek payı var. Konak yedeği 2.048 MiB. Uzun metinle kanal adımları örtüşmüyor. Make tek iş, CPU kotası tek çekirdek veya kullanılabilir bellek 4.172 MiB altında ise seri çalışır. Güç kesmede açık işçi sayısı ve CPU bağı, üç işçilik üst sınırın altında ayrıca uygulanır.
- **D-1703.** Yapay grafikte iki kök havuzu tam doldurur. İki düzey alt make çağrısı üst payı devralır. FIFO buluşması, yaprakların aynı anda çalışmasını ve iki payın kayıtlarını kanıtlar. Düz ve ağırlıklı havuzda başarı, yaprak çıkışı 17 ve kalıtımın kaldırıldığı kilitlenme denendi. İki saniyelik sınır yalnız bozma deneyinde kullanıldı. Normal deneylerde paylar boşaldı. Üretim koşucusunun kalıtım kuralı değişmedi.

## Denenen 30 kapı

Tablodaki 28 kapı en az bir tam tekil denemede geçti. İkisi hata verdi. Tabloda düzeltme ya da kaynak ayarı gereken yerde tamamlanan yeni deneme, diğerlerinde ilk ölçüm kullanıldı. Disk için ilk eksiksiz hata ölçümü seçildi. Konak ve ARM sürücü şemsiyelerinde bağımsız alt hedeflerin de rapora girmesi için `make -k` kullanıldı. İlk hata anını toplam süre saymadım.

- **Disk.** [C233-009](codex233_yamalar/C233-009.md) için son turda 20 kesme noktasının üçünde fsck geçti. Diğer 17'sinde yazma 18–22 işlemde tamamlandı. Hedefler 32–80 aralığındaydı. Tamamlanan yazıyı kesilmiş kabul etmedim. Ayna ayrışması ek adımı ve büyük disk sınaması çalışmadı.
- **Sürücü konak.** Hız185 yanlış işlem sayısı, Hedef131 eski C imzası, Hedef131 kanıtı eksik IR gövdesi, Hız195 etkisiz bozma, Lig198 eksik işlevler, Belge220 eski sayı, Lig680 beklenen çıktı adedi nedeniyle kırmızı. Ayrıntılar [C233-002](codex233_yamalar/C233-002.md), [003](codex233_yamalar/C233-003.md), [004](codex233_yamalar/C233-004.md), [005](codex233_yamalar/C233-005.md), [006](codex233_yamalar/C233-006.md) ve [007](codex233_yamalar/C233-007.md) içinde. Hedef131 eşlik kopyası derlendikten sonra ASan raporu verdi.
- **Bellek.** [C233-001](codex233_yamalar/C233-001.md) için eksik bağımlılığı sınama bölümüne ekledim. Hata veren 4,408 sn'yi karşılaştırma dışında bıraktım. İlk başarılı temel 31,030 sn. Ölçüm yükü daha düşük tekrarlar eşli tabloda.
- **ARM.** [C233-008](codex233_yamalar/C233-008.md) sonrasında 2.599 bayt kaynak ve 65.536 bayt IR kapasitesiyle Dalga 56'nın 123 örneği geçti. Eşzamanlılık deneyinde iki işlemciye sabitlenen dört vCPU 180 sn sınırına takıldı. Dört işlemciye sabitlenen tekrarda kilit ve semafor 400.000, bariyer 100.000. ARM sürücü sunucusunun etkin alanı ilk turda bir örnekte 16 bayt oynadı, sonraki ölçümde sabit kaldı.
- **Diğer sonuçlar.** Belge15'te sekiz kaynak ve 178 komut, Masa139'da 144 kare ve tek piksel bozması geçti. ASan özeti 144 başarılı, 0 hata, 52 atlanan, 4 bilinen istisna, 2 sızıntı muafiyeti. Kurulumdaki iki sudo komutu ve gerçek USB adımı atlandı. Kabuk kapısı önce 125,123, sonra 66,841 sn sürdü. Derleme evresi de 40,552 sn'den sıfıra indiğinden farkı ekran değişikliğine mal etmedim.

## Ek havuz

İlk otuzlu taramadaki en uzun üç süreyi yeniden ölçtüm. Süreler saniye cinsinden. Bunlar kısa takım kapısının parçası değil.

| Hedef | İlk tur | İkinci tur | Üçüncü tur |
|---|---:|---:|---:|
| Disk | 1.161,283 hata | 232,273 hata | 234,819 hata |
| Temiz kurulum | 903,172 geçti | 830,890 geçti | 835,120 geçti |
| ARM sürücü | 547,248 geçti | 430,283 hata | 438,674 geçti |

- Diskin ilk ve son turu aynı üç kesmeyi doğruladı. Kazanç, artık gerçekleşemeyecek bir kesmeyi beklememekten geliyor. İkinci turda üçüncü kesme noktasına ulaşılınca yazı zaten bitmişti. Hiçbir hata başarılı ölçüme çevrilmedi.
- Kurulumun 851,680 / 778,200 / 786,102 saniyesi derlemeydi. Her denemede boş HOME, temiz yerel klon ve yeniden tohum kurulumu kullanıldı. Önceden derlenmiş ürün taşımak ilk kurulumu sınama amacını bozardı. Süre farkını kod kazancı olarak saymadım.
- ARM sürücü geçişlerinde derleme 330,310 ve 212,868 sn. Önbellek ve makine yükü değişti. İkinci turda tek konuk kilidi yüzünden Dizin212 QMP bağlantısında süre doldu. Üçüncü turda diğer konuklu işler sona erdikten sonra iki yuva kullandım. Dizin212 ve Aktarım213 geçti. Bu tekrarlar için hızlanma iddiası yok.

## Kalanlar ve sınırlar

İlk disk ölçümünde üç konuk aynı anda çalıştı. Bu, iki konuk sınırını aştı. O koşuyu durdurdum. Sonraki üç disk turunda güç kesme havuzunu bir işçiye sınırladım. İlk sürücü şemsiyelerinde süreç örnekleyicisi de ikiden yüksek değerler gösterdi. Kilitli tekrarda bile yardımcı süreçler ile konukları tek başına bu sayıdan ayırmak mümkün olmadı. [C233-010](codex233_yamalar/C233-010.md) iş dağıtımında kalan sorunu anlatıyor.

Kapanış kapısında otuz sınama var. Evre tablosunda eksik veya yinelenen satır ile yanlış toplam, bozuk kaynak kopyalarında ise on iki farklı değişiklik reddediliyor. İki yapay kilitlenme gerçek konuk kullanmıyor. İşleyiş ve diğer kapı sonuçları [ilerleme kaydında](../../otomasyon/chatgpt/codex233_ilerleme.md). Uzun kıyasları hiçbir takım tarifine bağlamadım.
