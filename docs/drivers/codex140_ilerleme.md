| Program ve bir iş | Mimari | Bugün · kullanıcı | Bugün · çerçeve | Bugün · çekirdek | Tahliye · kullanıcı | Tahliye · çerçeve | Tahliye · çekirdek |
|---|---|---:|---:|---:|---:|---:|---:|
| Masaüstü · fare hareketi ve hasar hesabı | ikisi | 0 | 0 | 0 | 0 | 0 | 0 |
| Düzenleyici · bir ekleme veya silme | ikisi | 0 | 0 | 0 | 0 | 0 | 0 |
| Terminal · ekle ve sil | ikisi | 0 | 0 | 0 | 0 | 0 | 0 |
| Dosyalar · bir dizin yenilemesi | ARM64 | 258,56 / 25.041 | 255,81 / 3.910 | 0 | 258,56 / 25.041 | 255,81 / 4.655 | 0 |
| Dosyalar · bir dizin yenilemesi | x86_64 | 258,56 / 25.041 | 0 | 0 | 258,56 / 25.041 | 0 | 0 |
| İzleyici · PID listesiyle yeniden çizim | ikisi | 0 | 0 | 0 | 0 | 0 | 0 |
| Tarayıcı · HTML sayfasını bırak ve aç | ikisi | 0 | 0 | 0 | 0 | 0 | 0 |
| nc · bir tuşu bayta çevirme | ikisi | 0 | 0 | 0 | 0 | 0 | 0 |
| ssh -L · bir baytlık kanal iletisi | ARM64 | 0 | 0 | 0 | 89,43 / 29.811 | 95,33 / 1.564 | 0 |
| ssh -L · bir baytlık kanal iletisi | x86_64 | 0 | 0 | 0 | 89,43 / 29.811 | 0 | 0 |
| ssh -L · SSH kanalı, istemci konakta | ARM64 | 0 | 0 | −11,93 / 44.152 | −125,21 / 222.986 | 0 | 0 |
| ssh -L · gerçek bağlantıda gidiş dönüş | x86_64 | 0 | 0 | 0 | −125,21 / 222.986 | 0 | 0 |
| Sunucu · tam HTTP yanıtı | ARM64 | 77,51 / 208.676 | 27,93 / 41.891 | 0 | 77,51 / 208.676 | 27,93 / 41.891 | 0 |
| Sunucu · tam HTTP yanıtı | x86_64 | 77,51 / 208.676 | 0 | 0 | 77,51 / 208.676 | 0 | 0 |

# Dalga 140 · Bellek ölçümleri

Her hücrede **eğim (bayt/iş) / doğrudan en büyük mutlak sapma (bayt)** var. Tek sıfır ikisinin de sıfır olduğunu gösterir. “İkisi” ARM64 ve x86_64 için ayrı ayrı aynı sonucu ifade eder. Sunucu bugün zaten tahliyeli olduğu için iki sütun aynı deneydir. Isınma kimliği doğrulanmış SSH için 1.256, diğer satırlarda 256 iş. Ardından 100 iş arayla iki uç dahil 11 örnek. [656 ham örnek](codex140_ornek.tsv) 56 ayrı diziyi içeriyor. [Bulgular ve kararlar](codex140_bulgular.md) ile [adres incelemesi](codex140_adres.md) ayrı dosyalarda.

## A1 · Ölçüm yöntemi

