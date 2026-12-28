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
| ssh -L · gerçek bağlantıda gidiş dönüş | x86_64 | 0 | 0 | 0 | −137,13 / 232.525 | 0 | 0 |
| Sunucu · tam HTTP yanıtı | ARM64 | 77,51 / 208.676 | 27,93 / 41.891 | 0 | 77,51 / 208.676 | 27,93 / 41.891 | 0 |
| Sunucu · tam HTTP yanıtı | x86_64 | 77,51 / 208.676 | 0 | 0 | 77,51 / 208.676 | 0 | 0 |

# Dalga 140 · Bellek ölçümleri

Her hücrede **eğim (bayt/iş) / doğrudan en büyük mutlak sapma (bayt)** var. Tek sıfır ikisinin de sıfır olduğunu gösterir. “İkisi” ARM64 ve x86_64 için ayrı ayrı aynı sonucu ifade eder. Sunucu bugün zaten tahliyeli olduğu için iki sütun aynı deneydir. Isınma 256 iş, ardından 100 iş arayla iki uç dahil 11 örnek. [502 ham örnek](codex140_ornek.tsv) 42 ayrı diziyi içeriyor. [Bulgular ve kararlar](codex140_bulgular.md) ile [adres incelemesi](codex140_adres.md) ayrı dosyalarda.

## A1 · Ölçüm yöntemi

- Ölçer geçici ELF'leri ve diskleri yalnız `build/` altında oluşturdu. Çekirdek ve kullanıcı adres uzaylarını aynı QMP duruşunda okudu. Kullanıcı ve çekirdek canlı baytı, `kem_bump − __heap_start` değerinden serbest zincirdeki bütün blok boylarının çıkarılmasıyla hesaplandı. Bu ölçü tahsis başlıklarını ve bölge içi boşluğu içeriyor. TSV'deki genel ve etkin alanlar bölge bloklarının kullanılan kısmı, tepe ise serbest zincir çıkarılmadan önceki boy.
- Çerçeve sütunu için boş çerçeve sayısının negatifi 4.096 ile çarpıldı. Böylece artı değer tüketimi gösteriyor. x86_64'te sürece baştan ayrılan havuz, süreç içindeki büyümeyi gizleyebiliyor. ARM64 sayfaları kullanıldıkça ayırıyor. Tuşla ilerleyen ELF'ler çıkınca boş sayı başlangıca dönmek zorunda. Sunucu ve gerçek SSH oturumu çalışırken ölçüldü.
- Her sütunda kesmeli en küçük kareler doğrusu kullanıldı. Sapma, her örneğin bu doğrudan uzaklığının en büyüğü. Örnekler arasındaki ani zirveler bu sayıya dahil değil. Doğruyu ayrıca merkezlenmiş çarpımlar toplamıyla hesapladım. 42 dizide altı sütunun eğimi, sapması ve net farkı eşleşti.
- Dalga 111'in geçici girişini kullandım. Düzenleyicide olay kaynağı, nc'de tuş bekleme değişiyor. Terminalde düzenlenen satırın uzunluğu, tarayıcıda başlık, İzleyici'de PID, masaüstünde hasar sayısı sınanıyor. Dört masaüstü işi aynı süreçte farklı döngülerde ölçülüyor. Dosyalar bağımsız uygulamanın `ge_liste` yolunu kullanıyor. Her turdaki dizinde üst satır ve iki baytlık `a.txt` var. Bunlar birer belirli işlem, tam bir masaüstü oturumu veya gezinme senaryosu değil.
- İki mimaride `ssh_yon_aktar` ve kanal iletisi oluşturma çalıştı. Bekleme, soket okuması ve şifreli iletim yerine sıralı bir bayt verilip çıkan tür, uzunluk ve veri sınandı. ARM64 EL0 donanım rastgeleliği sunmuyor (`runtime/kullanici/arm64/kem_rastgele.kem`). Orada gerçek oturum kurulmadı. x86_64 ek deneyinde ayrı bir konuk istemcisi `127.0.0.1:27931` portuna bağlandı. Yerel Paramiko sunucusu her sıra baytını doğrulayıp tersini gönderdi. Örnek alınırken bir sonraki istek gelmiş, yanıtı henüz gönderilmemişti. Kullanıcı ölçümü yalnız SSH sürecinin PID'sinden alındı.
- HTTP'de bir bağlantıda aynı dosya için tam uzunluk, gövde ve yanıt sırası denetlendi. Bütün konak sunucuları geri döngüdeydi. Konuk ağları QEMU kullanıcı ağıyla sınırlandı.
- İlk ARM tekrarında konuk seri satırdan sonra tuşu alamadı. Ölçer seri kesmesinden dönüş için 30 ms bekliyor, basma ve bırakmayı 10 ms arayla ayrı gönderiyor. Hiçbir eksik iş başarılı sayılmıyor. Ön denemelerde çekirdekte tuş beklemesine giriş sırasında 196.928 bayta kadar geçici fark görüldü. Tablodaki tam koşumda her işin kendi 11 çekirdek ölçümü eşitti.

