# Dalga 145 · İlk on iyileştirme

Puanlar bu sekiz programı yazarken karşılaştığım engellere göre tahmin. Etki ve kolaylık 1–5 aralığında. Eşitlikte daha çok programın yararlanacağı işi öne aldım.

| Sıra | İyileştirme | Etki × kolaylık | Gözlem |
|---:|---|---:|---|
| 1 | Kitabın 16. dersinde çalışan bir argüman okuma örneği göster | 5 × 5 = 25 | Sekiz giriş, C145-001 |
| 2 | 09. derste ASCII dışı baytın işaretli genişlemesini göster | 5 × 5 = 25 | İlk Türkçe CSV reddedildi, C145-007 |
| 3 | 09. derste sıfır dışında başlayan kesit kullan | 4 × 5 = 20 | C145-003 |
| 4 | Sayı yazdırma örneğine tam32 değişken ekle | 4 × 5 = 20 | Sabit ile değişken aynı davranmadı, C145-005 |
| 5 | 06. derste iki dosyalı genel yapı ve alan örneği göster | 4 × 5 = 20 | Sekiz T045, C145-006 |
| 6 | 16. dersten dosya kılavuzuna ve tutamaç denetimine bağlantı ver | 4 × 4 = 16 | C145-002 ve C145-008 |
| 7 | Kitabın ilk örneklerinin yanına ayrılmış adlar dizini koy | 3 × 5 = 15 | C145-009 ve C145-010 |
| 8 | L013 için mantıksal olumsuzlama yazımına örnek ver | 3 × 4 = 12 | C145-004 |
| 9 | T040 altında aynı kaynaktan gelen ikincil adları ayrı say | 4 × 3 = 12 | İlk 19 tanının 12'si türemiş adlar |
| 10 | Kök harita aracının alt dizin desenlerini sınayan bir fikstür ekle | 3 × 3 = 9 | 30 gerçek girdinin tümü ilk taramada eksik, C145-011 |

## Tekrar eden işler

[Ortak araçlar](../../ornekler/orta145/ortak.kem) ve [girdi okuyucusu](../../ornekler/orta145/girdi.kem) dışındaki çağrı yerlerini saydım. Sekiz program da UTF-8 girdi doğrulama, sınır kontrollü bayt alma, metin parçalarını biriktirme ve birleştirme, tam32 yazma ve hata biçimlendirme kullanıyor. Beşer program satır ayırma, boş alanı koruyarak tek bayttan bölme, tavana göre doğal sayı okuma ve kalan metni alma kullanıyor. Bunlar ortak kütüphanede önce mevcut işlevlerle karşılaştırılabilecek adaylar. Dizi doldurma dört programda kaldı. Burada hiçbir kütüphane veya derleyici dosyası değişmedi.

## Ölçüm

AArch64, paylaşımlı konak, 29 Aralık 2026. Her satırda giriş ve program dizinindeki modüller ile doğrudan içe aktarılan 254 satırlık iki ortak modül sayıldı. Boş satır ve yorumlar dahil. Python ve standart kütüphane hariç. Toplam 30 farklı KEMGU dosyası, 3.144 fiziksel satır var. Ortak kısmı yalnız bir kez sayınca programlara özgü kod toplamı 2.890 satır. Denetim ve derleme birer kez ölçüldü. Süreler ms, tepe yerleşik bellek (RSS) KiB.

