# Dalga 111 bulguları

[1.0 hedefleri](../../belgeler/KEMGU_1.0_Hedefi.md) H4'ü bellek, H5'i KEMGU-OS ve H6'yı masaüstü için kullanıyor. H7 fiziksel ARM64 kartı gerektiriyor. A, H4–H6 ölçümlerinin güvenilirliğini sınar. B, H4'e, C, H5'e, E ise H4–H6'ya kanıt sağlar. QEMU sonuçları fiziksel donanım kabulü sayılmaz.

## A · Olay kaybı ile konak bekleyişini ayırma

QMP `query-cpus-fast` ile bulunan iş parçacıklarının Linux kullanıcı ve sistem sürelerinin en büyüğü örneklendi. Bu, konuğa ayrılmış işlemci süresinin göstergesidir. Emekli komut sayısı veya birebir konuk saati değildir. Birlikte çalışan vCPU'ların süreleri toplanmadı. UART dosyasının büyümesi, PID ve görev kesme sayacı da koşula göre izlenir. Süreç çıkışı ve özgün çıktı kontrolleri korunur. Linux sayacı okunamıyorsa monoton saat kullanılır.

Bir örnekte SMP açılışı 16,488 konak saniyesi aldı, en yoğun vCPU yalnız 5,19 saniye çalıştı. GOP adım 2'de 5,112 konak saniyesi ve 4,16 vCPU saniyesi sonunda kayıt doğru adıma ulaştı. Başarısız eski koşuların ham olay kayıtları elde bulunmadığından bu sonuçlar geçmişteki her kırmızının nedenini kesinleştirmez.

İzlenen kısa beklemelerde ilerleme bütçesi yenilenebilir. vCPU ve çıktı birlikte durunca en geç 15 saniye, sahte ilerleme sürse de en geç 55 saniye sonra hata verilir. Bu sınır tek bekleme içindir. QMP çağrısının kendisi veya tüm kapının süresi için garanti vermez. Süresi deneyin parçası olan boşta gözlemler aynı kaldı.

### Bekleme payı

Aşağıdaki değerler ilk koşudaki tek beklemelerin en uzun konak süresidir. Sabit sınırın bu süreye oranını aşağı yuvarlamadan iki ondalıkla gösterdim. Paylaşımlı makineyi boşaltma imkânı olmadığı için bunlar yüksüz ölçüm sayılmaz. Ölçülmemiş kapılara tahmini süre atamadım. Kaynak başına sabitler ve onları çağırabilen kapı kümeleri için `python3 -B tools/kapi/sure_envanteri.py --ozet` komutu kullanılabilir. AST taraması sabit sayıları bulur. Hesaplanan süreler, kabuk betikleri ve fiilen hangi dalın çalıştığı bu taramadan çıkarılamaz.

| Kapı | Koşul | Önceki sınır (sn) | Gözlenen (sn) | Pay |
|---|---|---:|---:|---:|
| `calistir_bm_x86_klavye16` | Seri satır | 15 | 4,647 | 3,23 |
| `calistir_bm_x86_klavye16` | Taşma sayımı | 30 | 10,528 | 2,85 |
| `calistir_bm_x86_cok_surec_hesap` | Kabuk açılışı | 45 | 12,313 | 3,65 |
| `calistir_bm_x86_cok_surec_hesap` | Komut sonucu | 15 | 4,588 | 3,27 |
| `calistir_x86_erken_gop` | İstisna adımı | 20 | 6,858 | 2,92 |
| `calistir_x86_erken_gop` | Normal açılış kaydı | 20 | 4,330 | 4,62 |
| `calistir_x86_erken_gop` | Kabuk açılışı | 45 | 10,877 | 4,14 |
| `calistir_bm_x86_ps2_irq` | UEFI çıktısı | 59,93 | 9,344 | 6,41 |
| `calistir_bm_x86_disk` | Kabuk açılışı | 45 | 15,286 | 2,94 |
| `calistir_bm_x86_disk` | İlk günlük başlığı | 15 | 8,537 | 1,76 |
| `calistir_bm_x86_disk` | Yazma sayacı | 15 | 7,620 | 1,97 |
| `calistir_bm_x86_ekran_fare_bolum_ps2` | Kabuk açılışı | 45 | 14,608 | 3,08 |
| `calistir_bm_x86_smp_surec_hesap` | Kabuk açılışı | 45 | 16,488 | 2,73 |
| `calistir_bm_x86_smp_surec_hesap` | Komut sonucu | 15 | 4,600 | 3,26 |
| `calistir_bm_x86_smp_surec_hesap` | 100 çocuğun toplanması | 90 | 13,899 | 6,48 |
| `calistir_bm_x86_es101` | 100.000 işin ömür deneyi | 90 | 15,600 | 5,77 |