## B4 · Eşiği geçen ek deneyler

| Deney | Mimari | Yalın kullanıcı | Tahliyeli kullanıcı | Yalın çerçeve | Tahliyeli çerçeve | Tahliyeli en uzun duraklama |
|---|---|---:|---:|---:|---:|---:|
| Dosyalar, 6.000 yenileme | ARM64 | 261,97 / 32.650 | 48,58 / 272.624 | 256,40 / 3.546 | 109,23 / 174.373 | 8,976 µs |
| Dosyalar, 6.000 yenileme | x86_64 | 261,97 / 32.650 | 48,58 / 272.624 | 0 | 0 | 762,740 µs |
| Sunucu, 1.000 istek | ARM64 | 3.607,12 / 17.887 | 77,51 / 208.676 | 3.622,73 / 1.862 | 27,93 / 41.891 | 14,848 µs |
| Sunucu, 1.000 istek | x86_64 | 3.607,12 / 17.887 | 77,51 / 208.676 | 0 | 0 | 1.620,749 µs |
| ssh -L, 1.000 gidiş dönüş | x86_64 | 0 | −137,13 / 232.525 | 0 | 0 | 714,256 µs |

Ek dizin deneyinde 256 ısınmadan sonra her 300 işte bir örnek alındı. Tüm ek deneylerde çekirdek eğimi ve sapması sıfır. Tahliye sayıları ölçüm penceresinde Dosyalar için iki, sunucu için yedi, gerçek SSH için üç. Duraklama sayacı ısınma dahil en uzun devri saklıyor. ARM64 sanal sayacı ve frekansı, x86_64'te TSC ve konuğun milisaniye başına çevrim değeri kullanıldı. Geçici LLVM çıktısında süre yeni bölgenin kuruluşundan sonraki eşiğin hesabı bitene kadar ölçüldü. Sayaçlar 24 bayt sabit alan tutar. Kesme ve konak zamanlaması süreye girebilir. Süre kapı eşiği değildir.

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
python3 -B "$d/yon.py"
python3 -B "$d/kabuk.py" --iz
```

İlk komuttan önce kısa kapı ARM imajını ve derleyiciyi hazırlar. Kabuğun ilk denemesinde Dalga 111'in eski başlık koordinatları artık Terminal yazısını bulamadı. Yalnız bu ölçümün geçici çağrısında üç konumu güncelledim. Hücre, renk, indirilen içerik, açık dosya ve soket denetimleri korundu. İlk işaretli koşu 9 dk 15 sn, blok adreslerini de işaretleyen ikinci koşu 6 dk 1 sn sürdü. [Çağrı ve adres sonuçları](codex140_bulgular.md) ikinci koşuya ait.

## D · Koşum günlüğü

| Denetim | Sonuç |
|---|---|
| Başlangıçta `calistir_bellek111` | İki mimaride geçti, 2 dk 29 sn |
| `calistir_chatgpt_kopru` | Geçti, 3 dk 16 sn |
| 1.000 iş, iki kip | ARM64 57 sn, x86_64 102 sn. Tam SSH ek deneyi 122 sn |
| 6.000 iş, iki kip | ARM64 51 sn, x86_64 92 sn |
| `calistir_omur140` | Kullanıcı ELF önbelleği kapalı ve ARM imajı yeniden yapılarak 60,811 sn, geçti |
| `calistir_kapi_kayit calistir_kapi_kapsam lint` | Geçti, 11,5 sn |
