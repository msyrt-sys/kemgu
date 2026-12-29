# Dalga 146 · masaüstü doğrulaması

Taban `0635fdd5`, dal `codex/dalga146`. Sonuçlar yerel QEMU koşularıdır. Bir satırın geçtiği, o hedefin çıkış kodunun sıfır olduğu anlamına gelir. Yerel prova fiziksel makinede bir ölçüm sayılmaz.

## A · Kapılar

| Kapı | Farkın nedeni | Değişiklik ve gözlem | Sonuç |
|---|---|---|---|
| `calistir_gecikme107` | Menü, iki pencere ve yeniden çizilen alan büyüdü | 1280×776 gövdenin yedi durumunu PSF ile karşılaştır, her turda 62 olayı say | Geçti, son üç turda 1.221.154, 1.190.434 ve 1.221.154 piksel |
| `calistir_gop_tam_hd` | Seri kesitler fiziksel ekranda mantıksal konumda kalıyor | 2× ölçekli gerçek başlık, araçlar, PID ve tüm PNG ile seri özeti birlikte doğrula | Geçti, 19 adım |
| `calistir_masa108` | Eski sabit bölgeler ve tema | Aynı seri eylemlerde PSF, QMP, seri ve uygulama içeriğini karşılaştır | Geçti, 1024×768 ve 1920×1080 |
| `calistir_pxe107` | Eski ilk iki pencere | Ortak 1280×800 pencere hesabı ve seri tekrar | Geçti |
| `calistir_g6_kabul_prova` | Eski seri tur tablosu | Yerel taklitte ortak modelin ürettiği turu kullan | Geçti, yalnız prova |
| `calistir_x86_masaustu_temel` | İlk terminalin sütun sayısı eski boyutta kaldı | HAZIR öncesi ilk konsolu boyutlandır, altı uygulamayı gerçek hücrelerinden doğrula | Geçti, beş tur. Serbest çerçeve 93.921 → 90.327 → 93.921 |
| `calistir_x86_masaustu_dayanim_kisa` | Açma, sürükleme, sağ yarı ve kapanış eski ölçüde | Her adımın tüm gövdesini yeni modelden hesapla | Geçti, 32 tur ve TCP kapanışları |
| `calistir_bm_x86_ekran_fare_bolum_ps2` | Eski çerçeve, çubuk, menü, kısayol seçimi ve uygulama konumları | İlk görüntünün sınırını koru, PSF ve seçili simgeyi tüm gövdede denetle | Geçti, 7 sn sınırı korundu. 12 kare, 16 terminal, dosya ve belge akışları |
| `calistir_kilavuz` | Komutlar ve belgeler eski satırlarda aranıyordu | Terminal, dosya ve belge denetimlerini güncelle | Geçti, 36 komut |
| `calistir_x86_kabul89` | Eski hücreler, menü, seçim ve resim tuvali | Üç fiziksel boyutu %100 arayüz ile sınayıp Türkçe belgeyi FAT üzerinden doğrula | Geçti, 1024×768, 1920×1080 ve 2560×1440. 1584×872 tuvalin tüm pikselleri ile ekran kipi geri dönüşü doğrulandı |
| `calistir_x86_ortak_disk` | Bölüm listesi ve yol taşındı | Sol disk sütununu ve yolu doğrula | Geçti, KEMGU %2 |
| `calistir_x86_ek89` | Dosya işlemleri, onay ve durum satırı değişti | Hedef, hata ve seçim hücrelerini karşılaştır | Geçti |
| `calistir_kilavuz137` | İlk başlık tabanda zaten (104,72) idi, renk ve seçim yineleniyordu | Ortak başlık ve seçim kullan | Geçti, iki kilit, iki düzen geçişi, F4 ve iki F7 |
| `calistir_x86_akicilik89` | Profil kodu menü dalına giriyordu. Büyük belge belleği tüketiyordu | Tekil ekleme noktasını doğrula, hareketsiz basışı sürüklemeden ayır, tamponu küçült | Geçti, 4 açılışta ortanca 130,45 ms ve en yüksek 254,53 ms. Boşta 61,043 sn ve 52/52 HLT |
| `calistir_kurulum` | ARM64 başlığı (72,68) aranıyordu | Yerel temiz klonda (104,72) başlığını denetle | Geçti, temiz klon, 42 ve 21 örnekleri, LSP, ARM64 PSCI, x86_64 S5, 79 ve 178 komut |
| `calistir_bm_x86_belge15` | Pencere denetimleri ve kılavuzun yerleşimi ayrıştı | Temel pencereyi ve iskeletli başlığı ayırt et | Geçti, 8 kaynak ve 178 komut |
| `calistir_x86_masaustu_pxe` | Üç kaynağın bölge ve çubuk beklentisi eskidi | Ortak PSF ve günlük tablosunu USB ve seri tekrarlarıyla denetle | Bekliyor |
| `calistir_kurulum_qemu` | RAMFB kılavuzundaki pencere kesitleri eskidi | Altı görüntüyü konuktan yenile ve tekrar karşılaştır | Geçti, USB, PXE ve olumsuz kurulum senaryoları |
| `calistir_arm_bosta106` | Uyanma sonrası başlık ve yazılı istem değişti | PSF ayraç çizgisini ve başlığı doğrula | Geçti, TCG ve KVM |
| `calistir_arm_girdi89` | RAMFB pencere düğmesinin odak kenarı kaydı | Klavye odağı ile fare hedefini ayrı doğrula | Geçti, 30.000 basma ve 30.000 bırakma |
| `calistir_masa135` | GOP gerileme denetimi | Dört kipte sahne ve renk bozulması | Geçti, 36 sahne ve kip başına 20 sabotaj |
| `olc_masa135` | ARM64 gerileme denetimi | Kenar ve çizim denetimleri | Geçti, RGB eşit ve C135 OK |
| `calistir_masa139` | Ortak görünümün iki mimaride denetimi | ARM64 tik, bütçe, GOP ve tek piksel değişikliği | Geçti, 144 GOP karesi ve 68 sabotaj |
| `calistir_masa141` | İptal ile kaydetme arasında giriş yarışı | İptal örtüsünün kalkmasını ve uygulamanın olay beklemesini doğrula | Bekliyor |