PS/2 ve ekran için 10 saniyelik gözetim sınırında 8,023 ve 8,098 saniye görülmesi beklenen sekiz saniyelik boşta gözlemden kaynaklandı. Bu iki deneyde gözlem süresi korunur. Diskte güç kesme kararı yazma sayacına, açılışta başarı özgün UART içeriğine bağlıdır.

### Bozma denetimi

Dalga 101'de ARM64 kanal maskesi kaldırılınca ilk denemede 200.000 iş kayıpsız bitti. Zamanlayıcının araya girmesine bağlı bu deneyde, yalnız geçici konukta yazma anındaki kesme bayrağı da okunuyor. Aynı ölçüm koduyla sağlam iki kanal yolu iki mimaride hatasız çalıştı. Maskeyi atlayan sürümler `PANIK: kanal yazarken kesme acik` verdi. Sıra ve veri kaybı kontrolleri de çalışıyor.

| Kapı son eki | Geçici bozma | Sonuç |
|---|---|---|
| klavye16 | Pause dizisi, kilit ışıkları, taşma sayacı, Ctrl+C sırasında panik | Dördü de reddedildi |
| cok_surec_hesap | Yanlış hesap sonucu | Beklenen seri çıktı tutmadı |
| erken_gop | İstisna rengini değiştirme | İlk farklı satır 0 |
| ps2_irq | IRQ1 sayacını dört değere sarma | Tuşun tüketildiği doğrulanamadı |
| disk | ESP izni, FAT aynası, LFN, disk kimliği, RTC, çoklu USB, boşaltma ve LRU | Sekizi de reddedildi |
| ekran_fare_bolum_ps2 | 0x203040 yerine 0x203041 | Piksel denetimi 55 saniyede durdu |
| smp_surec_hesap | Geçersiz işlemci numarası | SMP doğrulaması reddetti |
| es101 | Sıra, maskeleme, yığın ve diğer dalga 101 bozmaları | İki mimaride 14 olumsuz ve 4 olumlu örnek geçti |

Çoklu USB'de Dalga 12'nin ikinci aygıta baş ve çevrim yerine sabit 0 ve doğru veren bozması, ilk denemede iki dosyanın da okunmasına izin verdi. Artık xHCI komutunu sürmeden hemen önce ortak halkanın başı ve çevrimi, devralan tüketicinin konumuyla karşılaştırılıyor. Eski bozma bu noktada hata veriyor. Sağlam imaj hem aygıt kimliğini hem iki dosyanın bağımsız okunmasını geçti.

[Bekleme envanteri](codex111_sureler.tsv) önce kaynak ve kapı kümelerini, sonunda ölçüm alınabilen çağrıları gösterir. `--ornek KAPI=TSV` seçeneği kaynak, satır, olay adı, sınır ve konak süresi sütunlarını alır. 50 ms üstündeki beklemeler kaydedildi. Satır numaraları ölçüm sırasındaki sürüme aittir. Yalnızca gözetim süresi olan boşta gözlemlerin payı, uzatılması gereken iş süresini göstermez. es101 kendi iş süresini raporlar. Ortak bekleme dökümü oluşmayan bu kapının ömür ölçümü yukarıdaki tabloda yer alır.

## B · Aynı süreçte 1.000 iş

İki uçta QMP ile çekirdek tepesini (`kem_bump`) ve boş çerçeveyi okudum. Geçici ELF yalnızca iş numarasını seri hatta bildirir. Konuk durdurulduğunda test aracı CR3 veya TTBR0 ile kullanıcı adreslerini çevirir. ELF'in `kem_bump` değerini ve genel bölgenin bloklarında kullanılan baytların toplamını okur. ELF'in çerçeve havuzu sabitken de süreç içindeki büyüme böyle görülebiliyor. Her ELF'in çıkışından sonra boş çerçeve sayısı geri dönmeli. Seri kabukta ayrı kullanıcı ELF'i yok.