- Ölçer geçici ELF'leri ve diskleri yalnız `build/` altında oluşturdu. Çekirdek ve kullanıcı adres uzaylarını aynı QMP duruşunda okudu. Kullanıcı ve çekirdek canlı baytı, `kem_bump − __heap_start` değerinden serbest zincirdeki bütün blok boylarının çıkarılmasıyla hesaplandı. Bu ölçü tahsis başlıklarını ve bölge içi boşluğu içeriyor. TSV'deki genel ve etkin alanlar bölge bloklarının kullanılan kısmı, tepe ise serbest zincir çıkarılmadan önceki boy.
- Çerçeve sütunu için boş çerçeve sayısının negatifi 4.096 ile çarpıldı. Böylece artı değer tüketimi gösteriyor. x86_64'te sürece baştan ayrılan havuz, süreç içindeki büyümeyi gizleyebiliyor. ARM64 sayfaları kullanıldıkça ayırıyor. Tuşla ilerleyen ELF'ler çıkınca boş sayı başlangıca dönmek zorunda. Sunucu ve gerçek SSH oturumu çalışırken ölçüldü.
- Her sütunda kesmeli en küçük kareler doğrusu kullanıldı. Sapma, her örneğin bu doğrudan uzaklığının en büyüğü. Örnekler arasındaki ani zirveler bu sayıya dahil değil. Doğruyu ayrıca merkezlenmiş çarpımlar toplamıyla hesapladım. 56 dizide altı sütunun eğimi, sapması ve net farkı eşleşti.
- Dalga 111'in geçici girişini kullandım. Düzenleyicide olay kaynağı, nc'de tuş bekleme değişiyor. Terminalde düzenlenen satırın uzunluğu, tarayıcıda başlık, İzleyici'de PID, masaüstünde hasar sayısı sınanıyor. Dört masaüstü işi aynı süreçte farklı döngülerde ölçülüyor. Dosyalar bağımsız uygulamanın `ge_liste` yolunu kullanıyor. Her turdaki dizinde üst satır ve iki baytlık `a.txt` var. Bunlar birer belirli işlem, tam bir masaüstü oturumu veya gezinme senaryosu değil.
- İki mimaride `ssh_yon_aktar` ve kanal iletisi oluşturma çalıştı. Bekleme, soket okuması ve şifreli iletim yerine sıralı bir bayt verilip çıkan tür, uzunluk ve veri sınandı.
- ARM64 EL0 donanım rastgeleliği sunmuyor (`runtime/kullanici/arm64/kem_rastgele.kem`). ARM64 ek deneyinde Dalga 37'nin her imaj için yeni ürettiği tek oturumluk tohumu yalnız geçici SSH ELF'ine ekledim. ELF önbelleğe alınmadı. ARM TCP girişinde `kem_vfs_hw.kem:4854` bağlantıyı döngü dışından gelmiş sayıyor. `kem_os_vfs_ortak.kem:3993` ise yalnız döngüde dinleyen uçta bunu reddediyor. İkinci konuk süreciyle kurulumda kanal açılamadı. Bu yüzden yalnız kabul çağrısının yerine QEMU içinden konaktaki geri döngü istemcisine bağlanan uç koydum. Kimlik, sunucu anahtar kontrolü, SSH kanal açma, şifreli iki yönlü aktarım ve sıfır çıkış kodu sınandı. Üretim ARM64 ELF'inin doğrudan yönlendirmesi doğrulanmadı.
- x86_64 ek deneyinde ayrı bir konuk istemcisi `127.0.0.1:27931` portuna bağlandı. Yerel Paramiko sunucusu her sıra baytını doğrulayıp tersini gönderdi. Örnek alınırken bir sonraki istek gelmiş, yanıtı henüz gönderilmemişti. Kullanıcı ölçümü yalnız SSH sürecinin PID'sinden alındı.
- HTTP'de bir bağlantıda aynı dosya için tam uzunluk, gövde ve yanıt sırası denetlendi. Bütün konak sunucuları geri döngüdeydi. Konuk ağları QEMU kullanıcı ağıyla sınırlandı.
- İlk ARM tekrarında konuk seri satırdan sonra tuşu alamadı. Ölçer seri kesmesinden dönüş için 30 ms bekliyor, basma ve bırakmayı 10 ms arayla ayrı gönderiyor. Hiçbir eksik iş başarılı sayılmıyor. Ön denemelerde çekirdekte tuş beklemesine giriş sırasında 196.928 bayta kadar geçici fark görüldü. Ana deneyde her işin kendi 11 çekirdek ölçümü eşitti. ARM64 ek SSH deneyinde iki farklı çekirdek değeri görüldü.

## B4 · Eşiği geçen ek deneyler

| Deney | Mimari | Yalın kullanıcı | Tahliyeli kullanıcı | Yalın çerçeve | Tahliyeli çerçeve | Tahliyeli en uzun duraklama |
|---|---|---:|---:|---:|---:|---:|
| Dosyalar, 6.000 yenileme | ARM64 | 261,97 / 32.650 | 48,58 / 272.624 | 256,40 / 3.546 | 109,23 / 174.373 | 8,976 µs |
| Dosyalar, 6.000 yenileme | x86_64 | 261,97 / 32.650 | 48,58 / 272.624 | 0 | 0 | 762,740 µs |
| Sunucu, 1.000 istek | ARM64 | 3.607,12 / 17.887 | 77,51 / 208.676 | 3.622,73 / 1.862 | 27,93 / 41.891 | 14,848 µs |
| Sunucu, 1.000 istek | x86_64 | 3.607,12 / 17.887 | 77,51 / 208.676 | 0 | 0 | 1.620,749 µs |
| ssh -L, 1.000 gidiş dönüş | ARM64 | 0 | −125,21 / 222.986 | 0 | 0 | 9,024 µs |
| ssh -L, 1.000 gidiş dönüş | x86_64 | 0 | −125,21 / 222.986 | 0 | 0 | 1.172,205 µs |