## B · Ölçüm yöntemi

- Görüntülerin karşılaştırmasında PSF glifleri, pencere ölçüleri, katman sırası ve renkler konuktan bağımsız olarak hesaplanır. Özet, çözünürlük ve ölçeğe bağlıdır. Örneğin ölçeklenmemiş duvarda `38fd50c1…` hâlâ gözleniyor. Bütün kiplerde tek bir özet dayatılmadı.
- HAZIR anında “Enter” ipucu ilk çizimde 32 sütunluk terminal konumunda kalıyor, sonraki çizimde doğru yere gidiyordu. İlk terminale mevcut boyutlandırma yordamı uygulandı. Denetim ilk karede kalıyor.
- 4 MiB belge çalışma zamanında “dizi buyutulemedi” paniğine yol açtı. En geniş çözünürlükte sunum belleği 2.621.440 bayttan 655.360 bayta indi. Aynı ekranın bütün pikselleri 64 satırlık şeritlerle sunuluyor. Dosya ve satır sayısı değişmedi.
- 107'deki eski 360.000 piksel sınırının içindeki iki açma/kapama alanı ve menü payı ayrıldı. Eski zorunlu alan 2 × (288 × 168 + 144 × 192), yeni alan ortak pencere sınırlarından ve 200 × 318 menüden hesaplanıyor. Fazladan çizim için 207.936 piksel kalıyor. Ham piksel sayısı raporlanıyor. Geçiş ve olay başına çağrı sınırları aynı.
- Kısa kapılar dışında da eski renk, konum ve özetler tarandı. 104, 105, 109, 111, 115 ve telefonun ilk başlık ve tuş ölçerleri ortak yerleşime bağlandı. Tarihî RAMFB görünümünün renkleri ile iskeletli masaüstünün renkleri ayrı tutuldu.
- Varsayılan ORNEK89 değeri 4. Bu kısa koşu en az 20 örneğe bağlı 200 ms p95 koşulunu sınamaz.

- 2560×1440 dosya penceresinde tek satır seçmek tüm pencereyi yeniden çizdiriyordu. İki basış arasındaki 40 tik sınırını koruyarak odaktaki basit seçimler için mevcut hücre farkı yordamı kullanıldı. Çift tıklamada dört gerçek PS/2 raporunun 16 baytı tüketilmeli, düğme bitleri sırayla 1, 0, 1, 0 olmalı ve halka taşmamalı.

- 2560×1440 çözünürlükte imlecin 7×7 piksellik artısı resmin üstünde kalıyordu. İmleç (64,640) noktasına taşındı. Resim karşılaştırmasına maske eklenmedi.
- Geçici ölçüm sürümünde ikinci resmin çift tıklaması 101 tik arayla işlendi. Kapanan pencerenin dizide kalan yuvası bir sonraki tıklamada yer değiştiriyordu. Hasar hesabı önceki ve yeni açık pencere sıralarını karşılaştırıyor. Açılan veya kapanan pencerenin kapladığı alan hâlâ çiziliyor. Düzeltmeden sonra geçici ölçümde bir klasör ve altı resim için sırasıyla 3, 6, 3, 5, 2, 3 ve 7 tik ölçüldü. Bu ölçümün ek seri satırları normal çıkış metnine uymadığı için tanı koşusu kabul sonucu sayılmadı. Değiştirilmemiş seri çıkışı isteyen asıl kabul kapısı üç kipte geçti.

### Sabotaj

Konakta aşağıdaki komut 51 bozulmayı yakaladı. Hücre kullanan kapılar için aynı PSF okuyucusu, saklanmış gerçek 1280×800 Terminal 1 karesi ve sekiz ayrı konum kaymasıyla sınandı. Bu, her kapı için yeniden sanal makine açan bir bozuk konuk deneyi değildir. Diğer kontroller arasında tüm GOP adımlarında tek piksel, seri tur özetleri, iki çözünürlükte ilk kare, CPU glifi, geçersiz yüzde, eski RAMFB kılavuzu ve pencere içeriği var. Önce sağlıklı örnek denetlenir.

```sh
python3 -B tools/kapi/konak.py konak tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex tools/g6 tools/yuk -- tests/qemu/sabotaj146.py
```

## C · Kapsam ve kapanış

Paralel koşum eki uygulandı. Seçici `0635fdd5` tabanı için tam takımı seçtiğinden bölüm sonlarında yalnız ilgili kapılar çalıştırıldı. Tam takım, geniş sürücü ve dayanıklılık takımları entegrasyona bırakıldı. En fazla iki yerel QEMU kullanıldı. Uzak makineye, AMT'ye ve fiziksel diske erişilmedi. Derleyici kaynağı değişmedi. Derleyici kusuru saptanmadı.
