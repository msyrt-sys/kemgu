# Dalga 136 · Yirmi gerçek tanı

Her satır bağımsız bir programdır. Her iki ikiliye aynı program standart girdiden verildi.

| Kod | Program | Önce | Sonra |
|---|---|---|---|
| P090 | <code>işlev f() { ver 1 }</code> | <code>';' bekleniyor</code> | <code>Dönüş deyimi bitmedi. Sonuna ';' koyun.</code> |
| P033 | <code>sabit x: tam32 = 0</code> | <code>';' bekleniyor</code> | <code>Sabit bildirimi bitmedi. Sonuna ';' koyun.</code> |
| P018 | <code>yapı A { 1: tam32; }</code> | <code>sozdizimi: alan adi bekleniyor / 'gerçekzamanlı' ya da 'çıplak' sonrasi 'işlev' bekleniyor</code> | <code>Yapı alanının adı eksik. Tipten önce alan adını yazın.</code> |
| P018 | <code>çıplak x</code> | <code>sozdizimi: alan adi bekleniyor / 'gerçekzamanlı' ya da 'çıplak' sonrasi 'işlev' bekleniyor</code> | <code>Niteleyiciden sonra işlev eksik. 'gerçekzamanlı' veya 'çıplak' sonrasına 'işlev' yazın.</code> |
| P260 | <code>işlev f(){ satıriçi_asm { mimari: arm64 şablon: "nop"</code> | <code>sozdizimi: satirici_asm govdesi icin '{' bekleniyor / satirici_asm sonunda '}' bekleniyor</code> | <code>Satır içi komut bloğu kapanmadı. Sonuna '}' koyun.</code> |
| P354 | <code>işlev f(x: vektör&lt;tam32, doğru&gt;){}</code> | <code>sozdizimi: vektor&lt;T, N&gt; ikinci argumani compile-time tamsayi literal olmali / cesit varyant payload'unda ')' bekleniyor</code> | <code>Vektörün şerit sayısı geçersiz. İkinci argümana doğrudan bir tamsayı yazın.</code> |
| P354 | <code>çeşit A { B(tam32 }</code> | <code>sozdizimi: vektor&lt;T, N&gt; ikinci argumani compile-time tamsayi literal olmali / cesit varyant payload'unda ')' bekleniyor</code> | <code>Varyant yükü kapanmadı. Tiplerden sonra ')' koyun.</code> |
| T001 | <code>işlev f(){ değişken x: tam32 = "a"; }</code> | <code>Tipler uyuşmuyor: beklenen tam32, bulunan metin</code> | <code>Tipler uyuşmuyor: beklenen tam32, bulunan metin. Değerin tipini düzeltin.</code> |
| T020 | <code>işlev f() -&gt; tam32 { ver "a"; }</code> | <code>ver tipi islev donus tipi ile uyumsuz</code> | <code>Dönüş tipi uyuşmuyor: beklenen tam32, bulunan metin. Döndürülen değeri düzeltin.</code> |
| T028 | <code>işlev f(){ değişken x = 1 &amp; doğru; }</code> | <code>bit ve kaydirma islecleri tamsayi ister</code> | <code>&amp; işleci tamsayı bekliyor. İki tarafta da tamsayı kullanın.</code> |
| T028 | <code>işlev f(){ değişken x = dizi_olustur("a"); }</code> | <code>bit ve kaydirma islecleri tamsayi ister</code> | <code>Dizi kapasitesi tamsayı değil. Kapasiteyi tam32 olarak verin.</code> |
| T028 | <code>işlev f(){ değişken x: Dizi&lt;tam32&gt; = [1]; dizi_al(x, doğru); }</code> | <code>bit ve kaydirma islecleri tamsayi ister</code> | <code>Dizi indisi tamsayı değil. Çağrının ikinci argümanına tam32 verin.</code> |
| T050 | <code>yapı X { x: X; }</code> | <code>tip kendini sonsuz kez iceriyor: boyu (arada Dizi&lt;..&gt; ya da &amp; olmali) ya da gereken generic ornek sayisi sinirsiz</code> | <code>Tip kendi içinde sınırsız büyüyor. Araya Dizi&lt;T&gt; veya başvuru koyun.</code> |
| CP005 | <code>işlev f(){ değişken y: yetki&lt;Dosya&gt; = yetki_olustur(1,1); }</code> | <code>yetki&lt;R&gt; iki kez tuketildi ya da iptal sonrasi kullanildi</code> | <code>Yetki kapsam sonunda tüketilmedi. Yetkiyi devredin veya bırakın.</code> |
| CP005 | <code>işlev f(){ değişken y: yetki&lt;Dosya&gt; = yetki_olustur(1,1); imha(y); imha(y); }</code> | <code>yetki&lt;R&gt; iki kez tuketildi ya da iptal sonrasi kullanildi</code> | <code>Yetki daha önce tüketildi. Taşımadan önce kullanın ve yalnız bir kez tüketin.</code> |
| L001 | <code>işlev f(){ değişken x = tekkez_olustur(1); }</code> | <code>lineer deger tuketilmedi (kapsam sonunda sizar)</code> | <code>Lineer değer kapsam sonunda tüketilmedi. Kapsamdan çıkmadan değeri bir kez tüketin.</code> |
| L002 | <code>işlev f(){ değişken x = tekkez_olustur(1); imha(x); imha(x); }</code> | <code>tasima sonrasi erisim: deger tuketildi ya da kullandigi dizi suren bir goreve/kanala verildi</code> | <code>Taşınmış değer yeniden kullanıldı. Son kullanımdan sonra taşıyın.</code> |
| DRF006 | <code>işlev f(){ değişken k = kanal_oluştur(1); }</code> | <code>kanal_olustur tamsayi kapasite ve baglamdan eleman tipi ister</code> | <code>Kanalın öğe tipi belirsiz. Değişkeni kanal&lt;tam32&gt; gibi bir tiple bildirin.</code> |
| DRF006 | <code>işlev f(){ değişken k: kanal&lt;tam32&gt; = kanal_oluştur("a"); }</code> | <code>kanal_olustur tamsayi kapasite ve baglamdan eleman tipi ister</code> | <code>Kanal kapasitesi tamsayı değil. Kapasiteyi tam32 olarak verin.</code> |
| V020 | <code>işlev f(){ değişken t = vektor_doldur(); }</code> | <code>vektor cagrisi argumanlari gecersiz</code> | <code>vektor_doldur için argüman sayısı yanlış. 1 değer verin.</code> |