Eski uygulama kaynakları `5c0e258e` sürümünden alındı. İki tarafta aynı geçici ölçer ve aynı çekirdek kullanıldı. İlk durak giriş tamponunu hazırlar. Uygulamalarda 256 iş, ARM64 kabuğunda 256 satır ve x86_64 kabuğunda 1.024 satır ısınmanın ardından ölçüm başlar. Sayılar 1.000 işteki toplam artıştır. Çerçevede pozitif sayı ilave kullanılan sayfaları gösterir. Bölge sütununun 1.000'e bölümü iş başına bayt eğimidir.

| İş | Önce çekirdek x86 / ARM (B) | Önce çerçeve x86 / ARM | Önce ELF tepesi (B) | Önce bölge (B/iş) | Sonra iki mimaride çekirdek / çerçeve / ELF / bölge |
|---|---:|---:|---:|---:|---:|
| Masaüstü terminalinde yaz ve sil | 0 / 0 | 0 / 0 | 0 | 0 | 0 / 0 / 0 / 0 |
| Tarayıcıda HTML sayfasını bırak ve aç | 0 / 0 | 0 / 71 | 262336 | 288,032 | 0 / 0 / 0 / 0 |
| nc tuşu | 0 / 0 | 0 / 3 | 0 | 16 | 0 / 0 / 0 / 0 |
| SSH karakteri ve VT satır çizimi | 0 / 0 | 0 / 109 | 459088 | 447,800 | 0 / 0 / 0 / 0 |
| Düzenleyicide ekleme veya silme, yeniden çizim | 0 / 0 | 0 / 86 | 327920 | 352,040 | 0 / 0 / 0 / 0 |
| Kabukta `echo a` | 0 / 0 | 0 / 0 | — | — | 0 / 0 / — / — |

- Tarayıcı, masaüstü ELF'inde çalışır. Boş sayfanın dizi alanları pencere ömrü boyunca saklanır. Her turda aynı HTML açılır ve başlık denetlenir.
- nc için hazır tuş verilir. SSH'da VT gerçek ekran hücrelerine yazar. UTF-8 skalerini paketleyen yardımcı ve yeniden kullanılan satır tamponu geçici metinleri kaldırır. Uygulamanın terminal eki `test/kullanici/ssh_terminal.kem.in` üzerinden seçilir. Ortak çalışma zamanı kaynağı değişmedi.
- Düzenleyicide olay girdisi geçici ELF'e verilir. 128 geçmiş yuvasında tek skaler için ayrılmış kısa diziler döngüsel kullanılır. Durum satırı çizim tamponunda oluşturulur. Yapıştırma ve toplu değiştirme ayrı yollar olarak kaldı.
- İlk x86 kabuk ölçümünde 100 ısınma satırından sonra tepe 196.752 bayt yükseldi. 512 KiB tahliye eşiği ilk defa ölçüm penceresinde aşılıyordu. İlk tahliye devrini kapsayan ısınma ile aynı kabukta artış kayboldu. Kabuğun tahliye ayarı değişmedi.
- Ayrı bir `--tahliye` denemesinde düzenleyicinin genel bölge farkı sıfıra indi, ELF tepesi yine 327.920 bayt arttı. Diğer üç artış da sürdü. Bu gözlem tek başına bir derleyici kusuru göstermedi. Uygulamalara yeni tahliye bayrağı eklenmedi.

Kısa deney nc, SSH, düzenleyici ve kabuğu örnekler. Uzun deney altı yolu da çalıştırır. Kapı, çerçeve ve uygulama farklarında sıfır ister. Çekirdek tepesi için `hizmet111` gibi 128 KiB üst sınır kullanır. Bu örnekler tüm ağ protokolünü, her web içeriğini veya tüm düzenleme işlemlerini kapsamaz.

## C · G244 ve G246

| Makine | Önce, bir kalıcı bağlantı açık | Sonra | Yakalanan TCP kesiti | RST |
|---|---|---|---:|---:|
| x86_64 | 32. kısa istekte bağlantı sıfırlandı | 500 kısa ve aynı kalıcıda iki yanıt | 7.007 | 0 |
| ARM64 | 500 kısa ve aynı kalıcıda iki yanıt | 500 kısa ve aynı kalıcıda iki yanıt | 7.812 | 0 |