| Program | Özel + ortak | Özel dosya | Denetim ms / KiB | Derleme ms / KiB | KEMGU ms / KiB | Python ms / KiB | Py/KEM süre | Tanı | İlk tanı nedeni gösterdi mi? |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| tablo | 374 + 254 = 628 | 3 | 26,690 / 5312 | 484,720 / 88164 | 8,646 / 1696 | 101,057 / 11580 | 11,69 | 29 | Evet, L013 işareti gösterdi |
| markdown | 374 + 254 = 628 | 3 | 24,596 / 5312 | 438,101 / 87552 | 9,614 / 2016 | 79,830 / 11420 | 8,30 | 0 | Tanı yok |
| satranc | 368 + 254 = 622 | 3 | 23,302 / 5312 | 418,590 / 88020 | 5,289 / 1696 | 89,897 / 11260 | 17,00 | 0 | Tanı yok |
| defter | 352 + 254 = 606 | 3 | 17,522 / 6112 | 463,360 / 89540 | 7,165 / 1696 | 75,942 / 11960 | 10,60 | 1 | Evet, T002 eksik içe aktarımı işaret etti |
| yorum | 360 + 254 = 614 | 3 | 15,668 / 5088 | 440,025 / 87440 | 10,676 / 1856 | 95,850 / 11260 | 8,98 | 0 | Tanı yok |
| rota | 361 + 254 = 615 | 5 | 19,424 / 5632 | 509,770 / 87824 | 10,788 / 2332 | 114,609 / 12860 | 10,62 | 0 | Tanı yok |
| duzen | 353 + 254 = 607 | 4 | 26,062 / 5556 | 452,082 / 87512 | 8,018 / 1856 | 68,604 / 11260 | 8,56 | 2 | Evet, P046 |
| ders | 348 + 254 = 602 | 4 | 12,936 / 5456 | 660,752 / 87340 | 8,512 / 1696 | 83,592 / 11580 | 9,82 | 4 | Evet, P046 |

Tekrar ölçmek için depo kökünde `systemd-run --user --scope -p MemoryMax=2G python3 -B -X utf8 tests/orta145/kapi.py --olc` çalıştır. [Kapı](../../tests/orta145/kapi.py) her derleme adımından önce MemAvailable değerini okur. Denetim `--check`, derleme `--llvm` ile `clang -O1` ve bağlama sürelerinin toplamıdır. Derleme RSS değeri bu iki sürecin büyük olanıdır. Çalışma süresi aynı girdili beş yeni sürecin duvar saati ortancası, RSS ise GNU time ile alınan en yüksek değerdir. Süreye ölçüm aracını ve Python yorumlayıcısını başlatma da giriyor. Bu oranlar kısa komutların uçtan uca süresini karşılaştırır. Uzun süre açık kalan bir süreçte algoritma hızını buradan çıkaramayız.

Ölçüm girdileri Python dosyalarının `yuk` değişkenleridir. Sırayla 100 satırlı aralıklı tablo, 60 Markdown bölümü, rok hakları olan orta oyun, sekiz kaydın mizanı, 3.000 çağrı, 64 × 64 açık harita, 250 sözcüklü düzenleme ve 24 ders. Beş tekrarın tüm çıktıları da karşılaştırıldı. Hata sayısı her programın ilk başarılı derlemesine kadar derleyicinin bildirdiği toplamdır. Daha sonra küçültülen örnekler ve davranış bozma deneyleri bu sayıya girmez. Ortak modülün ilk hataları yalnız ilk programa yazıldı.

## Takılma günlüğü

Aşağıdaki kısa gövdeleri `işlev main() -> tam32 { … ver 0; }` içinde dene. Denetim komutu `build/kemgu --check` ve ardından dosya yoludur. Çalıştırma için [örneklerdeki derleme tarifi](../../ornekler/orta145/README.md) geçerlidir. Kılavuz ve kitapta bulamadığım ilk üç noktayı kaynak incelemesinden önce [ilerleme notuna](../../otomasyon/chatgpt/codex145_ilerleme.md) yazdım.