## Çalışma kaydı

- A1 · 638b0804, Linux aarch64. 5.149 izlenen program, 27.852 tanı, 228 farklı kod ve ek P072 örneği. Dizin eşitliği ve envanter denetimi geçti.
- A2 · CLI, LSP, C mirası, kitap, editör ve kapı bağımlılıkları bagimlilik.md içinde sınıflandırıldı.
- B3 · Sorun ve yapılacak düzeltme için iki cümle, 160 karakter sınırı.
- B4 · Sözlük tanımdaki varyant, varyant yükü ve lineer terimlerini koruyor.
- B5 · Aynı kodda neden ayrımı ve konum koruma kuralı yazıldı.
- C6 · Her grubun yamasını önce temiz kaynakta tek başına, sonra dördünü birlikte denedim. İzlenen derleyici dosyaları değişmedi.
- C8 · Altınlar ve kitap ile dil dizini ayrı yamalarda. Doğrulamada 51 CLI senaryosu, 58 LSP oturumu, 292 C mirası sınaması ve 4.060 sabit çıktı geçti. Mirasın önceden kaydedilmiş dört tanı farkı duruyor. Güncel tabanla yalnız 979 insan çıktısı değişti. Belgede 233 kod ve 413 neden var.
- D9 · Varsayılan envanter kapısı iki çağrı biçiminde de geçti. Sıkı kaynak denetimi tabanda 549 ihlal buldu. Öneride 233 kısa metin ve 115 sabit ek denetlendi. P020, P033 ve P100 için harf istisnaları test/tani136/muaf.tsv içinde.
- D10 · İlk 20 örneğin dökümleri iki ikilide aynı. Sınanan 11 bozuk kopya önce LLVM ara gösterimine derlendi. Kapı eksik harf, 160 karakter aşımı, tek ve üç cümle, iki iç terim, iki sözlük hatası, yanlış yazım, kaçış ve başka kodun iletisini kullanma denemelerini ayrı ayrı yakaladı.

## Sabit nokta ve ağaç taraması

Aynı kaynak için tabanla üretilen ilk ve yeni derleyiciyle üretilen ikinci LLVM dosyası bayt bayt karşılaştırıldı. İkinci üretimde yığın sınırı 900 KiB. P için Clang -O2 -flto, T, G ve kalanlar için -O0 kullanıldı. Harfler yama adıdır.

| Yama | LLVM satırı | İşlev | --checkdump farkı | İnsan çıktısında kod sırası farkı |
|---|---:|---:|---:|---:|
| p.patch | 322.734 | 1.940 | 0 | 0 |
| t.patch | 322.982 | 1.939 | 0 | 0 |
| g.patch | 322.851 | 1.938 | 0 | 0 |
| k.patch | 322.575 | 1.939 | 0 | 0 |

Her satır için 5.149 izlenen dosyada 27.852 kod ve konum, insan çıktısında 27.797 başlık, ek hata akışında 25 T022 kaydı karşılaştırıldı. Üretilen selfhost/konak.kem ayrıca OK verdi. İnsan çıktısı yinelenen bazı tanıları göstermiyor. Makine dökümünü bu yüzden ayrı ölçtüm.

## Ek denetimler

- TANI123 için 57 örnek, 39 ilk deneme ve 569 inceleme dosyasında karar ile ilk tanı denetimi geçti.
- Girdi98 kopyasında 7 düzenleme, 3 küçük program, 24 kurtarma ve 9 NUL örneği geçti. İki satırlı T002 önerisi tek tanı olarak okundu.
- Kural işaretleyicisinin uyarlanmış kopyasında 651 noktanın kimliği, kodu, işlevi ve türü korundu. İşaretli derleyici 1.945 LLVM işlevi üretti. İz kipinde P130, P131 ve V020 görüldü.
- make -j2 calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint geçti. Kayıtta 943 kapı, kapsamda 631 çağrı kalıbı var. make -j2 calistir_chatgpt_kopru kart ve 322 testle geçti.
- Paylaşımlı koşum talimatı uyarınca tam takım, geniş takım, dayanıklılık, QEMU ve şemsiyeleri başlatan seçili takım çalıştırılmadı. Seçim yalnız tools/kapi/kapi_secici.py --taban 638b0804 ile listelendi.