Ek dizin deneyinde 256 ısınmadan sonra her 300 işte bir örnek alındı. Bu grupta sadece yalın ARM64 SSH kanalının çekirdek eğimi ve sapması sıfırdan farklı. Tahliye sayıları ölçüm penceresinde Dosyalar için iki, sunucu için yedi, gerçek SSH için üç. Duraklama sayacı ısınma dahil en uzun devri saklıyor. ARM64 sanal sayacı ve frekansı, x86_64'te TSC ve konuğun milisaniye başına çevrim değeri kullanıldı. Geçici LLVM çıktısında süre yeni bölgenin kuruluşundan sonraki eşiğin hesabı bitene kadar ölçüldü. Sayaçlar 24 bayt sabit alan tutar. Kesme ve konak zamanlaması süreye girebilir. Süre kapı eşiği değildir.

### SSH ısınmasının etkisi

İlk 256 işlik ısınmadan sonraki 1.000 gidiş dönüşte tahliyeli x86_64 yığın tepesi 196.752 bayt büyüdü. Tahliyeli ARM64'te çerçeve kullanımı 286.720 bayt arttı ve ilk sınır aşıldı. Bu sırada üç devir gerçekleşti. Her iki mimaride iki kipin de ilk 1.256 işini ısınma sayarak **1.000 yeni gidiş dönüş** daha ölçtüm. Kapı bu aralıkta hem tepe hem çerçeve için sıfır eğim ve sıfır sapma arıyor. İlk evre `ISINMA140` olarak ayrıca yazdırılıyor. ARM64'te yalın çekirdek iki düzey arasında gidip geldi, net fark sıfır. Bu deneyde bir geçici bölge boyuyla uyumlu 65.632 baytlık fark dışında üçüncü düzey veya farklı aralık kabul edilmiyor. Ana deney ve ilk evredeki SSH verisi karıştırılmadı.

## C · Kapılar ve sabotaj

Kök Makefile değiştirilmedi. Kısa hedef tam takımın `calistir_arm_surucu_ssh` alt yapımında `calistir_dalga35_arm_parite` önkoşulu. Uzun hedef dayanıklılık alt yapımında `dalga41-uzun` önkoşulu. Tekil çalıştırmak için şu komutlar kullanılır.

```sh
make -j1 -f Makefile -f tests/drivers/mk/140-omur.mk calistir_omur140
make -j1 -f Makefile -f tests/drivers/mk/140-omur.mk omur140_boz
make -j1 -f Makefile -f tests/drivers/mk/140-omur.mk calistir_omur140_uzun
```

Kısa kapıda nc için altı ölçünün eğim, sapma ve net artış üst sınırları sıfır. Sunucuda en az iki tahliye gerekli. Kullanıcı ve etkin bölge için 128 B/iş, tepe ve çerçeve için 64 B/iş, çekirdek ve genel bölge için sıfır. Tahliye döngüsünün testere dişlerini ayrıca sapma ve net artışla sınırladım. Uzun kapıda bilinen büyümeyi gizlememek için [her işin üst sınırları](../../tests/drivers/omur140/sinir.py) ayrı. Dosyalar için 1.000 işte 260 B/iş, 6.000 işte yalın 264 ve tahliyeli 52 B/iş. Bu bütçeler gerilemeyi sınar, H4'ün sağlandığını göstermez.

| Bozma | Sayı | Beklenen ve görülen ret |
|---|---:|---|
| Sunucuyu listeden çıkarma | 1 | Liste kontrolü |
| Başlık, günlük ve kısmi gönderim adresini saklama | 3 | Yeni ham adres veya çağrı dışına taşan adres |
| Gerçek nc ölçümünde ELF, çerçeve, çekirdek, genel ve etkin bölge sütunlarına ayrı ayrı doğrusal artış ekleme | 5 | Yalnız bozulan alanın adıyla ret |
| Son örneği silme, sunucu yerine devri olmayan dizi verme | 2 | İş sayacı veya yetersiz devir |
| Konukta her işe 64 bayt ekleme, iş sayacını sıfıra sabitleme | 2 | 80 B/iş ve 80.000 bayt artış, diğer deneyde beklenen 256 yerine 0 |

Bozuk üç sunucu kopyası da ARM64 ELF'ine derlendi. Bozuk iki nc ELF'i QEMU'da çalıştı. Kalan sekiz sınama liste ya da ölçüm verisini geçici olarak değiştirdi. Başka nedenle oluşan hata sabotaj başarısı sayılmıyor.

## Yeniden ölçüm ve kapsam

`0dd69106` tabanında 29 Aralık 2026, İstanbul saatiyle yaklaşık 01.15'te başladım. Varsayım olarak tam programların her özelliğini tek bir iş saymadım. Her satırda tekrarlanabilen ve sonucunu kontrol edebildiğim tek işlemi seçtim. Ağ deneyi olmayan programların iş başına maliyeti kabuk açılışını içermiyor.