| No ve sınıf | En küçük örnek | İlk ileti veya gözlenen sonuç | Beklenti ve izlenen yol |
|---|---|---|---|
| C145-001 · belge boşluğu | `yazdir_tam(arg_sayi());` | Tanı yok | 16. derste ilk metnin nereden geldiğini görmek istedim. İkili adı da sayılır. Sayıyı denetleyip `arg_al(1)` kullandım. |
| C145-002 · belge boşluğu | `yazdir_metin(dosya_oku("yok"));` | Derleyici tanısı yok | Okuma hatasını boş içerikten ayırmak istedim. Dosya belgesine ve çalışma zamanı imzalarına baktım. Boyutu önceden ve okuma sonunda kontrol ettim. |
| C145-003 · belge boşluğu | `yazdir_metin(metin_kes("abcd", 1, 2));` | Tanı yok, çıktı bc | Son parametre uzunluktur. Bitiş konumuyla çalışan `parça` önce farkı alıyor. |
| C145-004 · kötü ileti | `eğer !yanlış { ver 1; }` | L013 “Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin: !” | Ret doğru. Yazım önerisi bekledim. Kılavuzda `değil` var. Burada `== yanlış` kullandım. Dört L013, üç T040 ve 12 ikincil T002 görüldü. |
| C145-005 · belge boşluğu | `değişken n: tam32 = 7; yazdir_metin(tam_metin(n));` | T001 “Tipler uyuşmuyor: beklenen tam64, bulunan tam32. Değerin tipini düzeltin.” | Sabit -45 geçtiği için değişkenin de geçmesini bekledim. `ondalık` içinde tam64'e genişlettim. |
| C145-006 · belge boşluğu | Bir modülde `genel yapı Sayfa { ham: metin; }`, diğerinde `değişken t = Sayfa { ham: "" };` | İlk alan tanısı T045 “Sayfa.ham dışarıya kapalı. Genel bir alan kullanın.” | Genel yapı alanının da görünmesini bekledim. İçe aktarılan tipte her alanı ayrıca genel yaptım. İkinci turda ilk tanı T001, toplam iki T001 ve sekiz T045. |
| C145-007 · belge boşluğu | `yazdir_tam(metin_bayt("ç", 0) olarak tam32);` | Denetim geçti. Çıktı −61. İlk Türkçe CSV, HATA UTF-8 verdi. | UTF-8 baş baytı 195 bekledim. Yerleşik imza tam8, işaret genişlemesi tutarlı. Aşağıdaki karşılaştırmada 195 aldım. |
| C145-008 · belge boşluğu | `değişken h = dosya_gecersiz(); eğer handle_gecerli_mi(h) { ver 1; }` | T002 “handle_gecerli_mi bu kapsamda tanımlı değil. Yazımı ve içe aktarmaları denetleyin.” | Açma gibi yerleşik olmasını bekledim. stdlib::dosya modülünden içe aktardım. |
| C145-009 · belge boşluğu | `değişken uygula = 1;` | P046 “'uygula' sözcüğü ayrılmıştır. Başka bir ad seçin.” | Düzenleme komutunun işlev adında kullandım. Kılavuzdaki ayrılmış adı gözden kaçırmışım. Tanım ve çağrıyı komut_işle yaptım. |
| C145-010 · belge boşluğu | `değişken boş = 0;` | P046 “'boş' sözcüğü ayrılmıştır. Başka bir ad seçin.” | Koltuk sayacı için kalan_koltuk kullandım. Kılavuzda listeleniyor. Bir P046, bir T040 ve iki ikincil T002. |
| C145-011 · eksik özellik, ölçüm aracı | `Path("ornekler/orta145").glob("*/ana.kem")` | Derleyici tanısı yok. Üretim denetimi “HİÇBİR KAPI OKUMUYOR” dedi. | Girişlerin alt modüllerini bulmasını bekledim. Python globu sekiz giriş buldu, statik desen alt dizin ayıracını tanımadı. Kapıda her dizin için doğrudan glob kullandım. |

C145-007 için aynı ikilide karşılaştırma yaptım.

```kemgu
işlev main() -> tam32 {
    yazdir_tam(metin_bayt("ç", 0) olarak tam32);
    yazdir_tam((metin_bayt("ç", 0) olarak tam32) & 255);
    ver 0;
}
```

İlk satır -61, ikinci satır 195. Derleyicide doğrulanmış bir yanlış kod üretimi bulmadım. Harita üreticisi betiklerdeki koşullu yolları da izlediğinden köprünün diğer çağıranlarını da tüketici sayar. Kart kipinde sekiz ana dosya gerçekten denetlenir. Davranış karşılaştırmasını sürücü alt yapımındaki `calistir_orta145` yürütür.
