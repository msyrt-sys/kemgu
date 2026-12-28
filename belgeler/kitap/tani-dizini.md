# Tanı kodları dizini

`tools/belge/tani_nedenleri.tsv` ve derleyicinin iletilerinden `tools/belge/tani_dizini.py` ile üretilir.
Bir kod birden fazla denetimde kullanılabilir. `%s` gibi alanları derleyici doldurur.
Son sütundaki çizgi, kodun henüz bir derste geçmediğini gösterir.

| Kod | Nedenler | Kitapta geçtiği yer |
|---|---|---|
| AS001 | <code>satirici_asm mimari etiketi hedef mimariyle uyusmuyor (--mimari ile hedef sec)</code> | — |
| AS002 | <code>asm cikti hedefi lineer (tekkez/yetki) olamaz — asm lineer deger uretemez</code><br><code>asm operandi yalniz kopyalanabilir primitif (tamN/dtamN/mantiksal/karakter/*T)</code><br><code>lineer (tekkez/yetki) deger asm'e dogrudan gecemez — once ham adres cikar</code> | — |
| BL001 | <code>bolge_al beklenen *T baglami ister (degisken v: *T = bolge_al(bol, n))</code> | — |
| BL002 | <code>bolge_al eleman sayisi tamsayi (tam64) olmali</code><br><code>bolge_al ilk argumani yetki&lt;R&gt; olmali (odunc alinir)</code><br><code>bolge_al tam 2 arguman gerektirir (böl: yetki&lt;R&gt;, n: tam64)</code> | — |
| CP004 | <code>delege ilk argumani yetki&lt;R&gt; olmali</code><br><code>delege izin argumani tamsayi olmali</code><br><code>delege tam 2 arguman gerektirir (y, izin)</code><br><code>geri_al argumani yetki&lt;R&gt; olmali</code><br><code>geri_al tam 1 arguman gerektirir (yetki&lt;R&gt;)</code><br><code>yetki&lt;R&gt; icin kaynak tipi gerekli</code><br><code>yetki&lt;R&gt;: bilinmeyen kaynak tipi (Dosya/Soket/Bellek/Donanim/MMIO/OTP_Anahtar bekleniyor)</code><br><code>yetki_olustur ilk argumani sabit tamsayi olmali (1=Dosya 2=Soket 3=Bellek 4=Donanim 5=OTP_Anahtar 6=MMIO)</code><br><code>yetki_olustur izin argumani tamsayi olmali</code><br><code>yetki_olustur tam 2 arguman gerektirir (kaynak_tipi: tam16, izin: tam16)</code><br><code>yetki_olustur: bilinmeyen kaynak tipi id</code> | — |
| CP005 | <code>dosya_kapat sonrasi kullanim (olu handle)</code><br><code>iptal edilmis yetki&lt;R&gt; odunc alinamaz (geri_al sonrasi erisim)</code><br><code>kilit_yok sonrasi kullanim (olu handle)</code><br><code>soket_kapat sonrasi kullanim (olu handle)</code><br><code>yetki&lt;R&gt; iki kez tuketildi (move sonrasi erisim)</code><br><code>yetki&lt;R&gt; scope sonunda tuketilmedi</code><br><code>yetki&lt;R&gt; tipinde &amp;degisken alinamaz (linear ihlal)</code><br><code>yetki&lt;R&gt; tipinde referans alinamaz (linear ihlal)</code> | [08-yetki](08-yetki.md), [15-hatalar](15-hatalar.md) |
| CP006 | <code>odunc yetki kacabilecek veya tuketebilecek yere verilemez</code> | — |
| CT001 | <code>eger kosulu sabitsure tipinde olamaz (timing leak; ifsa(...) kullanin)</code><br><code>esles deger sabitsure tipinde olamaz (kol secimi timing leak)</code><br><code>iken kosulu sabitsure tipinde olamaz (loop iteration count = gizli = timing leak)</code> | [08-yetki](08-yetki.md) |
| CT002 | <code>sabitsure tipinde dizi indeksi yasak (cache-timing yan kanali — ifsa(idx) kullanin)</code> | — |
| CT003 | <code>sabitsure tipi normal tipe implicit donusturulemez (ifsa(...) zorunlu)</code> | [15-hatalar](15-hatalar.md) |
| CT004 | <code>sabitsure tipi uzerinde / veya % yasak (variable-time div)</code> | — |
| CT005 | <code>sabitsure_olustur tam olarak bir arguman gerektirir</code> | — |
| CT006 | <code>sabitsure&lt;...&gt; sarilan tip constant-time yetenekli degil (kesirli/metin/yapi/secimlik/nesting yasak)</code><br><code>sabitsure&lt;sabitsure&lt;T&gt;&gt; nesting yasak</code><br><code>sabitsure_olustur: sarilan tip constant-time yetenekli degil</code><br><code>sabitsure_olustur: sarilan tip constant-time yetenekli degil (kesirli/metin/yapi yasak)</code> | — |
| CT007 | <code>ifsa tam olarak bir arguman gerektirir</code><br><code>ifsa(...) operandi sabitsure tipinde olmali</code> | — |
| CT008 | <code>kaydirma miktari sabitsure olamaz (variable-shift variable-time)</code> | — |
| DRF001 | <code>gorev&lt;T&gt; V1'de kesirli T desteklemiyor (kesirli32/64) — closure tamsayi/isaretci donmeli</code><br><code>gorev&lt;T&gt; V1'de kesirli T desteklemiyor (kesirli32/64) — runtime sonucu tamsayi yazmacindan okur</code><br><code>gorev_baslat argumani islev() -&gt; T tipinde olmali</code><br><code>gorev_baslat closure'i parametresiz olmali (() -&gt; T)</code><br><code>gorev_baslat tam 1 arguman gerektirir (closure: islev() -&gt; T)</code> | — |
| DRF002 | <code>gorev_birlestir argumani gorev&lt;T&gt; olmali</code><br><code>gorev_birlestir tam 1 arguman gerektirir (gorev&lt;T&gt;)</code> | — |
| DRF003 | <code>kanal_gonder ilk argumani kanal&lt;T&gt; ya da gonderen&lt;T&gt; olmali</code><br><code>kanal_gonder tam 2 arguman gerektirir (kanal&lt;T&gt;, v: T)</code><br><code>kanal_gonder v argumani kanal eleman tipinde olmali</code> | — |
| DRF004 | <code>kanal_al argumani kanal&lt;T&gt; ya da alan&lt;T&gt; olmali</code><br><code>kanal_al tam 1 arguman gerektirir (kanal&lt;T&gt;)</code> | — |
| DRF005 | <code>dondur argumani &amp;degisken T olmali</code><br><code>dondur tam 1 arguman gerektirir (&amp;degisken T)</code> | — |
| DRF006 | <code>kanal&lt;T&gt; V1'de kesirli T desteklemiyor (kesirli32/64) — kanal tamsayi tasir, kesirli deger bozulur</code><br><code>kanal_olustur kapasitesi tamsayi olmali</code><br><code>kanal_olustur tam 1 arguman gerektirir (kapasite: tam32)</code><br><code>kanal_olustur'un eleman tipi baglamdan cikarsanmali (ornek: degisken k: kanal&lt;tam32&gt; = kanal_olustur(8))</code> | — |
| DRF007 | <code>alan&lt;T&gt; (alici ucu) uzerinden kanal_gonder yapilamaz — gonderen&lt;T&gt; ya da kanal&lt;T&gt; gerekir</code><br><code>gonderen&lt;T&gt; (gonderici ucu) uzerinden kanal_al yapilamaz — alan&lt;T&gt; ya da kanal&lt;T&gt; gerekir</code> | [07-gorev](07-gorev.md) |
| DRF008 | <code>gorev kapanisi referans yakalayamaz (degeri tasi ya da kanal kullan)</code> | [07-gorev](07-gorev.md) |
| E001 | <code>olarak ile tekkez&lt;T&gt; hedeflenemez (Linear Types kuralı)</code> | — |
| E002 | <code>olarak: kaynak ve hedef sayisal/karakter olmali</code> | — |
| E003 | <code>olarak ile tekkez&lt;T&gt; kaynaktan extract edilemez (kullan(...) gerekir)</code> | — |
| E004 | <code>olarak: kayip prezisyon (kesirli64 -&gt; kesirli32)</code><br><code>olarak: kayip prezisyon (tam64 -&gt; tam8/tam16)</code> | [01-baslangic](01-baslangic.md) |
| E010 | <code>kuresel degiskene erisim yalniz guvensiz blokta</code> | — |
| E011 | <code>kuresel degisken tipi yalniz skaler/ham-pointer olabilir (Dizi/yapi/metin yasak — allocator'a baglanamaz)</code> | — |
| E012 | <code>kuresel degisken baslangic degeri sabit-literal olmali (sayi/mantik/karakter/bos)</code> | — |
| E013 | <code>çıplak işlev yalnız çıplak/extern çağırabilir (ρ-suz C-ABI)</code> | — |
| G001 | <code>*T ham pointer dereferans yalniz guvensiz blok icinde kullanilabilir</code><br><code>*T pointer indeksleme yalniz guvensiz blok icinde kullanilabilir</code><br><code>ham bellek yerlesigi yalniz guvensiz blok icinde kullanilabilir</code> | [04-bellek](04-bellek.md) |
| G002 | <code>satirici_asm yalniz guvensiz blok icinde kullanilabilir</code> | — |
| G003 | <code>stack dizi degiskeni Dizi&lt;T&gt; parametresine gecirilemez (annotasyonlu heap Dizi kullanin: degisken xs: Dizi&lt;T&gt; = [..])</code> | — |
| G004 | <code>islev/lambda degiskeni yeniden atanamaz (V1: KARMA closure temsili deger-bagimli; yeni bir 'degisken' ile baglayin)</code> | — |
| G005 | <code>isaretci yakalayan closure frame'i asamaz (kopyalanan isaretci gosterdigi bolgeyi asabilir): skaler yakalayin, degeri parametre olarak gecirin ya da V2'yi bekleyin</code> | — |
| G006 | <code>yerelin adresi cerceveyi asamaz (donen isaretci olu yigin gozesini gosterir): degeri KOPYALA olarak dondur, cagirandan referans al ya da bolgeden tahsis et</code><br><code>yerelin adresi kapsamindan kacamaz (hedef baglama daha uzun yasar; kapsam bitince isaretci olu gozeyi gosterir): hedefi ayni kapsamda tanimla ya da degeri KOPYALA</code> | [15-hatalar](15-hatalar.md) |
| G42 | <code>generic uygula icinde kendi tip parametresi olan metot desteklenmiyor</code> | — |
| L001 | <code>dosya islev cikisinda ACIK (kapatilmadi)</code><br><code>kilit islev cikisinda TUTULU (birakilmadi)</code><br><code>lineer baglama scope sonunda tuketilmedi</code><br><code>lineer deger uretildi ama TUKETILMEDI (sonuc bir degiskene baglanip &#96;esles&#96; ile acilmali)</code><br><code>soket islev cikisinda ACIK (kapatilmadi)</code> | [05-tekkez](05-tekkez.md), [15-hatalar](15-hatalar.md) |
| L002 | <code>alinmamis kilit birakildi (eslesmeyen/cift birak)</code><br><code>ayni kilit iki kez alindi (self-deadlock)</code><br><code>kapali dosya tekrar kapatildi (cift kapat)</code><br><code>kapali soket tekrar kapatildi (cift kapat)</code><br><code>kismi tasinmis lineer yapi butun olarak tasinamaz (alani disari alinmis; yalniz imha edilebilir)</code><br><code>lineer alan zaten disari tasindi (kismi tasima sonrasi yeniden erisim)</code><br><code>lineer baglama iki kez tuketildi (move sonrasi erisim)</code><br><code>sahipligi goreve ya da kanala tasinmis baglamaya erisim (R-YAKALAMA-THREAD / R-KANAL: yakalama ve gonderim TASIR)</code><br><code>yapi zaten tuketildi (tasima sonrasi alan erisimi)</code> | [05-tekkez](05-tekkez.md), [07-gorev](07-gorev.md), [15-hatalar](15-hatalar.md) |
| L004 | <code>lineer (tekkez) tipinde &amp;degisken alinamaz</code><br><code>lineer (tekkez) tipinde referans alinamaz</code> | — |
| L005 | <code>&#96;%s&#96; govdesi disaridan gelen lineer baglamayi tuketiyor (dongu 0 kez donerse tuketilmez, &gt;=2 kez donerse cift tuketim)</code><br><code>esles kollari lineer tuketimde tutarsiz (bazi kollar tuketiyor, bazilari tuketmiyor)</code><br><code>kosullu dallar lineer tuketimde tutarsiz (bir dal tuketiyor, digeri tuketmiyor)</code> | [05-tekkez](05-tekkez.md) |
| L007 | <code>imha(...) operandi lineer tipte olmali (tekkez&lt;T&gt;, yetki&lt;R&gt;, gorev&lt;T&gt; veya &#96;yapi tekkez&#96;)</code><br><code>kullan(...) operandi tekkez tipinde olmali</code> | — |
| L008 | <code>tekkez_olustur tam olarak bir arguman gerektirir</code> | — |
| L009 | <code>bos karakter literali</code> | — |
| L010 | <code>karakter literalinde birden fazla karakter</code> | — |
| L011 | <code>gecersiz raw metin baslangici</code> | — |
| L012 | <code>kapatilmamis blok yorum</code> | — |
| L013 | <code>beklenmeyen karakter</code><br><code>beklenmeyen karakter '!'</code> | — |
| L014 | <code>kapatilmamis metin literali</code> | — |
| L015 | <code>kapatilmamis raw metin literali</code> | — |
| LC001 | <code>lineer deger tuketen kapanis yalniz bir kez calisabilecek yerde kullanilabilir</code> | — |
| LR002 | <code>dizi elemani lineer tipte olamaz (lineer deger dizi uzerinden iki kez tuketilebilirdi)</code><br><code>dizi elemani tekkez tipinde olamaz (V1: dizi lineer eleman iceremez)</code><br><code>lineer alan yalniz bir BAGLAMA uzerinden tasinabilir (gecici deger veya 32+ alanli yapi desteklenmiyor)</code><br><code>yapi alani lineer tipte olamaz (lineer alan icin &#96;yapi tekkez&#96; kullanin)</code> | [05-tekkez](05-tekkez.md) |
| M001 | <code>esles exhaustive degil — eksik varyant(lar): [%s]</code><br><code>esles exhaustive degil — eksik: […]</code> | [02-akis](02-akis.md) |
| M002 | <code>cesit varyanti bulunamadi</code> | — |
| M003 | <code>cesit varyant payload alan sayisi uyumsuz</code><br><code>cesit varyant payload desen sayisi uyumsuz</code> | — |
| M004 | <code>cesit varyant payload tipi uyumsuz</code> | — |
| MM001 | <code>mmio_oku16 tam 2 arguman gerektirir (y: yetki&lt;MMIO&gt;, adres: tam64)</code><br><code>mmio_oku32 tam 2 arguman gerektirir (y: yetki&lt;MMIO&gt;, adres: tam64)</code><br><code>mmio_oku64 tam 2 arguman gerektirir (y: yetki&lt;MMIO&gt;, adres: tam64)</code><br><code>mmio_yaz16 tam 3 arguman gerektirir (y: yetki&lt;MMIO&gt;, adres: tam64, deger: tam16)</code><br><code>mmio_yaz32 tam 3 arguman gerektirir (y: yetki&lt;MMIO&gt;, adres: tam64, deger: tam32)</code><br><code>mmio_yaz64 tam 3 arguman gerektirir (y: yetki&lt;MMIO&gt;, adres: tam64, deger: tam64)</code><br><code>soket_baglan tam 3 arguman gerektirir (y: yetki&lt;Soket&gt;, host: metin, port: tam32)</code> | — |
| MM002 | <code>ag islemi ilk argumani yetki&lt;Soket&gt; olmali</code><br><code>mmio islemi ilk argumani yetki&lt;MMIO&gt; olmali</code> | — |
| MM003 | <code>mmio_oku16 adres argumani tamsayi (tam64) olmali</code><br><code>mmio_oku32 adres argumani tamsayi (tam64) olmali</code><br><code>mmio_oku64 adres argumani tamsayi (tam64) olmali</code><br><code>mmio_yaz16 adres argumani tamsayi (tam64) olmali</code><br><code>mmio_yaz16 deger argumani tamsayi (tam16) olmali</code><br><code>mmio_yaz32 adres argumani tamsayi (tam64) olmali</code><br><code>mmio_yaz32 deger argumani tamsayi (tam32) olmali</code><br><code>mmio_yaz64 adres argumani tamsayi (tam64) olmali</code><br><code>mmio_yaz64 deger argumani tamsayi (tam64) olmali</code><br><code>soket_baglan host argumani metin olmali</code><br><code>soket_baglan port argumani tamsayi olmali</code> | — |
| P000 | <code>sozdizimi hatasi</code> | — |
| P001 | <code>ust duzey tanim bekleniyor (islev/yapi/cesit/ozellik/uygula/kullan/disa/modul/sabit)</code> | — |
| P010 | <code>ifade bekleniyor</code> | — |
| P011 | <code>tip bekleniyor</code> | — |
| P012 | <code>&amp; sonrasi 'kendin' veya 'değişken kendin' bekleniyor</code><br><code>parametre adi bekleniyor</code> | — |
| P013 | <code>parametre tipi icin ':' bekleniyor</code> | — |
| P014 | <code>islev adi bekleniyor</code> | — |
| P015 | <code>'(' bekleniyor</code> | — |
| P016 | <code>')' bekleniyor</code> | — |
| P017 | <code>islev govdesi icin '{' bekleniyor</code> | — |
| P018 | <code>alan adi bekleniyor</code><br><code>değiştirici (çıplak/gerçekzamanlı) sonrası 'işlev' bekleniyor</code> | — |
| P019 | <code>alan tipi icin ':' bekleniyor</code> | — |
| P020 | <code>alan sonunda ';' bekleniyor</code> | — |
| P021 | <code>yapi adi bekleniyor</code> | — |
| P022 | <code>'{' bekleniyor</code> | — |
| P023 | <code>'}' bekleniyor</code> | — |
| P024 | <code>tip parametre adi bekleniyor</code> | — |
| P025 | <code>tip parametre listesinde '&gt;' bekleniyor</code> | — |
| P030 | <code>sabit adi bekleniyor</code> | — |
| P031 | <code>':' bekleniyor (sabit tipi)</code> | — |
| P032 | <code>'=' bekleniyor (sabit degeri)</code> | — |
| P033 | <code>';' bekleniyor</code> | — |
| P034 | <code>'degisken' bekleniyor (kuresel sonrasi)</code> | — |
| P035 | <code>kuresel degisken adi bekleniyor</code> | — |
| P036 | <code>':' bekleniyor (kuresel tipi)</code> | — |
| P037 | <code>'=' bekleniyor (kuresel baslangic degeri)</code> | — |
| P038 | <code>';' bekleniyor</code> | — |
| P039 | <code>'çıplak' modifier iki kez yazılmış</code> | — |
| P040 | <code>yol bekleniyor</code> | — |
| P041 | <code>yol devami bekleniyor</code> | — |
| P042 | <code>';' bekleniyor</code> | — |
| P043 | <code>secili import adi bekleniyor</code> | — |
| P044 | <code>secili import listesi icin '}' bekleniyor</code> | — |
| P045 | <code>alias adi bekleniyor</code> | — |
| P046 | <code>Bu sözcük ayrılmıştır. Başka bir ad seçin</code> | — |
| P050 | <code>'disa' sonrasi tanim bekleniyor (islev/yapi/sabit)</code> | — |
| P051 | <code>'genel kullan' yalniz secili liste ya da glob alir (kullan m::{a, b}; / kullan m::*;)</code><br><code>'genel' sonrasi tanim bekleniyor (islev/yapi/cesit/sabit)</code> | [04-bellek](04-bellek.md) |
| P060 | <code>modul adi bekleniyor</code> | — |
| P061 | <code>'{' bekleniyor</code> | — |
| P062 | <code>'}' bekleniyor</code> | — |
| P070 | <code>'{' bekleniyor</code> | — |
| P071 | <code>'}' bekleniyor</code> | — |
| P072 | <code>bloklar, tipler, desenler ve moduller ic ice en cok 128 kat olabilir</code> | — |
| P073 | <code>ifadeler ve 'degilse eger' zinciri en cok 1000 kat olabilir</code> | — |
| P080 | <code>degisken adi bekleniyor</code> | — |
| P081 | <code>'=' bekleniyor (degisken degeri)</code> | — |
| P082 | <code>';' bekleniyor</code> | — |
| P090 | <code>';' bekleniyor</code> | — |
| P100 | <code>';' bekleniyor</code> | — |
| P101 | <code>';' bekleniyor</code> | — |
| P110 | <code>')' bekleniyor</code> | — |
| P120 | <code>alan adi bekleniyor</code> | — |
| P121 | <code>']' bekleniyor</code> | — |
| P122 | <code>cagri argumanlari icin ')' bekleniyor</code> | — |
| P123 | <code>yol devami bekleniyor</code> | — |
| P124 | <code>nitelikli tip adi bekleniyor (modul::Tip)</code> | — |
| P125 | <code>turbofish '::&lt;..&gt;' sonrasi '(' bekleniyor (yalniz islev cagrisi)</code> | — |
| P130 | <code>alan adi bekleniyor</code><br><code>kullan(...) icin '(' bekleniyor</code> | — |
| P131 | <code>alan icin ':' bekleniyor</code><br><code>kullan(...) icin ')' bekleniyor</code> | — |
| P132 | <code>imha(...) icin '(' bekleniyor</code><br><code>yapi olusturmasinda '}' bekleniyor</code> | — |
| P133 | <code>imha(...) icin ')' bekleniyor</code> | — |
| P140 | <code>lambda kapanis '&#124;' bekleniyor</code> | — |
| P150 | <code>delege/geri_al icin '(' bekleniyor</code><br><code>dizide ']' bekleniyor</code> | — |
| P151 | <code>delege/geri_al icin ')' bekleniyor</code> | — |
| P200 | <code>degisken adi bekleniyor (icin dongusu)</code><br><code>ozellik adi bekleniyor</code> | — |
| P201 | <code>':' bekleniyor (icin dongusu)</code><br><code>ozellik govdesi icin '{' bekleniyor</code> | — |
| P202 | <code>ozellik govdesinde 'islev' bekleniyor</code> | — |
| P203 | <code>ozellik govde sonu '}' bekleniyor</code> | — |
| P210 | <code>uygula govdesi icin '{' bekleniyor</code><br><code>yapici deseninde ')' bekleniyor</code> | — |
| P211 | <code>desen bekleniyor</code><br><code>uygula govdesinde 'islev' bekleniyor</code> | — |
| P212 | <code>Cesit::Varyant deseninde varyant adi bekleniyor</code><br><code>uygula govde sonu '}' bekleniyor</code> | — |
| P213 | <code>Cesit::V payload deseninde ')' bekleniyor</code> | — |
| P214 | <code>yapi deseninde alan adi bekleniyor</code> | — |
| P215 | <code>yapi deseninde '}' bekleniyor</code> | — |
| P220 | <code>esles kolunda '=&gt;' bekleniyor</code> | — |
| P221 | <code>esles kolu sonunda ';' bekleniyor</code> | — |
| P230 | <code>esles govdesi icin '{' bekleniyor</code> | — |
| P231 | <code>esles sonunda '}' bekleniyor</code> | — |
| P240 | <code>aciklama adi bekleniyor</code> | — |
| P241 | <code>':' bekleniyor</code> | — |
| P242 | <code>metin literali bekleniyor</code> | — |
| P243 | <code>guvensiz aciklamasinda ']' bekleniyor</code> | — |
| P260 | <code>satirici_asm govdesi icin '{' bekleniyor</code><br><code>satirici_asm sonunda '}' bekleniyor</code> | — |
| P261 | <code>bilinmeyen satirici_asm clause'u (mimari/sablon/cikti/girdi/bozulan/cevrim)</code><br><code>mimari adi bekleniyor (x86_64/arm64)</code> | — |
| P262 | <code>':' bekleniyor</code> | — |
| P263 | <code>kisit icin metin literali bekleniyor</code><br><code>sablon icin metin literali bekleniyor (r#"..."# onerilir)</code> | — |
| P264 | <code>'(' bekleniyor</code><br><code>')' bekleniyor</code><br><code>',' bekleniyor</code> | — |
| P266 | <code>satirici_asm 'mimari:' clause'u zorunlu (arch-tag)</code> | — |
| P267 | <code>satirici_asm 'sablon:' clause'u zorunlu</code> | — |
| P268 | <code>cevrim icin negatif olmayan tam sayi literali bekleniyor</code> | — |
| P269 | <code>cikti hedef degisken adi bekleniyor</code><br><code>cikti hedefi '&amp;degisken_adi' bekleniyor</code><br><code>cikti hedefinde alan adi bekleniyor</code> | — |
| P310 | <code>secimlik&lt;...&gt; icin '&lt;' bekleniyor</code> | — |
| P311 | <code>secimlik&lt;...&gt; icin '&gt;' bekleniyor</code> | — |
| P312 | <code>sonuc&lt;...&gt; icin '&lt;' bekleniyor</code> | — |
| P313 | <code>',' bekleniyor (sonuc&lt;T,H&gt;)</code> | — |
| P314 | <code>sonuc&lt;...&gt; icin '&gt;' bekleniyor</code> | — |
| P315 | <code>islev tipinde '(' bekleniyor</code> | — |
| P316 | <code>islev tipinde ')' bekleniyor</code> | — |
| P317 | <code>islev tipinde '-&gt;' bekleniyor</code> | — |
| P318 | <code>'&lt;' bekleniyor (generic)</code><br><code>generic argumanlari bos olamaz</code> | — |
| P318b | <code>Dizi&lt;T&gt; tam olarak bir tip argumani gerektirir</code> | — |
| P319 | <code>'&gt;' bekleniyor (generic)</code> | — |
| P330 | <code>tekkez&lt;...&gt; icin '&lt;' bekleniyor</code> | — |
| P331 | <code>tekkez&lt;...&gt; icin '&gt;' bekleniyor</code> | — |
| P340 | <code>sabitsure&lt;...&gt; icin '&lt;' bekleniyor</code> | — |
| P341 | <code>sabitsure&lt;...&gt; icin '&gt;' bekleniyor</code> | — |
| P350 | <code>cesit adi bekleniyor</code><br><code>yetki&lt;...&gt; icin '&lt;' bekleniyor</code> | — |
| P351 | <code>cesit govdesi icin '{' bekleniyor</code><br><code>yetki&lt;...&gt; icin '&gt;' bekleniyor</code> | — |
| P352 | <code>cesit varyant adi bekleniyor</code><br><code>vektor&lt;T, N&gt; icin '&lt;' bekleniyor</code> | — |
| P353 | <code>',' bekleniyor (vektor&lt;T, N&gt;)</code> | — |
| P354 | <code>cesit varyant payload'unda ')' bekleniyor</code><br><code>vektor&lt;T, N&gt; ikinci argumani compile-time tamsayi literal olmali</code> | — |
| P355 | <code>cesit sonunda '}' bekleniyor</code><br><code>vektor&lt;...&gt; icin '&gt;' bekleniyor</code> | — |
| P360 | <code>gorev&lt;...&gt; icin '&lt;' bekleniyor</code> | — |
| P361 | <code>gorev&lt;...&gt; icin '&gt;' bekleniyor</code> | — |
| P362 | <code>kanal&lt;...&gt; icin '&lt;' bekleniyor</code> | — |
| P363 | <code>kanal&lt;...&gt; icin '&gt;' bekleniyor</code> | — |
| RT001 | <code>gercekzamanli islev govdesinde dinamik dizi tahsisi</code><br><code>gercekzamanli islev govdesinde lambda (closure tahsis)</code> | — |
| RT002 | <code>gercekzamanli islev govdesinde 'icin' loop (V1 yasak)</code><br><code>gercekzamanli islev govdesinde 'iken' loop (V1 yasak)</code> | — |
| RT003 | <code>gercekzamanli cagri zincirinde ozyineleme (karsilikli/dolayli — V1 yasak)</code><br><code>gercekzamanli islev govdesinde ozyineleme (V1 yasak)</code> | — |
| RT004 | <code>gercekzamanli islev govdesinde non-realtime cagri</code> | [08-yetki](08-yetki.md) |
| RT005 | <code>gercekzamanli cagri zinciri cok derin (WCET hesaplanamaz)</code><br><code>gercekzamanli cagri: callee bilinmiyor (WCET hesaplanamaz)</code><br><code>gercekzamanli govdede dolayli cagri (V1 yasak)</code> | — |
| RT006 | <code>'gerçekzamanlı' modifier iki kez yazılmış</code> | — |
| RT007 | <code>gercekzamanli govdede satirici_asm acik 'cevrim:' anotasyonu ister (opak maliyet 0 sayilamaz)</code> | — |
| T001 | <code>'*' sadece pointer ya da referans tipinde kullanilir</code><br><code>alan tipi uyumsuz</code><br><code>arguman tipi parametre tipi ile uyumsuz</code><br><code>atama tipi uyumsuz</code><br><code>bilinmeyen ikili operator</code><br><code>bilinmeyen tekli operator</code><br><code>bit operatoru iki tarafi ayni tip olmali</code><br><code>degisken tip annot ile baslangic uyumsuz</code><br><code>desen eslesen degerin tipiyle uyusmuyor</code><br><code>dizi_al ilk argumani Dizi&lt;T&gt; olmali</code><br><code>dizi_boyut argumani Dizi&lt;T&gt; olmali</code><br><code>dizi_ekle eleman tipi Dizi'nin eleman tipinden farkli</code><br><code>dizi_ekle ilk argumani Dizi&lt;T&gt; olmali</code><br><code>dizi_kapasite argumani Dizi&lt;T&gt; olmali</code><br><code>dizi_kapasite_ayarla ilk arg Dizi&lt;T&gt; olmali</code><br><code>dizi_yaz eleman tipi Dizi'nin eleman tipinden farkli</code><br><code>dizi_yaz ilk argumani Dizi&lt;T&gt; olmali</code><br><code>esitlik karsilastirma ayni tip olmali</code><br><code>ifade beklenirken farkli dugum tipi</code><br><code>ikili operator iki tarafi ayni tip olmali</code><br><code>karsilastirma iki tarafi ayni tip olmali</code><br><code>method arg tipi uyumsuz</code><br><code>sabit deger tip annot ile uyumsuz</code><br><code>vektor_doldur arg tipi beklenen element tipi ile uyumsuz</code><br><code>yapi deseni eslesen degerin tipiyle uyusmuyor</code> | [01-baslangic](01-baslangic.md), [13-araclar](13-araclar.md), [15-hatalar](15-hatalar.md) |
| T002 | <code>asm cikti hedefi tanimsiz degisken</code><br><code>modul uyesi bulunamadi</code><br><code>secili import: modul uyesi bulunamadi</code><br><code>tanimsiz sembol</code><br><code>tanimsiz sembol (modul adi deger degil)</code><br><code>tanimsiz sembol (tip adi deger degil)</code><br><code>yapi tanimi bulunamadi</code><br><code>yapi tipi tanimsiz</code> | [15-hatalar](15-hatalar.md) |
| T003 | <code>bir() yalniz sayisal tipte kullanilabilir</code><br><code>ikili operatorun sag tarafi sayisal degil</code><br><code>ikili operatorun sol tarafi sayisal degil</code><br><code>karsilastirma sayisal tip ister</code><br><code>sifir() yalniz sayisal tipte kullanilabilir</code><br><code>tekli '-' sayisal ister</code> | [15-hatalar](15-hatalar.md) |
| T004 | <code>'degil' mantiksal ister</code><br><code>mantiksal op iki tarafi mantiksal olmali</code> | — |
| T005 | <code>indeks tamsayi olmali</code> | — |
| T006 | <code>cagri icin islev tipi gerek</code> | — |
| T007 | <code>alan erisimi yapi tipi gerek</code> | — |
| T008 | <code>indeksleme dizi tipi gerek</code> | — |
| T009 | <code>alan bulunamadi</code><br><code>yapi deseninde bilinmeyen alan</code> | — |
| T010 | <code>bir() arguman almaz</code><br><code>cagri arguman sayisi uyumsuz</code><br><code>dizi_al iki arguman gerektirir (d, i)</code><br><code>dizi_boyut bir arguman gerektirir</code><br><code>dizi_ekle iki arguman gerektirir (d, e)</code><br><code>dizi_kapasite bir arguman gerektirir</code><br><code>dizi_kapasite_ayarla iki arguman gerektirir</code><br><code>dizi_olustur tam olarak bir arguman gerektirir</code><br><code>dizi_yaz uc arguman gerektirir (d, i, e)</code><br><code>method cagri arguman sayisi uyumsuz</code><br><code>sifir() arguman almaz</code> | — |
| T011 | <code>bilinmeyen kullanici tipi</code><br><code>bilinmeyen tip</code><br><code>tip dugumu beklenirken farkli dugum</code> | [15-hatalar](15-hatalar.md) |
| T012 | <code>yapi deseni TUM alanlari listelemeli (eksik alan sizabilir; &#96;..&#96; V1'de yok)</code><br><code>yapi olusturmada eksik alan</code> | — |
| T013 | <code>dizi elemani beklenen tip ile uyumsuz</code><br><code>dizi elemanlari farkli tipte</code> | [15-hatalar](15-hatalar.md) |
| T014 | <code>bos dizi tipi cikarsanamaz (context lazim)</code> | [15-hatalar](15-hatalar.md) |
| T015 | <code>lambda parametre tip annotasyonu gerek</code> | — |
| T016 | <code>modul bulunamadi</code><br><code>nitelikli tip yolu cozumlenemedi (modul/yapi bulunamadi)</code> | — |
| T017 | <code>yapida bilinmeyen alan</code> | — |
| T020 | <code>ver tipi islev donus tipi ile uyumsuz</code><br><code>ver; gerek (donus tipi BOS olmali ya da deger ver)</code> | [15-hatalar](15-hatalar.md) |
| T021 | <code>eger kosulu mantiksal olmali</code><br><code>iken kosulu mantiksal olmali</code> | — |
| T022 | <code>asm cikti hedefi degisken olmali (lvalue)</code><br><code>atama hedefi lvalue olmali (tanimlayici/erisim/indeks; *p yalniz guvensiz)</code><br><code>gecersiz &amp;degisken yolu: elemani yerele al, degistir, dizi_yaz ile geri yaz</code><br><code>sabite &amp;degisken referans alinamaz</code><br><code>sabite atama yapilamaz</code><br><code>salt okunur referans (&amp;T) uzerinden yazma: &amp;degisken T gerekir</code> | [15-hatalar](15-hatalar.md) |
| T023 | <code>ver islev govdesi disinda</code> | — |
| T024 | <code>ayrilmis yerlesik adi yerel baglamayla golgelenemez</code><br><code>degisken zaten tanimli</code><br><code>islev adi ayrilmis bir dil yerlesigiyle cakisiyor</code><br><code>islev tanimi cakismasi</code><br><code>kullan: ad cakismasi (modul bagi)</code><br><code>kuresel tanimi cakismasi</code><br><code>modul tanimi cakismasi</code><br><code>ozellik tanimi cakismasi</code><br><code>parametre adi cakismasi</code><br><code>sabit tanimi cakismasi</code><br><code>secili import: yerel tanimla ad cakismasi</code><br><code>yapi alan adi cakismasi</code> | [14-proje](14-proje.md), [15-hatalar](15-hatalar.md) |
| T026 | <code>tip tanimi cakismasi (cesit)</code><br><code>yapi tanimi cakismasi</code> | — |
| T027 | <code>icin koleksiyonu Dizi&lt;T&gt; olmali</code> | — |
| T028 | <code>bit DEGIL (~) tamsayi tipi ister</code><br><code>bit operatoru (&amp; &#124; ^) tamsayi tipi ister</code><br><code>dizi_al indeks tamsayi olmali</code><br><code>dizi_kapasite_ayarla yeni kapasite tamsayi olmali</code><br><code>dizi_olustur kapasite tamsayi olmali</code><br><code>dizi_yaz indeks tamsayi olmali</code><br><code>kaydirma miktari tamsayi olmali</code><br><code>kaydirma operatoru sol taraf tamsayi ister</code> | — |
| T030 | <code>tip argumani bound karsilamiyor (uygula bildirimi yok)</code><br><code>tip argumani islev bound'unu karsilamiyor (uygula bildirimi yok)</code> | [11-generic](11-generic.md), [13-araclar](13-araclar.md) |
| T031 | <code>bilinmeyen ozellik (bound olarak)</code><br><code>bilinmeyen ozellik (islev generic bound)</code> | — |
| T040 | <code>kullan: modül dosyası bulunamadı</code><br><code>kullan: modül yüklenemedi (dosya bulunamadı ya da yükleyici koşmadı)</code> | — |
| T041 | <code>modul uyesi 'genel' degil (private-by-default: disari acmak icin 'genel' isareti gerekir)</code><br><code>secili import: uye 'genel' degil (private-by-default)</code> | [14-proje](14-proje.md) |
| T042 | <code>belirsiz ad: birden cok secili import ayni adi getirdi (nitelikli erisim kullanin: modul::ad)</code> | — |
| T043 | <code>sayi literali hedef tipe sigmiyor</code> | [15-hatalar](15-hatalar.md) |
| T044 | <code>turbofish tip argumani sayisi islevin generic parametre sayisiyla uyumsuz</code> | — |
| T045 | <code>yapi alani 'genel' degil: %.*s.%.*s (%s)</code> | — |
| T046 | <code>kullan: aynı modül yolu iki ayrı dosyaya çözülüyor</code> | — |
| T047 | <code>donus tipi olan islevin sonuna 'ver' olmadan ulasilabiliyor</code> | — |
| T048 | <code>tip argumani sayisi bildirimle uyusmuyor</code> | — |
| T049 | <code>uygula ozelligin imzasina uymuyor (eksik ya da fazla metot, farkli alici, parametre, donus)</code> | — |
| T050 | <code>tip kendini sonsuz kez iceriyor: boyu (arada Dizi&lt;..&gt; ya da &amp; olmali) ya da gereken generic ornek sayisi sinirsiz</code> | [03-veri](03-veri.md) |
| T051 | <code>main tanımlayan giriş dosyası içe aktarılamaz; ortak tanımları ayrı bir modüle taşıyın</code> | — |
| T052 | <code>çeşit en çok 256 varyant bildirebilir</code> | — |
| T053 | <code>bu tipin değerleri == ve != ile karşılaştırılamaz</code> | [11-generic](11-generic.md) |
| V001 | <code>vektor&lt;T, N&gt; tipinde T vektor-yetenekli skaler olmali (tam/dtam/kesirli/mantiksal)</code><br><code>vektor_doldur argumani vektor-yetenekli skaler olmali</code> | — |
| V002 | <code>vektor&lt;T, N&gt; tipinde N {2,4,8,16,32,64} setinde olmali</code> | — |
| V003 | <code>vektor operandlarinin element tipleri (T) esit olmali</code><br><code>vektor operandlarinin lane sayilari (N) esit olmali</code><br><code>vektor_esit her iki argumani vektor olmali</code><br><code>vektor_esit operandlari ayni T, N olmali</code><br><code>vektor_kucuk/buyuk operandlari ayni T, N vektor olmali</code> | — |
| V004 | <code>vektor ile skaler karma operasyon V1'de yasak — vektor_doldur(s) ile explicit broadcast kullan</code> | — |
| V005 | <code>kesirli vektor uzerinde % yasak (FP modulo undefined)</code> | — |
| V006 | <code>kesirli vektor uzerinde bit operatoru yasak</code> | — |
| V009 | <code>vektor_min/max 1 arguman alir</code><br><code>vektor_min/max operandi sayisal vektor olmali</code><br><code>vektor_topla 1 arguman alir</code><br><code>vektor_topla operandi sayisal vektor olmali</code><br><code>vektor_topla operandi vektor olmali</code><br><code>vektor_ve_azalt 1 arguman alir</code><br><code>vektor_ve_azalt operandi vektor&lt;mantiksal, N&gt; olmali</code><br><code>vektor_veya_azalt 1 arguman alir</code><br><code>vektor_veya_azalt operandi vektor&lt;mantiksal, N&gt; olmali</code> | — |
| V010 | <code>vektor_sec a/b ayni vektor tipi, N mask ile esit olmali</code><br><code>vektor_sec mask vektor&lt;mantiksal, N&gt; olmali</code><br><code>vektor_sec(mask, a, b) 3 arguman alir</code> | — |
| V011 | <code>vektor_yukle serit sayisini baglamdan alir: hedefin tipi vektor&lt;T, N&gt; olarak yazili olmali</code> | — |
| V020 | <code>vektor_doldur tam olarak 1 arguman alir</code><br><code>vektor_eleman ikinci arguman tamsayi olmali</code><br><code>vektor_eleman ilk arguman vektor olmali</code><br><code>vektor_eleman(v, i) 2 arguman alir</code><br><code>vektor_eleman_yerlestir(v, i, s) 3 arguman alir</code><br><code>vektor_esit 2 arguman alir</code><br><code>vektor_kucuk/buyuk 2 arguman alir</code><br><code>vektor_sakla(d, i, v) 3 arguman alir; d dizi, v vektor olmali</code><br><code>vektor_yukle(d, i) 2 arguman alir; d dizi olmali</code> | — |