```sh
export PYTHONDONTWRITEBYTECODE=1 KEMGU_ELF_ONBELLEK=1
export PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex
d=tests/drivers/omur140
for mimari in aarch64 x86_64; do
    python3 -B "$d/olc.py" "$mimari" --kapi
    python3 -B "$d/olc.py" "$mimari" --dizin
    python3 -B "$d/olc.py" "$mimari" --kip yalin --ad sunucu
done
python3 -B "$d/yon.py" aarch64
python3 -B "$d/yon.py" x86_64
for mimari in aarch64 x86_64; do
    python3 -B "$d/devir.py" "$mimari" masaustu
    python3 -B "$d/devir.py" "$mimari" dosyalar
    python3 -B "$d/devir.py" "$mimari" dosyalar --pencere
done
python3 -B "$d/kabuk.py" --iz
```

İlk komuttan önce kısa kapı ARM imajını ve derleyiciyi hazırlar. Kabuğun ilk denemesinde Dalga 111'in eski başlık koordinatları artık Terminal yazısını bulamadı. Yalnız bu ölçümün geçici çağrısında üç konumu güncelledim. Hücre, renk, indirilen içerik, açık dosya ve soket denetimleri korundu. İlk işaretli koşu 9 dk 15 sn, blok adreslerini de işaretleyen ikinci koşu 6 dk 1 sn sürdü. [Çağrı ve adres sonuçları](codex140_bulgular.md) ikinci koşuya ait.

## D · Koşum günlüğü

| Denetim | Sonuç |
|---|---|
| Başlangıçta `calistir_bellek111` | İki mimaride geçti, 2 dk 29 sn |
| `calistir_chatgpt_kopru` | Geçti, 3 dk 16 sn |
| 1.000 iş, iki kip | ARM64 57 sn, x86_64 102 sn. İlk x86_64 SSH ek deneyi 122 sn |
| 6.000 iş, iki kip | ARM64 51 sn, x86_64 92 sn |
| `calistir_omur140` | Kullanıcı ELF önbelleği kapalı ve ARM imajı yeniden yapılarak 60,811 sn, geçti |
| `calistir_kapi_kayit calistir_kapi_kapsam lint` | Geçti, 11,5 sn |
| `omur140_boz` | 13/13 beklenen nedenle kırmızı. Geçici ELF'lerin de derlendiği son tekrarda önbellekli süre 5,3 sn |
| `calistir_omur140` tekrarı | Hazır ARM imajı ve önbellekle geçti, 9,7 sn |
| `kabuk.py --iz` | 60 indirme ve kapanış, 11 ek bloktan 0 kaldı |
| `calistir_hizmet111 calistir_bellek111` | İki mimaride geçti, 4 dk 17 sn. ARM'de ilk bağlantı 10.599. yanıtta beklerken ikincisi 400 isteği bitirdi |
| `devir.py` | İki mimaride masaüstü, ödünç liste ve pencere koşulu tamamlandı |
| `yon.py` | Uzatılmış ısınmayla ARM64 31,3 sn ve x86_64 194,0 sn. İki kipte de ölçüm bittiğinde 2.256 tam gidiş dönüş. Örnekleme için başlatılan son alışveriş de doğrulandı |
| `uretilenler_yenile calistir_uretilenler` | Yalnız yüzey haritası yenilendi. 65 dosya güncel |
| `make -j1 test_secili TABAN=0dd69106` | İlk koşu 4 dk 38 sn sonra eski yüzey haritasında durdu. Yenilemeden sonra sekiz hedef de geçti, 15 dk 42 sn |

Seçici `calistir_arm_surucu_ssh`, `calistir_belge_baglari`, `calistir_belge_kapisi`, `calistir_bm_x86_belge15`, `calistir_chatgpt_kopru`, `calistir_kapi_kapsam`, `calistir_kapi_kayit` ve `calistir_kapi_secici` hedeflerini çağırdı. Kısa kapı ARM alt yapımından da geçti. Belge15 sekiz kaynak ve 178 komutu doğruladı. Köprüde 324 başarılı doğrulama satırı, kapsam denetiminde 631 çağrı kalıbı ve 631 girdi vardı.

Son paralel koşum talimatına göre tam, geniş ve dayanıklılık takımlarını çalıştırmadım. Uzun kapının bileşenlerini tek tek ve birer QEMU ile koştum. Uzun deneyleri kısa takıma eklemedim. Değişen 19 yolun tamamı dalga kapsamında. Yüzey haritasında kısa ve uzun takımlara birer kapı eklendi. Dal değiştirme, birleştirme, uzaktan alma, gönderme ve PR yok. Görev dosyasında ayrıca bir ek havuz tanımlı değildi.