Sonuçlar iki alt deneyin aynı sanal makinede çalıştığı son uzun kapıya aittir. x86'daki 32 yuva doluysa yalnız sahipsiz ve iki yönde kapanmış bağlar taranır. Okunmamış veri, gönderilecek veri, uçuşta veri veya gönderilmeyi bekleyen ACK varsa bağ korunur. Uygun bağlar arasından dört saniyelik vadesi ilk dolacak olanın yuvası yeniden kullanılır. Normal durumda süre korunur. ARM64'te sorun üremedi. Kâhin yanıtları bayt düzeyinde, açılış ve kapanışları paket kaydında denetler. Bu deney gecikmiş paketlerin her olası sıralamasını kapsamaz.

Seri istemde Ctrl+C satırı temizler. Açıkça beklenen arka plan işinde yalnız bekleme iptal edilir. Her ikisinde sonuç 130'dur. Kâhin aynı PID'yi süreç listesinde bulur, sonlandırır ve toplar. ARM64 ön plan ELF kesmesinin 143 kuralı bir ve dört vCPU'da ayrıca doğrulandı.

## E · Dört vCPU ve birlikte çalışma

Her turda ikinci terminal açılır, betik çalışır, yerel HTTP sunucusuna bir GET gider ve terminal kapatılır. Betik çıktısı, dosya boyu, istek yolu ve kapanıştan sonra FAT içindeki dosya doğrulanır. QMP'de dört vCPU aranır. Ölçer tam bir kullanıcı sürecini, açık soketleri, standart üç akış dışındaki tanıtıcıları, boş çerçeveleri ve iki canlı yığın boyunu denetler. Çerçeve ve tanıtıcılar her turda, altı sayaç birlikte başlangıç ve bitişte karşılaştırılır. x86 kurulu imajında sık tahliye yalnız ölçüm konuğunun kabuğunda etkinleştirilir.

| Mimari ve oturum | Ölçüm (sn) | Tur | Süreç / soket / tanıtıcı | Boş çerçeve | Çekirdek (B) | Kullanıcı (B) |
|---|---:|---:|---:|---:|---:|---:|
| ARM64 | 1800,5 | 55 | 1 / 0 / 0 | 2673 | 3514512 | 2117248 |
| x86_64 kurulu | 1800,5 | 46 | 1 / 0 / 0 | 37035 | 3579168 | 3427968 |

Tablodaki değerler hem ısınma sonrası başlangıç hem de son ölçümdür. x86_64'te yalnız sürecin bekliyor olması, çekirdekte bir geçici ayırmanın sürmediğini garanti etmiyor. Bu nedenle son ölçer BSP'nin HLT durumunu da arar. Kurulu imajda son 46 örnekte çekirdek canlı baytı değişmedi. Bu koşuda genel bölge 1.306.896, kabuk tur bölgesi 122.456 bayttı.

### C111-001 · x86_64 kabuğundan ön planda açılan masaüstünde kalıcı fark

`--tahliye` açıkken bir komut bitmeden art arda betik ve indirme çalıştırıldığında kullanıcı belleği ve çerçeveler geri geldi. Çekirdek canlı baytları 1.800,3 saniyede 3.644.928'den 3.775.968'e çıktı. İlk ve son kullanıcı belleği 3.427.968 bayt, boş çerçeve 37.035 idi. Sonuç kırmızı. Yeniden üretmek için depo kökünde aşağıdaki komut kullanılır.

```sh
PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex \
  ~/sinirli.sh python3 -B -u tests/qemu/oturum111.py x86_64 --on-plan
```

Konukta gereken betik tek satırdır. `/ev/bin/a.ks` dosyası `echo oturum105` içerir. Kabukta `baslat /ev/masaustu.elf oturum` ile başlayan komut, 30 dakika boyunca açık kalır. İkinci terminalde `calistir /ev/bin/a.ks` ve yerel sunucuya `indir.elf` komutları tekrarlanır. İlk koşuda iki ısınma turu vardı. Son ölçer en çok beş turda ardışık iki eşit örnek arar.

Aynı ön plan yolunda her çevrimde tahliye isteyen kısa tanıda genel bölge 1.312.208 baytta sabit kaldı. Kabuk tur bölgesi altı indirmede 127.688'den 146.168 bayta çıktı. Bu gözlem tek başına derleyici kusuru veya komut bittikten sonra süren bir sızıntı kanıtlamıyor. Kaynaklar değiştirilmeden inceleme için açık bırakıldı. Kurulu masaüstü ana kabuk döngüsünden başlatılıyor. Bu iki açılış biçiminin sonuçları ayrı tutuldu.

## 1.0 sonrası

Bu çalışmada 1.0 hedefleri dışına çıkan yeni bir özellik eklenmedi.
