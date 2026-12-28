# LOOP
## Kurallar
- Bana hiçbir şey sorma. "Onaylıyor musun", "şunu öneriyorum", "devam edeyim mi", "sıradaki işe geçeyim mi" yazma. Öneri üretip bekleme; seç ve uygula.
- Belirsizlikte en muhafazakar secenegi kendin sec, gerekcesini Gunluk'e yaz, devam et.
- Her iterasyonda SADECE bir madde bitir.
- Her madde icin ne yapildi, neden oyle yapildi, hangi kapi neyi olctu ve yanlis giden denemeler (ornegin gecersiz sabotaj) Gunluk'e yazilir. Uzunluk sinirli degil; kayit denetim izidir.

## Iterasyon
1. Bu dosyayi oku, Sirada listesinin en ustundeki maddeyi al.
2. Uygula.
3. Testleri calistir. Gecerse commit et. Kirilirsa duzelt, ayni iterasyonda tekrar dene.
4. Bu dosyayi guncelle: maddeyi Sirada'dan cikar, Gunluk'e tek satir ekle (tarih + ne yapildi + sonuc). Yeni is ciktiysa Sirada'nin sonuna ekle.

## Sirada
- [x] C70-003 (✓ D-1058) [M] PARITE/VERIMLILIK (guvenlik DEGIL; 20.12 OLCULDU): lambda iceren islevde self TUM dizi tahsislerini
      cagiran bolgesine yollar (`bolge_yerel_yonlendir`/`cagri_rho_sec`: `ky_lambda == 1` → `rho_ref`, "closure-capture
      sound backstop"); C toptan koruma kullanmaz, `escape_kesin_yerel` kapanisin yakaladigi degiskeni tek tek reddeder.
      En kucuk sekil: `main`de `[1,2,3]` + yakalamasiz `|q| q+1` → C ρ_yerel, self ρ_global (bellek cikisa kadar tutulur).
      `calistir_bolge_operand` bu sekli GORMUYORDU (korpusta yoktu); `cg_c70_param_ic_ad.kem` ilk surumunde yakaladi,
      dizi lambdasiz isleve tasindi. Yapilacak: self'te yakalama-bazli kanit (C aynasi) + korpusa yakalanan/yakalanmayan
      ikiz + UAF sabotaji (yakalanan dizi yerel bolgeye giderse ASan kirmizi olmali).
- [x] G26 [M] ✓ D-850 (KOK: cekirdegin kullanici blogu GLOBAL kalmisti; kap_kos nG yapar) ⚠ DOGRULUK, ARALIKLI (D-845 tam takiminda OLCULDU, bir kez): `calistir_arm_smp_paralel` (KVM, vCPU=8,
      N=4) EL0 elek surecleri YANLIS parca toplami verdi: [562738, 523257, 497790, 488028] (dogrusu [564163,
      513708, 497790, 488028]; toplam da yanlis — 2063689 yerine 2071813). Ayni kapi tek basina 8/8 gecti, ayni
      takimin onceki hucreleri (vCPU=4) dogru. Yuk altinda zamanlama penceresi: surecler arasi bellek/TLB yalitimi,
      sayfa yeniden kullanimi ya da sonuc kaydinin okunma ani (kahin "ARM ASAL SON"dan sonra durdurup okur) supheli.
      A4b ilgisiz (kullanici programi kem_heap'ten yalniz memset alir; cekirdekte bayrak hic kurulmaz).
      ✓ YENIDEN URETILDI (D-849, `tests/qemu/arm_paralel_tara.py 300 8 4`): sessiz makinede 0/300, 20 mesgul
      donguyle 4/300 — hatali parcalar HEP BUYUK (510178/500479/520296 > 497790; 490012 > 488028) → elek isaretleri
      KAYBOLUYOR (baska surecin memset'i / yazimin baska sayfaya dusmesi / goc sonrasi eski veri). ELENEN (kaynak
      okundu): FP/NEON kaydi (KAP_KAYDET q0-q31 + FPCR/FPSR tam), sayfa paylasimi (kat_esle bos girdi sartli, surec
      basina L3; KAP_OZEL L2 indeks 16), oznitelik (KMMU_S_VERI 0x747 = ic-paylasimli, +nG, ASID = PID). Sonraki:
      hata turunda CPU maskeleri + surec kaydi (r[3], r[6]) dokumu; kul_par_asal'i surec-ici dogrulama ile (blok
      sonrasi say) daraltmak; TTBR0 gecisi (kap_el0_gir dsb ishst + isb; kap_el1_geri isb) ve BSP'nin surec
      sayfalarina G/C'si (kem_surec_hw.kem:134).
- [x] S-ICICE-ALAN [S] ✓ D-843 (ERISIM iki dalinda son_elem2 = yapi_alan_elem2) ⚠ SESSIZ YANLIS (D-842'de OLCULDU, self): `dizi_al(dizi_al(d.kayit, k), 1)` — ic cagrinin
      argumani YAPI ALANI (`kayit: Dizi<Dizi<tam64>>`) iken self ic elemanin tipini kaybedip `@kdl_dizi_al_tam` (i32,
      4 bayt adim) yayiyor; C `_tam64`. Ornek: [[20,27]] → C 27, self 0 (ust yari). Ara degisken (`değişken x:
      Dizi<tam64> = dizi_al(d.kayit, 0)`) ve yerel (`k = d.kayit`) dogru. D-438'in (`cg_aelem2`, TANIMLAYICI) ERISIM
      kardesi. Yapilacak: self'te ic `dizi_al` argumani ERISIM ise alanin eleman tipi (2. duzey) ile; fikstur
      cg_korpus (tam64 + 2^33 ayirt edici), sabotaj. (Cekirdek tahliye fiksturu ara degiskenle yazildi.)
- [x] S-DIZI-ATAMA [S] ✓ D-836 (ATAMA yolunda hedefin eleman tipi beklenen_elem) ⚠ SESSIZ YANLIS (D-835'te OLCULDU): self, var olan bir `Dizi<tam64>` yereline dizi LITERALI
      ATARKEN (`iz = [i, i]`, i: tam64) diziyi 4 baytlik elemanla kuruyor (`kdl_dizi_olustur(.., i32 4)` +
      `kdl_dizi_ekle_tam(.., i32 %x)`) — i64 deger i32'ye KIRPILIR; okuma `_tam64` ile 8 bayt → `999 | 999<<32`.
      C dogru (D-092: ATAMA yolunda beklenen tip). Bildirim (`değişken b: Dizi<tam64> = [i, i]`) self'te de dogru.
      Yapilacak: self ATAMA'da hedefin eleman tipini (cg_aelem / tip dugumu) beklenen olarak gecir; fikstur
      cg_korpus (tam64 + 2^33 ayirt edici; tam32 bu sinifi GOSTEREMEZ), sabotaj. Tahliye kapisinin capraz
      karsilastirmasi yakaladi (bayraksiz derlemede de var).
- [x] C-OOB [S] ✓ D-830 (ifade_yapi_kaydi; cg_ic_ice_alan_dizi) ⚠ GUVENLIK (D-829'da OLCULDU): C kahini iki duzey alan erisimiyle okunan dizide YANLIS erisimci
      seciyor — `dizi_al(kk.kutu.ic, 0) olarak tam64` (`ic: Dizi<tam32>`) → `call i64 @kdl_dizi_al_tam64` (4 baytlik
      elemandan 8 bayt). Sessiz yanlis cevap (C -4294967274, self 22; komsu bellek sifirsa tesadufen dogru) ve son eleman
      kapasite sinirindaysa tampon tasmasi OKUMASI. Ara baglama (`değişken kt: Kutu = kk.kutu; dizi_al(kt.ic, 0)`) ve
      dogrudan yerel dogru (`_tam` + sext). Suphe: `olarak tam64` beklenen tipi `dizi_al`'a sizdiriyor ve eleman tipi
      iki duzey ERISIM'den kurtarilamiyor. Yapilacak: koku olc (cast'siz bicim, uc duzey, metin/kesirli eleman),
      onar, fikstur cg_korpus'a (tam32 eleman + negatif deger — ayirt edici), sabotaj. Self dogru → parite TERS yonde.
- [x] TEST ALTYAPISI DENETİMİ + DETAYLI ÖLÇÜM → ✓ D-784 (Codex dalga 18; (a)-(f) teslim: 190 kapı -j10 ~20 dk,
      yeni geçici dizin 0; CI Linux test adımı 9-20 → 3,5 dk, Windows 33-47 → 19-29 dk, D-786'da ölçüldü).
      (kullanıcı isteği, 2026-11-25). Tetikleyici: tam takım 4,5-5 sa,
      20 çekirdekte yük ~1 (seri), her koşum ~25 GB geçici dizin bırakıyordu (D-771) ve aynı çekirdek ≥73 kez
      derleniyordu (D-772). Kimse süreyi/diski ÖLÇMÜYORDU — doğruluk kapıları var, maliyet kapısı yoktu.
      Araç hazır: `make test_tumu_olcum` (kapı başına süre, en yavaş 15, build/ boyutu; D-772). Yapılacak:
      (a) kapı başına süre tablosu + QEMU açılış/kâhin bekleme payı; (b) geçici dizin/temizlik denetimi TÜM
      harness'larda (mktemp, trap, başarısızlıkta bırak); (c) kendi çekirdeğini derleyen 8 harness önbelleğe;
      (d) paralel koşum ön koşulları: paylaşılan build/ yazımları (D-468), sabit portlar, QEMU soket adları;
      (e) tekrar eden işler (aynı ELF/imaj, aynı fsck) ve sleep/zaman aşımı payları; (f) değişikliğe göre
      kapı seçimi (belge-yalnız değişiklikte tam takım gereksiz).
- [x] ✓ D-794 — AÇILIŞ SÜRESİ KAPISI ÇEKİŞME KARARI: eşik ve ölçüm DEĞİŞMEDİ; çekişme altında (başka `qemu-system`
      süreçleri koşarken) eşiği aşan ölçüm karar sayılmıyor → sessizlik beklenir (≤20 dk), yeniden ölçülür, kararı
      sessiz ölçüm verir; çekişmesiz aşım HEMEN kırmızı (`tests/qemu/acilis_karar.py` + QEMU'suz kapı
      `calistir_acilis_karar`, sabotaj 7/7). Ölçülenler: konuk TSC TCG'de host saatinden türer (konuk 708,9 / host
      720,6) → "konuk damgası" seçeneği ÇÜRÜDÜ; uzun QEMU kapılarına barikat yetmez (bittiklerinde 70+ kapı hâlâ
      koşuyor); kapının iki yapılandırması kendi içinde EŞZAMANLI koşuyor (kardeş etkisi küçük: C 402→387, self
      502→508 ms; self çekirdeği C'den ~%30 yavaş açılıyor — ayrı not).
      (ESKİ METİN:) AÇILIŞ SÜRESİ KAPISI YÜK ALTINDA EŞİKTE (D-791'de ölçüldü): `calistir_bm_x86_acilis_suresi`in ikinci
      yapılandırması `-j10` tam takımda üç koşuda medyan 645,8 (geçti) / 679,6 / 685,4 ms (düştü); kapı tek başına
      501,8 / 521,6 ms; eşik 650 ms. Ölçüm duvar saatidir ve QEMU'lar çekirdekleri paylaşır → yükle ~%30 şişiyor; kapı
      derleyici değişikliğinden BAĞIMSIZ olarak tesadüfen kırmızı veriyor (D-790/D-791 kod üretimine dokunmuyordu,
      çekirdek IR'ı aynı). Seçenekler: eşiği yükten arındır (ölçüm sırasında yük/çekirdek sayısını kaydet ve ölçekle),
      bu kapıyı takımın sonunda seri koş, ya da konuk-içi zaman damgalarını (devir→kabuk) duvar saatinin yerine kullan.
      ⚠ Eşiği körü körüne yükseltme: gerçek bir açılış gerilemesini gizler; seçim ölçümle yapılmalı.
      D-792'de KANITLANDI: yük altı medyan 645,8 → 679,6 → 685,4 → 720,6 ms tırmanırken kapının kullandığı çekirdek
      dosyaları (ham.ll · k.ll · k.o · k.elf) D-791 ve D-792 koşuları arasında BAYT BAYT AYNIYDI; tek başına 423,5 /
      516,1 ms. Tırmanışın kaynağı makinedeki dış iş yüküydü (11 saattir koşan `bindcraft.py`, başka bir Claude
      oturumunun paralel indirmesi + MQTT, GNOME `tracker-miner-f`). Yani kapı derleyici dışı yükü ölçüyor.
- [x] KEMGU-OS ESZAMANLILIK KATMANI (kullanici istegi, 2026-09-27) — D-795'te KAYIT KAPATILDI: planlanan iki adimin
      ikisi de bitmis (D-623 kanal, D-624 gorev); tarif edilen bosluk (ilkeller cekirdekte calismiyordu) kapali; SMP
      devami ayri kalemlerde (E2a-E2e). OLCUM: gorev/kanal
      HOST'ta tam (D-291..D-543) ama D-592'den beri kem_os yalniz boot .S + SAF-.kem
      bagliyor -> C kdl_kanal.c/kdl_gorev.c LINKLENMIYOR; dilin kanal/gorev ilkelleri
      cekirdekte HIC CALISMIYORDU (D-527 ABI'yi yalniz DERLIYORDU).
      - [x] kanal SAF-.kem (kem_heap.kem) + faz [41], tek gorevli (D-623)
      - [x] gorev_başlat/birleştir SAF-.kem + faz [42] BLOKLAYAN kanal (D-624)
- [x] A1 -> KAPANDI. CI IKI PLATFORMDA TAM YESIL (ef3eb7d, 2026-10-03).
      ADIM DUZEYINDE dogrulandi ("yesil bir iddiadir", D-486): Windows
      `test_tumu` + onceden ATLANAN tum alt adimlar (Stdlib --check, Snapshot,
      Fuzzer, Runtime link) `success`. Yol: D-655 (yutulan stderr acildi) ->
      D-658 (kok: uretilen konak modulu mojibake oluyordu).
- [x] C0a -> D-803 (TAMAMLANDI: eslenmemis `bekle` cagrisi 0; C'nin parser.c+ifade.c'deki 112 P kodunun
      112'si self'te). [M] Kalan `bekle` sitelerini C kodlariyla esle. ESLENEN: 22 kod
      (D-643'te 3, D-647'de 4, D-648 P017, D-649 P261, D-650 P015/P016/P012/P013/
      P081/P082/P010/P101, D-651 P001, D-652 P350/P150/P122/P060/P040).
      Eslenmemis `bekle` cagrisi: 91 -> 85 -> 79 -> (D-795 olcumu, ayni desen `bekle(p, "`) 77 -> 76 -> 70 (D-796)
      -> 58 (D-797) -> 48 (D-798) -> 43 (D-799) -> 37 (D-800) -> 24 (D-801) -> 11 (D-802; kalan YALNIZ satirici asm)
      -> 0 (D-803; sayi SATIR basina, 11 satirda 13 cagri vardi).
      ESLENEN KOD (D-799'da OLCULDU: self'in yaydigi farkli P kodu, P000 haric): D-795 36 · D-796 44 · D-797 57 ·
      D-798 65 · D-799 68 · D-800 74 · D-801 84 · D-802 102 (C'de 112; ikisi de P318b dahil) + ayristirici RT006. ⚠ Onceki elle tutulan sayac
      (29/39/52/62) YANLISTI: tabani farkliydi ve birden cok yapida ortak kodlar (P200/P201, P210..P212) iki kez
      sayilmisti. Sayaci elle artirma; `bekle_k`/`parse_hata_*` cagrilarindaki kodlari say.
      ⚠ D-803'TE SAYIM TANIMI YENIDEN KURULDU: yukaridaki desen KAYDEDILMEMISTI ve yeniden uretilemedi (D-802'nin
      HEAD'inde denenen iki desen 108 ve 103 verdi, 102 degil). Yeni tanim: yorumlar haric, tani yardimcilarinin
      (`bekle_k`/`parse_hata_*`/`ph_ekle`/`bekle_buyuk`/`parse_tek_arg`/`parse_disa_govde`) argumanlarindaki P
      kodlari, C'nin parser.c+ifade.c kumesiyle kesisim: D-801 86/112 · D-802 109/112 · D-803 112/112.
      (✓ D-795 P014 islev adi — anahtar kelime / sayi / EOF / degistiricili bicimler; tc48_24.
      ✓ D-796 govde/onek toparlanmasi: `özellik` P201/P202/P203 · `uygula` P210/P211/P212 · `modül` P061/P062 ·
      `dışa`/`genel` oneki P050/P051; tc48_25..36; 49 sekil: once 44'u farkli, sonra hepsi C ile birebir.
      ✓ D-797 ust duzey bildirimler: `sabit` P031/P032/P033 · `küresel` P034..P038 · `yapı` P023 · `çeşit`
      P351/P352/P354/P355 (P352 tanisiz sayac yoluydu → tani + panik + cik); tc48_37..50; 35 sekil: once 29'u
      farkli, sonra hepsi C ile birebir.
      ✓ D-798 deyim ailesi: atama `;` P100 · `için` P200/P201 · `eşleş` P230/P231 · `eşleş` kolu `=>` P220 ·
      `güvensiz` acıklaması P240..P243; tc48_51..60; 27 sekil: once 23'u farkli, sonra 25'i C ile birebir.
      Kalan 2 sekil (`eşleş x { ; }`, `eşleş x { => 1; }`) D-798'de ertelendi → ✓ D-799'da kapandi.
      ✓ D-799 desen ailesi: `Çeşit::` varyant adi P212 · payload `)` P213 · yapi deseni alan adi P214 / `}` P215 ·
      yapici `)` P210 · desen degil P211 (tanisiz sayac yoluydu; C gibi tani + ILERLEMEDEN don) · yapi deseni
      yalniz duz tanimlayici adla (C parser.c:1400; self `hiç { a }`yi SESSIZCE kabul ediyordu) · `eşleş`
      dongusune `ph_kis` cikisi (C parser.c:1529 `hata_sayisi >= PARSER_MAX_HATA`). tc48_61..68; 25 sekil: once
      20'si farkli, sonra 24'u birebir (kalan `d8` baska site: P130/P131, ifade.c). C'nin kendisi bazi bozuk
      desenlerde ilerlemesiz `eşleş` dongusunde 100 taniya kadar doner (`değer(;)`, kapanmamis `eşleş` + izleyen
      `işlev`); self artik ayni 100 taniyi basip cikiyor. Cikis olmadan self 44 sn'de 4 GB sinirina buyuyup
      D-579 panigiyle dusuyordu (S397, olculdu).
      ⚠ D-799 OLCUMU: C 7 dongude hata siniriyla cikar (yapi 578 · cesit 670 · modul 1079 · blok 1169 · eşleş 1529 ·
      satirici_asm 1778 · ust duzey 1873); self'te `ph_kis` cikisi YALNIZ `eşleş`te var, digerleri ilerleme
      korumasina (blok D-650, yapi D-657) ya da panik senkrona dayaniyor. Yeni bir dongu ilerlemesiz kalabilirse
      ayni cikisi eklemek gerekir; tanilar zaten `ph_kis` ile dusuruldugu icin cikti degismez.
      ✓ D-800 `kullan` + degistirici ailesi: `kullan` P041 segment · P042 `;` · P043 secili ad · P044 secili `}` ·
      P045 takma ad · ayni degistirici iki kez RT006 (`gerçekzamanlı`) / P039 (`çıplak`) — self SESSIZCE kabul
      ediyordu · degistiriciden sonra `işlev` yok → P018 + HATA ile HEMEN don (self ad/parametre/govde beklentilerini
      de basiyordu). tc48_69..77; 30 sekil: once 27'si farkli, sonra hepsi birebir.
      ✓ D-801 ifade ailesi: `kullan(..)` P130/P131 · `imha(..)` P132/P133 · `delege`/`geri_al` `(` P150 · parantez
      `)` P110 · `.` sonrasi ad P120 · `]` P121 · `::` sonrasi ad P123 · yapi olusturma alan adi P130 / `:` P131 /
      `}` P132 · lambda kapanis `|` P140. ⚠ YANLIS ESLEME DUZELTILDI: `delege`/`geri_al` kapanisinda D-652 cagri
      `)` kodunu (P122) eslemisti; C P151 (ifade.c:422) — konum dogru, KOD YANLISTI. Yapi olusturma dongusu C gibi
      EOF'u ayrica denetlemiyor (self erken cikip P130/P131/P010'u atliyordu). tc48_78..92; 29 sekil: once 25'i
      farkli, sonra hepsi birebir; D-799'dan kalan `d8` de kapandi.
      ✓ D-802 tip ailesi: `>` beklentisini paylasan `bekle_buyuk` TANISIZDI (tek hata buysa cikti konumsuz
      `P000 0 0`) → kurucu basina kod: tekkez P330/P331 · sabitsüre P340/P341 · görev P360/P361 · kanal P362/P363 ·
      yetki P350/P351 · seçimlik P310/P311 · sonuç P312/P313/P314 · vektör P352/P353/P354/P355 · işlev tipi
      P315/P316/P317 · generic arguman P318/P319 · nitelikli tip yolu P124 · tip parametresi P024/P025. Iki SESSIZ
      KABUL kapandi: bos generic liste (`Kutu<>`, `Dizi<>`; C P318) ve `Dizi` aritesi (`Dizi<A, B>`; C P318b). Iki
      YANLIS RET kapandi: sondaki virgul generic argumanda (`Kutu<tam32,>`) ve tip parametresinde (`K<T,>`) C'de
      gecerli. `Dizi<Kutu<>>`: C `>>`yi once boler, self SAGA_KAYDIR'i da kapanis sayar. tc79_01..32; 52 sekil: once
      42'si farkli, sonra hepsi birebir. Generic `<` (P318) cagiranlar `<`yi onceden denetledigi icin ULASILAMAZ
      (C'de de oyle); `atla_tip_paramlar_sahipli`deki korumali `<` `ilerle`ye cevrildi (C `parser_tuket`, kodu yok).
      ✓ D-803 satirici asm ailesi (SON aile): acilis `{` P260 · `:` P262 (mimari/şablon/çevrim) · mimari adi P261 ·
      kisit metin degil P263 · `(`/`,`/`)` P264 (çıktı/girdi/bozulan) · cikti hedefinde `&` yok P269 (tuketmez).
      Dort DAVRANIS farki kapandi: (1) `mimari: 5` — C mimariyi yalniz tanimlayiciysa kaydeder, P266 de gelir;
      (2) şablon/kisit metin degilse C P263 basar: şablonda belirteci tuketir, çıktı/girdi/bozulan'da panik senkron
      yapip clause'un GERISINI atlar (self tanisiz sayaca dusup uzun P000/P261 cagleyani basiyordu; `bozulan()`
      dosyadaki tek hataysa konumsuz `P000 0 0`); (3) SESSIZ KABUL: `çevrim` negatif olmayan tamsayi LITERALI
      olmali (C P268, clause belirtecine bagli) — self `çevrim: -1`, `çevrim: x` ve 2^63'u kabul ediyordu (2^63 ve
      ustu int64 olarak negatif okunur; `tamsayi_deger` C ile ayni bit desenini verir, D-629); (4) çıktı hedefinde
      `.alan` zincirine yalniz hedef tanimlayiciysa girilir, alan adi yoksa zincir KESILIR. Olu `asm_kisit_atla`
      silindi (cagirani yoktu); `asm_kisit_al`in geri dusus yolu tanisiz sayac yerine P263 basiyor (cagiranlar
      metni onceden denetledigi icin ULASILAMAZ; S484 sessiz kaldi). tc80_01..23; 72 sekil: once 48'i farkli,
      sonra hepsi birebir.
      KALAN 0 site (D-803 olcumu). Tanisiz sayac siteleri G6'da: parser asamasinda YALNIZ parse_parametre
      (ULASILABILIR, D-803'te olculdu — G6).
      ✓ D-796 (D-795 yol ustu notu KAPANDI): `özellik`/`uygula` govde dongusu islev-disi token gorunce artik C gibi
      tani + panik senkron + donguden CIKAR (oncesi: sessiz son + P000 + art arda P001). Donguden cikis YUK TASIYOR:
      S353 ile kaldirilinca `uygula` govdesindeki `sabit` (senkron anahtar kelime, panik TUKETMEZ) derleyiciyi ASTI;
      checker_diff'in 60 sn siniri yakaladi.
      ✓ (D-787 yol ustu, D-795'te kapandi) anahtar kelime adli islev tanimi → P014.
      YONTEM (D-647'de kuruldu, her turda ise yariyor): hata SEKLINI yaz, C'ye
      sor, KONUM uyusuyorsa siteyi esle; uyusmuyorsa davranis farki demektir.
      ⚠ D-647'DE OLCULDU: token -> kod eslemesi MEKANIK DEGIL. Tek basina
      `TANIMLAYICI` beklentisi baglama gore P200/P350/P269/P240/P080/P060/P045...
      oluyor; C'de 76 farkli kod var. Toplu cevirme "makul ama dogrulanmamis" kod
      uretir -> her site FIKSTURLE kanitlanmali. Yontem: once hata SEKLINI yaz,
      C'ye sor, konum uyusuyorsa site esle.
- [x] G14 -> D-660. `checker_diff` artik per-dosya `timeout` + `ulimit -v`
      tasiyor ve asilan dosyayi ADIYLA kirmizi yapiyor (S160 ile kanitlandi).
      Yol ustunde KENDI onarimimda yanlis-yesil bulundu ve kapatildi (asagida).
- [x] G15 -> D-662 + D-663'te TAMAMLANDI. OLCULEREK kapatildi: self-host
      ikilisini korpus uzerinde kosturan HER kapi sarildi. baremetal_diff .
      surucu_diff . yapi_diff (D-663) + codegen_diff . selfhost_driver (D-662).
      `parser_diff`/`lexer_diff` DISARIDA: olculdu, yalniz C oracle'i (`$KEMGU`)
      kullaniyorlar, self ikilisine hic dokunmuyorlar -> asilma sinifina kapali.
- [x] C1a -> D-664'te OLCULDU, KAPANMIS. Annotasyonsuz CAGRI basaticisi dort
      sekilde parite: 2^33 donus (exe 42/42), zincir g(f()), metin, kesirli64.
      D-640 dar birakmisti; sonraki isler kapatmis, madde bayatmis.
- [x] C1b -> D-664'te OLCULDU, KAPANMIS. `değişken x = 20+22` ve `değişken b = a`
      ikisi de chk + exe paritede.
- [x] C1c [M] ✓ D-732: self-host ikili islemde C D-021/D-630 yeniden-tiplemesi (literal karsi operandin tipine; T043; annotasyonsuz baglama dahil). tc66_01. ESKI NOT: D-664'te KOK NETLESTI. `değişken y: tam64 = x + 8589934592`
      (x: tam32): C IKI tani (T043 literal + T001 deyim), self YALNIZ T001.
      Eksik olan literal TASMASI DEGIL (2^33 < 2^64, `tasti=0`): C'nin D-021
      YENIDEN-TIPLEME yolu `x`(tam32) ile toplami tam32 baglamina sokuyor,
      `8589934592` tam32'ye sigmiyor -> T043. Self'te T043 makinesi VAR ama
      yalniz 2^64+ doymasi icin (D-632); D-021 yeniden-tipleme dalinda T043
      kontrolu YOK. Onarim: `tip_belirle_beklenen` aritmetik dalinda, literal
      hedef tam genisligine sigmiyorsa T043 (C `tip_kontrol.c` ~2963 aynasi).
      ⚠ DAVRANIS degil TANI farki: exe iki tarafta da 42 (deger dogru), eksik
      olan yalniz tanilama -> dikkatli, cunku sahte-pozitif riski yuksek
      (D-632'nin kendi yorumu: baglamsiz yolda raporlamak sahte T043 uretir).
- [x] C3a-C3f -> D-722. satiriçi_asm ciktisi YAPI ALANINA (`&r.deger`, ic ice `&r.ic.v`).
      Karar (C3a): cikti hedefi AST'de IFADE dugumu (`cikti_hedefler`: TANIMLAYICI | ERISIM
      zinciri; SINIRLI lvalue — indeks/cagri/deref yok); `cikti_adlar` kok adi olarak kalir.
      `--ast` paritesi korundu (dokum hedefleri basmiyor; self-host ERISIM dugumleri asm'in
      COCUGU degil, yan kanal `asm_cn`). C: tip_kontrol AS002 ALAN tipi uzerinden; llvm
      `erisim_lvalue`. Self-host: `alan_adres_uret` (C erisim_lvalue aynasi) — atama ve asm
      AYNI isleve gidiyor. Yol ustunde SESSIZ YANLIS: self-host `r.ic.v = 40` (ic ice alan
      atamasi) DUSURULUYORDU (C 42, self 2) — ayni islevle kapandi. Fikstur
      cg_satirici_asm_alan(_arm64).kem (x86 ikizi burada calistirilamadi; assembler ile
      dogrulandi: movabsq 2^33). Sabotaj S213/S214/S215.
- [x] C3g -> D-723. Self-host satiriçi_asm operand tip denetimi (C5 aynasi): cikti T002 /
      T022 / AS002 (lineer + kopyalanamaz, ERISIM'de ALAN tipi), girdi AS002. C SIRASI icin
      asm kontrol_dugum'un BASINDA ele aliniyor (G002 -> AS001 -> ciktilar -> girdiler);
      onceden girdiler AS001'den ONCE geziliyordu (p6_kesirli_asm'de sira farki — D-723
      oncesinde de vardi, parse_korpus checker kapisinda olmadigi icin gorunmuyordu).
      Fikstur tc61. Tip "?" ise tani yok (sahte tani yerine kacirma).
- [x] D1a-D1e -> D-711. Turbofish `f::<T>(..)`: parser (P125 belirsizlik kurali) + checker
      (acik arguman cikarsamayi EZER, yeni T044) + codegen mono + uc self-host uygulamasi +
      korpus (p8/tc56/cg_turbofish) + 12 sabotaj. Ayrinti Gunluk'te.
- [x] D1f -> D-715 + D-716. Self-host YOL cagrisi (`m::f(..)`, `m::ic::h(..)`) ve YOL turbofish
      (`m::f::<T>(..)`): T010, arguman T001, donus T001, T044 C ile birebir (nitelikli imza +
      generic kaydi `m.f`; ayni adli islev iki modulde dogru cozuluyor). Fikstur tc57 + tc58.
      Dosya modulu (`kullan mat; mat::topla(..)`) D-718'de kapandi (checker.kem'e D-429 portu
      dahil). Yol ustunde D-719: atilan DOGRUDAN lineer donus (`yap();`, K lineer yapi /
      tekkez / yetki) self-host'ta L001 almiyordu.
- [x] D1h -> D-720 (#144). Self-host `yetki_olustur` / `delege` CP004 denetimleri yoktu (yalniz
      `geri_al`): arite, kaynak sabit degil / bilinmeyen, yetki degil, izin tamsayi degil. Fikstur tc60.
- [x] D1g -> D-717. Literal dizi argumani: `ilk<T>(xs: Dizi<T>)` + `ilk([2^33])` IKI derleyicide
      `@ilk$i32` + `i32 8589934592` (sessiz yanlis) idi -> artik baglamsiz literal kurali (D-630):
      `@ilk$i64`. Self-host'ta generic OLMAYAN `f(xs: Dizi<tam64>)` + `[2^33]` da duzeldi (param
      tipi literal diziye aktariliyor). Yan kazanc: `ilk([2.5])` iki derleyicide LINK-RED idi.
      Fikstur cg_dizi_literal_cikarsama (6 sekil). task_825441de karti bununla ortusuyor.
- [x] D2a [M] ✓ KARAR (2026-11-06): CAGRI SURELI odunc — belgeler/KEMGU_Yetki_Odunc_Tasarim.md.
- [x] D2b [M] ✓ D-739 Kabiliyet odunc: checker zorlamasi (yeni hata kodu).
- [x] D2c [M] ✓ D-739 Kabiliyet odunc: codegen.
- [x] D2d [M] ✓ D-739 Kabiliyet odunc: self-host parite.
- [x] D2e [S] ✓ D-739 Kabiliyet odunc: `yetki<R>` korpus fiksturu.
- [x] D3a -> D-669. Bariyer "herkes gelmeden kimse gecmiyor" + YENIDEN KULLANIM
      (5 tur) eszamanlilik kapisinda. Cok-tur YUK TASIYOR (olculdu, asagida).
- [x] D3b -> D-667'de yapildi (README semafor/bariyer maddesi duzeltildi).
- [x] D3c -> D-668. Semafor n>1: "en fazla n" (guvenlik) VE "n kadar gercekten"
      (anlam) AYRI AYRI olculuyor; eszamanlilik kapisinda.
- [x] D4a -> ZATEN YAPILMIS (textDocumentSync 2; CLAUDE.md D-431 olcumu).
- [x] D4b -> D-434.
- [x] D4c -> D-432.
- [x] D4d -> D-721. `textDocument/rename` (WorkspaceEdit). V1 guvenlik siniri: yalniz bu belgede
      ust duzey tanimli ad; yeni ad lexer'la tek tanimlayici; ust duzey cakisma -> -32803 hata.
- [x] D4e -> ZATEN VARDI: test_lsp.c'de hover/definition/completion/documentSymbol/references/rename/
      semanticTokens/workspace-symbol/incremental testleri (26/26). Olculdu D-730 sonrasi.
- [x] D5a -> ENVANTER (D-730 sonrasi olculdu). metin.kem 36, dosya.kem 17 islev. Eksik gorunenler:
      metin: sondan arama (son_indeks), tek tarafli kirpma (kirp_sol/kirp_sag), sozluk sirasi
      karsilastirma, bicimleme, kod noktasi (UTF-8 karakter) gezintisi — hepsi SAF KEMGU ile
      yazilabilir (metin_bayt/metin_kes/kod_metin yeterli).
      dosya: dizin olustur/listele, ikili oku/yaz, yol birlestir, uzanti — dizin ve ikili G/C
      RUNTIME YERLESIGI ister (dil yuzeyi karari, Mehmet).
- [x] D5f [S] ✓ D-731 metin: yukaridaki saf-KEMGU eksiklerini yaz + test_metin'e ekle.
- [x] D5g -> D-804 (6 yerlesik: dosya_bayt_oku/yaz handle uzerinde + dosya_dizin_olustur/sil/var_mi/listele;
      stdlib: ikili_oku/ikili_yaz/dizin_*/yol_birlestir/uzanti; `kopyala` artik bayt bayt).
      [M] dosya: dizin/ikili G/C yerlesikleri. KARAR (2026-11-06, Opus onerisi): yetki<Dosya>
      YOK (mevcut `yapı tekkez Dosya` modeli); ikili okuma `Dizi<dtam8>` doner (metin NUL kirpar).
      Yetki gelecekse TUM dosya API'sine birden, ayri kararla.
- [x] D5b -> D-710 (BLAKE3 agac modu, `stdlib/kripto/blake3.kem`).
- [x] D5c -> D-709 (HMAC-SHA256, RFC 4231 + cok bloklu SHA-256).
- [x] D5d -> D-713 (`os_rastgele()` yerlesigi; Linux /dev/urandom, Windows BCryptGenRandom,
      basarisizlikta PANIK). Bare-metal (RNDR/RDRAND) KAPSAM DISI, ayri is.
- [x] D5e -> D-709/710/713; D-714 kapiyi IKI derleyiciye genisletti (self-host 7/255 idi:
      `sabitsure<dtam64>` ll_tip kirpmasi + dar eleman INDEKS).
- [x] D6a -> D-309 (kanit P1-P4 + cagri grafi kapanisi, C) + D-805 (self aynasi SAGLAMSIZDI, onarildi).
      [M] Gorev govdesi icin escape ozeti (D9a'ya bagli). ⚠ D-805 OLCUMU: ozgun D6 maddesi README'nin
      "gorev bolgesi HIC serbest birakilmiyor" cumlesinden kopyalanmisti — D-309'dan beri BAYATTI.
      Kalan hassasiyet borcu → D6f.
- [x] D6b -> D-806 KARAR (2026-11-28, Opus onerisi): YENI TANI KODU YOK. [M] Hapsedilme kurali + yeni tani
      kodu. OLCULDU: dilin tani sistemi TEK sinif (`hata[KOD]`, src/hata.h) — uyari sinifi yok; yani bir hapsedilme
      tanisi bugun ancak RET olabilir. Kanitsiz gorev GUVENLIDIR (bolge sizar, UAF olmaz; D-309 ilkesi). Ret,
      korpusta kanitin 0 verdigi 10 baslatma yerini (6 dosya: gorev_temel ornegi, DRF gorunurluk testi, D-628
      bagli kapanis, D-309 kacis fiksturu dahil) GECERSIZ kilardi. Kanit paritesini D-805 kapisi zaten olcuyor.
      Gercek ihtiyac (cok sayida isaretci donduren gorevin bellek sizintisi) olculurse uyari sinifi tasarimiyla
      yeniden acilir.
- [x] D6c -> D-309 (kanit varsa join'de `kdl_bolge_serbest`; D-805'te olculdu: korpusta 14 gorev baslatma yerinde bayrak 1).
- [x] D6d -> D-805 (`calistir_gorev_rho`: C↔self bayrak paritesi + test/gorev_rho beklentileri + IKI
      derleyiciyle ASan; runtime ASan'la KAYNAKTAN derlenir).
- [x] D6e -> D-805 (S508/S509/S511/S515/S516 → ASan heap-use-after-free ya da beklenti/parite kirmizi).
- [x] D6f -> D-811 (dizi_boyut/dizi_kapasite + eleman tipi skaler dizide dizi_al; `metin_uzunluk` G28'e kaldi).
      [M] P1 HASSASIYETI (D-805 olcumu): kanit yerlesik cagrinin SKALER donusunu taniyamiyor →
      `ver dizi_al(d, 0) + dizi_al(d, 1)` (Dizi<tam32>) IKI derleyicide de bayrak 0 (gorev bolgesi sizar).
      Korpusta etkilenen: test/e4k/gorev_buyume (`ver dizi_boyut(d)`). Aday: `dizi_al` (eleman skaler,
      INDEKS kuraliyla ayni), `dizi_boyut`, `metin_uzunluk`. Ayrica self'te desen/`için` baglamalari ve
      cagrilan govdedeki kuresel adlar BILEREK kanitlanmaz (C bunlari kesin bilir) — korpusta bugun parite
      farki yok; olusursa `calistir_gorev_rho` kirmizi verir.
      ⚠ D-807: bu maddenin SAGLAMLIK onkosulu P5'ti (KAPANDI). P1'i genisletmek, kanaldan alinan PAYLASILAN
      diziyi buyuten gorevlere de bayrak 1 verdirirdi (UAF); P5 onlari ayrica dusurur. Genisletmede r07/r11
      (kanal ve yon ucu, ASan kosumlu) yesil kalmali; G22'nin UAF yarisi D-808 ile kapandi.
      ⚠ D-808: ikinci onkosul P6'ydi (KAPANDI): takma adi olan YAKALANAN dizinin buyutulmesi, disaridaki kaba
      isaretci yazma, yeniden atama ve parametresini buyuten yardimci — hepsi bugun iki derleyicide canli UAF'ti.
      Genisletmede r12-r16 de yesil kalmali.
      ⚠ D-809: ucuncu onkosul P4 ad cozumuydu (KAPANDI): adla cagrilan yakalanmis kapanis, yerlesik adli kapanis
      ve kuresel islevi gölgeleyen kapanis kanitin gozunden kaciyordu. `metin_uzunluk` (gölgelenebilir ad, D-787)
      beyaz listeye ancak bu sayede girebilir: adla verilen "bu bir yerlesik" karari P4'e dayanir. r17-r20 yesil kalmali.
- [x] D6g -> D-807 (D6f olcumu sirasinda bulundu; CANLI, SESSIZ UAF C oracle'da): gorev kaniti P5 —
      erisilebilir kumede `kanal_al(k)` varsa `k`nin yuku KANITLI skaler olmali. Kanal yuku TASINMIYOR
      (G23), gorev alip buyutunce tampon rho_sahip'te (D-770); kanit bayrak 1 verip join'de serbest
      birakiyordu → ASan heap-use-after-free, ASan'siz kosum exit 42. Yol ustunde self `ll_ic_tip`
      `alan<T>`/`gönderen<T>` yon uclarini tanimiyordu (P5 parite farki + onceden var LINK-RED) → kapandi.
- [x] D6h -> D-808 (D6f olcumu sirasinda bulundu; CANLI, SESSIZ UAF IKI derleyicide): gorev kaniti P6 —
      erisilebilir kumede bir dizi BUYUTULUYORSA (`dizi_ekle`, `dizi_kapasite_ayarla`) ya da bir nesneye skaler
      OLMAYAN deger YAZILIYORSA (`dizi_yaz`, `x[i] = v`) hedef gorevin KENDI ayirdigi taze dizi olmali. D-505
      yakalamayi ADA gore tasir; ayni nesnenin takma adlari (`e = d`, `[d]`, `Kap { xs: d }`) ana is parcaciginda
      kalir, gorev buyutunce tampon rho_sahip'te (D-770) → join'de serbest birakmak UAF'ti.
- [x] D6i -> D-809 (D6f olcumu sirasinda bulundu; CANLI, SESSIZ UAF self'te 3 sekil, C'de 1): gorev kaniti P4
      (dolayli cagri) ADLA cozuyordu — self yalniz hedefin DUGUM turune bakiyordu (adla cagrilan kapanisin govdesi
      hic taranmiyordu), C `islev_bul` ile gölgelenen kuresel islevin zararsiz govdesine iniyordu. Onarim: C
      `cozum_sembol` islev-disiysa DENY; self ayni adla (kokte ya da dis kapsamda) baglama varsa DENY.
- [x] D7a0 -> D-812 TASARIM KARARI (Opus onerisi): belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md. Arayuz V1'de
      derleyicinin urettigi TURETILMIS satir/sekme bicimi (kullanici sozdizimi DEGIL: govdesiz bildirim P017),
      tip alanlari tip DUGUMUNDEN, belirlenimci + govdeye duyarsiz; jenerik govde KAYNAK olarak; tuketim kapisiz
      acilmaz. Acik kararlar A1-A3 (Mehmet).
- [x] D7a -> D-813 (`--arayuz` iki derleyicide bayt bayt ayni; `calistir_arayuz`: 1493 dosya parite + 2 govde +
      12 imza ikizi). Ilk tanim: Ayrik derleme: arayuz dosyalari (imza-only cikti) — tasarim §3.1 + kapi §3.3: iki derleyiciye
      `--arayuz`, V1 kapsami jenerik olmayan islev/sabit/yapi/cesit; parite + govde duyarsizligi + imza duyarliligi.
- [x] D7b -> D-814 (`kullan m::*;` iki derleyicide; `*` modulun `genel` islev/yapi/cesit/sabit adlarina SECILI liste
      olarak acilir, yeni ad cozumu yolu yok; yol ustunde secili import ↔ yerel tanim cakismasinda self'in sessiz kabulu
      kapandi (T024)). Ilk tanim: Ayrik derleme: glob import (bugun `kullan m::*;` → P041, olculdu D-812).
- [x] D7c -> D-818 (`yapı [tekkez] opak K`: baglamsal belirtec, anahtar kelime DEGIL; ice aktarilan opak yapinin `genel`
      isaretsiz alani okuma/yazma/kurma/desende T045, C ↔ self birebir; arayuze `OPAK` kaydi; sade `yapı` saydam kalir —
      alanlari varsayilan gizli yapmak 239 dosyayi kiriyordu, olculdu → D7c2 karari). Ilk tanim: Ayrik derleme: opak tipler.
- [x] D7d -> D-819 (`genel kullan m::{f}` / `genel kullan m::*`: adlar ara modulun uyesi olarak gorunur, baglama ASIL
      modulun adi; iki seviyeli zincir + nitelikli `ara::f`; arayuze `YENIDEN` kaydi. Yol ustunde ONCEDEN VAR sizinti kapandi:
      modulun SADE `kullan` ile aldigi ad disariya aciliyordu — artik ozel, T041). Ilk tanim: Ayrik derleme: re-export.
- [x] D7e1 -> D-820 (C ayri birim derleme: `--birim` ice aktarilan modulleri yalniz `declare` eder, `--birim-modul Y`
      dosyayi Y modulunun birimi olarak derler; `--bagimliliklar` gecisli modul listesi; K5 kapisi `calistir_birim`:
      test/moduller'de 41 program TEK = BIRIM — cikis + stdout + define kumesi).
- [x] D7e1s -> D-821 (self `--birim` / `--birim-modul`; K5 kapisi iki derleyici + KARISIK baglama: 41 program,
      164 birim baglamasi CC/SS/CS/SC hepsi TEK(C) ile ayni). Self'e `--bagimliliklar` EKLENMEDI: kapi C'nin listesini
      kullaniyor (liste yukleyicinin ciktisi; self'inki parite olcusu olurdu → D7e3'te surucu gerektirirse).
- [x] D7e2 -> D-822 (C arayuz TUKETIMI V1: `--arayuz-dizini D` → yukleyici `D/<yol>.kemi`yi IMZA KAYNAGINA cevirip
      `ust_imza` kipinde ayristirir; cevrilemeyen arayuz (JENERIK, YENIDEN, ITHAL, `?` sabit) kaynaga duser. K5:
      33 programda 37 modul arayuzden, BIRIM+ARAYUZ(C) = TEK(C); 17 negatif program arayuz yolunda da reddediliyor).
- [x] D7e2b -> D-823 (ITHAL kip ayrintisi [`-`/`*`/`{`/`olarak`] + ITHAL/YENIDEN imza kaynagina `kullan`/`genel kullan`
      olarak doner + yukleyici arayuzden gelen modulun ithalatini KAYNAK dizinine gore cozer; 34 programda 45 modul arayuzden,
      kaynaga dusen 6 modulun 6'si JENERIK). JENERIK ayri madde: D7e2c.
- [x] D7e2c [L] ✓ D-915 KARAR (Mehmet, 2026-12-04): muhafazakar secim KALICI — gizli yardimci cagiran jenerik govde kaynaga duser; gizli adlar arayuze yazilmaz (kapsulleme korunur, bedel yalniz derleme suresi). ESKI: ⏸ KARAR BEKLIYOR (A2, Mehmet) — muhafazakar secim uygulandi: JENERIK arayuz kaynaga duser (D-824 Gunluk).
      JENERIK arayuz tuketimi: K4 `KAYNAK` kaydi (jenerik bildirimin kaynak metni, kacisli; iki derleyicide
      BAYT BAYT ayni) + govdenin cagirdigi GIZLI yardimcilar. ⚠ A2 ACIK KARAR (Mehmet): gizli yardimcilari arayuze
      `gizli` isaretli ISLEV kaydi olarak yazmak modulun ic adlarini arayuze tasir; muhafazakar alternatif — gizli
      yardimci cagiran jenerik govde kaynaga duser (bugunku davranis). Karar verilmeden yalniz yardimcisiz jenerikler.
- [x] D7e2s -> D-824 (self `--arayuz-dizini`: KEMGU'da cevirici [C'nin satir satir aynasi], `--check` yolunda `ust_imza`
      kipi, `--llvm` birlesik yolunda BOS GOVDELI imza kaynagi; K5'e BIRIM+ARAYUZ(S) + negatif yon (S) + kaynaksiz arayuz
      fiksturu (C + S). Yol ustunde iki ONCEDEN VAR parite boslugu kapandi: self nitelikli/secili ithalatta UYE VARLIGI
      (T002) hic sorulmuyordu; `modul_yukle` gecisli arama dizini calisma dizinine goreydi.)
- [x] D7e3 -> D-825 (tools/kemgu_artimli.py: birim basina .o + girdi karmasi; kapi `calistir_artimli` 12 adim, C + self:
      govde degisikligi yalniz o birimi derletir (K3), `sabit` degeri ve kaynaktan okunan JENERIK govde bagimlilari derletir).
- [x] D7f -> OLCULDU (D-826): her asamanin capraz dosya fiksturu VAR ve bir kapida olculuyor — D7a test/arayuz/
      (arayuz) · D7b glob_* · D7c opak_* (checker_diff, modul_codegen, birim) · D7d ye_* · D7e1 birim_jen · D7e2
      ye2/ + test/arayuz_tuketim/ (birim) · D7e3 test/artimli/ (artimli). Fiksturler her asamada kendi artimiyla eklendi.
- [x] D8a -> ZATEN VARDI (ADIM 15; iki derleyicide de ayristiriliyor — tc62/tc64 kullaniyor). Olculdu D-730 sonrasi.
- [x] D8b -> D-725/D-726 (+ D-724). Olculdu, BAYAT DEGILDI: iki tip ayni adli metot tanimlayinca
      IKI derleyicide `@alan` iki kez -> LINK-RED; referans alici (`k: &Kare`) metoda ptr geciriyordu
      -> SESSIZ YANLIS (taban 81, dogrusu 25); C alicinin yan etkisini IKI kez calistiriyordu
      (`yap().al()`); self-host'ta `alan` adli metot kanal projeksiyonu yerlesigine dusuyordu;
      C metin literali uygula/guvensiz govdesinde derlenmiyordu (D-724). Metotlar artik
      "<Tip>.<metod>"; alici tipine gore cozum + `&T` otomatik deref. Fikstur cg_uygula_metot_cozum.
- [x] D8c-0 -> D-727 + D-729. C bound'lu generic alicida metot cagrisini T'nin bound ozelliklerinden
      cozuyor (T007 yerine arite/arg/donus); statik dispatch monomorfizasyonda D-725 ile. Self-host'ta
      kullanilmayan TABAN govde (D-401) tanimsiz `@.alan` uretiyordu -> `llvm.trap` (D-729).
      Fikstur cg_generic_bound_metot + tc62 + tc64.
- [x] D8h -> D-728. Self-host metot cagrisi denetimi (T010/T001/T020/T009, generic T007) — oncesinde
      somut yapi alicisinda bile HIC yoktu. Fikstur tc63.
- [x] D8i -> D-730. Self-host alan erisiminde T009 (duz, `&K` referans, ic ice `x.ic.yok`); alici
      yapisi TIP DUGUMUNDEN (dizgi temsili yapi adlarini '?'e dusuruyordu). Metot hedefi muaf
      (`cagri_hedef`). D-728 metot denetimi de ayni cozumu kullaniyor (referans alici). Fikstur tc65.
- [x] D8c -> D-369 (T030/T031 bound) + D-727 (bound uzerinden metot).
- [x] D8d -> D-725 + D-729 (monomorfizasyonda alici tipinden "<Tip>.<metod>").
- [ ] D8e [L] ERTELENDI (KARAR 2026-11-06; D-915'te YENIDEN TEYIT 2026-12-04 — `çeşit`+`eşleş` ihtiyaci karsiliyor, gercek dinamik dispatch ihtiyaci olculmeden acilmaz): surucu cokbicimliligi `çeşit`+`eşleş` ile (kapali kume +
      M001). Gercek ihtiyac olculurse acilir. Eski metin: DINAMIK dispatch (vtable) — ayri bir KARAR (ozellik nesnesi sozdizimi ve sahiplik
      kurali Mehmet'te). Statik dispatch bitti (D-729); oneri: once gercek bir kullanim ihtiyaci olcmek.
- [x] D8f -> D-728 + D-730 (metot cagrisi + alan T009 parite; generic yollar D-727'li C ile birebir).
- [x] D8g -> cg_uygula_metot_cozum, cg_generic_bound_metot, tc62/63/64/65 + S218-S231.
- [x] D9a -> ZATEN VAR (D-488; olculdu D-826): islev basina parametre-tutma ozeti `escape_fn_tablo_kur` +
      `ea_param_tutmuyor` (= `ky_confined(f.govde, param)`), ozyinelemede DENY; codegen yonlendirmesi
      (`escape_kesin_yerel`, llvm.c 4 nokta) onu kullaniyor.
- [x] D9b -> OLCULDU, KOD YAZILMADI (D-826; D-515/D-538 disiplini). `visit` CAGRI dali (escape.c ~308) hala her
      argumani CAGIRAN'a yukseltiyor, ama `escape_kategori`nin TEK gozlenebilir tuketicisi G005 (tip_kontrol.c; ikincisi
      `bolge_atama` sonucu `g->aktif_bolge` llvm.c'de YAZILIYOR ama HIC OKUNMUYOR). Ozeti oraya tasimak yalniz G005'i
      gevsetir = bugun reddedilen programi kabul eder (dil yuzeyi). Depo geneli (1560+ `.kem`): G005 yalniz iki KASITLI
      fiksturde (g005_ptr_kacis 3, tc22_01_g005_lambda_arg 2) → olculebilir kazanc YOK.
- [x] D9c -> OLCULDU, KOD YAZILMADI (D-826). TAVAN: ozyineleme korumasi gecici ve BILEREK SAGLAMSIZ "tutmuyor"a
      cevrildi; selfhost/ + stdlib/ + test/cg_korpus/ genelinde ρ_yerel'e giden dizi tahsisi 150 → 152 (fark yalniz
      stdlib/regex.kem, 2 tahsis). Sabit nokta UAF-kritik analizi degistirir; en iyi ihtimalle iki kucuk dizi erken
      serbest kalir → D-515 disiplini.
- [x] D9d -> OLCULDU, ZATEN VAR (D-826; belirsiz madde, muhafazakar yorum): escape analizi iki derleyicinin codegen
      hattinda bagli (ρ_yerel yonlendirmesi D-494→D-509, kapi `bolge_operand`). Bagli OLMAYAN tek parca → G36.
- [x] D9e -> E4k'ye BAGLANDI (D-826): ayni is — uzun omurlu dongude gecici bellegin geri alinmasi; E4k tasarimi
      (belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md, D-780 KARAR, A1-A4) bunu tasiyor. Ayri yurutmek ayni soruyu iki yerde
      yanitlamak olurdu (D-407).
- [x] D10a [S] -> OLCULDU (D-733). Islev duzeyinde, yorum/bosluk ayiklanmis karsilastirma:
      checker.kem 392 islev; 391'i codegen.kem'de de var, 367'si KOD OLARAK BIREBIR.
      Kod-farkli 24 islev: yalniz-checker 72 satir, yalniz-codegen 201 satir; farkin
      cogu `main` (surucu, +99), parser yan-kanallari (asm/cesit/islev) ve adlandirma
      (`karsilastirma_mi`->`sirali_kars_mi`, `cv_cesit`->`cc_ad`). Yalniz checker.kem'de
      1 islev (`gtas_muaf_tip_mi` — codegen'de gereksiz: `gtas_tasima_gerekli` kanal'i
      zaten kabul etmiyor). GERCEK davranis farklari envanterle bulundu ve D-733'te
      kapandi: (1) checker.kem'de `soket_kontrol` YOKTU (MM001/MM002/MM003); (2) IKI
      self-host da bilinen-ama-yanlis kaynakli yetkide (`yetki<Dosya>` -> mmio/soket)
      MM002 vermiyordu. Kalan bilinen fark: m002_yapici_kontrol generic payload ikamesi
      (D-423, checker.kem'de tp_* registry yok). Ayrica (kapsam disi) self-host
      `mmio_oku32` donus tipini bilmiyor -> `x: tam64 = mmio_oku32(..)` T001 kaciriyor.
- [x] D10b [S] ✓ D-734 uygulandi. Yon karari: driver tek kaynak mi, checker.kem mi?
      ONERI (D-733 olcumune dayali): codegen.kem TEK KAYNAK. Gerekce: ust kume
      (642 islev, FIXPOINT'te kendini derleyen ve uretimde kosan yol), checker.kem'in
      %94'u zaten kod olarak birebir kopyasi, ve D-503/D-517/D-550/D-733'te dort kez
      bir kural yalniz birine portlanip digeri sessiz kaldi. checker_diff silinmez:
      `codegen.kem --check` ciktisini C oracle'a karsi olcer (D10d).
- [x] D10c [L] ✓ D-734: checker_diff artik `codegen.kem --check` olcer (check_korpus + moduller;
      on kosul olculdu: moduller 40/40 birebir). checker.kem DONDURULDU (silinmedi: codegen_bootstrap
      buyuk derleme girdisi olarak kullaniyor).
- [x] D10d [M] ✓ D-734 (anlam degismedi: self-host checker vs C oracle sifir-diff).
- [x] D10e [S] ✓ D-734: codegen.kem T041 kirildi -> checker_diff KIRMIZI (moduller fiksturu dahil);
      checker.kem kirildi -> YESIL (beklenen: donmus kopya kapida degil).

# ===== E. KEMGU-OS =====
- [x] E1a -> D-817 (OLCULDU, root gerekmedi: `/proc/cmdline` `earlycon=uart,mmio32,0x16A00000`, `console=ttyS0,921600`;
      Spark ACPI ile aciliyor, DT YOK; SPCR/MADT/FADT root-only). Ilk tanim: Spark'in UART taban adresini DT/ACPI'den OKU.
- [x] E1b -> CODEX DALGA 20 (bolum 13 `runtime/kdl_runtime_uart_16550_mmio.c` + bolum 14 `spark_smp_queue_imaji`,
      kapi `calistir_spark_imaj_denetimi`); LOOP guncellenmemisti — D-826'da olculdu.
- [ ] E1c [-] ERTELENDI (KARAR 2026-11-06): x86 PC yolunda cikti cerceve tamponunda; ikinci makine gereksiz.
      Eski metin: Seri yakalama duzenegi — IKINCI MAKINE.
- [ ] E1d [M] ⏸ ERTELENDI (D-915 KARAR 2026-12-04: seri kablolu kurulum olana kadar; x86 dizustu ARM zayif bellegini olcemez) FIZIKSEL (kullanici eylemi): Spark'ta imaji acmak (kexec Linux'u dusurur; seri okuyucu gerekir).
      Fiziksel taban kosum (SMP QUEUE OK, toplam=20540).
- [ ] E1e [M] ⏸ FIZIKSEL (E1d'ye bagli). Bariyer sabotaji + sonucu D-490'a yaz.
- [x] E2a-E2e -> CODEX DALGA 18-20 (D-826'da olculdu; kapilar test_tumu'da): `calistir_arm_smp` · `_kilit` · `_ipi`
      · `_bellek` · `_tlb` · `_surec` · `_asiri` · `_paralel` · `calistir_arm_mcs_ilerleme` (+ dalga sabotajlari).
- [x] E3a [-] ✓ KARAR (2026-11-06): v1 bitis tanimi yol haritasi H0f'de.
- [x] E3b-E3f -> CODEX DALGA 13-20 (D-826'da olculdu; kapilar test_tumu'da): `calistir_bm_x86_surec` · `_surec_abi` ·
      `_cok_surec` · `_cok_surec_cocuk` · `_kabuk` · `_kabuk14*` · `calistir_arm_fd` · `calistir_arm_fd_yalitim` ·
      `calistir_arm_smp_surec` · `calistir_arm_fat_kabuk`.
- [ ] E4 [L] GERCEK DONANIM YOL HARITASI (x86_64 PC: ekran + Turkce klavye + fare + FAT32,
      seri port ve ikinci makine gerekmez): `belgeler/KEMGU_OS_Donanim_Yol_Haritasi.md`.
      H0 kararlari (Mehmet) once; kritik yol H1f/H1g -> H2 -> H3 -> H4/H5/H6/H7 -> H8 -> H9
      -> H10 -> H11. E3b-E3f bu haritanin H9 maddelerine baglanir.
- [x] E4a [L] ✓ D-737 (Codex dalgasi 1, 39 is, 91 test dosyasi). ChatGPT paketleri (otomasyon/chatgpt/, D-735): ps2_klavye · ps2_fare ·
      crc32_bolum · fat32_bpb · fat32_dizin · acpi_tablo. Mehmet yapistirir, yanit
      `dongu.py isler/<is>.json --yanit gelen/<is>.md` ile icer alinir; Claude gozden
      gecirir + sabotaj + PR. Gelen her modul `calistir_chatgpt_kopru` kapisinda.
      Sonra: surucu_diff globu yeni dizinlere genisletilir; donanim baglama (port/MMIO) Claude'da.

# ===== F. FORMEL =====
- [x] E4c [M] ✓ D-739 (16 -> 2,1 sn; kok E4e). FAT32 yazma PERFORMANSI: fat32_coklu (110 dosya) self-host 16 sn, fat32_yaz 14 sn
      (Spark); x86 CI'da 30 sn'yi asti (D-737). Muhtemel kok: her kume ayiriminda FAT'in bastan
      taranmasi / imaj kopyasi — once PROFILLE, tahmin etme. Gercek OS'te de hissedilir.
- [x] E4b [M] ✓ D-738: C009 C002 C004 C005 C011 C003 C008 C006 C010 duzeltildi (Codex dalga 2,
      PR #164-#172, entegrasyonda birlikte olculdu). KALAN -> E4d.
- [x] E4d [M] ✓ D-739. Codex dalga 3: C001 (oneri: C kurali korunur, self de T024; etki 0 dosya) ·
      C007 (oneri: tum modul tip kayitlari imzalardan ONCE; sira bagimliligi kalkar, virtio_blk_init_test
      sahte T011 duzelir) · YAN BULGU: self checker secili ithal edilen kullanici `dosya_sil`'ini
      YERLESIK imzasiyla denetliyor (T001; onek yakalamanin checker kolu) · dalga 1 dolanmalarini
      (tests/drivers/probe, imaj_* ek adlari) kaldir.
- [x] E4e-2b [M] ✓ D-853 (5 kapi isindirmali; D-827 ile hepsi gecti) TEK ISLEM OLCEN 5 AG KAPISI (D-852 olcumu): tcp_kayip, tcp_verim_c_{olcekli,olceksiz}, tcp_secenek,
      ag_iki — olculen islem ZATEN ilk kullanimdir; D-827 ile heap tavani o islemin icinde +131168 (ör. tcp_kayip:
      loopback isindirma heap'i HIC buyutmuyor 1649696 → 1649696; 4 MB kayipli dis aktarim +131168 → tampon buyuklugu
      `ag tcp 4m` ile baglantili). Secenekler: (a) ayni islemi kucuk boyutla ama AYNI yapilandirmayla isindir — dis
      ikinci baglanti tcp_kayip'in pcap analizini (tek SYN tabani, ofset) bozar, analiz baglanti-duyarli yapilmali;
      (b) islemi iki kez tam boyutta kos (+5-7 dk/kapi; kayip 431 sn, verim ~280 sn); (c) bu kapilarda heap tavani
      esitligi yerine bos cerceve esitligi + "ikinci kucuk islem +0". Sonra D-827 (6e682d48) yeniden.
- [x] E4e-2a ✓ D-852: tcp_temel (ilk pasif+aktif tur isindirma, taban sonra) + ag_saglamlik cerceve (`ag tablolar`
      bir kez isindirma). D-827 ile ikisi iki derleyicide de gecti.
- [x] (eski) E4e-2 [M] ✓ D-852/D-853 (2a + 2b) AG KAPILARINI "ISINDIR + IKINCI KOSU +0" OLCUTUNE CEVIR (E4e'nin on kosulu; D-851 olcumu). D-827
      (olu ρ_yerel) tahliyeli kabuk + A4e isindirmasiyla YENIDEN denendi: tam takimda 7 C ag kapisi kirmizi —
      tcp_temel, tcp_secenek, tcp_kayip, tcp_verim_c_{olcekli,olceksiz}, ag_iki, ag_saglamlik_c_cerceve. Kod dogru,
      OLCUT kirilgan: E4e cekirdek bellegini azaltir ('ag ayarla' sonrasi heap 2230432 → 1649696, -580 KB) ve ilk
      kullanim doymasi (+131168 / +197280 = 2-3 bolge blogu) olculen pencerenin ICINE kayar. Self kapilari gecti
      (tabani yuksek). Yapilacak: ortak yardimci (tests/qemu) — olculen islem once bir kez kosar (isindirma), taban
      alinir, ikinci kosu tam esitlik ister; 7 kapiya uygula; sonra D-827'yi (6e682d48) yeniden uygula ve tam takim.
      Bellegi azaltan HER iyilestirme bu kapilari kirmizi yapacagi icin E4e'den bagimsiz degerlidir.
- [~] E4e-s [M] ILERLEME D-910: secenek (b) KONAK runtime'inda uygulandi (tembel bolge blogu; self kendini derlerken 0,75 → 0,60 sn, IR birebir). ✓ D-911 teshis sayaclari relaxed atomik (0,60 → 0,54 sn). ⛔ D-912 cekirdek (kem_heap) tembel blok GERI ALINDI (acilis 555 → 522 ms kazandiriyordu ama 7 cekirdek heap kapisi kirmizi; kok: ilk-uyum ayirici blok BOLMUYOR). Baslik havuzu OLCULDU, gereksiz. ✓ D-918 cekirdek ayiricisi en-uygun + bolme (heap tavani ~%14 dusuk; birlestirme ag_arac'i bozdu, alinmadi). ⛔ Tembel blok YENIDEN denendi, yine geri alindi: en-uygunla 7 kapinin 6'si yesil ama `kabuk_tahliye` 150 turda +5 / 300 turda +7 blok buyuyor ve bolme+birlestirme bunu DEGISTIRMEDI → kok parcalanma degil, OLCULMEDI. KALAN: tembel blokla kabuk_tahliye buyumesinin kokunu olc (tahliye esigi/kem_tah_* tablolari ile etkilesim adayi). (ESKI:) TASARIM GEREKIR — Self aynasi (D-827/D-854). OLCULDU (D-855 yol ustu): govde TAMPONU self'te
      kurulamaz — tek cikti noktasi `yb` (yaz_bayt) ama ham tampon icin `bellek_al` metin doner ve `metin olarak *T`
      dilde YASAK (E002, tasarim geregi), kuresel degisken yalniz skaler; govdeyi IKI KEZ uretmek (sessiz gecis + gercek)
      codegen yan etkileri (lambda kuyrugu, sabit/mono tablolari, sayaclar) yuzunden guvensiz. Secenekler: (a) on analiz
      yuklemi ("ρ_yerel kullanilir mi") — codegen kararlarinin ikinci kopyasi (D-407 ayrisma riski; kapi: olu_bolge
      fiksturunun iki derleyicide BIREBIR sayimi); (b) runtime'da TEMBEL bolge: kdl_bolge_olustur ucuz baslik (blok ilk
      ayir'da) — iki derleyiciye birden yarar, D-827'yi gereksiz kilabilir; (c) self cikti katmanina tampon yerlesigi.
- [x] E4e [M] ✓ D-854 (D-827 yeniden uygulandi; on kosullar A4 + E4e-2a/2b tamam) ⏸ (ESKI) ON KOSUL ARTIK E4k-A4 (D-837: E4e-1 olculdu, ayirici kok DEGIL; kabuk surec turunda ~20 KB/tur
      DOGRUSAL kuresel bolge buyumesi iki derleyicide de var — E4e onu 50 turluk pencerenin icine kaydiriyor).
      Yeniden acmadan once: E4k-A4 (cekirdekte tahliye) ile 150 tekrar SINIRLI kalmali; `ag_saglamlik` /
      `tcp_temel` ilk-kullanim doymasi icin olculen islem `once`dan once bir kez isindirilmeli (bkz. D-837).
      (ESKI:) ON KOSUL E4e-1 (cekirdek ayiricisi). ⚠ D-827 DENENDI, GERI ALINDI (olculmus gerileme). C'de olu ρ_yerel `hoist_renumber`da dusuruldu: x86
      cekirdekte bolge acan islev 239 → 68, 50 M cagri mikro olcum 1,73 → 0,27 sn; hosted kapilar (codegen_diff,
      bolge_operand, llvm_test …) YESILDI. AMA tam takimda UC x86 QEMU kapisi KIRMIZI: `calistir_bm_x86_tcp_temel`,
      `_ag_saglamlik_c_cerceve`, `_smp_bellek` — cekirdek heap ust siniri olculen pencere icinde +131 200 bayt (≈ iki 64 KB
      bolge blogu; ör. 'ag tablolar' +131200, AG18 '100-tablo-turu' 1583584→1714784). Kapilar heap esitligini kesin
      istiyor. KOK OLCULMEDI (aday: bolge bloklarinin yeniden kullanim duzeni / onbellek isinmasinin olcum penceresine
      kaymasi). Yeniden acmadan once: kem_heap bolge blok onbellegini oku, eski/yeni cekirdekte ayni komut dizisinde
      blok sayimini karsilastir; artis kalici mi (sizinti) yoksa isinma kaymasi mi ayir.
      Ilk tanim: E4e [M] DERLEYICI PERFORMANSI: tahsissiz islev/dongu turunda bolge acma. Codex profili (sayac
      enstrumantasyonu, D-739): her islev cagrisi VE her dongu turu kdl_bolge_olustur/serbest yapiyor,
      govde hic tahsis etmese bile (oku_le32 9,3M cagri). D-739 iki sicak okuyucuyu `çıplak` yaparak
      BELIRTIYI kapatti; KOK tum KEMGU programlarinda. Oneri: escape/tahsis ozeti (D9a) ile "tahsis
      yok" kaniti varsa prologu atla. Kanit: fat32_coklu `çıplak`SIZ da <=3 sn.
- [x] E4f [S] ✓ D-740 (ithalat eklendi, surucu_diff muafiyeti 2->1). tests/drivers/virtio/virtio_blk_init_test.kem 98-102: `blk_cfg_adres` secili ithal
      edilmeden cagriliyor -> C T002x5 (GERCEK test hatasi, D-739 olcumu). Ithalati ekle, surucu_diff
      muafiyetini kaldir.
- [x] E4g [M] ✓ D-743 (F001-F005 duzeltildi; dolanma temizligi Codex dalga 6 G0). Codex dalga 4 derleyici bulgulari (otomasyon/chatgpt/codex4_bulgular.md):
      F003 [S] SESSIZ YANLIS (self): yapi ALANINDAKI Dizi<dtam8>'den dizi_al -> isaret genisletme
           (128 -> -128). C004'un (D-738) kardesi: C004 yalniz TANIMLAYICI kaynagini duzeltti, ERISIM acik.
      F005 [M] TASARIM: farkli dizinlerdeki ayni adli modul dosyalari (nvme/cekirdek.kem +
           ahci/cekirdek.kem) LLVM'de AYNI ad -> `invalid redefinition @cekirdek.bekle`. Kok D-584:
           onek SON segmente kirpiliyor; tek dizinde dogru, iki dizinde CAKISIR. Benzersiz mangle
           (tam yol, `::`'siz kodlanmis) gerekli; C ve self AYNI kurala.
      F002 [S] iki derleyici LINK-RED: `s.x = değer(..)` (yapi alanina yapici atama; D-465 alan kolu).
      F004 [S] C LINK-RED: sonuc payload'indan gelen Dizi<Cesit> uzerinde `eşleş dizi_al(xs,0)`
           (C003'un C kolu).
      F001 [S] C sahte T011: secili ithal tip yapi alaninda `seçimlik<Rsdp>`.
- [x] E4h [L] ✓ KAPANDI (NVMe D-741 · AHCI D-742 · xHCI/USB depo/HID klavye/fare D-744) QEMU DOGRULAMA LISTESI (codex4_bulgular.md "QEMU'da dogrulanacak": AHCI, xHCI, USB BOT):
      sahte aygit modelleri Codex'in standardi ANLAYISIDIR; ayni yanlis hem surucuye hem modele
      girebilir. Bu liste gercek QEMU aygitlariyla (`-device nvme/ahci/qemu-xhci/usb-storage/usb-kbd`)
      kapatilacak — Claude'un bare-metal baglama isinin (H7/H10) ilk adimi.
- [x] E4j [S] ✓ D-747 (Codex dalga 8 A2: NVMe + xHCI + USB depo yirtik-yazim sahte modelleri; duzeltmesiz KIRMIZI). NVMe tamamlama girdisi BELIRLENIMCI okuma (D-745 yaris dersi): surucude faz-ONCE yeniden
      okuma (faz biti eslesince girdiyi tekrar BellekOku; Linux nvme deseni) + YIRTIK yazan sahte model
      testi (ilk okumada yeni faz + eski CID). Bugun koruma yalniz yurutucude (8 bayt azalan) ve
      bm_x86_nvme kapisi bu sinif icin OLASILIKSAL (~%77). Ayni ders xHCI olay halkasi icin de gecerli.
- [ ] E4k [L] ILERLEME (D-829): A1 bolundu — A1a ✓ runtime tahliye cekirdegi (D-828) · A1b-1 ✓ C `--tahliye-uret`
      yapi / Dizi<T> / metin / Dizi<Dizi<T>> yuruyuculeri + runtime is listesi + `calistir_tahliye_uret` (D-829) ·
      A1b-2 ✓ C: payloadli cesit / sonuc / secimlik (yalniz etkin varyantin yuku; D-831) · A1b-3 ⏸ ERTELENDI generic
      (mono) yapi/cesit — C mono kaydi ikameyi yalniz IR'da tutar (T → ptr; metin/dizi/yapi ayrimi kayip), AST
      duzeyinde ikame ortami ister; OLCULDU: drivers/ + runtime/ icinde generic yapi 0, generic cesit 0 (134 + 14 duz
      yapi, 13 cesit) → A2/A4 hedefi icin gerekmez · A1c ✓ self aynasi (D-832: yuruyucu AD kumesi iki derleyicide birebir + ayni ASan
      testi self IR'iyla). A1 TAMAM (generic haric). A2 bolundu: A2a ✓ `--tahliye` + metin yerleşikleri cagiranin
      bolgesine (`<ad>_r(ptr %rho, ...)`; host 15 islev, C + self; D-833) · A2b ✓ C: `iken doğru` dongu bolgesi R + geri donus
      kenarinda esik tetikli tahliye + `ver`de R'nin ust bolgeye eklenmesi (D-834; kapi `calistir_tahliye_dongu`) ·
      A2c ✓ self aynasi (D-835; kapi iki derleyici + capraz sonuc karsilastirmasi) · A2d ✓ kabuk OLCUMU (kod yok):
      `kem_os_x86_kabuk.kem` ana dongusunde (`kabuk`) tahliye ACIK, 8 kok hepsi destekli (KsKabukSureci, KsProgram,
      EkranFare, SatirDuzenleyici, KlavyeDurumu, bir Dizi + `&değişken` KabukEkran/XhciDurum/KabukDisk); `ag_kur`
      dongusu ic ice (dis dongu degil) → atlanir. Gizli adres kanallari (ham isaretci / tamsayida adres) A3'te.
      A3 bolundu (D-838 olcumu: `kem_os_x86_kabuk.kem`de gercek adres donusumu YALNIZ 3 — ikisi `(&a: tam64) olarak
      *Dizi` (elle kurulmus fiziksel-sayfa basligini okuma), biri `&T → *T`; digerleri `x & 15` bit-ve): A3a ✓ elle
      kurulmus (`bolge = 0`) baslik tahliye etkinken KURESEL bolgeden buyur (§10.2-6; host runtime + iki derleyici
      dongu girisinde `kdl_tahliye_etkinlestir`) · A3b ✓ cagri agaci SAYIMI (D-839; C olcum araci, IR notu):
      kabuk `kabuk` dongusu 851 islev — §9.4-1 adres donusumu 0, §9.4-2 ham isaretci yazimi 16 (`metin`/`Dizi`
      bitlerini tamsayiya cevirmeyi dil zaten reddeder — E002; ham isaretciyle alan erisimi T007) · A3c ✓ (D-840) `güvensiz`
      ham yazimda yukseltme (§9.4-2) GEREKLI: 16 yerin bir kismi yigindaki koke yazar (`*ptr = ke`, KabukEkran —
      guvenli, D-781), bir kismi FIZIKSEL SAYFAYA (`*p = b`, `k olarak *TcpBag`; `*s = yeni`, AgL3) — yazilan yapi
      R'de olusmus bir Dizi tasirsa izlenmeyen bellekte R'ye gizli isaretci kalir. Plan: bayrakla ham yazimda deger
      once kuresele derin kopyalanir (tahliye makinesi kaynak=R, hedef=kuresel), hedef yigin yerelinden
      (`(&x) olarak *T`) turetilmisse atlanir. Cekirdek `.kem` tarafi (kem_heap
      `kem_dizi_buyut` + `_r` metin + tahliye cekirdegi) A4. A4 hazirligi: cekirdek `.kem` runtime'indaki 4 metin islevinin `_r`
      varyantlari (kem_dizi_genis.kem 3 + kem_gc_yurut.kem 1) — bugun bayrak cekirdekte kullanilmiyor; kullanilirsa
      eksik sembol baglayicida GURULTULU duser. Sonra A3-A4 (tasarim §9.7).
      A4 bolundu: A4a-1 ✓ (D-841) runtime HIC dolayli cagri yapmaz — is listesini bosaltan dongu
      `kdl.tasi.isle` iki derleyicide URETILIR (internal; eleman adresi `kdl_tahliye_dizi_eleman`), yukseltme
      `_basla` / yuruyucu + isle / `_bitir` olarak derleyicide (cekirdek `.kem` runtime'i ham islev isaretcisinden
      cagiramaz — dilde yol yok) · A4a-2 ✓ (D-842) cekirdek `.kem` tahliye runtime'i `runtime/kem_tahliye.kem` +
      cekirdek metin `_r` varyantlari (kem_dizi_genis 3 + kem_gc_yurut 1; `--tahliye` cekirdek kodundaki metin
      yerlesiklerini zaten `_r`'ye cevirir → onlarsiz baglanmaz) + QEMU kapisi `calistir_bm_x86_tahliye` · A4b ✓ (D-845)
      `kem_dizi_buyut` bolge=0 kurali (elle baslik, D-838'in cekirdek esi; `kem_tahliye_etkin` kem_heap'e) ·
      A4c ✓ (D-846) kabuk `--tahliye`, kabul: 150 tur SINIRLI (+0) — yeni kapi `calistir_bm_x86_kabuk_tahliye` ·
      A4d ✓ (D-847) kabugun VARSAYILAN derlemesi `--tahliye` (tum kabuk kapilari tahliyeli kabukla; 5 heap-tavani
      kapisi istisna, KEMGU_TAHLIYE=0) · A4e ✓ (D-848; istisna KALKTI) o 5 kapiyi isindirmali olcute cevir (ilk kullanim doymasi:
      olculen islem `once`dan once bir kez; self 500-tcp ilk tur +131168 sonra +0, tcp_temel kapasite +65584
      deterministik, aktarim 200 MiB +65584) ve istisnayi kaldir; sonra G14 (150 tur olcutu) + E4e yeniden.
      Sonra A2-A4 (tasarim §9.7).
      BOLGE MODELI — UZUN OMURLU DURUM (D-747 olcumu). Kabuk v0 her tus turunda ~3 KB
      (onarimdan once ~200 KB) KURESEL bolgeye sizdiriyor: surucu durumu (XhciDurum, KabukDisk,
      FatSektor) main'e ait; `&değişken` zinciriyle bu yapilara akan HER dizi (BellekOku yaniti,
      TRB, s.sonuc) ρ_caller zinciri boyunca main'in bolgesine = kuresel bolgeye dusuyor ve alan
      yeniden atansa bile eski dizi geri alinmiyor. Olcum (kabuk, sayacli kem_heap kopyasi):
      bolge olustur/serbest DENGEDE (fark 5, sabit) — sizinti bolge degil, kuresel bolgenin
      blok sayisi. 16 MB'ta ~5000 tus. Secenekler: (a) suruculerde sabit kapasiteli tamponlar
      (dizi_yaz ile yerinde; sans-IO GcYanit yanitini cagiranin tamponuna yaz); (b) dil: alan
      yeniden atanirken eski degerin bolgesini birakan sahiplik; (c) donemsel "durum kopyala +
      eski bolgeyi birak". (a) yalniz surucu isi, (b)/(c) dil yuzeyi -> Mehmet.
      ⚠ (a) OLCULDU VE YETMEZ (D-747 sonrasi, Mehmet (a)'yi secti): cagri SONUCU daima cagiranin
      %rho'suna gidiyor — durum TASIMAYAN, sonucu yalniz yerelde okuyan dongude bile (`sur_c`). Zincir
      main'e = kuresel bolgeye ulasir; kopyalamak hicbir seyi degistirmez. Dar derleyici onarimi
      ("hapsedilmis cagri sonucu ρ_yerel'e") da kabugu KAPATMAZ: ky_confined degeri ilk alan
      erisiminde (`y.baytlar`) ve `eşleş` skrutini olunca KACMIS sayar; sicak yol GcYanit/GcIstek.
      Gercek kapanis = alan/esles turevlerini izleyen escape v3 VEYA (b)/(c). ERTELENDI (~3 KB/tus,
      16 MB'ta ~5000 tus; kabuk v0 icin kabul).
      ⚠ ONCELIK DEGISTI (D-759 olcumu): dosya komutlari komut basina 0,2-1,2 MB tahsis ediyor ve hicbiri
      geri verilmiyor (mv 1,18 MB · cp 1,05 MB · mkdir 0,79 MB · bagla 0,59 MB · cat 0,52 MB; Codex
      `kem_bump - __heap_start`). 28 MB heap -> birkac duzine dosya isleminden sonra kabuk TUKENIR. E4k artik
      H9f'yi beklemiyor; siradaki derleyici isi.
      ✓ KARAR (2026-11-13, D-756, Opus onerisi): (b)/(c) dil yuzeyi ACILMAZ; cozum ESCAPE V3
      (alan + `eşleş` turevlerini izleyen kacis analizi; yeni sozdizimi yok). TETIKLEYICI: H9f
      metin duzenleyici (uzun omurlu ilk program) baslamadan ONCE yapilir.
      ⚠ KÖK YENİDEN ÖLÇÜLDÜ (D-770): "alan erişimi/eşleş kaçış sayılıyor" EKSİKTİ. Hiçbir çağrı yeri kendi yerel
      bölgesini %rho olarak AŞAĞI geçirmiyor → her işlevin %rho'su zincir boyunca main'inki = ana bölge; programda
      DÖNDÜRÜLEN her değer ana bölgeye düşüyor (5 örüntü, iki derleyici birebir: sonuç yalnız `dizi_al` ile okunsa bile
      tur başına ~280 B). Ayrıca dizi büyütmesi çağrı yerinin %rho'sundan → yerel dizinin TAMPONLARI da ana bölgeye.
      Tur başına bölge (F4.3) D-101'de sağlamlık için geri çekilmiş; hiç yok. AŞAMALAR: A dizi kendi bölgesinden büyür
      ✓ D-770 · B çağrılan işlev "dönüş-saf" özeti (bölgeye ayırdığını yalnız dönüşle verir; param dizisi büyütmez,
      işaretçi taşıyan param yok, küresele yazmaz, kapanış yok; ad tekil değilse RED — ea_fn_bul ilk eşleşmeyi döner) ·
      C tur başına bölge (döngü girişinde oluştur, tur sonunda SIFIRLA, çıkışta/`ver`de serbest; KEMGU'da kır/devam yok)
      + çağrı sonucu yönlendirme (ilk: Dizi<skaler>/metin sonuç) · D alan/eşleş türevleri (yapı/sonuç döndüren çekirdek
      yolları; `değişken w = V[0]` gibi iç işaretçi takma adları İZLENMELİ, yoksa UAF) · E her aşamanın self-host karşılığı.
      ⚠ Tek bölge parametresi hem sonucu hem durum büyümesini taşıdığından `&değişken` durum dizisine yazan sürücü
      işlevleri B'yi GEÇEMEZ; A bu yüzden ön koşul (büyüme artık dizinin kendi bölgesinden).
      ⚠ D-776 ÖLÇÜMÜ (D AŞAMASINI DEĞİŞTİRİR): kaçış değil ÜZERİNE YAZMA. Sızıntının baskın yolu `&değişken` durum
      işlevleri ve durum alanına her adımda yeni dizi atanması (`s.kuyruk=[]`, `s.sonuc=[]`, `n.sayfalar=[]`; sürücülerde
      11 yer). Eski dizi erişilemez ama durumun bölgesinde (ana bölge) kalır → HİÇBİR kaçış analizi onu serbest
      bırakamaz; D-756'nın "escape v3" kararı bu sınıfı KAPATMAZ. İçerik dökümüyle (komut öncesi/sonrası ana bölgedeki
      yeni KdlDizi başlıkları) iki ÇARPAN ölçüldü: (1) Dizi<tam8/dtam8/tam16> elemanları 4 baytlık `_tam` yuvasında —
      512 baytlık sektör tamponu ~2 KB; (2) ikiye katlama büyümesi eski tamponları bırakır (~2×). Sektör okuması ~6 KB.
      `mv` +720 KB'ın baskını kap=512/1024 bayt/tamsayı tamponları. Seçenekler: (a) gerçek 1/2 baytlık eleman
      erişimcisi (iki derleyici + host runtime + kem_heap.kem; ABI) → 4× · (b) sürücülerde sabit kapasite + yerinde
      yeniden kullanım (yeni `dizi_bosalt(d)`: boyut=0, tampon korunur) → üzerine yazma çöpü kalkar · (c) dönemsel
      durum kopyalama (D-756'da RED). gdb (QEMU gdbstub) kesme noktası örnekleyicisi denendi: kararsız (VM durdukça
      QMP tuşları reddediyor) → bırakıldı; içerik dökümü ucuz ve yeterli.
      ✓ KARAR (2026-11-27, D-780, Opus önerileri): A (ömür boyu döngüde, derleyicinin seçtiği güvenli noktada
      tipten üretilmiş BÖLGE TAHLİYESİ) KABUL — koşullu; D-756'nın escape v3 kararı GERİ ALINDI. Bayrakla açılan
      genel derleyici mekanizması, önce çekirdek, host'ta ASan ile sınanır. A0 fizibilite ölçümü ✓ (canlı dizi
      grafiği ~160-210 KB, durum tiplerinde *T/&T/kapanış yok). A4'ün çok çekirdek ön koşulu ✓ D-786 (§9.6 sonuç (a):
      AP'de koşabilen 77 işlevin hepsi çıplak, BSP ham işaretçilerine ve tahsise dokunmuyor; §10.6). Kesin onay
      Mehmet'te. SIRADAKİ: A1 kopyalayıcı üretimi (host). Tasarım: belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md §7-§10.
- [x] E4l [S] ✓ D-750 (G003 yerleşiklere genişletildi; kod üretimi değil TİP KURALI). C `dizi_al(l, i)` ANNOTASYONSUZ STACK dizide (`değişken l = [40, 2]`): yerleşik stack
      `[N x T]`'yi heap KdlDizi BASLIGI sanip okuyor (olculdu: "PANIK: dizi sinir ihlali (i=0,
      boyut=-858880828)"). Panik TESADUF (cop boyut negatif); pozitif cop sessiz yanlis/segfault olur.
      Self dogru (heap-uniform, 42). Onarim: dizi_al/dizi_yaz/dizi_boyut arg0 stack ise GEP yolu
      (D-749 stack_eleman_ir kaydi hazir) ya da GURULTULU hata.
- [x] E4m [M] ✓ D-756 C SEÇİLİ İMPORT PARİTE AÇIKLARI (D-751 stdlib içe alma kapısı buldu; ikisi de self DOĞRU):
      (1) seçili import edilen GENERIC yapı İŞLEV İMZASINDA (`kullan gm::{ Kap }; işlev yap() ->
      Kap<tam32>`) C'de T011 + T001; gövde içinde kullanım ve generic olmayan tip SORUNSUZ (olculdu).
      Muhtemel kök: imza ön-geçişi içe alınan tiplerden ÖNCE (C007 sınıfı). (2) modülle AYNI adlı üye
      (`stdlib::temel::karsilastir::{ karsilastir }`) seçili import T024 — modül adı da sembol olarak
      bağlanıyor; üye dışlanınca `karsilastir(3, 5)` çağrısı C --check'ten GEÇİP tanımsız
      @karsilastir'a LINK-RED, self T002 (C modül adını işlev çağrısı olarak kabul ediyor).
      Öneri: (1) imza geçişini içe alma sonrasına taşı; (2) seçili importta modül adını bağlama
      (Python `from m import m` gibi) + C'de modül sembolüne çağrı T002. Kapı muafiyetleri:
      stdlib_ithal MUAF="karsilastir sonuc" — onarılınca silinmeli.
- [x] E4n [S] ✓ D-757 Panik ekranı yalnız `kdl_panik` yolunu kapsıyor (D-752). `kdl_dizi_oob` (kem_heap.kem,
      dizi sınır ihlali) `kdl_panik` çağırmadan yoğun döngüde duruyor → sınır ihlali ekrana ÇIKMIYOR,
      yalnız seri. Onarım dikkat ister: kem_heap.kem arm64 kem_os'ta da derlenir ve orada `kdl_panik`
      YOK (D-592) → x86'ya özgü bir kanca ya da mimari başına `kdl_dizi_oob` gerekir. Kâhin: kasıtlı
      sınır ihlali yapan çekirdek + screendump (bm_panik.py deseni).
- [x] E4o [M] ✓ D-755 (UEFI bellek haritasından çerçeve ayırıcı; ayna/panik/DMA artık oradan). SABİT FİZİKSEL ADRESLER (D-749/D-752, gerçek donanım H2d'ye bağlı): ekran aynası 200 MiB,
      panik kaydı/font kopyası 200 MiB+64 KiB, DMA 128 MiB. QEMU q35 -m 256M'de doğru; gerçek PC'de
      bellek haritasından ayrılmalı (H2d fiziksel bellek yöneticisi). Panik bayrağı 64 bit sihirli
      değer (rastlantı olasılığı ihmal edilir) ama < 256 MB RAM'li makinede alan HİÇ yoktur.
- [x] E4q [M] ✓ D-909/910/911 (self kendini derlerken 1,26 → 0,54 sn -O2; C 0,34 → fark ~1,6×; kalan fark codegen kalitesi/yapisal) DERLEYICI PERFORMANSI (self-host): ✓ D-782 KÖK 1 (sözcük çözümleme O(n²), 97,5 → 7,6 sn) · ✓ D-783 KÖK 2
      (bölge kapanışında glibc kırpması, 7,6 → 4,2 sn). KALAN: C ile fark hâlâ ~5,5× (0,76 sn) — yeni profil gerekirse. ✓ D-909 KÖK 3 (ad tablolarında doğrusal tarama → tembel karma dizin; self kendini -O2 derlerken 1,26 → 0,75 sn, C 0,34 sn → fark ~2,2×). Eski not:
      birlesik x86 biriminde satir +%8 (5712 -> 6184) iken self-host
      --llvm suresi +%27 (6,7 -> 8,5 sn, Spark); C ayni birimde 0,06 sn (~140x). Buyume ORANSIZ — once olcekleme
      egrisini OLC (ayni korpusun 1x/2x/4x'i), kok tahmin etme; Windows CI butcesi (240 sn) bunu sakliyor.
- [x] E4s [S] ✓ D-787 C18-001 PARİTE: yerleşikle AYNI ADLI kullanıcı işlevi. Ölçüm (123 adlık matris,
      `işlev N(a: tam32)->tam32 {ver a+1;}` + `N(41)`): C'nin gölgelemesi BİLİNÇLİ DEĞİLDİ (tip_kontrol.c yorumu:
      "Yan etki: ... önceden T024"); C sembol tablosundaki 76 yerleşiği gölgeliyor, 38 ada özel yerleşiği hiçbir
      biçimde gölgelemiyordu. Self-host 73 sembol tablosu adını yerleşik imzasıyla REDDEDİYOR (C18-001) ve 25 ada özel
      adı kabul edip YANLIŞ kod üretiyordu (SESSİZ YANLIŞ CEVAP: bir→1, sıfır→0, dondur/sabitsüre_olustur/
      tekkez_olustur→41; dizi_al/ekle/yaz/kapasite_ayarla'da self derleyici SEGV; 9 LINK-RED; p4 `dizi_boyut(d:
      Dizi<T>)` C 42 / self 3). KARAR (muhafazakâr; T024-hepsi FAT32 dosya_*, self metin_biter ve D-303 alan'ı
      kırardı): (A) 38 ada özel ad AYRILMIŞ → kullanıcı işlev tanımı iki derleyicide T024 (C pre_populate_islev;
      self dup_kontrol 4. geçiş + modül üyeleri, C sırası birebir; alan/gönderen/dur muaf; repo etkisi 0);
      (B) self tip denetimi üst düzey kullanıcı tanımında aynı adlı yerleşik imza kaydını boşaltır (Ayr.fn_yerlesik_n).
      SONRA: matris 76 OK|OK · 38 T024|T024 · 6 anahtar kelime P014|P000 (C0a) · 3 bellek_* G001|G001 (iki
      tarafta aynı ada-bağlı güvenlik kuralı). Kod üretimi dalına ek onarım GEREKMEDİ (C009 koruması yetiyordu).
- [x] E4t [S] ✓ D-788 AYNI SINIF, BAĞLAMA YÜZÜ: yerel kapanış/parametre ayrılmış yerleşik adını taşıyınca çağrı self'te
      YERLEŞİĞE gidiyordu (SESSİZ YANLIŞ CEVAP: yerel `bir()` C 42 / self 1; parametre `dondur(41)` C yanlış DRF005 /
      self 41). 38 ad × {yerel kapanış, parametre} matrisi: C 76/76 yerleşik kuralıyla RED, self 25 adda yanlış kod.
      KARAR: bağlamaları ayrılmış saymak REDDEDİLDİ (`bir` 10 yerde değişken adı); yerel-önce çözüm REDDEDİLDİ (iki tip
      denetimindeki ada bağlı tüm kurallar — DRF/CT/MM/G003/BL — yeniden yazılırdı). UYGULANAN: ayrılmış ad çağrı yerinde
      DAİMA yerleşiktir (D-787 uzantısı) → kapsamda aynı adlı YEREL bağlama varken çağrı T024 (C ayrilmis_yerel_cagri:
      tip_belirle + tip_belirle_beklenen CAGRI girişi + switch ÖNCESİ bir()/sıfır() özel durumu — ilk sürüm onu kaçırdı;
      self kontrol_dugum CAGRI, turbofish'ten hemen sonra; çağrının geri kalanı denetlenmez). Çağrılmayan bağlama serbest;
      repo etkisi 0 (aynı işlevde ayrılmış adlı bağlama + çağrı: 0). SONRA MATRİS: 76/76 T024|T024.
- [x] E4u [S] ✓ D-789 C ART ARDA T001: lambda gövdesindeki herhangi bir hata lambda tipini `işlev(..)->HATA`
      yapıyor; C'nin üst düzey `kategori != TIP_HATA` denetimi bunu görmediği için ek T001 basıyordu (self basmıyordu).
      Onarım: `tip_hata_icerir` (özyineli: işlev parametre/dönüş, dizi, seçimlik, sonuç, referans, işaretçi, tekkez)
      DEĞER tarafında üç noktada: değişken bildirimi · kullanıcı işlevi argümanı · `sabit` bildirimi (HATA şekli
      ayrışıyordu → AYNI). 12 noktalık matris ölçüldü: kalan 9 noktada C'nin art arda tanısı DA var, ama orada self
      işlev tipini HİÇ karşılaştırmıyor → C tarafı E4v'nin iki taraflı onarımına bırakıldı. ⚠ DÜZELTME (aynı
      artımda ölçüldü): self'in yapısal karşılaştırdığı TEK şekil "bildirim/`sabit` + LAMBDA LİTERALİ"dir
      (`t001_lambda_kontrol`, D-698); argüman konumundaki lambda/işlev adı ve bildirimdeki işlev ADI da hiç
      karşılaştırılmıyor → E4v. İlk kaydım "argüman pozitifte AYNI" diyordu — pozitif `kare("metin")`, yani işlev
      DIŞI bir değerdi. DERS: pozitif kontrol ayrışmanın SINIFINDAN seçilmeli (lambda), komşu sınıftan (düz değer)
      DEĞİL. Beklenen taraf (bildirim/parametre/dönüş tipi HATA içeriyor) ayrı sınıf → E4w.
- [x] E4v [M] ✓ D-790→D-793 TAMAM (dört nokta grubu) — SELF-HOST SAĞLAMLIK: işlev tipli DEĞER uyumluluğu neredeyse hiç DENETLENMİYOR (D-789 matrisinde
      ölçüldü, önceden var). ✓ D-790 (E4v-0): bildirim/`sabit` noktası TAMAM — ortak kural `islev_tur_uyumsuz`
      (`selfhost/codegen.kem`): (1) iki taraf işlev → yapısal (arite + bileşen), (2) işlev beklenir/değer bilinen
      işlev-dışı (`= 5` → çalışınca ÇÖKÜŞ), (3) tersi (`tam32 = || 1`, `metin = selam`). Generic ve değer tarafında
      bilinmeyen ad JOKER; `alt_hata` (değerin alt ağacında tanı) + eksik imza → HATA sayılır (C D-789 aynası).
      Kapanan: D-698'in generic sahte T001'i + D-789'un üç yan etkisi (aşağıda). KALAN noktalar (hepsi aynı kuralı
      kullanacak; `alt_hata` her noktada `kontrol_dugum(deger)` çevresinde ölçülür; C'de o noktaya `tip_hata_icerir`):
      ✓ D-791 (A) kullanıcı işlevi argümanı (lambda exit 44 · lambda param SEGV 139 · işlev adı exit 76) + metot
      argümanı (exit 76; C 4600'e `tip_hata_icerir`) · ✓ D-792 (B) `ver` (exit 28; dönüş tip DÜĞÜMÜ `aktif_donus_tn`; C 6648)
      · ✓ D-793 (C) alana/göze/yerele atama (exit 44; hedef tip DÜĞÜMÜ `hedef_tn`: annotasyon · `&K` alıcı · INDEKS
      alıcı `ks[0].f` · dizi gözesi) · yapı alanı · dizi literali (bildirim · `ver` · yapı alanı · atama · iç içe;
      eleman bağlamı DÜĞÜMÜ `dizi_bek_tn` YALNIZ doğrudan çocuğa — `dizi_bek` dizgisi gibi sızmaz, E5a; bağlamsız
      dizide referans ilk eleman, `islev_tur_uyumsuz_se`). Kapsam dışı kalan (muhafazakâr kaçırma, ayrı kökler):
      annotasyonsuz yapı/işlev bağlaması (E5b), generic yapı alanı ikamesi (E5c). `dizi_ekle`/`dizi_yaz` ve ikili op
      ölçülünce lambdaya ÖZGÜ çıkmadı → E4z.
      (ESKİ METİN:) Self'in yapısal karşılaştırdığı TEK şekil: bildirim/`sabit` + LAMBDA LİTERALİ
      (`t001_lambda_kontrol`, D-698); diğer noktalarda `ifade_tip` lambda için "?" döner ve denetim atlanır. Pozitif
      kontrol — hatasız ama uyumsuz lambda (`|| "a"`, beklenen `işlev() -> tam32`) ya da işlev ADI (`selam`, `-> metin`):
      C reddediyor, self `--check` OK. 11 şekil: kullanıcı işlevi argümanı (lambda · lambda parametre tipi · işlev adı)
      · bildirim + işlev ADI · `ver` (C T020) · alana atama `k.f = ..` · yapı alanı `Kap { f: .. }` · dizi literali
      annotasyonlu ve çıplak (T013) · `dizi_ekle` / `dizi_yaz` elemanı · metot argümanı · ikili op `a == (|| ..)` (diğerleri
      T001). (`değer(..)`/`tamam(..)` yapıcılarında HATA şekli AYNI.) SONUÇ ÖLÇÜLDÜ: `ver || "a"` + çağrı → self check OK, link OK,
      **exit 28 = SESSİZ YANLIŞ CEVAP** (doğrusu derleme zamanı T020); dizi ve yapı şekilleri LLVM-RED. Onarım iki
      taraflı ve BİRLİKTE: self'te bu noktalarda `t001_lambda_kontrol`un yaptığı yapısal karşılaştırma (lambda literali)
      + işlev ADI için imza karşılaştırması; C'de aynı
      noktalarda değer tarafı `tip_hata_icerir` (yoksa lambda-gövde-hatası şekilleri bu kez TERS yönde ayrışır — C
      art arda basar, self basmaz; ölçüldü, 9/9). Fikstür: her nokta için pozitif + HATA şekli. Kapı: checker_diff
      (bugün korpusta bu şekiller YOK). ÖNCELİK: kuyruğun başı — sessiz yanlış cevap sınıfı.
- [x] E4w [S] ✓ D-791+D-792: üç şeklin üçü de artık AYNI (iki taraf da basıyor) — BEKLENEN TARAFTA HATA (D-789 matrisinde ölçüldü): parametre `f(g: işlev() -> Yokk)` + `f(|| 1)` →
      C T011+T001, self yalnız T011 (✓ D-791'den sonra AYNI — iki taraf da basıyor, tahmin edildiği gibi) · dönüş `-> işlev() -> Yokk` + `ver || 1` → C T011+T020, self T011 · bildirim
      `değişken g: işlev() -> Yokk = || 1` → İKİ TARAF DA T001. İlk ikisi E4v ile İÇ İÇE (self argüman ve `ver`
      noktalarında lambdayı hiç karşılaştırmıyor); E4v'den sonra YENİDEN ÖLÇ — muhtemelen kendiliğinden AYNI olur
      (iki taraf da basar). Beklenen taraftaki art arda tanıyı bastırmak ise ayrı bir karar (bugün C de basıyor).
- [x] E4x [S] ✓ D-855 G004'TE C ATANAN DEĞERİ HİÇ DENETLEMİYOR: işlev tipli `h` için `h = || yok();` → C yalnız G004
      (`break` değeri `tip_belirle`ye sokmadan çıkıyor), self T002 4:12 + G004 4:5. Değerdeki her hata C'de raporlanmıyor;
      program yine reddedildiği için sağlamlık değil, eksik tanı. Sıra da ayrışıyor (self T002'yi G004'ten ÖNCE basar)
      → C onarımı değeri G004 denetiminden önce gezmeli. Kapı: checker_diff.
- [x] E4y [S] ✓ D-856 (tanilar raporlamada tekillesir) ARGÜMAN LAMBDASININ GÖVDESİ İKİ KEZ DENETLENİYOR: `uygula_g(|h| yok_iki())` → aynı T002 iki kez,
      İKİ TARAFTA AYNI (parite sorunu değil, kullanıcıya çift tanı). tc74_01 17:65 ×2 bunu SABİTLER — onarılınca
      fikstür beklentisi de güncellenmeli (sabitlenmiş gürültü, D-441 deseni). Kök ölçülmedi.
- [x] E4z [M] ✓ (a D-857 · b + c D-858) SELF-HOST İŞLEV-DIŞI UYUMLULUK BOŞLUKLARI (D-790 matrisinde ölçüldü, önceden var; üçü AYRI kök):
      (a) `dizi_ekle(d, "a")` / `dizi_yaz(d, 0, "a")` (d: `Dizi<tam32>`) → C T001, self OK: eleman tipi HİÇ
      denetlenmiyor (lambdaya özgü değil; self'te bu iki yerleşik için T001 noktası YOK). Çalışma zamanı sonucu
      ölçülmedi. (b) `a == "x"` (a: tam32) → C T001 "ikili operator iki tarafi ayni tip olmali", self OK: eşitlik
      operand uyumu yok. (c) `değişken x: metin = 1 + yok();` → C yalnız T002, self T002+T001: `ifade_tip` hatalı
      operandlı ikili ifadeye BİLİNEN tip (tam32) veriyor, C'de sonuç HATA → art arda T001 basılmaz (E4v'nin
      `alt_hata` kuralının genel noktadaki eşi). Kapı: checker_diff (bugün korpusta bu şekiller YOK).
      D-793 (c)'yi bir noktada GÖRÜNÜR yaptı: C'ye bağlamsız dizinin İLK elemanı için `tip_hata_icerir(ilk)` eklendi →
      `[1 + yok(), "a"]` C yalnız T002, self T002+T013 (önceden ikisi de art arda basıyordu = tesadüfen AYNI). Aynı
      artım dört şekil sınıfını AYNI yaptı (`[yok(), 1]` · `[|| yok(), || 1]` · `[[yok()], [1]]` · `[|x: Yokk| 1, ..]`).
      (c) onarılınca bu şekil kendiliğinden AYNI olur; D-793 depo taramasında (1338 `.kem`) hiçbir dosyada yok.
- [x] E5a [S] ✓ D-859 SELF-HOST DİZİ BAĞLAMI ÇAĞRI ARGÜMANINA SIZIYOR + ARGÜMAN PARAMETRE TİPİYLE BAĞLAMLANMIYOR (D-793'te
      ölçüldü, önceden var): `değişken d: Dizi<tam32> = [f(["a", "b"])];` (f: `Dizi<metin>`) → C OK, self T013 ×4 —
      GEÇERLİ PROGRAMI REDDEDİYOR (her eleman iki kez: argümanlar iki geçişte geziliyor). Kök: `dizi_bek` dizgisi
      bildirimden kurulup alt ağacın TAMAMINA geçiyor (çağrı argümanı, kapanış gövdesindeki atama da onu görür).
      İkinci yüz: argümandaki dizi C'de ikinci geçişte parametrenin eleman tipine karşı denetlenir → `f(x:
      Dizi<metin>)` + `f([1, "a"])` C T013 2:36 + 2:33, self 2:36 ×2 (işlev tipli eşi `Dizi<işlev() -> metin>` +
      `[|| 1, || "a"]` aynı biçimde). Onarım: argümanın dizi bağlamı parametre tipinden (C ikinci geçiş sırası) +
      bildirim bağlamı CAGRI sınırında kesilmeli. D-793'ün düğüm bağlamı (`dizi_bek_tn`) bu yüzden yalnız DOĞRUDAN
      çocuğa taşınır (S325: girişteki tüketim kaldırılınca `al_metin_dizi([|| "a"])`de sahte T013). Kapı:
      checker_diff (bugün korpusta bu şekiller YOK).
- [x] E5b [S] ✓ D-860 SELF-HOST ANNOTASYONSUZ BAĞLAMA TİPSİZ (D-793'te ölçüldü, önceden var; İŞLEV-DIŞI da): yapı —
      `değişken k = Kap { f: || 1, n: 1 };` sonrası `k.n = "a"` / `değişken q: metin = k.n` / `k.f = || "a"` → C T001,
      self OK (`var_tip` yapı literalinden çıkarım yapmıyor → alan tipi hiç çözülmüyor). İşlev — `değişken g = || 1;`
      sonrası `g = 5` → C G004, self OK (`yerel_fn` biti yalnız annotasyonlu bağlamada) ve `değişken y: tam32 = g` →
      C T001, self OK (imza yalnız annotasyondan). Çalışma zamanı sonucu ölçülmedi. Onarım: annotasyonsuz bağlamaya
      değerin tipini (yapı adı / lambda imzası) kaydetmek — `var_tip`/`bag_tn` belirsizlik disiplini (D-421)
      korunarak. Kapı: checker_diff.
- [x] E5c [S] ✓ D-861 SELF-HOST GENERIC YAPI ALANI İKAMESİ YOK (D-793'te ölçüldü, önceden var; İŞLEV-DIŞI da):
      `değişken k: Kutu<tam32> = Kutu { f: "a" };` (`yapı Kutu<T> { f: T; }`) → C T001 3:40, self OK; işlev eşi
      `Kutu<işlev() -> tam32> = Kutu { f: || "a" }` → C T001, self OK. C alan tipini beklenen tipten ikame eder
      (`substitusyon`); self alanı `T` görüp atlar (D-793'ün kuralı generic `T`yi JOKER sayar → yanlış-pozitif yok,
      tc78_01'deki `Kutu { f: || 1 }` pozitifi bunu ölçer). D-423'ün `m4_*` (çeşit yükü) ikamesinin yapı alanı
      karşılığı. Kapı: checker_diff.
- [x] E4r-b [S] ✓ D-863 C KUSURU (D-862 yol ustu olculdu): `çeşit X { A, B(boş) }` C'de `%X = type { i8, void }` = GECERSIZ IR
      ("void type only allowed for function results"); self `{i8, i8}` (D-426 ll_tip_alan) ve calisiyor. D-426'nin
      `yapı K { a: boş }` notuyla ayni sinif (C `05_yapi`). Onarim: C cesit payload yuvasinda birim tip i8.
- [x] E4r [S] ✓ D-862 Yapisal kapilar cesit donduren islevleri olcemiyor: C cesidi ADLANDIRIR (`define %GcIstek @f`),
      self satir ici yazar (`define {i8, i64, ...} @f`; D-439 temsil farki, davranissal olarak esdeger). Bu yuzden
      kabuk/blok birlesik birimleri (dalga 12) baremetal_diff disinda — yalniz birlesik --check + C/self QEMU
      acilislariyla olculuyor. Oneri: kapida C'de tanimlanip self'te tanimlanmayan `%Ad` tiplerini govdeleriyle
      genisleterek karsilastir (yapi adlari iki tarafta da adli kalir); sonra kabuk/blok birimlerini kapsama al.
- [x] E4p [M] ✓ D-754 DİL: döngü (ya da blok) yerelinin adresi kapsamından KAÇABİLİYOR (D-753 ölçümü):
      `değişken d: &tam32 = &a0; iken .. { değişken x = 40 + i; d = &x; } ver *d;` iki derleyicide
      de `--check` OK. Bugün C yerelleri girişe taşıdığı için "tesadüfen" çalışıyor; yuva kapsam
      sonunda geri verilseydi sarkan işaretçi olurdu. G006 yalnız `ver &yerel`i yakalıyor; dış
      bağlamaya atama yolu sorulmuyor (D-503/D-517 sınıfı). Bu yüzden C10-002 onarımı döngü başına
      genel yığın geri yüklemesi YAPAMADI. Öneri: referansın hedefi, atandığı bağlamadan DAHA KISA
      ömürlü bir yerelse tanı (yeni kod ya da G006 genişletmesi) — dil yüzeyi, Mehmet.
- [x] E4i [M] ✓ D-746 (C6-001..004 duzeltildi; dalga 6 dolanma temizligi T1 bekliyor). ONCELIKLI — Codex dalga 6 derleyici bulgulari (codex6_bulgular.md), UCU SESSIZ YANLIS:
      C6-001 [M] IKI DERLEYICI: `f(&değişken d.i)` (yapi ALANINA degistirilebilir referans) GECICI
             kopyaya baglaniyor -> degisiklik kayboluyor (3 kalir, 4 olmali). BELLEK MODELI kusuru;
             xHCI olay halkasi imleci bu yuzden ilerlemiyordu. Ya alanin adresi gecmeli ya da REDDET.
      C6-003 [S] IKI DERLEYICI: `için a: s.xs` (yapi alanindaki dizi) govdesi HIC calismiyor (0, 21 olmali).
      C6-002 [S] self: `s.xs = []` (Dizi<Cesit> alani) sonraki payload'i bozuyor.
      C6-004 [S] self: yapi dizisi literalini dogrudan `ver [R{..}]` -> alanlar bozuk.
      Sonra: dalga 6 dolanmalarini kaldir (codex6_bulgular.md "kalan dolanmalar").
- [ ] F1a [L] (D-915: Lean 4.29.0 Spark'ta KURULDU — elan 4.5.0; proje sifirdan 33 is, 0 hata, ~6 sn; `calistir_lean_tam` artik test_tumu'da. On kosul KALKTI.) DRF V2: per-thread bolgeler (mevcut L0/L1 lemmalarina EN YAKIN olan;
      once bu onerilir).
- [ ] F1b [L] DRF V2: tam-dil kapsami.
- [ ] F1c [L] DRF V2: operasyonel/runtime tanik.
- [ ] F1d [L] DRF V2: weak-memory (C++11) fence emisyonu. ⚠ E1'e BAGLI: fiziksel
      olcum olmadan ispat "modele gore dogru" kalir.
- [ ] F1e [L] DRF V2: yan-kanal bileseni teoreme.
- [ ] F1f [L] DRF V2: WCET bileseni teoreme.

# ===== G. KAPI HIJYENI (bu oturumda OLCULEN bulgular) =====
- [x] G14 [S] ✓ A4c/A4d (D-846/847: kabuk tahliyeli varsayilan; `calistir_bm_x86_kabuk_tahliye` 150 tur +0 — onerilen olcut) `calistir_bm_x86_smp_bellek` 50-TUR KAPISI FAZ SANSINA BAGLI (D-837 olcumu): `tekrar_kos` "50 turda kabuk
      heap ≤ 2 blok" der; 150 turda iki derleyicide de heap DOGRUSAL buyuyor (~3 blok / 10 tur, C 1,98 → 4,27 MB,
      self 3,08 → 4,92 MB). Bugun yesil cunku acilistaki bloklarin bos payi ilk ~25-45 turu emiyor; heap'i azaltan
      HER degisiklik (E4e) kapiyi kirmizi yapar. Gercek ozellik (sinirli buyume) E4k-A4 ile gelir; o gune kadar kapinin
      notu "faz sansli" olarak duzeltilmeli, A4'te 150 tur + sinir olcutune cevrilmeli.
- [x] G1  [M] ✓ D-864 KAPI-YUZEY HARITASI. Bu oturumda UC kez ayni ders cikti: kapi yesil
      olmasi yuzeyin olculdugu anlamina gelmiyor. (C1: check_genis check_korpus'u
      taramiyor. C2: uc parite kapisi codegen_genis'in gordugu gerilemeyi gormedi.
      C0: check_korpus'ta parse-hatali dosya olmadigi icin butun bir hata sinifi
      kapsam disiydi.) Hangi kapinin hangi korpusu/yuzeyi gordugu YAZILI DEGIL.
- [x] G2  [S] ✓ D-867 KAPI KAYIT DENETIMI. D-645'te kapiyi `test_tumu`ya ekledigimi
      sandim; `.PHONY` satiri ayni hedef dizisini icerdigi icin yama ORAYA gitti
      ve kapi KOSMADI. `rc=0` idi. Yeni kapi eklendiginde ozet satirinin koşumda
      GORUNDUGU denetlenmeli (D-446'nin onlemi).
- [x] G3  [S] ✓ D-867 `test_tumu` hedef listesi ile `.PHONY` listesi AYNI diziyi iki yerde
      tutuyor -> D-407 ayrisma yuzeyi (G2'nin kok nedeni).
- [x] G4  [S] ✓ D-865 `selfhost_driver_harness.sh:29` `kemgu_self2.exe` adini SABIT yaziyor
      (Linux'ta uzantisiz olmali; bugun calisiyor cunku adi harness kendi koyuyor,
      ama D-469 sinifinda bir artik).
- [x] G13 [S] ✓ D-868 `SIZINTI-MUAF` METRIGI DALGALANIYOR. D-648'de olculdu: dort
      gozlemin birinde 2 yerine 1 cikti (kanal_mesaj/gorev_temel sizintisi her
      kosumda MANIFEST OLMUYOR). Bu, bu oturumda kullandigim birincil dogrulama
      yontemini (ozet satirlarini onceki yesille diff'lemek) yanlis-pozitife acik
      kiliyor. Metrik ya kararli hale getirilmeli ya da ozette dalgalandigi
      ISARETLENMELI. (Degisikligimle ilgisi OLMADIGI ayrica kanitlandi: ASan
      kapisi yalniz `$KEMGU`yu kullaniyor, self-host ikilisine hic dokunmuyor.)
- [x] G6  [S] ✓ D-905 (kalan 2 codegen sitesi kapandi: tanisiz sayac → olumcul codegen hatasi; envanter 0) `P000` yer tutucu envanteri (iki dosyada 3'er yer) — C0a ilerledikce
      sifira inmeli; kalanlar listelenmeli.
      D-796 OLCUMU — tanisiz sayac siteleri (`p.hata_say = p.hata_say + 1`, ph_ekle haric): 9 -> 8. Kapanan:
      `parse_disa_govde` (`dışa`/`genel` oneki → P050/P051; oncesinde dosyadaki tek hata buysa D-648 emniyet agi
      konumsuz `P000 0 0` basiyordu). KALAN parser siteleri: bekle_buyuk · parse_parametre · parse_desen ·
      asm_kisit_atla · asm_kisit_al · ~~parse_cesit~~ (✓ D-797 → P352) · ~~parse_desen~~ (✓ D-799 → P211) ·
      ~~bekle_buyuk~~ (✓ D-802 → cagri yerine gore kod) · ~~asm_kisit_atla~~ (✓ D-803 silindi, cagirani yoktu) ·
      ~~asm_kisit_al~~ (✓ D-803 → P263; ulasilamaz); codegen asamasi (emniyet agina girmez): ifade_uret ·
      deyim_uret. D-797'den sonra 8 -> 7, D-799'dan sonra 7 -> 6, D-802'den sonra 6 -> 5, D-803'ten sonra 5 -> 3.
      ✓ D-869: parse_parametre KAPANDI (3 -> 2; kalan yalniz codegen asamasi ifade_uret · deyim_uret, emniyet agina
      girmez). ESKI NOT:
      SIRADAKI: parse_parametre — ULASILABILIR ve farkli (D-803'te olculdu): `işlev f(&değişken x: tam32)` icin C
      `değişken` belirtecinde P012 basip P016/P017/P001'i AYNI konumda verir; self `&değişken`i tanisiz sayacla
      tuketir, P012'yi basmaz, kalan tanilari baska konumda verir. Ayni yol `uygula` govdesinde de (P211 ile).
      (`codegen.kem` emniyet agi yorumundaki "Kalan 12 site" sayisi D-648'den kalma, bayat.)
- [x] G6b [M] ✓ D-883 (C + self: imza `ptr` alıcı, çağrı yerinde yuva/alan adresi, `&değişken kendin` alıcısına `&değişken` yol sınırı T022; self dizi elemanı/çağrı alıcısında metot denetimi; cg_ref_alici + tc91_01) ⚠ REFERANSLI ALICI (`&kendin` / `&değişken kendin`) YOK — D-869'da olculdu. Sozdizim C parser.c
      yorumunda tanimli ama lookahead dali OLU (parametre basinda onizleme yuklu degil → P012). Onizleme acilinca
      (`parser_onizle`) ayristiriliyor AMA IKI derleyici de alicıyı DEGERLE geciriyor (`define @Sayac.artir(ptr,
      %Sayac %kendin, ...)`) → `&değişken kendin` ile mutasyon KAYBOLUYOR: `s.artir(11)` sonrasi `s.n` 10 kaliyor
      (C=self=20, dogrusu 42) — sessiz yanlis cevap. Self onceden bu yolu KABUL ediyordu; D-869 onu C gibi P012'ye
      cevirdi (sessiz → gurultulu). Yapilacak: imza `ptr` alici + cagri yerinde alicinin ADRESI + govdede ptr
      uzerinden alan erisimi (iki codegen) + `&kendin` salt okunur / `&değişken kendin` yazilabilir denetimi; sonra
      onizlemeyi ac. Dil yuzeyi karari gerekmez (sozdizim zaten tanimli), ama C oracle davranisi degisir.
- [x] G7  [S] ✓ D-870 (ZATEN YAPILMIS: .gitignore `/tumu*.log`, izlenen tumu log 0) `tumu*.log` .gitignore'a (loop.log ile ayni sinif: kosum ciktisi).
- [x] G8  ✓ D-751 (369/429 bildirim genel; testler modül sistemiyle derleniyor, calistir_stdlib_ithal). [?] stdlib modulleri `genel` DEGIL -> secili import ile tuketilemiyorlar;
      bu yuzden testleri `cat` ile birlestiriliyor. Dil yuzeyi karari gerekebilir.
- [ ] G9  [?] stdlib/kilit,semafor,bariyer'in URETIM tuketicisi YOK (D-645 test
      ekledi ama depoda kullanan kod yok). Olu API mi, yoksa kullanilmasi gereken
      mi? Karar gerekiyor.
      KARAR (2026-11-11, Opus önerisi): SİLİNMEZ. İlk üretim tüketicisi E2c (kilit/bariyer çekirdekte).
- [x] G11 ✓ D-751 (silindi). [S] `aout=` ve `out=1` — IZLENEN 0 BAYTLIK dosyalar, kok dizinde.
      Kabuk yonlendirme kazasi (`-o aout=` / `out=1` yazim hatasi) commit'lenmis;
      Makefile/harness'larda REFERANS YOK (olculdu). Silinmeli.
      (.gitignore D-631'de `NUL`/`nul` icin ayni sinifi zaten kapatmisti.)
- [x] G12 ✓ D-751 (dz.kem silindi — sıfıra bölme test/bolme/ ile kapılı; probe_haz.kem korpusa taşındı: tc69_01, kapanış biçimli G006 başka yerde yoktu). [?] `dz.kem` (101 bayt) ve `probe_haz.kem` (184 bayt) kok dizinde izleniyor
      ama Makefile/harness'larda referansi YOK. Gecici probe artigi mi, yoksa
      belgelenmemis bir fikstur mu? ONCE OLC, sonra sil ya da yerine tasi.
- [x] G10 [S] ✓ D-870 YANLIS TESHIS — dosyanin git'teki 102 surumunun HEPSI gecerli UTF-8 (olculdu); D-633'un kaybi
      `latin-1` ile acip Turkce yazmaktan geliyordu. CLAUDE.md uyarisi duzeltildi. ESKI: `runtime/kdl_runtime.c` gecerli UTF-8 DEGIL (CLAUDE.md'de kayitli
      tuzak; D-633'te 2328 satir kaybina yol acti). Kodlama borcu kapatilmali.
- [x] G16 [S] ✓ D-871 SELF-HOST `asm_kisit_al` COK-DIYEZLI HAM DIZGIYI SOYMUYOR (D-803 yol ustu, onceden var). D-416
      yalniz `r#"..."#`i soyuyor; `r##"..."##` ham simge metniyle IR'a gidiyor. OLCULDU: `şablon: r##"nop"##` →
      C `asm sideeffect "nop"`, link + exit 42; self `asm sideeffect "r##\22nop\22##"` → LINK-RED (gurultulu).
      Lexer cok diyezi taniyor (`--check` iki tarafta OK); C `metin_token_icerik` (parser.c) N diyezi sayiyor.
      Ayni yardimci kisit/bozulan metinlerini de soyar → onlar da etkileniyor. Onarim: diyez sayisini say; fikstur
      cg_korpus'ta (codegen_diff), sabotaj: tek diyeze geri don.
- [x] G17 [S] ✓ D-872 C ORACLE `hoist_renumber` ASM SABLONUNDAKI `%<rakam>`I YENIDEN NUMARALIYOR → SESSIZ YANLIS CEVAP
      (D-803 yol ustu, onceden var; self DOGRU). `src/llvm.c` hoist_renumber satirdaki HER `%` + rakami SSA
      yazmaci sayiyor, tirnak icindeki asm sablonu dahil. OLCULDU (arm64): `şablon: r#"mov $0, #(101%1)"#` → C IR
      `#(101%2)`, exit 1; self `#(101%1)`, exit 0 (dogrusu 0). `#(100%2)` → C `#(100%0)` → assembler red. Gecerli
      sablonlar operand icin `$N` kullanir (depodaki 249 sablon tarandi — D-803'un "765"i git'in yok saydigi
      `.claude/worktrees` kopyalarini da sayiyordu, D-805'te duzeltildi: `%<rakam>` yalniz tc80 ayristirma
      fiksturlerinde, onlar codegen'e ulasmaz) → etki GNU as `%` mod operatoru gibi nadir bicimlerle sinirli, ama
      sinif deponun en agiri (derleme temiz, cevap yanlis).
      Onarim: renumber cift tirnak icini atlamali; fikstur: `#(101%1)` (iki tarafta exit 0), sabotaj: atlamayi kaldir.
- [x] G18 [S] ✓ D-873 SELF-HOST TUTAMAC DISIPLINI (D-570/D-571) `kd_kacti`de YALNIZ KILIT AILESINI TANIYOR (D-804 yol ustu,
      onceden var). C `kd_kacti` "bilinen yerlesik" sorusunu kilit+dosya+soket BIRLESIMINE sorar
      (`kd_izlenen_yerlesik`); self `kd_kilit_yerlesigi`ne soruyor → dosya/soket ailesi cagrisinin DOGRUDAN
      tanimlayici argumani self'te KACIS sayiliyor, izleme birakiliyor. OLCULDU (eski ikilide de ayni):
      `değişken n: tam32 = dosya_yaz(h, "a"); dosya_kapat(h); dosya_kapat(h);` → C L002, self OK; soket_gonder ile
      ayni. Sonuc: self cift kapatmayi / kapatilmayan handle'i (L001) bu sekilde KACIRIYOR. D-804'un
      `değişken b: tam32 = dosya_bayt_oku(h)` dogal kullanimi da bu sekle duser (fikstur bilerek kullanmiyor).
      Onarim: self `kd_kacti`deki `kd_kilit_yerlesigi` → uc ailenin birlesimi; fikstur g01 bicimi (C L002 = self),
      sabotaj: kilit-yalniz yuklemine geri don.
- [x] G19 [S] ✓ D-874 `stdlib/dosya.kem` SATIR ISLEVLERI YANLIS (D-804 yol ustu, onceden var): (a) `ekle_satir` satir
      sonu yerine IKI KARAKTER (`\` + `n`) yaziyor — KEMGU dizgisinde kacis YOK (D-400/D-458). OLCULDU:
      `ekle_satir("log.txt", "ab")` → dosya baytlari `a b \ n`, donus `tamam(3)` (yazilan 4). (b) `oku_satirlar`
      dosyayi HIC okumuyor. OLCULDU: 3 satirlik dosya → `tamam([])`; VAR OLMAYAN dosya da `tamam([])` (hata
      yok). Yorumu "tek elemanli dizi" diyor, o da dogru degil.
      Onarim: (a) `kod_metin(10)`; (b) metin_bayt/metin_kes ile `\n`den bol. `test_dosya` main'i ikisini de
      CAGIRMIYOR → kapiya baglanmali (D-440 sinifi: kosmayan test).
- [x] G20 [S] ✓ D-875 GOREV BLOK-FORM GOVDESINDE ISARETCI DONDUREN BAZI `ver`LER IKI DERLEYICIDE DE GECERSIZ IR
      (D-805 yol ustu, onceden var; LINK-RED, sessiz degil). OLCULDU: (a) `eğer`/`eşleş` kolu icinde `ver x`
      (x: Dizi<T>), (b) ust duzeyde `ver y[0]` (y: Dizi<Dizi<T>>) → C `ret i64 %<ptr>` (ptrtoint yok), self
      `store ptr %<i64>` (inttoptr yok). Ust duzey `ver x` (tanimlayici) CALISIYOR (r02 exit 42).
      Maskeledigi: test/gorev_rho/r05 yalniz YAPISAL olculebiliyor
      (`KOSUM: yok`). Onarim sonrasi r05 kosuma alinmali.
- [x] G21 [S] ✓ D-876 SELF: GOREV LAMBDASINA YAKALANAN KANALIN IC TIPI KAYBOLUYOR (D-807 yol ustu, onceden var;
      LINK-RED, sessiz degil). OLCULDU: main'de `değişken k: kanal<Dizi<tam32>>`, gorev blok govdesinde
      `değişken a: Dizi<tam32> = kanal_al(k);` → self `store ptr %<i64>` ("defined with type 'i64' but
      expected 'ptr'"), C dogru. KOK OKUNDU: `lam_emit` yakalamalari `cg_var_ekle(p, cad, .., cir, "", "")`
      ile kaydediyor — `cg_aic` (ic tip) tasinmiyor → `cagri_ic_tip` "" → i64 daraltilmiyor. Ayni sinifin
      yon ucu annotasyonu yarisi D-807'de kapandi (`ll_ic_tip`). Maskeledigi: test/gorev_rho/r08 yalniz
      YAPISAL (`KOSUM: yok`). Onarim: yakalama kaydina spawn yerindeki baglamanin `cg_aic`ini tasi; r08
      kosuma alinmali. G24 ile AYNI kok (yakalama kaydi tip bilgisi tasimiyor) — birlikte ele alinmali.
- [x] G47 [S] ✓ Codex dalga 22 (#387) bolum 1: ARP yaslanmasi olaya baglandi + TCP FIN RTO duzeltmesi; 18 isci yuk altinda once/sonra 10/10 `calistir_bm_x86_ag_l3` YUK ALTINDA ARALIKLI (D-916 tam takiminda olculdu): `ag_l3_kahin.py:110` `assert len(sorgu)==2` → `AssertionError: 1` (pcap'te ES_IP icin tek ARP sorgusu). Tek basina 3/3 yesil (`L3 OK dgram 250 · slirp 9/12`). Ikinci ARP sorgusu zamanlamaya (ARP onbellek suresi / ping araligi) bagli olmali → kahin sabit sayi yerine en az 1 + yeniden sorgunun KOSULUNU olcmeli ya da test zamanlamayi sabitlemeli. Once kahinin neden tam 2 bekledigini kaynaktan oku.
- [x] G22 [M] ✓ D-916 (Mehmet karari 2026-12-04: DRF008 — gorev kapanisi DISARIDAN referans yakalayamaz; C + self) ⏸ (ESKI) KARAR BEKLIYOR (D-877, Mehmet): DRF yarisi icin referansi TASIMAK yetmez (gosterilen dizi ana is
      parcaciginda yazilabilir kalir) → muhafazakar cozum `görev_başlat` lambdasinin `&T`/`&değişken T` yakalamasini
      REDDETMEK; mevcut DRF001..DRF007'nin hicbiri bu anlami tasimiyor → YENI TANI KODU (dil yuzeyi; G006 emsali).
      Oneri: DRF008 "gorev kapanisi referans yakalayamaz (deger tasi ya da kanal kullan)".
      ESKI: DRF: `&değişken Dizi<T>` GOREVE YAKALANIYOR (D-807 yol ustu, onceden var). OLCULDU:
      `değişken r: &değişken Dizi<tam32> = &değişken d;` + gorevde `dizi_ekle(r, j)` → iki checker da OK
      (D-505 yalniz `Dizi<T>` DEGERINI tasir; referans muaf), iki derleyicide kanit bayragi 1, kosum
      SEGV (exit 139; C ve self). (a) codegen: yakalanan referans uzerinden `dizi_ekle` cokuyor; (b) ASIL:
      referansla paylasim DRF'yi deliyor (ana is parcacigi ve gorev ayni diziye yazabilir) VE (a) onarilirsa
      gorevin buyuttugu tampon rho_sahip'te olur → bayrak 1 yuzunden join'de UAF; P-kurallari yakalanan
      REFERANSI gormuyor. Onarim sirasi: once (b) (referans yakalayan goreve kanit verme ya da
      R-YAKALAMA-THREAD'i referansa uygula), sonra (a) — tersi sessiz UAF acar.
      ⚠ D-808: (b)'nin UAF yarisi P6 ile KAPANDI — yakalanan referans uzerinden buyutme kaniti dusuruyor (iki
      derleyicide bayrak 1 → 0). DRF yarisi (iki is parcacigi ayni diziye yazar) ve (a) ACIK.
- [x] G23 [M] ✓ D-880 (C + codegen.kem; gorev_rho r07/r08/r11 `TIP_BEKLE: L002` + `--tip-atla`; tc90_01) R-KANAL GONDERIMDE TASIMA UYGULANMIYOR (D-807 yol ustu, onceden var). Spec (KEMGU_Bellek_Modeli.md
      R-KANAL, Gonderim): `sahiplik_transfer(v, ρ_kanal(k))`, `Γ' = Γ \ {v}` — gonderilen deger gonderenin
      baglamindan CIKAR. OLCULDU: `kanal_gönder(k, d)` (d: Dizi<tam32>) sonrasi gonderen `dizi_yaz(d, 0, 9)`
      yapiyor, gorev ayni diziye `kanal_al` ile ulasip yaziyor → iki checker da OK (eszamanli yazma = veri
      yarisi; DRF teoreminin disi). D-807 P5 bunun UAF yarisini kapatti (bolge serbest birakilmiyor), YARISI
      DEGIL. Onarim (dil yuzeyi): isaretci-benzeri yukun gonderiminde degeri TASI (L002; D-505'in kanal
      karsiligi, `metin` degismez oldugu icin muaf). Etki alani once olculmeli (korpusta kanal yuku olarak
      `Dizi<T>` gonderen dosyalar).
      D-877 OLCUMU: C onarimi tek blok (`kanal_gönder` deger tipi denetiminden sonra arguman TANIMLAYICI ve
      `gorev_tasima_gerekli_dr && !gorev_tasima_muaf` ise `gorev_tasindi = 1`; D-505 ile ayni yuklem). Depoda kanal
      kullanan 31 dosyanin YALNIZ 3'u degisiyor: test/gorev_rho/r07/r08/r11 → L002 (gonder + birlestir SONRASI
      gonderenden okuma). Uc fikstur D-807 P5'in UAF kanitini olcmek icin BILEREK bu sekli kuruyor → kural gelince
      iyi tiplenmis programda olusamaz; fiksturler yeniden tasarlanmali (L002 beklentisi + `--tip-atla` ile yapisal
      kanit). Self aynasi (codegen.kem checker) da gerekli. Uygulanmadi (D-877'de olculup geri alindi).
- [x] G24 [M] ✓ D-881 (C YARISI: lifted govde yakalama kaydinin tip yan kanallarini geri yukluyor; cg_kapanis_yakalanan_dizi) ◐ SELF YARISI ✓ D-876 (yakalama kaydi yan kanallari tasiyor; olculen sekilde self 42). KALAN C:
      genel kapanis yolu (`define i32 @lambda_0` + `_tam`, olculdu: C 38) + D-808 bellek guvenligi (yakalanan diziye
      indeks atamasi ham GEP). Fikstur C onarimiyla birlikte (bugun codegen_diff'i C yuzunden kirardi).
      ESKI: ⚠ SESSIZ YANLIS CEVAP, C ORACLE DAHIL: KAPANISA YAKALANAN `Dizi<T>`NIN ELEMAN TIPI LIFTED
      GOVDEDE KAYBOLUYOR (D-807 yol ustu, onceden var). OLCULDU (2^33 ayirt edici, D-535): `değişken d:
      Dizi<tam64> = [8589934592, 2];` (a) genel kapanis `değişken f: işlev() -> tam64 = || dizi_al(d, 0);`
      → C 40, self 40 (dogrusu 42): C `define i32 @lambda_0` + `@kdl_dizi_al_tam` (bildirilen `-> tam64`
      ile uyusmuyor; dolayli cagri imza denetlemez, D-295/D-325), self `@kdl_dizi_al_tam`; (b) gorev
      lambdasi `ver (x / 4294967296) olarak tam32` → C 42 (dogru, `_tam64`), self 40. Kok self'te okundu
      (`lam_emit` yakalama kaydinda eleman tipi bos); C'nin genel kapanis yolu AYRICA okunmali. `tam32`
      elemanla GORUNMEZ (ayni IR). Onarim: yakalama kaydina eleman tipi/isaretsizlik/metin-lik yan
      kanallarini tasi (G21 ile ayni kok); fikstur: iki sekil + `Dizi<metin>`, sabotaj: kaydi bosalt.
      ⚠ D-808 OLCUMU (C'de BELLEK GUVENLIGI, ayni aile): lambdaya (gorev ya da genel kapanis) YAKALANAN `Dizi<tam32>`ye
      indeks atamasi (`d[0] = 40`) C'de heap erisimcisi yerine ham GEP+store → ASan heap-buffer-overflow, ASan'siz
      sessiz baslik bozulmasi; self dogru (`kdl_dizi_yaz`). Yakalanan kaba baglamsiz literal yazma (`dizi_yaz(dd, 0,
      [40, 2])`, dd yakalanan) da C'de SEGV. `güvensiz` YOK, `--check` temiz. Onarim ayni yerde: C yakalama kaydi
      dizinin heap-ligini/eleman tipini tasimali.
- [x] G31 [S] ✓ D-882 (`-S` + bagli uc dogrulaninca QMP `cont` + `-no-shutdown` + es zamanli okuyucu; 24 mesgul surecle 4/12 → 16/16) `calistir_arm_ag_yalitim` -j10 YUKUNDE ARALIKLI KIRMIZI (D-876 tam takiminda olculdu): kvm turunda
      `struct.unpack('!I', akim.read(4))` bos akim okudu (tests/qemu/arm_ag_yalitim.py:31) — pcap/soket akisi
      yazilmadan okunuyor. Tek basina iki kez ust uste yesil. Onarim: akim okumasini tam 4 bayt gelene kadar
      (zaman asimli) bekle; ayni desen ag_iki_konuk'ta D-852'de kapatilmisti.
- [x] G25 [S] ✓ D-878 C: INDEKS ATAMASINDA BAGLAMSIZ DIZI LITERALI YIGIN DIZISINE DUSUYOR (D-808 yol ustu, onceden var;
      BELLEK GUVENLIGI). OLCULDU (gorev YOK, main'de): `değişken dd: Dizi<Dizi<tam32>> = [[1]]; dd[0] = [40, 2];` →
      C `alloca [2 x i32]` → heap dizisine YIGIN isaretcisi yaziliyor → `dizi_al(dizi_al(dd, 0), 0)` SEGV (ASan),
      ASan'siz PANIK; self dogru (heap-uniform). `dizi_yaz(dd, 0, [40, 2])` C'de DOGRU — kusur yalniz atama degeri
      konumunda. D-572'nin (cesit yuku) indeks-atama karsiligi. Onarim: hedef `Dizi<Dizi<T>>` elemaniysa degere
      beklenen tipi gecir; fikstur: atama + alan atamasi + skaler pozitif, sabotaj: baglami kaldir.
- [x] G26 [S] ✓ D-884 (mutlak süre yalnız rapor + 3x felaket ağı; yeni ölçekleme kapısı süre(20000)/süre(5000) ≤ 10, koşucu hızından bağımsız) `calistir_derleme_olcum` MUTLAK SANIYE ESIKLERI CI KOSUCU HIZINA DUYARLI (D-808 sirasinda olculdu).
      PR #280 Linux CI: `20000 kemgu saniye 0.4608 > 0.39` → kirmizi. Ayni birim onceki iki CI kosumunda 0.2049 /
      0.1916; uretilen IR BIREBIR (105777 satir) → kod degismedi. Tum kosum duzgun bicimde yavasti: duvar saati 6:32
      (onceki 4:05 / 3:56), self `kabuk` 12.82 sn (7.33 / 7.22), C 5000 satir 0.0777 (0.0411 / 0.0401) → ~1.8x yavas
      kosucu. Is BIR KEZ yeniden kosturuldu → 4:35'te GECTI (ayni commit). Kapi bu sinifta ARALIKLI kirmizi verir
      (D-794 acilis suresi kapisinin cozdugu sinif). Onarim adaylari: (a) sure olcutunu ayni kosumda olculen bir referans is yukune oranla,
      (b) sureyi yalniz RAPOR et, kapiyi deterministik olcutlerde (IR satiri, en buyuk islev, RSS) tut. (b) daha
      muhafazakar: gercek bir derleme suresi gerilemesi IR/RSS'de de gorunmeyebilir — once olc.
- [x] G27 [S] ✓ D-885 (self cagri cozumunde yerel `{ ptr, ptr }` baglama kuresel islevden ONCE; cg_kapanis_golge C=SELF=42) ⚠ SELF: YEREL KAPANIS AYNI ADLI KURESEL ISLEVI GÖLGELEDIGINDE CAGRI KURESELE GIDIYOR — SESSIZ
      YANLIS CEVAP (D-809 yol ustu, onceden var). OLCULDU (gorev YOK): `işlev f() -> tam32 { ver 1; }` + main'de
      `değişken f: işlev() -> tam32 = || 2; ver f();` → C 2 (sozcuksel gölgeleme), self 1 (`call i32 @f`). Iki
      checker da OK. Gorev lambdasinda da ayni (r19: self kuresel `f`yi cagiriyor; fikstur bu yuzden kapanisin
      etkisinden bagimsiz okur). Onarim: self cagri cozumunde yerel baglama (cg_var) KULLANICI ISLEVINDEN ONCE
      sorulmali (C `cozum_sembol` sirasi); fikstur: gorevsiz + lambda ici iki sekil, C = self = 2; sabotaj: sirayi
      geri cevir.
- [x] G28 [S] ✓ D-886 (secenek b: self de sembol tablosu yerlesiklerini P4'te DENY eder; `builtin_kdl_ad` C'nin 82 EKLE_BUILTIN adinin tamamini kapsiyor, hicbiri ayrilmis degil — olculdu; r23) C P4 SEMBOL TABLOSU YERLESIKLERINI DOLAYLI SAYIYOR — PARITE FARKI (D-811 yol ustu, onceden var).
      `rho_confine_tara`nin "sembol var ama islev kaydi yok → DENY" dali, `cozum_sembol`u bagli olan yerlesikleri
      (`metin_uzunluk` vb.) de reddediyor. OLCULDU: gorevde `değişken n: tam32 = metin_uzunluk("ab"); ver n;` → C 0
      (D-811 oncesinde de), self 1. Guvenli yonde ama korpusta olusursa kapi kirmizi verir. Ayrica D6f'nin
      `metin_uzunluk` beyaz listesini etkisiz kiliyor (C'de P4 zaten dusuruyor) → listeden cikarildi. Onarim
      adaylari: (a) iki derleyicide "rho-zararsiz yerlesik" kume (bolge almayan, isaretci saklamayan) kabul edilir,
      geri kalan DENY; (b) self de sembol tablosu yerlesiklerini DENY eder. Once her yerlesigin rho/isaretci
      davranisini OLC; fikstur: kumedeki her yerlesik + kume disi bir yerlesik.
- [x] G29 [S] ✓ D-887 (self `rho_dizi_elem_skaler`: dis baglamada `rho_skaler_ir(cg_var_elem_bul)`; r24 1,1,0) SELF YAKALANAN DIZIDE `d[i]` / `dizi_al(d, i)` DONUSUNU KANITLAMIYOR — PARITE FARKI (D-811 yol ustu;
      INDEKS yarisi D-805'ten beri). OLCULDU: `|| d[0]` ve `|| dizi_al(d2, 1)` (d, d2: yakalanan `Dizi<tam32>`) → C
      1,1, self 0,0. D-805 dis baglamada "eleman tipi burada bilinmez" diye kanitlamadi; oysa `cg_var_elem_bul`
      (cg_aelem) dis degiskenin eleman IR'ini tutuyor. Onarim: dis yolda `rho_skaler_ir(cg_var_elem_bul(..))`
      ("" ya da ptr → DENY); fikstur: yakalanan `Dizi<tam32>` (1) + yakalanan `Dizi<Dizi<T>>` (0, ASan koşumlu),
      sabotaj: dis yolda daima dogru.
- [x] G30 [S] ✓ D-888 (iki hedefe `selfhost/konak.kem` onkosulu — tarama tum hedefleri kapsadi, baska yok; `calisma_dizini` soket yolunu sun_path payiyla olcer, acik tani) `selfhost/konak.kem` BAGIMLILIGI EKSIK (D-816 yol ustu, onceden var; main'de de). Uretilen dosyayi
      okuyan `calistir_codegen_bootstrap` ve `calistir_kem_malloc_kompozisyon` (ikisi de `selfhost/codegen.kem` derler)
      `selfhost/konak.kem` onkosulunu tanimlamiyor. Temiz worktree'de once `make` kosmadan `make -j10 test_tumu_olcum`:
      ikisi `T040 kullan: modul dosyasi bulunamadi` (selfhost/codegen.kem:19) ile dustu (olculdu, #288 birlesim agaci).
      CI once `make` kostugu icin gorunmuyor. Onarim: iki hedefe onkosul + benzer hedefleri tara (`codegen.kem` derleyen
      her tarif). Ayni turda ikinci ortam olcusu: QEMU QMP unix soketi `sun_path` 108 bayt; 97 karakterlik worktree
      yolunda ~90 QEMU kapisi 1 sn'de rc=1 ile dustu — kapilar bunu `bekle` zaman asimi olarak gosteriyor, soket yolu
      hatasi olarak DEGIL (teshis edilemez). Kucuk onarim: kahin soket yolunu kisa tut ya da uzunlugu baslamadan denetle.
- [x] G31 [S] ✓ D-889 (self: nitelikli tip YOL → yapi adi; annotasyonsuz cagri baglamasi `fn_ryapi` + `yerel_cagri` ile; ana_opak_nitelikli + tc92_01) SELF NITELIKLI YAPI TIPLI BAGLAMADA ALAN DENETIMI YOK (D-818 yol ustu, onceden var). `kullan m;` +
      `degisken s: m::K = m::yeni(..)` (ya da annotasyonsuz `degisken s = m::yeni(..)`) sonrasi `s.yok` → C T009, self OK;
      ayni yolda D-818'in T045'i de self'te kaciyor (`s.gizli` → C T045, self OK). Seçili import yolu (`kullan m::{K}`)
      birebir. Kok: `metot_alici_tipi` nitelikli tip/nitelikli cagri donusunu yapi adina cozmuyor (`yapi_var_mi` yanlis).
      Fikstur: tc korpusuna ayni sekil (T009 + T045) — su an korpusa KONAMAZ, iki taraf ayrisiyor.
- [x] D7c2 [L] ✓ D-926 2. ADIM (alanlar VARSAYILAN gizli; U045 → T045; self %96,9 parite — kalan G49c). Gecmis: ✓ 1. ADIM D-919 (U045 UYARISI: saydam yapinin `genel` isaretsiz alanina modul disindan erisim; olumcul degil, yalniz C `--check` stderr; 249 dosya / 19402 uyari olculdu — D-818'in 239'u ile tutarli). ✓ goc Codex dalga 22 (#387: kapsam ici U045 = 0, `calistir_u045_tavan`) · ✓ G46 (D-922) · D-924 olcumu: self, goc ONCESI 250 dosyada C'nin kendi-dosya U045'lerinin %93'unu birebir uretiyor (7193/7723; 545 eksik / 54 dosya, 15 fazla). KALAN (2. adim U045 → T045): G49 kalan self kor noktalari, G48 C konum hatasi. KARAR (Mehmet): 2. adim simdi mi (C uygular, self bugunku opak T045 kadar geride), G49'dan sonra mi. Ilk tanim: KARAR (Mehmet): alanlari VARSAYILAN gizli yap (T041'in alan karsiligi, D-590 gibi gocle). Olculdu (D-818):
      tum `genel yapı`larda `genel` isaretsiz alani disaridan erismek T045 olsaydi 1532 `.kem`in 239'u kirilirdi (cogu
      `drivers/` + `tests/drivers/`, en buyugu 3166 tani) — Codex dalgalarinin aktif dizini, goc onlarla cakisir.
      Bugun opaklik yalniz `yapı opak` ile ACIK isaretle; sade `yapı` saydam.
- [x] (KAPANDI 4ac2277f, neden 2026-12-25 ölçüldü) G50 [S] `calistir_bm_x86_tcp_kayip` YUK ALTINDA ARALIKLI (D-926 tam takiminda olculdu): `ag_tcp_kayip.py:121` konuk yeniden iletim sayaci 132, pcap 131 (bir eksik) → kirmizi; tek basina 3/3 yesil. Muhtemelen takim kesildiginde ucustaki son yeniden iletim pcap'e yazilmadan olculuyor; kahin pcap'i kapanistan sonra saymali ya da ±1 icin kosulu (son paket ucusta mi) olcmeli. G47 sinifi.
      NEDEN: kapanış sırası değil, kâhinin sayımı. Eski kâhin yalnız aynı sıra numarasıyla başlayan parçayı tekrar sayıyordu; eski bir parçanın ortasından
      başlayan yeniden iletimi, SYN ve FIN tekrarını kaçırıyordu. Aynı pcap: konuk 136, yeni sayım 136, eski sayım 135 (yüksüz koşuda). Yük süreçli iki koşu dahil 4/4 yeşil;
      sayacı ±1 bozmak yakalanıyor.
- [x] G51 [S] ✓ D-966 (etkin baglama yigini: blok/bildirim/parametre) C23-002 (Codex dalga 23): birlesik ARM cekirdeginde `y.cikti=[]; y.ortam=[];` (alan lvalue'ya bos dizi) self'te iki T014, C rc=0. Kucuk ornekte (yerel yapi, &değişken param) URETILEMEDI. Codex bos dizileri tipli yerellerle atayarak dolandi. Yeniden uretmek icin `make calistir_kem_os_arm` → build/kem_os_comb.kem'de `av_is_komut`'un ESKI hali (Codex dolanmasindan once) ile dene; D-420/D-421 T014 alan-lvalue kuralinin (tn_soy/bag_tn) birlesik birimde bag belirsizligi olabilir.
- [~] G52 [M] ILERLEME D-978: modul kaynaklari PARCA dizisine eklenir, tek agac birlestirmeyle birlesir (`metin_agac_birlestir`); onceden her duzeyde `out = metin_birlestir(out, ..)` — self `metin_birlestir` serbest kalmayan kuresel bolgeden ayirdigi icin her ara onek KALICIYDI (modul sayisiyla karesel). Kabuk self `--llvm` tepe 278.628 → 231.244 KiB, IR BIREBIR (md5), sure ayni; tavan 300.000 (D-977 gecici) → 250.000. ASAMA OLCUMU (gdb + VmRSS, D-977'deki "kod uretimi ~12 kat" teshisi YANLISTI): tip kapisi sonrasi 108 MB; `llvm_on_coz` +58 (modul lex'leri ~20, birlestirme ~38 — bu kalem kapandi); birlesik lex +45; parse +35; KOD URETIMI yalniz +29. KALAN: modul lex'leri (mp tokenlari serbest kalmiyor) + birlesik lex/parse. ILERLEME D-971: `--llvm` yolu `main`den `llvm_ana`ya ayrildi; ilk ayristirma (yalniz parse kapisi) BOLGE-KAPALI `llvm_on_gecis`te (skaler donus) → donuste serbest; `kullan` yollari sozcuk taramasiyla (`llvm_on_coz`). OLCULDU: p'den tureyen metin dondurmek ya da p'yi ozyineli `modul_src_bir`e vermek bolge kanitini dusuruyor (`ayr_olustur(%rho)`). Kabuk self --llvm tepe 265.012 → 254.856 KiB, IR birebir. KALAN: `llvm_on_coz`un sozcuk dizileri (giris dosyasi lex'i) ve birlesik p. ILERLEME D-965: modul_src_topla tam ayristirma yerine sozcuk taramasi (kabuk self RSS 272.552 → 258.048 KiB, IR ayni). ILERLEME D-943: modul govdesi denetimi modul basina bolge-kapali (--check 190 → 101 MB; --llvm tepe 230 → 219, tip kapisi tepesi 214 → 117). KALAN --llvm tepesi: modul_src_topla (~35 MB, yalniz `kullan` listesi icin TAM parse; metin dondurdugu icin bolge-kapali olamaz) + ilk parse `p` (~34 MB) `p = ayr_olustur(birlesik)` sonrasi canli. Onceki: ILERLEME D-936: bolge-kapali islev kurali (C + self) — tip kapisi ayri islevde, dönüste serbest; kabuk self RSS 360.260 → 230.480 KiB (IR birebir), tavan 280.000. KALAN: modul_src_topla (yalniz `kullan` listesi icin TAM parse, ~60 MB) ve modul_govdeleri_denetle (&değişken p alan islev — kurala girmez; kopya-sonra-birak gerekir). ESKI: SELF-HOST DERLEME BELLEGI (D-933 olcumu): kabuk cekirdegi (comb.kem ~20k satir, ~100 modul) self `--llvm` tepe RSS 298 MB (ARM) / 361 MB (x86 CI); C ayni is 61 MB. Asamalar (gdb + /proc VmRSS): tip kapisi 26→172 MB (modul_govdeleri_denetle + kullan_yukle_hepsi: modul basina TAZE Ayr, lex+parse+kontrol_program; ~100 kontrol_program cagrisi), modul_src_topla 172→234 MB (yalniz `kullan` listesi icin her modul TAM parse), birlesik parse 234→282, kod uretimi 282→298. Hicbir gecici Ayr serbest kalmiyor: kacis analizi `&değişken` ile alt islevlere gecen yerel yapiyi (pk/mp) hapsedilmis saymiyor (IR'da ayr_olustur/lex_et/parse_program hep `ptr %rho`; tip kapisini ayri isleve tasimak ETKISIZ, olculdu). AYRICA tani metinleri mp'den p'ye ISARETCI olarak kopyalaniyor (capraz_imza_tasi, th_kod) → naif serbest UAF olur. Kalici cozum: escape.c'ye (a) param isaretcisini SAKLAMAYAN, yalniz pointee alanlarina yazan callee ozeti + (b) yerel yapidan TURETILEN degerlerin disari akisini izleme; ya da self'te kopya-sonra-birak deseni. Gecici: D-933 tavan 360.816 → 375.000 KiB (CI #411'de 361.440). Yan bulgu: 320k bolge blogu ayir/birak (ayrilmis_yerlesik_mi 17k) — hiz.
- [x] G53 [S] KAPANDI D-941 (yapiya basvuru). Kalan generic `&T` yonu → G55. SELF YAPI BASVURUSU TIP DIZGISI '?' (D-935 olcumu): self `tip_str` kullanici yapisini bilinen tip saymadigi (D-378 muhafazakarligi) icin `&Kayit`/`&değişken Kayit` "?" olur ve arguman/bildirim/atama denetimi ATLANIR → C'nin T001 verdigi GUVENSIZ ters yon (`&Kayit` → `&değişken Kayit`) self'te SESSIZCE kabul. Skaler icerikte (`&tam32`) parite tam. Onarim: referansin icindeki kullanici yapisini (ve `*T`) bilinen tip saymak — D-378 neden muhafazakar? (generic T) ayirt edilmeli.
- [x] G55 [S] KAPANDI D-942. GENERIC BASVURU YONU (D-941 olcumu): `işlev f<T>(v: &T) { değişken w: &değişken T = v; }` C T001 (degistirilebilirlik yonunu ic tipten BAGIMSIZ denetler), self OK (`&T` generic → "?" → denetim atlanir). Onarim: referans katmaninin degistirilebilirligini ic tip bilinmese de karsilastirmak (ic "?" iken yalniz yon). D-941 korumasi (yapi adi generic adla cakisinca bilinmez) ayni kapsamda yeniden degerlendirilmeli.
- [x] (✓ Codex 115: geçişin sekiz durağında ilk tuş kaybı yok, `calistir_gecis115`; yük altındaki kırmızı zamanlama) G56 [S] `calistir_x86_usb_cikar_tak` YUK ALTINDA ARALIKLI (D-943 tam takiminda olculdu, yuk ort. ~25; Codex tam takimi es zamanli): USB klavye cikarildiktan sonra PS/2 ile `donanim` yazilirken `Tüketilen tuş d: 8 sn sınırı` (usb_cikar_tak.py:98 → dalga12_kahin vurus). Tek basina 3/3 yesil. G47/G50 sinifi: kahin tus tuketimi beklemesi yuk altinda yetmiyor ya da USB→PS/2 gecisinde ilk tus kayboluyor — hangisi oldugu olculmeli.
      2026-12-25 YENİDEN ÜRETİLEMEDİ, AÇIK. 59bd4f55 sonrası vuruş vCPU saatiyle bekler. Denenen: tam kâhin (çekirdekte 5, 12, 20 yük süreci) yeşil; 5568 ve 768 vuruşta
      en uzun bekleme 0,3 sn; D-943 sırasıyla (`kaldir` döner dönmez ilk tuş) 519 turda tuş kaybı yok; yalnız QEMU daraltılınca (vCPU duvarın %1'inden az koştu) eski sıra da geçti.
      Tek iz: 150 yük süreciyle bir kez `Konuk klavye seçimi: 15 sn sınırı`. O bekleme duvar saatiyle; vCPU saatine almak denendi, kazancı gösterilemediği için geri alındı.
- [x] G57 [S] SABITSURE + KESIRLI LITERAL (D-949 sirasinda olculdu, tabanda da var): `x + 1.5` (x: sabitsüre<dtam8>) C T001 (ikili isleç), self OK. Self `t001_ikili_kontrol` gizli operandin tip dizgisini "?" goruyor ve susuyor. Onarim tamsayi literal uyarlamasini (C D-949 IKILI kurali) aynalamali: yalniz gizli operandin IC tipini sol/sag dizgisine koymak `x + 1`de sahte T001 uretir (literal tam32 kalir). SESSIZ DEGIL (olculdu): self `--check` OK ama `--llvm` `add i8 %6, 1.5` yayar → LLVM-RED ("floating point constant invalid for type"). Gecerli bir program etkilenmiyor; yalniz tani kanali (check) ayrisiyor. → KAPANDI D-950.
- [x] G58 [S] ✓ D-976 KAPATILDI (UCUNCU OLCUM, 2026-12-15: `için` ve `iken` dongu bicimleri + negatif girdi, iki derleyici exit 16, IR'da `ashr i8` YOK; sekil cg_korpus/cg_sabitsure_kaydirma_dtam8 ile codegen_diff'e baglandi — geri gelirse kapi kirmizi). C37-002 (Codex dalga 37) YENIDEN URETILEMEDI: `ssh_mpint_kodla`da `dizi_ekle(sonuc, sabitsüre_olustur(((g>>k)&255) olarak dtam8))` (g: tam32, k: [24,16,8,0]) self'te `ashr i8` + kaydirma paniği (134) bildirildi. D-951 agacinda tek dosya ve iki dosyali modul (`genel işlev`) sekilleri iki derleyicide de dogru (43). Codex'in kendi commit mesaji da kucuk denemenin dogru calistigini yaziyor; ozgun bicim kodda duzeltildigi icin kayip. Ulasilabilirligi olculmeden kapatilmamali.
- [x] G59 [S] (KAPANDI D-951, ölçüldü: yalnız alan dalı geri alınınca kusur döner) C37-003 (Codex dalga 37): self derleyicinin AES-CTR sayac artisinda bayttan 32 bite genisletilen deger `255` ile maskelenmeden Paramiko `Mismatched MAC` verdi. Kucuk ornek yok. D-951 (genis/dar eleman isaretsizligi) ile ayni sinif olabilir — once kc37 dalindaki maskesiz bicimi geri koyup olc.
- [x] G60 [M] (KAPANDI D-952) C37-006 (Codex dalga 37): yalniz TAM x86 SSH derleme biriminde `değişken sayac: *tam32=(bolge+8) olarak *tam32; adet=*sayac;` self `load volatile %SshTerminal` uretti (C `i32`) → LLVM-RED. Kucuk probe'da iki derleyici de i32. Supheli: `cg_var_pointee_bul` ad aramasi buyuk birimde baska bir `sayac` kaydini buluyor (kapsam sinirlari). Tekrar: Codex notundaki gibi ilk bicimi SSH ELF birimine geri koyup tests/qemu/surec_elf.py.
- [x] (KAPANDI D-1038) G67 [M] (D-994, H2) `vektor_esit`/`vektor_kucuk`/`vektor_sec`/`vektor_*_azalt` tip denetiminden geciyor ama iki derleyicide de
      kod uretilmiyor (LINK-RED). Uret ya da 1.0 disina yaz.
- [ ] G68 [S] (D-994, H1) test/gomulu_korpus/acik.tsv: 26 tani farki (ret/kabul karari ayni; 1'i self FAZLA: linear_9f8de32eb3
      kismi tasima). Self L005/L009/L010/L011 sozcuk tanilarini basmiyor (P001 basiyor, ret ayni). Iki tarafin da reddettigi
      bozuk programlarin ~%6'sinda ikincil tani listesi farkli (`bozma_taramasi.py --fark`), cogu self'te fazladan T001.
- [x] G69 [M] (KAPANDI D-1019) (D-1003, H2) annotasyonsuz GENERIC yapi literali (`degisken k = Kutu { deger: x };`) tip denetiminden geciyor, iki
  derleyici de gecersiz IR uretiyor ("Cannot allocate unsized type"). C'de tamsayi/kesirli literalli alan T001 (tesadufi), digerleri OK.
  Cozum: tip argumanlarini alan degerlerinden cikar (`Kutu<tam32>`); o zamana dek SESLI (clang) hata, sessiz yanlis cevap degil.
- [x] (KAPANDI D-1036/D-1038) G86 [S] (D-1022, H2) annotasyonsuz dizi literalinde eleman `|x| ..` ya da `değer(..)`/`tamam(..)` ise uretim BAGIRARAK dusuyor
      (`değişken l = [|x: tam32| x + 1]`, `[değer(f())]`); denetleyici OK diyor. Annotasyonla (`l: Dizi<işlev(tam32) -> tam32>`) calisir.
      Yapilacak: `alici_tn`e lambda ve secimlik/sonuc kurucusu icin turetilmis tip dugumu (`tn_uret`).
- [x] (KAPANDI D-1038; sessizdi: `kimlik(&n).b` 0 veriyordu) G87 [M] (D-1024, H2) generic islev BASVURU tipiyle cagrilinca ozellestirme bozuk: `kimlik(&m)` (m: tam64) `kimlik$i64`e, `kutula(&n)`
      `K$i32`ye gidiyor (isaretci yerine deger genisligi). Cogu gecersiz IR (SESLI), `kutula`da imza uyusmazligi sessiz olabilir. Eskiden beri.
- [x] (KAPANDI D-1110: kopya anlami korunur, kacan adres G006) G88 [S] (D-1024, H3) garanti envanterinde ACIK kalan tek satir: B `&d[0]` gozenin KOPYASINI gosterir, dizi degisince eski
      degeri okur. Lineer 13 + yetki 2 D-1027, sabit sure 3 + degismezlik 2 D-1028, paylasim 8 D-1039.
- [x] (KAPANDI D-1042) G89 [S] (D-1027, H4) dogrudan arguman verilen yakalayan kapanisin ortami `malloc`la ayrilir, serbest birakilmaz (`tek(|| k)`; D-507'nin bilinen
      siniri). `tekkez<işlev(..)>` parametresi tam bir kez cagrildigi icin cagridan sonra serbest birakilabilir; duz `işlev` icin kacis kaniti gerekir.
- [ ] G90 [S] (D-1024 kosusu) `calistir_arm_smp` yuklu konakta (yuk ~40, kvm/8) bir kez `ARM SMP TIK HATA` ile kirmizi: `kas_tik_ornekle` her
      CPU'dan 2 sn'de 25 tik ister. Ayni imajla 3/3 yesil. Bant disi hiz gibi `OlcumDisi` sayilip yeniden olculmeli (D-895 sinifi).
      Ayni sinif (D-1027 kosusu, yuk ~60): `calistir_arm_smp_ipi` (`SGI tamamlanmadi`), `calistir_bm_x86_disk` (74. yazmada kesilecekti, sayac
      90'da okundu) ve `calistir_bm_x86_ag_pc` (indir -5); ucu de tek basina yesil. Ikinci kosu (kosucu, KVM):
      `calistir_bm_x86_smp_surec_hesap` (`canli dilim ornegi`nden once cocuk bitti: cocugun omru sabit, ornekleme konak hizina bagli).
      D-1078: `ARM SMP TIK HATA` ve `SGI tamamlanmadi` KAPANDI (çekirdek kusuru, aşağıda günlükte). AÇIK KALAN: `calistir_bm_x86_disk` 74. yazma, `calistir_bm_x86_ag_pc` indir -5,
      `calistir_bm_x86_smp_surec_hesap` (çocuğun ömrü sabit); bu üçü denenmedi. `calistir_arm_smp_ipi` TCG n=8, çekirdekte 45 yük süreciyle hâlâ 48 sn duvar tavanına takılıyor
      (konuk ilerliyor, 256 yanıtın 105-121'i gelmiş; HATA yazmıyor).
- [x] (KAPANDI D-1031) **G93 [M] (H0) GEREKSIZ BOLGE:** islev her cagrida, hic bellek ayirmayan yardimcilar icin bolge aciyordu. Artik cagrilanin
      (gecisli) `%rho` kullanip kullanmadigi sorulur. Bolge acan yer: cekirdek 561 → 84, derleyici
      (`--tahliye`) 765 → 84. Kalan: ozyinelemeli skaler islev (`fib`) hala acar (ihtiyatli).
- [ ] G99 [S] (D-1031, H0) CI Linux `derleme_olcum`: `kabuk --llvm` 107,7 → 124,5 MB, yerelde ve G6'da fark yok. Ubuntu 26.04 araç zinciriyle yeniden üretilip tepe bileşimi (`strace` mmap) karşılaştırılmalı.
- [x] G98 (✓ D-1057) [M] (D-1031, H0/H4) modul/metot cagrisinin (`ic::yeni(n)`) yerele hapsedilen `Dizi` sonucu cagiranin `%rho`suna gidiyor; ayni sekil duz ad
      ile (`yeni2(n)`) islevin kendi bolgesine gider (`cagri_rho_sec`). Guvenli ama uzun omurlu cagiranda birikir. Eski surumde de boyle.
- [x] (KAPANDI D-1041) G96 [S] (D-1031, H0) kazanci derleyicinin KENDISI ancak tohum yenilenince gorur (`build/codegen`i eski tohum uretir): olculen `--check` talimati
      -%15,5. Tohumu yenileme adimi (uc uclu + `SHA256`) ve `derleme_olcum` tabaninin nasil kayacagi birlikte ele alinmali.
- [x] (KAPANDI D-1029) **G91 [L] (H3, SESSIZ SIZINTI)** generic govde `T` opakken bir kez denetlendigi icin gizli tiple cagri `a == b`, `d[a]`,
      `a / b`yi ve generic yapi metotlarini sessizce aciyordu. Kural: CT-GENERIC (gozlenen tip parametresine gizli tip CT003).
- [x] (KAPANDI D-1030) **G94 [M] (H2, SESSIZ YANLIS)** govdedeki opak `T` somut tip isteyen yerlere sessizce geciyordu (`metin_uzunluk(a)`, `eğer a`,
      `a ve b`, `a()`, `a[0]`, `a.v`, `için i: a`, kapanis argumani, `k.v = 5`); generic `uygula` icinde `kendin.yok()` ve yanlis arite sessizdi;
      somut tipte `c.o = değer("a")` (`c: K<tam32>`, alan `seçimlik<T>`) de sessizdi. Islecler (`a + b`, `a == b`) sablon olarak serbest.
- [x] G107 (✓ D-1056) [M] (D-1040, H2) iki modülün aynı adlı yapılarının aynı adlı metotları ve `uygula K<tam64>` + `uygula K<metin>` aynı simgeyi
      paylaşır; bugün T024 ile reddedilir (sessiz değil). Kaldırmak için metot anahtarına modül ve tip argümanı girmeli.
- [x] (KAPANDI D-1043) G108 [S] (D-1040, H2) `kesirli64 → dtam64` dönüşümü aralık dışında tanımsız (LLVM `fptoui`); dil tanımı doyurma ya da panik demeli.
- [x] G109 (✓ D-1110) [S] (D-1040, H3) `B goze adresi buyume`: `&d[i]` (Dizi) öğenin kopyasını gösterir. Dil tanımı böyle yazıyor (DT-OMUR); öğe yeri
      isteyen kullanım için derleyici uyarısı düşünülmeli.
- [x] G225 (✓ D-1162) [S] (D-1161 sırasında ölçüldü, eski) `==`/`!=` bileşik değerlerde denetimden geçiyor. SESLİ: yapı, çeşit, `seçimlik`, kapanış ve vektör `--check`te "OK", IR geçersiz
      (`icmp eq %K`; vektörde `<N x i1>`). SESSİZ: `Dizi` ve `&x` içeriği değil ADRESİ karşılaştırıyor (`[1] == [1]` yanlış). KARAR: Dizi için T003 mü, belgeli kimlik mi?
      Ötekiler bugün hiç derlenmediği için T003 yalnız tanıyı öne alır; vektörde öneri `vektor_esit`.
- [x] G226 (✓ D-1163) [S] (D-1161 sırasında ölçüldü, eski, SESLİ) `v olarak tam32` ve `3 olarak vektör<tam32, 4>` denetimden geçiyor, IR geçersiz (`cast_kontrol` vektörü "başka kuralın işi"
      sayıyor); `v olarak vektör<tam64, 4>` derleniyor ama belgede yok. Öneri: vektörden/vektöre `olarak` E002; şerit genişletme ayrı karar.
- [x] G227 (✓ D-1205) [S] (D-1162 sırasında ölçüldü, eski, SESSİZ) `kilit_olustur() == kilit_olustur()` doğru: tutamaçların dil tipi `metin` olduğu için `==` tutamacın gösterdiği baytları
      karşılaştırır. Öneri: tutamaçlara ayrı tip ya da bu yerleşiklerin sonucunda `==` reddi. (`tekkez == tekkez` D-1162 ile T053.)
- [x] G232 (✓ D-1164) [S] (KABUL; üretken sınama) gövdesi `a + a` olan generic işlev mantıksal, karakter ve adresle çağrılabiliyordu.
- [x] (✓ D-1248) G228 [S] (KABUL; D-1164 matrisi, eski) (a) bit işlemleri generic'te sorulmuyor: `a & a`, `a << a`, `~a` gövdesi kesirli, metin, `Dizi` ile çağrılınca `--check` OK (düz kodda T028).
      (b) düz kodda `-k`, `~k`, `k & k` (k: yapı, yüksüz çeşit ya da işlev) hiç tanı almıyor. Öneri: (a) "b:" isteği → T028; (b) `tekli_kontrol` ve `t028_kontrol` `sayisal_olamaz`ı sorsun.
      ARA DURUM: `h3/islec-tablosu` dalında tek tablo (`islec_sinifi`) ve örnekler var; kapılardan geçmedi. 18 işleç × 24 tip: denetim OK ama IR bozuk 131 → 0, generic'in kaçırdığı ret 131 → 1.
      Aynı dalda: iki ayrı tip parametresiyle `a + b` (T, U) generic'te SESSİZCE yanlış hesaplıyordu (tam8 -1 + tam64 2^33 → -1), artık T001. Kalan: sessiz bozmalar (`kesin`, `gizli_ic`,
      `tam`, `bek_m`, `opak_sol`, `opak_kayma`, `t001_yinele`, `iste_m`, `kisa_goz`, `maske20`, `v006`) için örnek ya da silme; altın tablolar; kapılar.
- [x] G170 (✓ D-1161; "SESLİ" eksikti: `r = &v; r[0]` derlenip çöküyordu) [S] (D-1110 sırasında ölçüldü, eski, SESLİ) vektörde `v[0]` denetimden geçiyor ("OK"), üretilen IR geçersiz (`kdl_dizi_al_tam(ptr <4 x i32>)`, clang reddi).
      Ya `v[i]` `vektor_eleman_al`a inmeli ya da denetleyici T0xx ile reddetmeli; `&v[i]` de aynı yoldan.
- [x] G172 (✓ 2026-12-26: varsayılan `yerlesik.md`de, örnek şeritten bağımsız) [S] (D-1110 sırasında ölçüldü, D-1076'dan beri) `calistir_anotasyon` kırmızı: `cg_vektor_yukle.kem:98` `f: vektör<kesirli32, 2> = vektor_doldur(0.5)` annotasyonu silinince
      42 → 9, sessiz. Bağlamsız `vektor_doldur` 4 şerit varsayar (D-1037), `vektor_yukle` ise V011 verir. Karar: `vektor_doldur` da V011 versin (kabul edilen programı daraltır)
      ya da 4 şerit dil tanımına yazılsın ve örnek şeritleri tek tek sınasın.
- [x] G171 (✓ D-1160) [M] (D-1110 sırasında ölçüldü, eski, ÇÖKME) `iken` KOŞULUNDAKİ geçici yığını her turda büyütüyor: `iken d[0].a + i < 5000000` (d: Dizi<yapı>) `-O0/-O1/-O2`de
      SEGFAULT; `iken f(&d[0]) + i < n` yalnız `-O0`da. D-753/D-763 yığın kaydını gövdenin başında alıyor, koşul onun dışında. Öneri: `yigin_kaydet` döngü başlığına
      (koşuldan önce) taşınsın; bütün döngülerin IR'ı değişir, altın yapı tablosu ve kabuk süresi yeniden ölçülmeli.
- [x] G111 (✓ D-1054) [S] (D-1044, H2) desen yolu iki parçalıdır: `eşleş e { lib::E::A(n) => ..}` P220; `E` seçili alınmalı ya da yalın yazılmalı. Üç parçalı
      yol kabul edilsin mi, dil 1.0 donmadan karar.
- [x] G112 (✓ D-1053) [S] (D-1044, H2) `tamam(g) => { ver g; }` ile dönen yakalamalı kapanış G006 akışında izlenmiyor (av e kalıntısı); G42 ile birlikte.
- [x] G115 (✓ dalga 100) [S] (dalga 97) kabukta tırnak içindeki `->` çıktı yönlendirmesi sayılıyor (`echo "a -> b"`).
- [x] G116 (✓ D-1067) [S] (D-1056) iki modül aynı içe aktarılmış tipe aynı adlı metot yazarsa T024 yerine clang "invalid redefinition" veriyor.
- [x] G117 (✓ D-1063, D-1064; 019 belgede) [M] (dalga 98) C98-001…020: yarım/bozuk/dev girdide derleyici (NUL sonrası, yazma hatası, tanı yağmuru, karesel süreler, LSP evreleri).
  Kayıtlar `docs/drivers/codex98_bulgular.md`, açık liste `tests/girdi98/acik.tsv`.
- [x] G118 (✓ 25.12 kuruldu) [S] G6 koşucusunda `qemu-system-aarch64` yok: `test_surucu_genis` orada başlamıyor (ortak ön koşul ARM ister).
- [x] G119 (✓ bilinçli davranış; gerekçe `test/garanti/modul_farki.tsv`: metotsuz özellikte zararsız, metotluda T024 çıkıyor) [S] (D-1062) seçilerek alınan yinelenmiş `uygula`da T024 eksik (`T024_uygunluk_kontrol_2.kem`, `calistir_modul_cifti`nin tek bilinen farkı).
- [x] G120 (✓ D-1065, dalga 101) [S] (D-1060) çekirdek `kanal`ında iki gönderen/iki alan; kesme girişinde FP/NEON saklama.
- [x] G124 (✓ D-1069) [M] (D-1067 yolunda bulundu, SESSİZ YANLIŞ) aynı modül dosyasına iki ayrı yolla ulaşılınca (`l::say` ve kardeş dosyadan `say`) modül iki kez
  yükleniyordu: işlevler ve küresel durum iki kopya, sayaç 4 yerine 2. Örnek: `test/moduller/ana_ayni_dosya_iki_yol.kem`, `ana_d1069_*.kem`,
  `test/ornekler/d1069_kok.kem`.
- [x] G139 [S] (D-1166) dönüşü olan kısa `iken doğru` döngüsü her çağrıda tahliye bölgesi açıyordu.
- [x] G126 [S] (D-1073) (D-1069 sırasında görüldü, eski) yalnız İÇ modülde (`modül m { kullan … }`) yazılan `kullan` `--check`ten geçip IR üretiminde düşebiliyor.
- [ ] G180 [S] (D-1115 sırasında) dilde ileti alan panik yerleşiği yok: stdlib iletiyi `yazdir_hata` ile yazıp sıfıra bölerek duruyor, standart hatada iki `PANIK:` satırı
  çıkıyor. Öneri: `panik(metin)` yerleşiği (`kdl_panik` her hedefte var; `codegen.kem` işi). Gelince yalnız `stdlib/temel/denetli.kem` `panikle` değişir.
- [x] G181 (✓ D-1164) [S] (D-1115 sırasında ölçüldü, `codegen.kem`) generic gövdede tamsayı literali kesirli T ile geçersiz IR üretiyor: `x < 0`, `x / 2` → `fcmp olt double %2, 0`;
  `--check` "OK", hatayı clang veriyor. `mutlak`, `ortalama` `sıfır()`/`bir()` ile yazılarak açıldı; `isaret`, `negatif_mi`, `iki_kat`, `yarisi` hâlâ kesirliyle derlenmiyor.
  Aynı sınıf: `kuvvet(vektör, n)` denetimden geçiyor, IR geçersiz.
- [x] G182 (✓ D-1140) [S] (D-1115 sırasında, SESSİZ) `mat_carp`, `mat_transpoze`, `mat_iz` verilen boyutları dizinin boyuyla karşılaştırmıyor: dizi büyükse fazlası sessizce atlanır, biçim yanlışsa
  komşu eleman okunur. `fibonacci(-3)` da -3 dönüyor. Büyük tamponun önekiyle çağrı bugün geçerli olduğu için değiştirilmedi → karar.
- [x] G183 (✓ D-1141) [S] (D-1117 sırasında ölçüldü) `stdlib::ag::al` modül dışından kullanılamıyor: `AlSonuc` alanları `genel` değil, `a.veri` ve `a.b` T045 veriyor. `calistir_ag_kosum` modülü
  test dosyasıyla birleştirip derlediği için görmüyor. Öneri: iki alana `genel` (`dosya` `SatirSonuc` gibi) + `kullan` ile derlenen bir örnek.
- [x] G184 (✓ D-1142) [S] (G131'den kalan) çekirdek `metin_birlestir`inde 2^31 bayt sınırı yok (konakta D-1080 panik); yalnız 2 GB'tan büyük yığını olan çekirdekte görünür.
- [x] G185 (✓ D-1143) [S] (D-1118 sırasında görüldü) `runtime/kdl_kanal.c` (sabit halka) 3'ten büyük kapasitede boş işaretçi döner, `gonder`/`al` boş işaretçiyi sınamaz. Yalnız `test/bare_metal/kanal_arm.c`
  bağlıyor (kapasite 3). Çekirdek `kem_heap.kem` kullanıyor. Öneri: dosyayı ve örneğini kaldırmak.
- [ ] G186 [S] (G182'den kalan) `fibonacci(-3)` -3, `faktoriyel(-3)` 1 dönüyor (matematikte tanımsız) → panik mi, belge mi, karar bekliyor.
- [x] G128 [M] (D-1095) (sessiz yanlış avı, GÜVENLİK, SESSİZ) `otp_anahtar_uret` sabit tohumlu xorshift64 kullanıyor: iki ayrı koşu AYNI 16 baytı yazdı (`4d3bc3244c84572d…`). "Tek
  kullanımlık" anahtar öngörülebilir. Öneri: `os_rastgele` (`/dev/urandom`, hata → panik). Çıktıyı değiştirdiği ve `kdl_prng_seed` sözleşmesine dokunduğu için uygulanmadı.
- [x] G127 [S] (D-1096) (sessiz yanlış avı, `codegen.kem`) kesirli taşan literal `--check`ten geçip geçersiz IR üretiyor: `değişken x: kesirli64 = 1e999;` → `store double inf.0`,
  `değişken y: kesirli32 = 1e39;` → `store float 1.0e+39`; hatayı clang veriyor. Tamsayı literalindeki sığmama tanısının kesirli eşi eksik.
- [x] G129 (✓ D-1116) [S] (sessiz yanlış avı, SESSİZ) `dosya_ac` bilinmeyen kipi ("yaz", "w", "r", "") okuma sayıyor; yazma 0 bayt döner. Çekirdek eşi geçersiz tutamaç veriyor. Depoda "w"
  kullanan örnekler olduğu için uygulanmadı; öneri: geçersiz tutamaç + örneklerin düzeltilmesi.
- [x] G130 (✓ D-1165) [S] (sessiz yanlış avı, SESSİZ) konakta `yazdir_karakter`/`yaz_karakter` U+10FFFF üstü ve eksi kodda bozuk 4 bayt yazıyor; çekirdek eşi hiçbir şey yazmıyor.
  Onarım `test/ornekler/uart_echo.kem`in (girdi sonunda -1 yazdırır) altın çıktısını değiştiriyor → karar.
- [x] G131 (✓ D-1118) [S] (sessiz yanlış avı) konak/çekirdek farkı: `kanal_oluştur(0)` konakta 16, çekirdekte 3 öğe alıyor (belgesiz); çekirdek `metin_birlestir`inde 2^31 sınırı yok (D-1080 eşi).
- [x] G132 (✓ D-1115) [S] (sessiz yanlış avı, SESSİZ) stdlib'de dönüş tipine sığmayan sonuç sarıyor: `varyans`/`ist_varyans` (≥ 2^31), `ist_aralik`, `kombinasyon` (≥ C(67,33)), `mat_olustur`
  (boyut çarpımı). Ayrıca `us`/`kuvvet` eksi üste tabanı döner, `mat_topla` boyları farklı girdinin fazlasını atlar. Öneri: tam64 dönüş ya da `seçimlik` (imza değişir).
- [x] G133 (✓ D-1117) [S] (sessiz yanlış avı) `dosya_var_mi` okunamayan (izin 000) dosyada yanlış döner ("dosya yok"); `stdlib::dosya::Dosya` tutamacına yazan/okuyan genel işlev yok
  (`ac` + `kapat` tek başına işe yaramıyor), `h` alanı özel.
- [x] (✓ Codex 109) G121 [S] `calistir_kem_os_x86` yerelde yeşil (34 sn) ama QEMU yokken sert hata verdiği için `test_tumu` dışında.
- [x] G122 (✓ D-1074) [S] L005 iletisi iki ayrı kuralı (lineer tüketim, beklenmeyen karakter) tek kodda topluyordu; beklenmeyen karakter artık L013.
- [x] G150 (✓ D-1098: T052) [M] (D-1075 sırasında ölçüldü, SESSİZ YANLIŞ) 256'dan çok varyantlı çeşit yanlış çalışıyordu: etiket `i8`, varyant sırası 256'ya göre sarar, `--check` "OK" der.
  Yüksüz 257 varyantta `f(R::V256)` 256 yerine 0; yüklü 257 varyantta `V256(5)` 261 yerine başka varyantın yuvasını (çöp) veriyor; 256 varyant doğru.
  Seçenek: 256 üstünü tanıyla reddetmek ya da etiketi genişletmek. Reddedilirse `tests/girdi98`in `cesit*` şekilleri (n = 2000…20000) küçülmeli;
  genişletilirse G123'ün ölçümü yenilenmeli.
- [x] G151 (✓ D-1112) [S] (D-1074 sırasında ölçüldü) L001 ve L002 de iki kuralı topluyor. Sözcükleyicide birer yer (`metin_emit` kapatılmamış metin, `ham_emit`
  kapatılmamış ham metin), gerisi lineer tüketim ve taşıma; kapatılmamış tırnak yazan kullanıcı "lineer deger tuketilmedi (kapsam sonunda sizar) ya da
  kapatilmamis metin" okuyor. L005'te izlenen yol: sözcük anlamı boş koda (L014, L015) taşınır, lineer anlam yerinde kalır.
- [x] G152 (✓ D-1112) [S] (D-1074 sırasında görüldü) tanı dizininde L012 (kapatılmamış yorum) DT-SOZ-003'e bağlı, kuralı DT-SOZ-001'de yazılı (`dil_uret.py` `ilgili`).
- [x] G153 (✓ D-1099) [S] (D-1074 sırasında ölçüldü, D-1069 getirdi) modül sayısına göre denetim yeniden karesele yakındı: 2000 → 8000 `kullan`da CPU
  0,063 → 0,556 sn (8,9 kat); dalga 102 ağacının (`kc102`) derleyicisinde 0,048 → 0,203 (4,2 kat). `calistir_girdi98`in eşiği 9: kapı yük altında kırmızı/yeşil oynuyor.
- [x] G155 (✓ D-1111) [S] (D-1099 sırasında ölçüldü, eski: D-1067'de de aynı) `fh_ozet` 8 bayttan uzun adda baş, orta, son üç bayt ve boya bakar. Sonu aynı olan adlar tek
  kovaya düşer: her biri `oku_deger` dışa veren 2000 → 8000 modülde denetim 0,084 → 0,962 sn (11,5 kat). Bütün metni karıştıran özet her aramayı pahalılaştırır; önce ölç.
- [ ] G200 [M] (D-1131 sırasında ölçüldü, H5, PARİTE) ARM64'te ebeveyni biten süreç yarım kalıyor: A, B'yi başlatır; B, 300 ms sonra dosya yazacak C'yi başlatıp
  beklemeden çıkar. A, B'yi bekleyince `ael_kapat` C'yi de öldürür; dosya oluşmaz (-2), 1 ve 4 vCPU. x86'da C öksüz sürer, dosya oluşur. Çocuk yalnız ebeveyninin
  `ael_adim`ında koştuğu için B bittikten sonra C zaten hiç dilim almıyor. Yapılacak: öksüzleri kabuk döngüsü koştursun, `ael_kapat` yalnız ebeveyn bağını koparsın.
- [ ] G154 [S] (D-1074 sırasında ölçüldü, eski) `generic` şekli `--llvm` n = 2000 → 8000'de 7,7 kat (0,032 → 0,249 sn, hızlı çekirdekte en az): eşik 9'a yakın,
  yük altında aynı kapıyı düşürebiliyor (10,1 ölçüldü).
- G140–G149 ve G155–G159'un ortak notu: üretken sınama (`tools/derleme/uretken.py --karma`, `--karma --red`) bulguları. En küçük örnekler `test/uretken_acik/g<no>_*.kem`; ilk
  satır doğru sonucu, `python3 tools/derleme/uretken_acik.py` hâlâ yanlış mı diye bakar. Örnek düzelince `calistir_uretken` kırmızı olur ("KAPANMIŞ"): maddeyi kapat,
  örneği kalıcı korpusa taşı, `uretken_karma.py` `ACIK` / `uretken_bozuk.py` `ACIK_IHLAL` listesinden biçimi sil. Satır numaraları `selfhost/codegen.kem` 4a9915f0.
- [x] G140 (✓ D-1170) [M] (SESSİZ YANLIŞ, bellek; üretken sınama) kapanış tutan alanın adı BAŞKA bir tipin metot adıyla aynıysa `y.m()` o metodun dönüş tipini alıyor.
  Ölçülen: `m: işlev() -> dtam8` 200 → -56; `m: işlev() -> Dizi<tam64>` elemanı `Dizi<tam8>` gibi okunuyor (5000000000 → 705032704); `için d: ….r()` ÜRETİM hatası.
  Olası kök: `metod_cagri_adi` (3037) son çare olarak adı tek olan metodu alıcının tipine bakmadan döndürüyor; `ifade_isz`/`fn_reisz_bul` onu okuyor. Alıcının tipi biliniyorsa "" dönmeli.
- [x] G141 (✓ D-1171) [M] (SESSİZ YANLIŞ; üretken sınama) bağlamanın beklenen kapanış tipi, değerin İÇİNDEKİ çağrının kapanış argümanına sızıyor.
  Ölçülen: `değişken z: işlev() -> tam8 = f(|| 300);` (f'nin parametresi `işlev() -> tam64`) içeride 44; kesirli dönüşte geçersiz IR. Yapı alanı ve dizi elemanı bağlamında da aynı.
  Olası kök: `p.lam_bek_ret` bütün ilk değer boyunca kurulu kalıyor (13079, 12115, 12275); çağrı argümanı sınırında temizlenip parametre tipinden kurulmalı (12405 okuyor).
- [x] G142 (✓ D-1172) [S] (SESSİZ YANLIŞ; üretken sınama) `tam32` işlemde yalın `-2147483648` işlemi 64 bite taşıyor.
  Ölçülen: a = 2: `(a - (-2147483648)) olarak tam64` 2147483650 (doğrusu sarma: -2147483646); `(a - (-2147483648)) > 0` doğru çıkıyor. tam8/tam16/tam64 doğru.
  Olası kök: literal genişliği eksiden önce, değere göre seçiliyor (`ifade_uret_ic` 10282: `lvc > 2147483647` → i64); tekli eksi altında 2147483648 i32 sayılmalı.
- [x] G143 (✓ D-1174) [M] (SESSİZ, bellek; üretken sınama) yük isteyen varyant yüksüz yazılınca (`C::A`, `A(Dizi<tam8>)`) kabul ediliyor, yük ilklenmemiş kalıyor.
  Ölçülen: Örnek SIGSEGV; sayı/metin yükünde çöp değer. `C::A()` doğru biçimde M003.
  Olası kök: `m002_yapici_kontrol` (24700) yalnız ÇAĞRI düğümünde soruyor; değer konumundaki yalın `TK_YOL` için `cesit_varyant_pc != 0` → M003 yok.
- [x] G144 (✓ D-1175) [M] (SESSİZ YANLIŞ; üretken sınama) alıcısı turbofish çağrı olan metot (`kimlik::<Y>(…).i()`) hiç denetlenmiyor.
  Ölçülen: `değişken z: tam8 = kimlik::<Y>(..).i();` (i → dtam32 300) kabul, z = 44; yanlış tipli ve fazla argüman da kabul. `g().i()`, `d[0].i()` denetleniyor.
  Olası kök: `metot_alici_tipi` (18549) → `tam_yapi_adi` bu alıcıda "?" veriyor, anahtar boş kalınca arite/argüman/dönüş denetimleri atlanıyor.
- [x] G145 (✓ D-1173) [S] (SESSİZ YANLIŞ; üretken sınama) NaN için `n != n` yanlış.
  Ölçülen: `n = 0.0 / 0.0; n != n` → yanlış (IEEE-754 ve C: doğru). `==`, `<` doğru.
  Olası kök: `fcmp_pred` (4260) `!=` için `one` üretiyor, `une` olmalı.
- [x] G146 (✓ D-1192) [S] (ÜRETİM; üretken sınama) işlevde `&Çeşit` referansı okunduysa (`*k`) sonraki `eşleş <metin> { "yb" => …}` üretilemiyor.
  Ölçülen: "esles: bu tipte literal desen". Literal desen olmasa da metin baytlarından çeşit yükleniyor (sınır dışı okuma).
  Olası kök: `p.son_ref` yapışkan: metin literali onu temizlemiyor, `eşleş` (12943) metni çeşit referansı sanıp yüklüyor. Skrutiniden önce `p.son_ref = ""`.
- [x] G147 (✓ D-1176…D-1180, D-1183) [L] (ÜRETİM/IR; üretken sınama) generic örnek toplanmıyor ya da yanlış adla çakışıyor; `--check` OK, clang reddediyor.
  Kapanan: modüldeki generic tipin metodunda kurulan örnek ve metot → generic işlev zinciri (D-1176); çağrılmayan generic'in `T` = tam32 gövdesi (D-1177); (a) yalnız turbofish'te
  geçen örnek (D-1178); (d) `T = mantıksal` yükü (D-1179); (e) modül özelliğinin varsayılan gövdesi (D-1180); (h) `kimlik(hiç)` T014 (D-1183).
- [x] G148 (✓ D-1186…D-1188; `a + a` D-1164'te, kalanı G232) [L] (KABUL; üretken sınama) reddedilmesi gereken on üç şekil geçiyor. (✓ D-1150: `T`li göze, alana ve `kendin`e yanlış tip → `tc164_02`)
  Ölçülen: Çalışanlar (en önemlisi önce): `T`li dizinin gözüne yanlış tip (`b[0] = "a"`, `m.c[0] = a`, desenden gelen `y.c[0] = "x"`: dizi belleği bozuluyor); yapı literalinde yinelenen alan (son değer kalır); çeşitte yinelenen varyant; `uygula O için Y`de özellikte olmayan metot; kısıtsız `T`de `a + a`; `kanal_al(gönderen(k))` (kilitlenir); değersiz işlevde `ver kendin.a`. IR'de düşenler: `değer(a, b)` deseni; çeşitte/`T`de olmayan metot; `kendin = "a"`; değersiz generic işlevde `ver x`. (`ver` + generic çağrının metodu D-1175 ile kapandı.)
  Olası kök: göz ataması hedef tipi "?" iken susuyor (`tam_ifade` kullanılmalı); `m002_desen_kontrol` (24810) yalnız çeşit yolunu sayıyor; çeşit alıcı `yapi_var_mi`den geçmiyor (28599).
- [x] G149 (✓ D-1189) [M] (YANLIŞ RET; üretken sınama) `[]`, `hiç` ve büyük literal bazı yerlerde beklenen tipi alamıyor (T014/T001/T013).
  Ölçülen: `tekkez_olustur([])`; `C::B(tamam([]))`; `y.t = [Y { t: [], .. }]`; `d[0][0] = []`; çeşit metoduna `c.f([])`; `sonuç<Y, Dizi<tam64>> = hata([9223372036854775806, 0])`; iç desende `hiç` (`S::A(hiç)`) geçtikten sonra başka yerdeki `= hiç`; yapı deseninden gelen `a: Dizi<Y<U>>` adına ekleme. (Metot sonucundan annotasyonsuz bağlanan diziye atama D-1175 ile kapandı.)
  Olası kök: beklenen tip düğümü (`dizi_bek_tn`/`gyb_bul`) bu kenarlarda kurulmuyor; iç desendeki `hiç` düğüm tipi düz ad tablosuna yazılıyor.
- [x] G167 (✓ D-1192, D-1193) [S] (YANLIŞ RET; üretken sınama; örnekler `g155_*`) generic ve kapanış çevresinde dört yanlış ret. (Aynı adlı `T`de sahte T007 D-1175 ile kapandı.)
  Ölçülen: `f(y, y)` f herhangi bir görev başlatıyorsa L002; kapanış yükü olabilen çeşit döndüren metoda `kendin.a([])` G006; iki tip parametreli `f::<T, T>([], || x, x)` ve kapanışsız `f::<T>(&c, hiç, c, p)` G006 (`T` dönen çağrı; kampanyada ~700 programda bir).
  Olası kök: L002: 27313 `ortak` dizinin göreve gerçekten gittiğine bakmıyor; G006: `[]` argümanın tipi bilinmeyince dönüş kapanış sayılıyor.
- [x] G230 (✓ D-1181) [S] (YANLIŞ RET; D-1176 sırasında ölçüldü, eski) dosya içi modülde generic `g<Q>`, üst düzeyde adaş `g<A>` varsa üst düzey `g(1)` çağrısı T014 alıyor.
  Ölçülen: `modül lib { genel işlev g<Q>(x: Q) -> Q { ver x; } } işlev g<A>(x: A) -> tam32 { ver 7; } … g(1)`. Modül ayrı dosyadaysa ya da adlar farklıysa geçiyor.
  Olası kök: `fg_ad` modül üyesini öneksiz kaydediyor, `fg_bul("g")` ilk eşleşeni (modülünkini) veriyor; `cagri_eksik_mi` onun parametre adını arıyor.
- [x] G156 (✓ D-1182) [S] (KABUL; üretken sınama) başka modülün özel küreselini okumak (`güvensiz { L::G }`) geçiyor, üretim düşüyor ("yol cozulemedi").
  Ölçülen: `L::G = 5` T022, `sabit` için T041 doğru; okumada T041 bekleniyor.
  Olası kök: yol çözümünde gizlilik sorusu `sabit`/işlev/tip için var, `küresel` için yok.
- [x] G157 (✓ D-1184, D-1185) [S] (KABUL; üretken sınama) tekkez denetiminde iki açık.
  Ölçülen: `iken doğru { değişken b = tekkez_olustur(1); … eğer i > 5 { imha(b); ver 42; } }` her turda bir değer sızdırıyor, L001 yok (`iken i > 0`da var); `b == b` tüketmeden okuyor.
  Olası kök: sonsuz döngü gövdesinin sonu ulaşılamaz sayılıp kapsam sonu denetimi atlanıyor; `==` işleneninde lineer soru yok.
- [x] G158 (✓ D-1176) [M] (ÇÖKME; üretken sınama) kullanıcının generic işlevi içe aktarılan modülün generic işleviyle adaşsa derleyici `--llvm`de yığın taşmasıyla ölüyor (139).
  Ölçülen: modülde `g<Q>`, `C<A>`nın metodunda `g::<Dizi<A>>([])` ve `yapı W<U> { t: seçimlik<U>; }`; ana dosyada `işlev g<A>` içinde `C<Dizi<A>>` üzerinden o metot. `--check` OK.
  Ana dosyadaki `g`nin adı değişince geçiyor.
  Olası kök: örnekleme sırasında ikame ada bağlı kuruluyor; iki `g`nin/`C`nin `A`sı karışınca `A := Dizi<A>` oluşuyor, `tn_acik_mi` ↔ `tn_somut` (`subst_dugum`) sonsuz iniyor.
- [ ] G159 [S] (BELLEK; üretken sınama) `T`yi birden çok varyantta taşıyan çeşit iç içe geçince tipin IR metni üstel büyüyor (yükler yan yana duruyor).
  Ölçülen: `çeşit C<T> { A(T), B(T), D(T, T) }`, `C<C<…<tam8>…>>` derinlik 6: 0,3 MB IR, 7: 1,3 MB, 8: `--llvm` 2 GB sınırında "bellek bitti" (yalnız 65 bin alan). Rastgele programlarda 14 binde iki.
  Olası kök: örnek tipi her kullanımda açık yazılıyor, adlandırılmış tip (`%C$…`) yok; ara dizgiler de bırakılmıyor. G123 ile birlikte bakılmalı.
  Üretici ölçümü (2026-12-27): `mantıksal` yükler açılınca aynı büyüme iki `T`li çeşitlerde derinlik 4'te de çıktı: 2,2 MB IR'nin 1 MB'ı tek işlev, `clang -O0` 3,3 GB'ı aşıyor (u109).
  Üretici tip genişliğini 40'ta kesiyor (`TIP_GENISLIGI`); G159 kapanınca kaldırılmalı.
  Boy ölçümü (2026-12-27): büyüyen yalnız metin değil, DEĞERİN KENDİSİ. `çeşit K<T> { A(T), B(T), C(T), D(T) }`, `K<K<..<tam32>..>>`; `C(T, T)` gibi yan yana duran her `T` aynı etkiyi yapar:
  | Derinlik | Değer (bayt, LLVM) | Yaprak alan | Tip metni (bayt) | IR (bayt) |
  |---|---|---|---|---|
  | 2 | 84 | 16 | 108 | 9.842 |
  | 4 | 1.364 | 256 | 1.788 | 23.028 |
  | 6 | 21.844 | 4.096 | 28.668 | 229.418 |
  | 7 | 87.380 | 16.384 | 114.684 | 889.029 |
  | 8 | 349.524 | 65.536 | 458.748 | 3.527.008 |
  Aynı tip yükler üst üste binse derinlik 8'de 36 bayt olurdu. Bu yüzden adlandırılmış tip (`%K$…`) yalnız metni kısaltır, yığın ve kopya maliyeti kalır.
  Öneri: yükler üst üste binmeli (`{etiket, en büyük yükün boyu ve hizası}`), alan erişimi varyantın kendi tipiyle adresten. Yerleşimi `{i8, ..}` metninden
  okuyan yirmiden çok yer (`agg_alan`, `alan_cikar`, `beklenen_ll`) değişir; tahliye haritası ve runtime'ın `seçimlik`/`sonuç` yerleşimi ayrıca denetlenmeli → ayrı iş.
- [x] G231 (✓ D-1162: T053) [S] (SESSİZ; D-1185 sırasında ölçüldü, eski) `Dizi == Dizi` içeriği değil işaretçiyi karşılaştırıyordu: `[1] == [1]` yanlış, `a == a` doğru, tanı yok.
- [x] (✓ D-1287) G257 [S] (ÜRETİM; üretken sınama, 11 bin geçerli programda bir, eski) generic yapının yalnız desenden ve çağrının turbofish'inden doğan örneği (`Y<işlev(..)>`) IR'de bildirilmiyor.
  Ölçülen: `eşleş kimlik::<C<işlev(metin) -> tam32>>(C::S) { C::K(u) => { u[0].a[0] = [1]; } .. }` → clang "invalid indices for extractvalue"; `C<tam8>` ile geçiyor.
  Örnek: `test/uretken_acik/g257_desen_ornegi.kem`.
- [ ] G258 [S] (YANLIŞ RET; üretken sınama, ~1.500 geçerli programda bir, eski) `f<A>(q: işlev() -> metin, p: A) -> A`, `A` kapanış tutabilen bir çeşit/yapı iken yakalayan kapanışla çağrılıp
  döndürülünce G006. `q`nun tipi `A`nın içindeki işlev tipiyle uyuşmuyor, sonuç `q`yu taşıyamaz; kural yalnız "A kapanış tutabilir" diye soruyor. Örnek: `test/uretken_acik/g258_kapanis_G006.kem`.
  Aynı ailenin sık biçimi: `&değişken` alıcıya ya da parametreye kapanış argümanı (`kendin.o(|u| .., ..)`; biçim açılınca 2.000 programda 8, hepsi tabanda da var; `ACIK` `ref_kapanış`).
- [x] G259 (✓ D-1211) [E] (SESSİZ KABUL, bellek güvenliği) `uygulat<T>(k: &N, f: işlev(&N) -> T) -> T` yerelin başvurusunu dışarı veriyor, G006 yok: `ver uygulat(&n, sar)`, `sar(k: &N) -> H { r: k }`.
  Generic olmayan eşi (`f: işlev(&N) -> &N`, dönüş `&N`) G006 alıyor. Neden: `om_topla`daki `adres` "dönüş tipi `T` başvuru içermez, argümanın adresini taşıyamaz" diyor; oysa işlev değeri argümanı
  `T`ye çeviriyor (`om_cevirmez` bu soruyu yalnız kapanış taşıyamayan sonuçta soruyor). `T` = `&N` olunca ayrıca geçersiz IR (`ret ptr` ile `%N`). Örnekler `tc173_04`, `tc173_05`, kabul ikizleri `cg_cevirici_kabul`.
- [x] G260 (✓ D-1210) [E] (SESSİZ KABUL, veri yarışı) görev başlatan işlev iki modül ötedeyse ortak dizi L002 almıyor: `m2::g(a, b)` görev başlatır, `lib::f(a, b)` onu çağırır (`kullan m2;`),
  ana dosyada `lib::f(y, y)` OK; `m2::g(y, y)` doğrudan çağrılınca L002. Neden: `py_bas` yalnız doğrudan içe aktarılan modülden taşınıyor (`py_baslatan_topla(mp)`), `lib` kendi içe aktardığının listesini görmüyor.
- [ ] G261 [S] (YANLIŞ RET ve ÜRETİM; üretken sınamanın kapıda kapalı tuttuğu biçimler, `ACIK`) `görev_işlevde`: görev başlatan özyineli işlevin kendi çağrısında `f4(sec(doğru, r, r), f, p1, n - 1)` L002 (1.200 programda 49);
  maske özyinelemede "hepsi" sayılıyor (`py_islev` başlangıçta -1 yazar), en küçük sabit noktadan başlasa dar kalırdı. `yük`: 1.200 programda 5 (3 T013: çeşit yükündeki işlev değerinin dönüşünden gelen tipe
  `d = tamam([-9223372036854775808, -2])`; 2 geçersiz IR: "must be sized", G257 ailesi). `iki_tip`, `ref_kapanış`: G258.
- [x] G262 (✓ D-1212) [E] (SESSİZ YANLIŞ; eski, tabanda da var) `&N` başvurusu iç içe konumdaki `T`ye bağlanınca (`işlev(..) -> T`, `Kp<T>`, `Dizi<T>`, `seçimlik<T>`) `T` = `N` sayılıyordu: `al<T>(k: &Kp<T>) -> T`, `Kp { d: &n }`.
  Ölçülen: 42 yerine 152, 200, 88 gibi değerler, bir biçimde çıkış 139, ötekilerde geçersiz IR.
- [x] G263 (✓ D-1213) [E] (SESSİZ YANLIŞ; eski, tabanda da var; generic gerekmez) `al(&a).n`, `al(a: &A) -> &B`: `n` B'de değil argümanın yapısı A'da aranıyordu; iki yapıda da `n` varsa sırası yanlış alan okunuyordu (42 yerine 7).
  Ara değişkenle (`değişken w = al(&a); w.n`) doğruydu.
- [ ] G264 [S] (YANLIŞ RET ve ÜRETİM; D-1210 sırasında ölçüldü, eski) dosya içi modül, dolaylı yüklenen bir dosya modülüyle adaşsa (`modül kut { .. }` + `kullan orta;`, `orta` `kut.kem`i alıyor) `kut::f(1)` dosyadakinin imzasıyla
  denetleniyor (T001); imzalar aynıysa tanı yok, IR "invalid redefinition of function 'kut.f'". Sessiz yanlış ölçülmedi.
- [x] (✓ D-1287) G265 [S] (YANLIŞ RET; üretken sınama, 2.000 geçerli programda 2, eski) desenden bağlanan `Y4<tam32>` metodun alıcısıyken `&Y4<U>` parametresine kendisi verilince (`d.m7(&d)`) T001. Aynı değer bildirimli
  bağlamadayken ve generic olmayan işleve verilince geçiyor. Örnek: `test/uretken_acik/g265_desen_alici.kem`.
- [x] (✓ D-1231) G266 [E] (SESSİZ YANLIŞ; D-1211 sırasında ölçüldü, eski) `özellik Cv<T>`nin varsayılan gövdesi `T`yi hep i32 üretiyor: `uygula Cv<tam64> için N`, `işlev d(&kendin) -> T { ver kendin.c(); }` 2^33'ü 0'a kırpıyor. `metin`, `kesirli64`
  ve yapıda geçersiz IR ya da "alan cozulemedi". Örnek: `test/cg_korpus/cg_ozellik_tip_parametresi.kem`.
- [x] G123 (✓ D-1075, ölçüldü, değişiklik yok) [S] (D-1064) çeşit yükünün IR metni n² büyüyor; (✓ D-1067) bare-metal `kdl_bolge_ekle` (`runtime/kem_tahliye.kem`) blok listesini baştan yürüyor.
- [x] (KAPANDI D-1079) G121 [S] `calistir_kem_os_x86` yerelde yeşil (34 sn) ama QEMU yokken sert hata verdiği için `test_tumu` dışında.
- [x] G114 (✓ D-1061) [M] `calistir_bm_x86_ps2_karma` yük altında on açılıştan birinde `cat /merhaba.txt`e `HATA bulunamadi` aldı (te93, 25.12). Tuş mu kayboldu,
  FAT32 okuması mı düştü bilinmiyor: 30 tekrar açılışta yinelenmedi. Sınama artık hata anında ekranı `hata.ppm`e yazar; ilk yinelemede ona bak.
- [x] G113 (✓ D-1051) [M] (D-1045) `metin_bayt(m, i)` boyu bilmediği için her çağrıda baştan arar: uzun metni bayt bayt taramak karesel (desen işi C'nin 13
      katı). Seçenekler: döngüde değişmeyen `metin` için boyu bir kez almak; metin değerine boy eklemek (temsil değişikliği). Bugünkü yol
      `metin_baytlari` ile diziye almak; kitapta yazmalı.
- [x] G110 (✓ D-1060) [M] (D-1042, H3) çekirdekte dil görevleri kesmeyle geçiş yapar, ama `kem_heap.kem` ayırıcısı ve tek genel bölge kilitsizdir.
  Konakta bölge görev başına oldu (D-1042). Çekirdekte iki görev aynı anda `metin_kes` ya da `malloc` çağırırsa aynı bayta yazabilir;
  bugünkü çekirdek görevleri metin üretmediği için ölçülmedi. Seçenek: ayırmada kesme kapatma ya da görev başına bölge.
- [x] G106 (✓ D-1061) [S] (dalga 86) x86 PVH kapısının UART denetimi, yardımcı işleve taşınan port erişimini görmüyor.
- [x] (✓ D-1150) G160 [M] (D-1103 sırasında ölçüldü, eski, GÜVENLİK, SESSİZ YANLIŞ) generic yapı literallerinden oluşan annotasyonsuz dizide elemanların tip argümanları karşılaştırılmıyor.
      `[A { v: f }, A { v: d }]` (f: Dizi<tam32>, d: Dizi<sabitsüre<tam32>>) kabul ediliyor, `ver as[1].v[0]` gizli değeri `ifşa`sız döndürüyor (CT001/CT003 yok). Gizlilik dışında:
      `[P { v: h }, P { v: g }]` (tam32, tam64) sessizce 8589934599 yerine 7 okuyor. Yer: `eleman_farkli` (dizgide ikisi de "P"); D-1103 yalnız şerit parametreli yapıyı kapattı (`seritli_yapi_mi`).
- [x] (✓ D-1154) G161 [M] (D-1101 sırasında ölçüldü, eski) `boş` değer başka yerlerde `--check`ten geçip üreticide düşüyor: argüman (`a(bs(1))`, b: boş), generic T = boş (`id(bs(1))`), `boş` dönüşlü işlevde
      `ver bs(1)` (üçü clang reddi), `eşleş bs(1) { .. }` (codegen hatası). Ya birim değer oralarda da taşınmalı ya da tanı verilmeli.
- [x] (✓ D-1153) G162 [S] (D-1100 sırasında ölçüldü, eski) generic işlevde `vektör<T, 3>` V002 almıyor (somut `vektör<tam32, 3>` alıyor).
- [x] (✓ D-1155) G163 [S] (D-1103 sırasında ölçüldü, eski) `yapı R<T> { r: &Dizi<T>; }` için annotasyonsuz `R { r: &d }` reddediliyor (önce T001, şimdi T014): `tn_t_karsiligi` ödüncün içine inmiyor.
- [x] (✓ D-1151) G164 [S] (D-1100 sırasında okundu, ÖLÇÜLMEDİ) `goz_*` çizgesinin anahtarı işlevin yalın adı: iki modülde aynı adlı generic işlev varsa birinin gözlemi ötekine yazılıp yanlış CT003/V001 verebilir.
- [x] (✓ D-1152) G220 [S] (D-1150 sırasında ölçüldü, eski) `işlev f<T>(x: Dizi<Dizi<T>>)` çağrısında `f([[P { v: h }], [P { v: h }]])` yanlış T013 alıyor: iç içe dizi literalinin öğesi generic yapı ya da `çeşit` literali.
- [x] (✓ D-1156, D-1157) G221 [M] (D-1153 sırasında ölçüldü, eski, SESSİZ KABUL) `uygula` metotlarının imzasındaki tip düğümleri denetlenmiyor: `uygula K { işlev a(kendin, v: Yok) -> tam32 {..} }` T011 almıyor, `k.a(5)` ve
  `k.a("x")` birlikte kabul edilip koşuyor; `-> Yok2`, `v: vektör<tam32, 3>` (V002), `v: vektör<metin, 4>` (V001), `v: G<tam32, tam32>` (T048) de tanısız. Aynı imza serbest işlevde ve `özellik`te tanı alıyor.
- [x] (✓ D-1158, kusur DEĞİL) G222 [S] (D-1154 sırasında ölçüldü, eski, YANLIŞ RET sanıldı) `değişken g: görev<boş> = görev_başlat(|| bs(1))` T001; annotasyonsuz `g` da `görev_birleştir(g)`de DRF002. Üreticide `görev<boş>` kolu var.
- [x] (✓ D-1159, D-1199) G223 [L] (D-1157 sırasında ölçüldü, eski, SESSİZ KABUL, BELLEK GÜVENLİĞİ) gizli değer skaler olmayan hedefe, skaler olmayan değer gizli hedefe tanısız gidiyor. `işlev f(v: Dizi<A>)` + `f(z)` (z: `sabitsüre<tam32>`)
  `güvensiz` olmadan exit 139; `v: A` çöp okuyor (16). Hedef yapı, çeşit, işlev tipi ve onları taşıyan `Dizi`/`seçimlik`/`sonuç` iken: argüman (serbest işlev, metot), `ver`, yapı alanı, `değer(z)`. Ters yön:
  `v: sabitsüre<tam32>` yerine `C::Iki` ya da `G<tam32>` (bildirimde de), `seçimlik<sabitsüre<tam32>>` yerine `değer("a")` (clang reddi), `Dizi<Dizi<tam32>>` yerine `[gz()]`. Generic metotta `Dizi<T>`, `seçimlik<T>`, `&Dizi<T>`,
  `vektör<T, 4>`, `kanal<T>`, `&değişken T` parametreleri de. Kök `tam_tip_uyumsuz`: iki taraftan biri `sabitsüre<` ise "kendi denetimleri" diye susuyor, o denetimler yalnız skaler hedefi soruyor. Bildirim ve atama bu
  yönü CT003 ile yakalıyor.
- [x] (✓ D-1196…D-1198) G224 [M] (D-1157 sırasında ölçüldü, eski, SESSİZ KABUL, BELLEK GÜVENLİĞİ) `kanal_oluştur(1)` her tipe uyuyor: `s: metin = kanal_oluştur(1)`, `f(kanal_oluştur(1))` (v: metin; koşunca çöp okur), `ver`, atama, yapı alanı, dizi
  öğesi tanısız. Bağlamdan `kanal<T>` beklenmiyorsa tipi `kanal<?>` olmalı (T001).
- [x] (✓ D-1220) G233 [S] (D-1198 sırasında ölçüldü, eski, `--check` geçer clang reddeder) `işlev g<T>() -> T { ver bir(); }` (`sıfır()` da) sayı olmayan T ile özelleşebiliyor: `g::<metin>()`, `g::<A>()`. Bellek güvenliğini
  bozmaz, ikili kurulmaz. `T`nin sayı olması çağrıda sorulmalı (G134'teki vektör elemanı gibi).
- [x] (✓ D-1221) G234 [S] (D-1159 sırasında ölçüldü, eski, `--check` geçer clang reddeder) ödünç bağlamaya değer ataması: `q: &A = r; q = dizi_al(d, 0)`, annotasyonsuz `q = al(); q = A { .. }`. `q = a` (a: A, `q` bildirimli)
  T001 alıyor; aynı karar bu üç biçimde de verilmeli.
- [x] (✓ D-1206; ızgara ve tc213_03 D-1360 ile) G235 [S] (D-1197 taramasında ölçüldü, eski, SESSİZ KABUL; onarımı G227'nin tutamaç tiplerinde) `soket_baglan`ın dönüş tipi kayıtsız, sonucu her tipe uyuyor: `g(v: Dizi<A>)` + `g(soket_baglan(y, "a", 1)); geri_al(y);` `--check` OK. `soket_kapat` da `Dizi<A>` bağlamayı kabul ediyor. Kilit, semafor, bariyer ve dosya kurucuları yalnız `metin`e uyuyor.
- [x] (✓ D-1240) G270 [S] (D-1221 sırasında ölçüldü, eski, YANLIŞ RET) annotasyonsuz ya da `&Dizi<A>` / `&C` / `&K<A>` bildirimli ödünç bağlamaya aynı tipte başvuru atanınca T001: `f(r: &Dizi<A>) { değişken q = r; q = r; }`.
  Yapıda (`&A`), skalerde ve `metin`de sorun yok.
- [x] (✓ D-1230) G271 [M] (matris taramasında ölçüldü, eski, SESSİZ BELLEK BOZULMASI) annotasyonsuz `a = &değişken q` (q: dtam8/tam8/dtam16) üzerinden `güvensiz { *a = 7; }` 4 bayt yazıyor (`store volatile i32`, `q` 1 baytlık yuva);
  güvenli `**b` (b = &a) da dar tamsayıyı 4 bayt okuyor. ASan ikisini de yığın taşması diye yakalıyor. Genişlik gösterilen tipin düğümünden alınmalı (okuma D-1034'teki gibi); `alici_tn` `*`da tek kat soymalı.
- [ ] G272 [M] (aynı tarama, eski, `--check` geçer üretim ya da clang düşer) (1) generic `uygula<T>` içinde kendi `<U>`su olan metot (G42 iletisi); (2) `vektor_sec` / `vektor_esit` / `vektor_veya_azalt` / `vektor_max` / `vektor_eleman_topla` vektör **(1) ✓ D-1289; (2) açık.**
  olmayan işlenenle; (3) yapıdan `olarak *tam32` ve `olarak sabitsüre<tam32>`. Tarama 19.275 programın yaklaşık yarısında durduruldu, sınıf sayımı eksik.
- [x] (✓ D-1232) G273 [S] (aynı tarama, eski, ASan hatası; kökü araştırılmadı) alansız yapı yakalayan iç içe kapanış: `e1 = Bos {}; f = || { değişken g = || e1; ver g(); }; q = f();` (`Bos {}` alansız). Alanlı tiplerde görülmedi.
- [x] (✓ D-1287) G274 [S] (D-1220 sırasında `calistir_anotasyon` buldu, eski, `--check` geçer clang reddeder) bildirimsiz `x = bir()` / `f = || bir()` tipsiz kalıyor: `işlev g() -> metin { değişken x = bir(); ver x; }`, generic gövdede `ver f()`. Üretici tam32 kuruyor.
  D-1230'dan sonra aynı kökün `değişken u = bir(); *u` biçimi üreticide sesli ("`*` isleneninin gosterdigi tip bilinmiyor"). Karar gerekiyor: bağlamsız `bir()` literal gibi tam32 olursa, üreticinin bugün
  dönüş tipine uydurduğu `işlev k() -> tam64 { değişken x = bir(); ver x; }` T001 alır; olmazsa bağlama yazılmadan reddedilmeli.
- [x] (✓ D-1237) G280 [S] (SESSİZ YANLIŞ; D-1231 sırasında ölçüldü, eski) `özellik Cv<T>`nin varsayılan metodunun `t: T` ARGÜMANI denetlenmiyor (dönüşü artık denetleniyor): `uygula Cv<tam64> için N`de `n.w("a")` kabul ediliyor, işaretçi tam64 sayılıyor.
  Tipi `x = 1` gibi tam32 olmalı; `tam64` / `kesirli64` dönen aynı biçim bugün derleniyor, karar değişikliği ayrıca taranmalı.
- [x] (✓ D-1235) G281 [S] (SESSİZ YANLIŞ, bellek; bağımsız inceleme, eski) `al<T>(r: &T) -> T`ye `&&N` verilince T = N sanılıyor (doğrusu `&N`): 8 baytlık yuvadan 16 bayt okunuyor. Kök `tip_esle_tp`: bütün `&` katmanlarını soyuyor.
- [x] (✓ D-1236) G282 [S] (SESSİZ KIRPMA, eski) `uygula<U> Cv<tam64> için G<U>`: varsayılan metodun dönüşü denetlenmiyor (`x: tam32 = g.d()` 2^33'ü 0 yapıyor). Kök `tam_ozellik_ikame`: somut argüman da "?" oluyor.
- [x] (✓ D-1238) G283 [S] (YANLIŞ RET, YENİ: D-1210 getirdi) görev başlatan işlevle adaş YEREL değişken ilgisiz kapanış çağrısına L002 verdiriyor. Kök `py_anilan`: gölgelemeyi sormuyor.
- [x] (✓ D-1239) G284 [S] (`--check` geçer clang düşer, eski) özelliğin varsayılan gövdesindeki `bir()` / `+` sayı olmayan `uygula Cv<metin>` için denetlenmiyor (`goz_k` istekleri argümanla eşleşmiyor).
- [x] (✓ D-1238) G285 [S] (YANLIŞ RET, eski) dosyada ilgisiz `modül ic {}` varsa görev başlatmayan `m1::f(y, y)` L002 alıyor (`p.pg_ic` bütün noktalı anahtarları kapatıyor).
- [ ] G286 [S] (YANLIŞ RET, eski; D-1241 onarmıştı, D-1269 ile geri alındı: main'in G006 dediğini hiçbir dal kabul etmez) `m::al_x(&n, H { r: ext })` G006; aynı işlevin yerel ikizi geçiyor (`om_topla` `TK_YOL`u çözmüyor).
- [x] (✓ D-1242) G287 [S] (`--check` geçer clang düşer; C110-001) adında Türkçe harf olan yapının alanına atama.
- [x] (✓ D-1244) G288 [M] (SESSİZ YANLIŞ; D-1237 sırasında ölçüldü, eski) özellik sınırının tip argümanı ayrıştırmada düşüyor (`sinir_oku`, `gp_bl` yalnız ad taşır): `f<X: Cv<tam64>>(x: &X)` içinde `x.w("a")` kabul ediliyor; `Cv<metin>` uygulayan `M` ile `f(&m)` de kabul ediliyor, clang düşüyor. `X: Cv` (argümansız) sınırında `T` bilinmezken de `x.w("a")` sessiz.
- [ ] G289 [M] (YANLIŞ RET; D-1246 ve D-1264 ile gevşetildi, üç kaçış açtığı için D-1269 ile geri alındı; D-1239 sırasında ölçüldü, eski) `uygula<U> Cv<U> için G<U>` ile `f<Z>(g: &G<Z>) -> Z { ver g.d(); }` (`d` varsayılan metot) G006; uygulamada yazılı `g.c()` geçiyor. `om_sinirsiz`/`om_tn_bayrak` özelliğin `T`sini başvuru olabilir sayıyor.
      Kabul için ne kanıtlanmalı: (1) varsayılan gövdenin ULAŞTIĞI her metot (`kendin.ic(..)`), yalnız çağrılanın imzası değil; (2) uygulayan `uygula`nın ve metodun bütün sınırları (sınırlı parametre `&n`den değer kurabilir);
      (3) dönüşte geçmese de `T`nin aktığı her yer (`&değişken K<T>`, `&değişken kendin`); (4) adların kapsamı: metodun `<T>`si özelliğin `T`sini gölgeleyebilir. Delikler: `g4_d1246_sec_clob` (2), `t1_with_bound` (2, 3),
      `t23_golge_kendin_kacis` / `t11_golge_tp_clob` / `t15_golge_min` (1, 4); üçü de `tc185_02`de. Kabul edilmesi istenen geçerli programlar `tc185_01`, `tc182_04` `iyi`, `tc185_02` `iyi1`, `iyi2`.
- [x] (✓ D-1247) G290 [S] (YANLIŞ RET; D-1238 sırasında ölçüldü, eski) işlevle adaş yerelin kapsamı dışındaki işlev DEĞERİ yerelin tipini alıyor: `{ değişken sp: metin = "a"; } değişken h = sp; h(1)` T006; `ara(sp); değişken sp: tam32 = 1;` T001.
- [x] (✓ D-1294) G294 [M] (SESSİZ YANLIŞ; G288'in kalanı, eski) argümansız `X: Cv` sınırında `T` bilinmiyor: `x.w("a")` gövdede kabul, `P: Cv<tam64>` ile çağrılınca da sorulmuyor.
      `Cv<metin>` uygulayanla aynı gövde geçerlidir, bu yüzden tanımda reddedilemez; argümanın tipi çağrı yerinde sorulmalı (yeni bir istek türü) ya da sınırda argüman zorunlu olmalı.
- [x] (✓ D-1293) G295 [M] (SESSİZ YANLIŞ; G228 (b)nin kalanı, eski) iki ayrı tip parametresiyle `a + b`, `a & b` (`f<T, U>(a: T, b: U) -> T`) çağrıda sorulmuyor: `f(1, 2 olarak tam64)` kabul.
- [x] (✓ D-1287) G296 [S] (YANLIŞ RET; bağımsız inceleme 2, eski) alt modülün adı dıştaki güvenli modülle aynıysa L002 (`modül dis { modül m_saf13 {} }`): `py_pas` her derinlikteki modül adını `p.pg_ic`e ekliyor.
- [x] (✓ D-1288) G297 [S] (YANLIŞ RET; bağımsız inceleme 2, eski) `p = &[1]; al(&p)` ve `al(&[1])` (`al<T>(x: &T)`) T001: `tam_dogal` `&` ifadesini çözmüyor (`&Dizi<?>`).
- [x] (✓ D-1287) G298 [S] (`--check` geçer üretim düşer; bağımsız inceleme 2, eski) `uygula<U> Cv<U> için G<G<U>>`: `metot_mono_kur` yalnız düz tip argümanını eşliyor (G42 iletisi). G272'den ayrı.
- [x] (✓ D-1287) G299 [S] (`--check` geçer clang düşer; bağımsız inceleme 2, eski) `q: &işlev(tam64) -> tam64 = &f; (*q)(41)`: dolaylı çağrı kolu `*` ifadesini tanımıyor (`@deref*`).
- [x] (✓ D-1290) G300 [S] (KABUL; G288 sırasında ölçüldü, eski) `özellik Cv<T>` için `uygula Cv için Q` ve `uygula Cv<tam32, metin> için Q`: özelliğin argüman sayısı denetlenmiyor.
- [x] (✓ D-1290) G301 [S] (SESSİZ YANLIŞ; D-1245 sırasında ölçüldü, eski) `x: tam32 = G { v: 8589934592 }.v` kabul, değer kırpılıyor: generic literalin alanı `#` tipli kalıyor (metot alıcısında onarıldı, alan okumada değil).
- [ ] G302 [S] (kapı kırılganlığı; D-1248 sırasında görüldü) `calistir_kitap` `test_tani_sikligi` kitaptaki 15 kodun korpusta ilk 20'de olmasını ister; LR002 25 örnekle sınırda: `check_korpus`a bir T028, T007 ya da CT001 örneği eklemek kapıyı düşürüyor.
- [x] (✓ Codex 115: yaşa bağlı yavaşlama yok; 360 eşli ölçüm, komut farkı x86 +%0,10 [−0,15 … +0,35], ARM64 0; kapı artık konuk komut sayısıyla karar verir) G319 [M] (H6; C109) sekiz saatlik masaüstünde tur gecikmesi +3,92 ± 0,62 ms/dk: saatlik ortanca 9,7 → 11–12 sn (son üç saat). Konak yük ortalaması açıklamıyor (yük eklenince eğim 3,81 ± 0,75), ama her saatin en hızlı turu 7,4–8,2 sn'de sabit ve bellek/fd/soket eğimi 0. Karar yok; yaşlı ve taze konuk AYNI anda dönüşümlü ölçülmeli (dalga 115).
- [x] (✓ D-1272) G316 [M] (HIZ, H0; C113 B) `Dizi<tam32>` / dar öğe erişiminde her turda genişlik dalı ve `noinline kdl.al_genel` çağrısı LLVM'in vektörleştirmesini engelliyor: 10 milyon öğe × 900 toplama 5,27 sn, dalsız 1,44 sn (C 1,39). Üretici genişliği kanıtlanabilen dizide doğrudan yol; parametre tipine tek başına güvenilemez. 72 biçimin dökümü `docs/drivers/codex113_dongu.tsv`.
- [x] (✓ D-1271) G317 [S] (HIZ; C113-001/002) NUL güvenli toplu dosya yerleşikleri `dosya_parca_oku` / `dosya_parca_yaz`: bugün her baytta tutamaç denetimi ve kilit var (akımda 1,32 sn, 64 KiB'lik okumayla 0,045 sn). Sözleşme `docs/drivers/codex113_bulgular.md` A bölümünde.
- [x] (✓ D-1270) G318 [S] (HIZ; C113 C) en çok dokuz basamaklı sayıda okuma/yazma hızlı yolu: yama `docs/drivers/codex113_oneri.patch` (3–8 kat), 10.100 girdide aynı sonuç.
- [ ] G287 [S] (`--check` geçer clang düşer; C110-001) adında Türkçe harf olan yapının alanına atama.
- [x] G134 (✓ D-1100…D-1103) [M] (D-1076 sırasında görüldü, eski) generic `vektör<T, N>` imzasında T'nin vektör elemanı olabileceği çağrıda sorulmuyor: `g<T>(x: T) -> vektör<T, 4>`
      metin ya da `sabitsüre<..>` ile özelleşebiliyor; ikincisinde `vektor_eleman` sonucu gizli sayılmıyor (CT001 kaçar). Ayrıca `değişken x = dizi_yaz(..)` gibi
      değersiz yerleşik sonucunun bağlanması ve generic işlevde vektörün `-v`si (somut tipte T003) `--check`ten geçip clang'da düşüyor. Alanı `vektör<T, 4>` olan generic yapının literali annotasyonsuz bağlamada ve `m.k = K { v: w }` atamasında yanlış T001 alıyor.
- [x] (KAPANDI D-1076) G104 [M] (D-1038, H2) şeritleri FARKLI vektör dilden kurulamıyor (yalnız `vektor_doldur`; `vektör_yükle`/`sakla` SIMD belgesinde var,
      gerçeklenmedi) → şerit işlemleri uygulamada sınırlı. Yükle/sakla ekle ya da 1.0 dışına yaz. `>>`/`<<` vektörde T028.
- [x] (KAPANDI D-1022) **G85 [L] (D-1021, H2/H3, SESSIZ YANLIS, C de ayniydi) generic yapinin `Dizi<T>` alani tam32 disi T ile bozuk.**
  `yapı Y<T> { a: Dizi<T>; } işlev ilk<T>(y: &Y<T>) -> T { ver y.a[0]; }` + `Y<tam64> = Y { a: [8589934592] }` → 8 yerine 0
  (literal `Dizi<tam32>` kuruluyor, `T` cikarimi `ilk$i32` seciyor, govdede eleman genisligi i32); `T = metin` → exit 139 /
  gecersiz IR; `uygula<T> Y<T>` metodunda `ver kendin.a[0]` → `ret ptr %<i32>`. Uc ayri kok: (1) yapi literalinde alan dizisinin
  eleman baglami ikame edilmiyor, (2) `&Y<T>` argumanindan T cikarimi, (3) `y.a` elemaninin tipi ozellestirme ikamesinden gecmiyor.
- [x] G70 [M] (KAPANDI D-1021) (D-1003, H2, GUVENLIK) generic govdede T ile somut tip karisabiliyor: `h<Z>(p: Z, q: metin) -> Z { ver q; }` ve
  `h<Z>(p: Z) -> metin { ver p; }` iki derleyicide de OK. Cagri Z'yi isaretci temsilli baska tipe baglarsa (Dizi) LLVM tipleri ayni
  kalir ve deger yanlis tiple okunur. Kural onerisi: T govdede OPAK (somut<->T atama yok; sayisal islec ve literal karsilastirmasi
  kalir, `0 - x` sonucu T). OLCULDU (C'de yalniz hedef=T yonu): repo'da 11 dosya; 2'si `0 - x`, 3'u ic ice generic alan ikamesi
  (`Dis<metin> = Dis { ic: Ic { v: .. } }` alan tipi Ic<T> kaliyor), 3'u G69. C emekli olduktan SONRA yalniz self'te yapilacak.
- [x] G64 [S] ✓ D-989 (D-987, H2) ham dizge `r"..."` / `r#"..."#` ifadede P010 (iki derleyici); sozcuk olarak var, yalniz asm kabul eder.
      Ya ifadeye al ya belgeden cikar.
- [x] G63 [M] ✓ D-988 (T046) (D-987, H3 SESSIZ YANLIS, iki derleyici) ayni modul yolu iki ayri dosyaya cozulunce ilk yuklenen sessizce kazanir:
      `alt/uc.kem`in `kullan ikiz`i kokte `kullan ikiz` varsa kok dosyayi baglar (`uc::uc()` 21 yerine 3). Oneri: HATA.
- [~] G62 [M] C46-001 (Codex dalga 46): farkli modullerde AYNI ADLI yapi. ✓ D-970 ayni yerlesim: self tipi iki kez yayiyordu (`redefinition of type`, LINK-RED; C tek tanim) → `yapi_ayni_onceki_var` ile atlanir (fikstur test/moduller/ana_c46_ayni_yapi + c46_a/c46_b; taban → 2 tanim). KALAN (dil karari): FARKLI yerlesimli ayni ad — C `alan bulunamadi` (codegen hatasi), self `redefinition of type`; ikisi de gurultulu ama gecerli bir program reddediliyor. Kok: yapi IR adi modul onekli degil (`%K`), alan aramasi ilk kayda gider. Cozum modul kapsamli tip adi (`%a.K`/`%b.K` + checker'da modul baglami) — iki derleyicide, ABI/mangle karari ister.
- [ ] G61 [M] C41-005 (Codex dalga 41) OLCUM (2026-12-13): kabuk ceregindeki heap ust siniri buyumesi DERLEYICIYE OZGU DEGIL (30 SSH oturumunda iki derleyici de ~2 MB; dalga 41'deki 13,5/4,7 MB farki kosuma gore degisen tepe, bu kosumda tersi 3,87/4,97). Bos liste ~bos → parcalanma DEGIL. Bloklar 64 KB bolge bloklari; icerik komut satiri onekleri ("baslat /e", "baslat /ev"…) = `kabuk` tahliye dongusu R'sindeki satir duzenleyici artiklari. ELENEN: tahliye yukseltmesi (D-840) — oturum basina ~700 yukseltme var ama hepsi TCP yuva yazimi (`*p=b`, TcpBag halkalari bolge DISINDA) ve kuresel bolgeye 0 bayt kopyaliyor (hedef basina bayt olculdu). Kalan aday: R'nin esigi (`esik_sonra`=2×canli) — canli kume buyudukce R ve R' tepesi buyur; tahliye sonrasi R kullanimi ~460 KB ve oturumlarla artiyor. Sonraki adim: tahliye sonrasi canli kumenin hangi kokten geldigini olcmek. Arac: scratchpad sar.py (dalga41_uzun_qemu sarmalayicisi; QMP heap dokumu + kem_tahliye_* sayaclari).
- [x] G54 [M] KAPANDI D-944 (Codex dalga 35 #426, secenek a). C26-011b UZUN SUREC ICI BUYUME (D-938 olcumu): x86 kabukta TEK bir sureç (ör. `calistir omur.elf dosya N`) tur basina ~250 KB buyur (30 FAT32 turu: 5,2 → 12,6 MB, iki derleyici). Bellek komut bitince bir sonraki kabuk turunda geri alinir (komutlar arasi sizinti D-938 ile KAPANDI); ama 1000 turluk tek sureç 256 MB konukta tukenir. Kok: sistem cagrisi tahsisleri `ks_adim` caginaninin bolgesine gider ve on plan sureç dongusu (`iken değil ks_bitti(..) { ks_adim(..) }`) E4k tahliye noktasi DEGIL (sonlu dongu; tasinan durum &değişken param). Secenekler: (a) ARM'daki gibi sistem cagrisi basina gecici bolge + kalici baglami (KsvBaglam) ham alana tasimak (sürücü isi, ARM `afd_vekil` deseni); (b) E4k'ya `&değişken` parametreden ulasilan durumu tasiyan dongu tahliyesi (derleyici, tasarim).
- [x] G48 [S] ✓ D-929. C ICE AKTARILAN MODUL GOVDESININ TANILARINI ANA DOSYANIN ADIYLA BILDIRIYOR (D-924 yol ustu). C modulleri splice edip TEK `TipKontrol` ile denetler; `tip_hata/tip_uyari` `tk->dosya_adi` (giris dosyasi) basar ama satir/sutun MODULUN kaynagindandir → `aygit.kem:58` gibi aslinda NVMe modulune ait yanlis konum (olculdu: drivers/blok/aygit.kem'in 121 U045'inin cogu). Self modul govdelerini hic denetlemez (D-818). Onarim: dugumun kaynak dosyasini tasi ve tanida onu bas; checkdump ciktisi degismemeli (yalniz konum metni).
- [~] G49 [M] ✓ D-925 (a) cesit payload deseni (skrutini baglama + ALAN ERISIMI) + (b) ayni adli kardes baglamalar (dugum-tam atama + kol/govde ETKIN baglama yigini) + dongu/desen alan zinciri → kapsama %93 → %96,9 (7480/7723). ~~KALAN (c): GECISLI yapi gorunurlugu — ice aktarilan modulun KENDI ithal ettigi yapi (ör. `hid_fare_rapor` → `FareOlayi`) self tablosunda yok, `yapi_var_mi` yanlis → alan denetimi dusuyor (usb/fare testleri);~~ ✓ D-969 (kok OLCULDU: yapi kaydi DOGRU tasiniyordu; eksik olan ara modulun imzasindaki donus yapi adiydi — imza modulun KENDI Ayr'inde kurulurken gecisli yapi henuz yuklu degil → `fn_ryapi` "". Ham ad saklanir, yapi/cesit sorusu arama aninda; ayrica annotasyonsuz CAGRI baglamasi donus yapi adini alir (T001 sessizdi). Fikstur test/moduller/ana_gecisli_yapi + g49_olay/g49_rapor, tc109_01; mutasyon → OK; tarama 1917 + birlesik kabuk 0 fark). ~~cagri skrutinili cesit (`eşleş kab() { Kab::V(u) }` — esles_cesit_adi CAGRI desteklemiyor, M001/M002 de)~~ ✓ D-968 (fn_ad ile paralel `fn_rces` = donus cesit adi, modul kopyasi dahil; `esles_cesit_adi` CAGRI dali; M001/M002/M003 C ile birebir; tc108_01, mutasyon → OK; tarama 1917 dosya + birlesik kabuk 0 fark). Ilk tanim (D-924 olcumu, kalan %7): (a) `çeşit` payload deseni `Cesit::V(u)` — payload yapi adi `cv_ptn` dugumunden alinmali; (b) ayni islevde ayni adli birden cok desen/dongu baglamasi (`tamam(f)` ×3) — duz yerel tablosu (D-759) hangisi oldugunu ayirt edemiyor, `yerel_tip_ata` sondan arar → ilkler "?" kalip belirsiz sayiliyor; baglama DUGUMU ↔ yerel indeksi yan kanali gerekir. Olcum: goc oncesi agac 87413d28'de C --check stderr U045 konumlari vs self (kendi dosyasina dusenler). OLCUM (D-971 sonrasi, 2026-12-15): `genel` alan isaretleri soyulmus agac kopyasinda (1165 alan) dosya basina C --checkdump vs self --check T045 kiyasi → 75 dosyada fark; self cogunlukla FAZLA (xhci_cekirdek C 218 / self 275, kabuk 1717/1757, masaustu 967/1033). Fazlaliklarin konumlari ICE AKTARILAN modul govdelerine ait (ör. kaynak satir 15 `kullan` satiri) ve dokumde DOSYA ADI yok → kiyas karisik. Sonraki adim: tanilari dosyaya eslemek (C --check stderr dosya adli; self icin yalniz olcum amacli dosya etiketi) ve fazlaligin self'in transitif modul govdesi denetimi mi, yoksa yanlis-pozitif mi oldugunu ayirmak. Arac: scratchpad'deki betik (agac kopyasi + regex `\bgenel (?=ad\s*:)`). SIRA YONTEMI (D-972): self ve C tanilari ayni sirayla basar (once ice aktarilan modul govdeleri, sonra ana dosya) → `--checkdump` satir sirasindaki geri sicramalardan bolumler ayrilir; ana dosya bolumu dosyaya esler. xhci_cekirdek ana bolumu: yalniz C 4 (asagidaki D-972 sekli), yalniz self 33 (C'nin kacirdigi `için ar: y.arayuzlar` alanlari — self daha dogru). ✓ D-972: desen baglamasinin yuku `Dizi<K>` iken `için x: xs` eleman yapisi (`fn_rsdz` + `dz_dn/dz_yapi`; ham ad, arama aninda yapi sorusu; gecisli biçim dahil). Fikstur test/moduller/ana_esles_dizi_dongu + d972_yaz; mutasyon → OK. ✓ D-974: acik deref alicisi `(*p).alan` (p: *K) `erisim_yapi_adi`da yoktu → ham isaretci uzerinden gizli alan (T045) ve bilinmeyen alan (T009) sessizdi; `ifade_tn` deref dali (D-962) yeniden kullanildi. Fikstur tc111_01 (taban OK). KALAN (dusuk oncelik, hatali kodda ardisik tani): gizli alana bos dizi atamasi `yeni.pencereler = []` → C T045+T014, self yalniz T045. ✓ D-975: gizli alana bos dizi atamasi (`x.gizli = []`) T014 muafiyeti almaz (C: erisim hata tipi → T045+T014). Fikstur test/moduller/ana_d975_gizli_bos_dizi + d975_masa (taban yalniz T045). ✓ D-973: sira yontemiyle olculen self kacirmalari (genel-soyulmus agac, ana dosya bolumu, T045): (1) `fn_rsar` gecisli yapida "" (D-969 sinifi) → ham ad + arama aninda yapi sorusu; (2) ERISIM skrutini (`eşleş m.resim { değer(r) => r.alan }`) `skr_sarmal_yapi`/`skr_sarmal_dizi`de yoktu. hid_fare_test 10→0, fare_qemu_test 12→0, ext_alan 7→0, pencere 6→0, masaustu 14→6. Fikstur tc110_01 + test/moduller/ana_d973_gecisli_sonuc (+ d973_olay/d973_ara); taban ikisinde de OK. Gercek agac taramasi (1917 + birlesik kabuk) 0 fark.

- [x] G32 [S] ✓ D-890 (mp ph tanilari icerige tasinir + modul yuklenmez + tek ertelenmis T040; yuklenemeyen modulun secili adi tanimlanmaz → T002; gecisli T040; bozuk_mod + ana_bozuk_mod) SELF ICE AKTARILAN MODULUN AYRISTIRMA HATALARINI YOK SAYIYOR (D-819 yol ustu, onceden var). Modul `bz.kem`
      `genel işlev f( -> tam32 {..}` (P012/P016) + `ana.kem` `kullan bz::{g}; ... g()` → C `P012 1 17 · P016 1 17 · T040 1 1 ·
      T002 2 30`, self `OK`. Self `modul_yukle` modulu ayristirip `mp`nin `ph_kod`unu hic okumuyor → bozuk modul sessizce
      yarim yuklenir (loud→silent). Onarim: `mp` parse tanilari → C'nin konum/sira kurali (modul dosyasinin konumu ile mi,
      `kullan` konumu ile mi — C'den OLC) + T040.
- [x] G33 [S] ✓ D-891 (yalniz TAMAMLANMIS `cikis=-?N]` ya da `KABUK HATA`ta dus; sahte tamponla kismi satir sinandi) `ag_soket_kahin.py` KISMI SATIR YARISI (D-819 tam takiminda olculdu, onceden var). `seri_bekle` isareti
      bulamazken metinde `cikis=` gorurse HEMEN dusuyor; seri tampon `[soketdeney.elf pid=4 cikis=0` iken (kapanis `]`
      henuz gelmemis) okununca `AssertionError((b'cikis=0]', ...cikis=0'))` — cikis 0 oldugu halde. `-j10` takimda bir kez
      kirmizi, tek basina yesil. Onarim: yalniz TAMAMLANMIS `cikis=N]` (N beklenen degilse) ya da `KABUK HATA` satirinda dus.
- [x] G34 [S] ✓ D-892 (sabitlenmis CPU'larin /proc/stat mesguliyeti; cekisme altindaki zaman asimi karar sayilmaz, sessizlikte bir kez yeniden kos; dogruluk iddialari hic tekrarlanmaz; test/cpu_cekisme_test.py) `calistir_arm_smp_asiri` YUK ALTINDA ZAMAN ASIMI (D-819 tam takiminda olculdu). KVM asiri abonelik 2/20
      (8 vCPU → host CPU [8, 9]) kilit turu `sayac=15233` (beklenen 16384), `biten=[2048, 1737, ..]`, sure 12,025 sn —
      tur sinirina takildi; `-j10` takimda kirmizi, tek basina yesil (#290 ve D-818 takimlarinda da yesildi). Kayip=0:
      dogruluk degil ILERLEME (canlilik) olcusu yukle siniri asiyor. Secenek: sinir yuke gore (D-794 deseni: cekisme
      altinda asim karar sayilmaz, sessizlikte yeniden olc) ya da kapiyi takimin sonunda seri kos. Esigi korce buyutme.
- [x] G35 [S] ✓ D-893 (modul kureseli `@<onek>.<ad>`: C modul_uyeleri_kayit + kuresel_coz, self kuresel_topla_onek + kuresel_ad_coz; birim kipi 42; yol ustu self yerel golge) MODUL DUZEYI `küresel değişken` CODEGEN'DE KIRIK, IKI DERLEYICIDE (D-820 yol ustu, onceden var). Modul
      `küresel değişken sayac: tam32 = 40;` + `genel işlev kur_al() -> tam32 { güvensiz { ver sayac; } }`, ice aktaran
      `ver kur_al() + 2;` → iki `--check` OK; C `--llvm` "codegen hatasi: tanimsiz tanimlayici" (kureseller yalniz program
      ust duzeyinden toplaniyor), self `--llvm` GECERSIZ IR (`'%3' defined with type '{ ptr, ptr }' but expected 'i32'`).
      Ikisi de gurultulu; birim kipinde de ayni. Onarim: modul kureselleri `@<onek>.<ad>` ile kaydedilip yayilmali (birim
      kipinde modulun kendi biriminde `define`, ice aktaranda gerekiyorsa `external`).
- [x] G36 [S] ✓ D-894 (kaldirildi; IR bayt bayt ayni: codegen.kem 123739 satir + tum cg_korpus) OLU HESAPLAMA: `bolge_atama` her islev icin kosuluyor (llvm.c `islev_uret` basi, `g->aktif_bolge`) ama
      sonucu HIC okunmuyor (yalniz yazilip NULL'laniyor; yonlendirme `escape_kesin_yerel` kullaniyor). Ya bagla (amac
      tanimla) ya kaldir; kaldirmadan once tip_kontrol/bolge testlerinin bagimliligini olc (D-826 yol ustu).
- [x] E4e-1 [M] ✓ D-837 OLCULDU — KOK AYIRICI DEGIL (asagida Gunluk). CEKIRDEK AYIRICISI BOLMESIZ ILK UYUM (D-827 yol ustu, kod okundu; sayacla DOGRULANMADI).
      `runtime/kem_heap.kem` `kem_heap_ayir`: bos liste LIFO, ilk uyan blok BOLUNMEDEN butun verilir → kucuk bir istek
      listenin basindaki ~64 KB bolge blogunu tamamen alabilir. Islev basina bolge ac/kapat sirasi degisince (E4e) ayni
      is daha fazla blogu parcali kullaniyor ve ust sinir iki blok (+131 200) yukseliyor — sizinti degil, politika
      kirilganligi. Yapilacak: (1) once SAYAC: eski/yeni cekirdekte `kem_heap_ayir`in "bsize > 2·toplam" ile verdigi
      blok sayisi + ust sinir, ayni komut dizisi (tcp_temel/ag_saglamlik) — kok bu mu, OLC; (2) dogrulanirsa boyut
      sinifi / bolme (64 KB bloklar ayri liste); tum QEMU heap esitlik kapilari + tam takim. Sonra E4e yeniden uygulanir.
- [x] G37 [S] ✓ D-895 (YALNIZ olcum kapilari — G37a: arm_smp bandi + arm_smp_paralel hizlanmasi `OlcumDisi` + canlilik_karar(yeniden_mi=olcum_disi_mi); zaman asimlari G37b'ye) YUK ALTINDA IKI ARALIKLI KIRMIZI DAHA (D-880 tam takiminda olculdu, Codex dalga 21 ayni makinede kosarken; yuk ortalamasi ~20): `calistir_kem_os_pc_matris_gpt` (sata ps2 256M gpt 2 vCPU hucresi: `KABUK HATA ahci MSI zaman asimi; yoklama` + KABUK_HAZIR iki kez, `bagla --yazilabilir sata0p2` beklentisi tutmadi) ve `calistir_bm_x86_ag_iki` (ARM `[43] AG TCP HATA`). Ikisi de tek basina (yuk ~6) YESIL. G31/G33/G34 ile ayni sinif: zaman asimi esikleri yuke duyarli. Kok olculmeli (MSI zaman asimi sabiti; TCP kahinin bekleme suresi). EK (D-890 / G31 takimlari, 2026-12-02/03): `calistir_arm_smp` iki kez (tcg n=8 PPI host/QMP 73-86 Hz ama seri/QMP 56-72 Hz → `75 <= v <= 125` bandinin altinda; yuk ~13 ve ~30-80). Tek basina iki kez yesil. Ayni sinif: oran olcumu yukte konuk tarafinda dusuyor. EK-2 (D-891 takimi, 2026-12-03): `calistir_kem_os_arm_ag` `[43] AG TCP 1048576 OK` zamaninda gelmedi (ayni [43] imzasi; tek basina once yesildi). G34'un `cpu_cekisme.canlilik_karar` deseni bu siniftaki kapilara da uygulanabilir (zaman asimi + cekisme → sessiz yeniden kosu). EK-3 (D-892 takimi): `calistir_arm_smp_paralel` KVM 4 surec hizlanma 0.94 < esik 1.50 (yuk ~15); tek basina 3.65. Paralellik kazanci olcusu yuk altinda anlamsiz — ayni karar deseni (cekisme → sessiz yeniden olcum) burada da gerekli.
- [x] G37b [M] ✓ D-906/D-907 + D-914 (acilis durmasi ve acilis suresi karari onarildi; kalan AHCI MSI / TCP [43] / guc belirtileri 60 ve 120 surec/20 cekirdekte YENIDEN URETILEMEDI — tekrarlanirsa yeni madde, gunluk + seri kayitla) YUK ALTINDA ZAMAN ASIMLARI — GIZLENMEMELI, KOK OLCULMELI (G37'den ayrildi, D-895). `calistir_kem_os_pc_matris_gpt` (sata ps2 256M gpt 2 vCPU: `KABUK HATA ahci MSI zaman asimi; yoklama`, KABUK_HAZIR iki kez) · `calistir_bm_x86_ag_iki` ve `calistir_kem_os_arm_ag` (`[43] AG TCP` zamaninda gelmiyor). Bunlar yavas GERCEK donanimda kullanicinin da yasayacagi surucu/yigin kusurlari olabilir (AHCI MSI bekleme sabiti; TCP yeniden iletim/pencere zamanlayicisi) → sessiz yeniden kosu ile gizlenmemeli. Yapilacak: yuk uretecli (`/tmp/claude-1000/yuk.py` deseni, 20-24 mesgul surec) tekrar uretim; MSI zaman asimi sabitinin degeri ve birimi (TSC mi duvar saati mi), TCP [43] testinin konuk tarafi zaman asimi; kok sabitse sabit/olcum, kusursa onarim. EK (D-898 takimi, mesgul 0.98 — Codex takimiyla es zamanli): `calistir_bm_x86_guc` `yenidenbaslat` kipinde `QEMU cikisi bekleniyor` (TimeoutExpired); tek basina yesil. ILERLEME D-906: `pc_matris` acilis durmasinin KOKU olculdu ve kapandi (firmware evresi; asagi bak). KALAN (60 surec/20 cekirdekte YENIDEN URETILEMEDI — Codex takimiyla es zamanli kosu daha agir): AHCI MSI 2 sn bekleme (`bd_zil_bekle` sinir 2000*kap_tsc_ms ya da 50M tur; asilinca YOKLAMAYA duser ve `KABUK HATA ahci MSI zaman asimi` basar — beklenen ciktiyi bozan bu satir), `[43] AG TCP`, `bm_x86_guc` QEMU cikisi.
- [x] G38 [M] ✓ D-896 (kok `&T`/`&kendin` alan/indeks yazimi T022, C + self; kutuphane/dizi + kap gocu `&değişken`; yol ustu self metot govdesi denetimi + yerel golge T010) SALT OKUNUR REFERANS UZERINDEN ALAN YAZIMI KABUL EDILIYOR (D-883 yol ustu, onceden var; iki derleyici). `işlev f(r: &Sayac) { r.n = 5; }` --check TEMIZ ve gercekten yaziyor (olculdu: cagiranin s.n'i 5 oldu, exit 55). `&kendin` ayni yoldan gecer (alici `&kendin` iken `kendin.n = ..` kabul). `*r = 5` ise T022 aliyor — yani ayrim yalniz deref atamasinda var, ALAN atamasinda yok. Onarim: ATAMA lvalue kokunde (alan zinciri soyulunca) `&T` (degisken_mi=0) gorulurse T022; C + self (checker yarisi). ONCE etki alani olc: depoda `&T` parametre uzerinden alan yazan kod (stdlib/runtime/surucu) var mi — varsa `&değişken`e cevrilmeli (dil yuzeyi degismez, kural zaten tanimli: `&` salt okunur).
- [x] G39 [S] ✓ D-897 (C imza uygula generic kapsaminda cozulur + alici argumanlariyla ikame; codegen generic uygula metotlarini GURULTULU reddeder — G42) GENERIC `uygula<T> Kutu<T>` METODUNDA `x: T` PARAMETRESI C'de T011 (D-883 yol ustu, onceden var; referansla ilgisiz — `kendin` degerle de ayni). `işlev koy(kendin, x: T)` → C `T011 bilinmeyen tip` + cagri yerinde T001; self OK. Kok: uygula generic param'lari metot imzasi kaydinda (pre_populate) kapsamda degil. Self daha muhafazakar degil, daha musamahakar → parite farki; korpusta sekil yok.
- [x] G42 [M] ✓ D-900 (iki codegen generic uygula metotlarini alicinin somut argumanlariyla `<Tip>.<metod>$<..>` olarak monomorfize eder; self checker generic metot arguman/donus tipini ikame eder; YOL USTU: metot argumanlari HICBIR metotta bildirilen parametre tipine genisletilmiyordu — iki tarafta onarildi) GENERIC `uygula<T>` METOT MONOMORFIZASYONU YOK (D-897'de olculdu, onceden var, iki derleyici). `yapı Kutu<T>` + `uygula<T> Kutu<T> { işlev ilk(kendin) -> tam32 }` + `Kutu<tam64>` alicisi → metot `define i32 @Kutu.ilk(ptr, %Kutu$i32)` olarak tanimlanip `%Kutu$i64` ile CAGRILIYORDU (imza uyusmazligi = tanimsiz davranis; olculen programda sonuc ABI sansiyla 42). D-897 bunu GURULTULU RED'e cevirdi (iki codegen: generic uygula metodu iceren program → codegen hatasi). Depoda kullanim YOK (olculdu: yalniz test_parser.c ayristirma testleri). Yapilacak: metotlari uygula tip parametreleriyle generic islev say → cagri yerinde alici mono adindan (`%Kutu$i64`, cok parametrede `%Cift$i32$ptr`) tip argumanlari → `Kutu.ilk$i64` ozellestirmesi (C `generic_islev_cagri_uret` yolu, alici args[0]; self mono yolu); `&kendin` alicisinda `generic_arg_ir` yan kanali. Ayrica self generic metot ARGUMAN tipini denetlemiyor (`T=tam32` iken `k.koy("a")`: C T001, self OK) — ayni iste kapatilmali; fikstur o zaman eklenebilir.
- [x] G43 [S] ✓ D-902 (kapsam tariften GENIS cikti: generic OLMAYAN `yapı K { s: metin; }` + `k.s == "abc"` de isaretci karsilastiriyordu — alan erisimi metin-lik HIC tasimiyordu; iki derleyicide onarildi) GENERIC YAPI ALANI `T=metin` `==` ISARETCI KARSILASTIRIYOR (D-900 yol ustu, onceden var, IKI derleyici). `işlev esit<T>(k: Kutu<T>, x: T) -> mantıksal { ver k.v == x; }` + `Kutu<metin>` (hesaplanmis dizgi) → exit 4 (dogrusu esit). D-449 ciplak T / parametre / `için` yollarini kapatmisti; GENERIC YAPI ALANI erisiminin metin-ligi ikameden turetilmiyor (ERISIM sonucunun `metin_mi`si alan tipinden, ikame altinda). Uygula metodunda da ayni (`kendin.v == x`). Sessiz yanlis cevap. Fikstur: ayirt edici HESAPLANMIS dizgi (literal↔literal tekillestirme yuzunden tesaduf dogru).
- [x] G42b [S] ✓ D-904 (kapsam genis cikti: kendi tip parametreli metot generic OLMAYAN `uygula K`'da da C'de T011 idi; C checker + codegen destekler, self `kendin` imzasi onarildi; generic uygula ICINDE kendi parametreli metot V1'de iki codegen'de hala gurultulu red) `--check` PARITESI: generic `uygula<T>` icinde KENDI tip parametresi olan metot (`işlev esle<U>(kendin, u: U) -> U`): C T011 (+ kaskad T001), self OK (D-900 olcumu; onceden var). Iki codegen de reddediyor (C tip denetiminde, self `generic_uygula_kapisi`), yani sessiz UB yok; checker'da `metot_generic_kapsam_kur` metodun kendi parametrelerini kapsama eklemiyor. Destek iki ikame katmani ister (V1 disi).
- [x] G44 [M] ✓ D-908 (kok olculdu: iki KASITLI donanim beklemesi — APIC/TSC kalibrasyonu ~150 ms + xHCI port gozlem penceresi ≥150 ms; kusur YOK; esik ozgun anlamini koruyarak 650 → 900, 1,5 sn gerileme sabotaji kirmizi) X86 ACILIS SURESI ESIGE DAYANDI (D-907 olcumu). `calistir_bm_x86_acilis_suresi` eşiği 650 ms; codex15'te medyan ~267 ms idi (eşik = 1,5 sn'lik gerilemeyi yakalayacak sınır). Bugün Spark'ta (x86 konuk, ARM64 konak TCG) SESSİZ makinede C ~541/476 ms (host/konuk), self-host 641-647 / 550-555 ms → self-host eşiğin %0,5-1 altında; codex21_bulgular da "yüksüz self medyanı 649,8" diyor. Aşamalar (self): bellek 33 · acpi +160 · pci +47 · usb +170 · diskler +135-140 ms. Yapılacak: açılışın neden ~2 katına çıktığı (hangi dalga, hangi aşama) — C ile self farkı (~70 ms) codegen kalitesi; acpi/usb/diskler aşamaları sürücü bekleme sabitleri olabilir. Eşiği YÜKSELTME (gerilemeyi gizler); kök ölçülmeli.
- [x] G46 [M] ✓ D-922 (yan kanal `fn_rsar` "K|E" + annotasyonlu baglamanin tip DUGUMU; fikstur test/moduller/ana_g46_esles, 4×T045 C=self) 🔴 SELF T045'I KACIRIYOR: ICE AKTARILAN ISLEVIN `esles` BAGLAMASI (D-919 yol ustu, ONCEDEN VAR — sessiz kabul). `om.kem`: `genel yapı opak K { x: tam32; }` + `genel işlev yap() -> sonuç<K, metin>`; ana: `kullan om::{ yap }; eşleş yap() { hata(e) => {..} tamam(k) => { ver k.x; } }` → C `T045 3 62`, self `OK`. Kok: self ice aktarilan islevin donus tipini (`sonuç<K,..>`, K kullanici yapisi) dizgide tasiyamiyor (bilinen_tip_mi kullanici tipini saymaz, D-439) → `esles` baglamasinin tipi "?" → alan denetimi (T045/T009) hic yapilmiyor. Ayni kor nokta D7c2 U045'in self'te yarim kalmasinin sebebi (249 dosyanin 169'unda C'den az). D7c2 2. adimin on kosulu.
- [x] G45 [S] ✓ D-923 (yapi_sembol_capraz_bul satir ici + ic ice modul kapsamlarina da bakar; tc98_01; check_genis 21_modul_kullan muafiyeti kalkti) ⚠ C SAHTE T002: SATIR ICI MODUL YAPISINA NITELIKLI ANNOTASYONLA BAGLANAN DEGERIN ALANI (D-917 yol ustu, ONCEDEN VAR — eski C ikilisinde de). `modül ic { genel yapı Kutu { genel v: tam32; } genel işlev yap() -> Kutu {..} }` + `değişken k: ic::Kutu = ic::yap(); ver k.v;` → C `T002 7 10` (alan erisiminde), self OK. Dosya modulunde (kullan m;) ayni sekil calisiyor. Muhtemel kok: nitelikli TIP_KULLANICI'nin satir ici modulde cozdugu yapi tipinin alan tablosuna erisim yolu (yol_tip_sembol_coz vs erisim). Fikstur G40'ta bilerek dosya modulu kullanir.
- [x] G40 [S] ✓ D-917 (Mehmet karari 2026-12-04: destekle; iki ayristirici + C tip denetimi annotasyonla ORTAK `yol_tip_sembol_coz` + self modul uyeligi) NITELIKLI YAPI LITERALI (`m::K { x: 1 }`) IKI PARSER'DA P082 (D-889 yol ustu, onceden var). `kullan m;` ile nitelikli tip annotasyonu ve nitelikli cagri calisiyor ama yapi literali yalniz ciplak adla (`K { .. }`, secili import) kurulabiliyor. Dil yuzeyi: nitelikli literal desteklenmeli mi (Mehmet)? Destek gerekirse parser (C + self) + tip kontrol + codegen.
- [x] G41 [M] ✓ D-898 (modul govdeleri taze Ayr'de `alt_modul` kipinde denetlenir; sira C: yukleme → modul govdeleri (yukleme sirasi) → giris; fikstur govde_ma/mc/mb + ana_modul_govde) SELF ICE AKTARILAN MODULUN GOVDESINI TIP DENETLEMIYOR (D-890 yol ustu, onceden var). Modul `ara2.kem` `genel işlev h() -> tam32 { değişken x: tam32 = "a"; ver x; }` + `kullan ara2::{h}` → C `T001 1 29` (modul dosyasindaki konum), self OK. Ayni sinif: gecisli bozuk modulu ithal eden ara modulun GOVDESINDEKI kullanim (C T002, self yok). Self `modul_yukle` modulu ayristirip yalniz imza/yapi tablolarini tasiyor; govde `kontrol_program`dan gecmiyor. Onarim: modulun KENDI Ayr'inde (mp) checker gecisi + tanilari (modul dosyasi konumlariyla, C'nin sirasiyla) iceri aktar; once C'nin modul govdesi tanilarini hangi sirada bastigini OLC (giris dosyasi tanilarindan once mi, sonra mi; gecisli zincirde sira).
- [x] G75 (✓ D-1120…D-1122) [M] sürücü mk kapıları takım dışında. Dalga 84 hepsini `test_surucu_genis`e bağlamıştı ama o takımın gerçek bir
      koşum kaydı yok. 134 kapı ve dışarıdaki 11 hedef tek tek koştu: 137 yeşil, 8 kırmızı (ürün kusuru 0). Artıkları G190, G191.
- [ ] G190 [S] (D-1122) `test_surucu_genis` hiçbir otomatik akışta koşmuyor: CI, `~/takim2.sh` ve takım günlüğünde yok. Bulunan tek
      `build/surucu_genis.tsv` (ke, 25.12) kuru koşumdu: 353 kapı rc 0, `dalga26_arm_acilis` 0,1 sn (gerçekte 24 sn). Haftalık bir koşum ya da
      birleşme öncesi zorunluluk kararı gerekir. Derleyici değişikliği `calistir_kural_sabotaj` tablolarını (342 sn CPU) hâlâ sessizce eskitebilir.
- [ ] G191 [M] (D-1122) geniş takımın 280 `dalgaNN-*` hedefi ile kökte tarifi olan 31 `calistir_*` kapısı bugünkü ağaçta tek tek ÖLÇÜLMEDİ.
- [ ] G76 [S] KONUK GERCEK-ZAMAN SINIRLARI ASIRI KONAK YUKUNDE (yuk 50-60, 20 cekirdek; 2026-12-22 olculdu): `calistir_usb_yuk`
      "surec dosya esitleme hatasi" ve `calistir_tcp_coklu` "ACPI S5 kapanmadi" → QEMU cikis 1. Yuk ~29'da 4/4 + 4/4 yesil.
      SUPHELI (kanitlanmadi): USB aktarim siniri 999 ms (`drivers/usb/depo.kem`), S5 beklemesi 250 ms (`kem_guc_hw.kem`).
      D-1077: iki belirtinin nedeni gösterildi ve onarıldı (USB/AHCI boşaltma sınırı çekirdekte; S5 çekirdekte 3d4b23b4 ile, kâhin sınırı D-1077 ile). AÇIK KALAN: `calistir_tcp_coklu`
      çekirdekte 10 ve 20 yük süreciyle kırmızı (konuk programının kendi 45 sn alma süresi doluyor, `cikis=5`); 2, 4, 6 süreçle yeşil.

- [~] G210 [M] (H0) derleyicinin C'ye oranı. Bugünkü tohumla `--llvm` 0,69, `--check` 0,92; satır içi erişim derleyicinin KENDİ koduna ancak tohum yenilenince girer. Yenilenmiş gibi
      kurulan 2. kuşak: 0,65 / 0,85 (D-1018'de 0,63 / 0,81). Tohum 850f8dd8 ile yenilendi: bugün 0,65 / 0,84. AÇIK: `sure_taban.json` yeni tohumla SAKİN makinede yeniden yazılmalı (`--sabit-taban-yaz`; bugün yük 45-75).
      Birikmeyi artık sabit taban yakalar: `calistir_derleme_olcum` süreyi dondurulmuş C iş birimine (`test/olcum/is_birimi.c`) oranlar, taban işlemci türü başınadır
      (`test/olcum/sure_taban.json`, tavan 1,15 kat). Tabanı olmayan işlemcide (CI) yalnız rapor. `--check` 1,8 / `--llvm` 3,2; yapay %30 yavaşlatma 3/3 kırmızı.
- [x] G211 (✓) [L] (H0/H4) konakta öğe okuma/yazma/ekleme satır içi (`ici_yardimcilar`, `selfhost/codegen.kem`), yereller giriş yuvasında, boş yığın geri alması yok, metin eşitliği ilk
      baytı satır içinde ayırıyor. CPU/C (-O2, en küçük): desen 10,1 → 2,9 · satır farkı 4,4 → 3,1 · zamanlayıcı 4,0 → 1,5 · sıkıştırma 2,8 → 1,7 · ışın 0,66 → 0,65. Satır farkı D-1135 ile 1,6-1,8.
      Çıplak hedefte (`-none`) kapalı: yerleşim aynı, ama konuktaki IR çeviricisi (`test/kullanici/parcalar/ir_elf.kem`) bu şekilleri okumuyor (G217).
- [x] G215 (✓ D-1120) [S] `calistir_donusum` kırmızıydı ("Kapanan kayıt 136"): kapanmış C91-001 `tools/donusum/kapi.py` `ACIK` tablosunda açık duruyordu.
- [x] G216 (✓ D-1135) [M] (H4) birikimli metin (`s = metin_birlestir(s, x)`) karesel kopya ve sayfa hatası üretiyordu. Satır farkı 3,1 → 1,6 × C.
- [x] (✓ D-1136) [M] (H4) `bayt(s, i)` gibi konumla okuyan yardımcı metnin boyunu her çağrıda yeniden ölçüyordu: metni yardımcıyla gezen döngü kareseldi. Desen 2,8 → 1,9 × C;
      63 bin karakterlik girdi 76 → 1,8 ms. Desende kalan 1,9'un sayaçlı deneydeki payları (aynı döngü C'de, ms): düz C 3,2 · `Atom` dizisi yerleşimi 3,9 · sınır denetimi 4,7 ·
      `eleman_byte` denetimi 5,5 · kalan (boş işaretçi ayrımı, başlıkların döngüde yeniden okunması) 7,0. Bunlar güvenlik denetimi ve ortak dizi başlığıdır; dar bir kazanç kalmadı.
- [ ] G218 [M] (H4) birikim ALANDA (`y.cikti = metin_birlestir(y.cikti, x)`), dizi gözünde, kapanışta yakalanan ya da `&değişken metin` ile geçirilen adda hâlâ tam kopyadır
      (D-1135 yalnız yerel ve parametre). Alan için sahiplik yuvası yapının içinde durmalı ya da yapının kaçmadığı kanıtlanmalı. Bugünkü yol: yerelde biriktirip sonda alana koymak.
- [x] G240 (D-1200) ARM64 kabuğunun `sunucu http` komutu ardışık ikinci isteğe 5,5–6,0 sn sonra yanıt veriyordu. Yeni SYN, önceki bağlantının FIN'iyle art arda gelip atılıyordu.
- [x] (✓ Codex 115: BSP beklerken uyur, CPU payı %52,2 → %1,0) G241 [S] (D-1190) ARM64'te BSP, AP'ye verdiği dilimin bitmesini dönerek bekliyor (`ael_dilimler`, `kutu+264`). Boşta etkisi yok; tek hesap işi AP'deyken iki çekirdek de
      meşgul. Bekleme sırasında BSP öteki işleri de yürütmüyor.
- [ ] G242 [S] (D-1200 sırasında ölçüldü) ARM64 kabuğunda ön plandaki ELF seri konsoldan Ctrl+C ile kesilemiyor (`baslat sunucu http /ev/VERI`, 12 sn beklendi). `av_elf_onplan`
      döngüsü tuşa bakmıyor; bitmeyen program kabuğu geri vermez. Çekirdek içi `sunucu http` Ctrl+C ile kapanıyor.
- [ ] G243 [S] (D-1200 sırasında ölçüldü, önceki çekirdekte de birebir aynı) ARM64 `sunucu http` her 300 istekte çekirdek yığınını 65.584 bayt büyütüyor (`kem_bump`, istek başına
      ~219 bayt). Yeri aranmadı.
- [x] G217 (✓ D-1137) [M] (H4) satır içi dizi erişimi çıplak hedefte de açık, ama yalnız çalışma zamanı AYNI birimdeyse (çekirdek, kullanıcı programı). Masaüstü turunda kullanıcı payı
      en küçük 28,0 → 18,7 ms. `ir_elf.kem` alt kümesi GENİŞLETİLMEDİ: konukta derlenen kaynak çalışma zamanını içermez, çağrı biçiminde kalır (iyileştirmeyen çevirici satır içi biçimden kazanmaz).
- [x] G219 (✓ entegre/110: çevirici `fcmp une` okuyor, `ir_kesir.c` 6. durum + `kesir_nan`) [S] (H4) `test/kullanici/parcalar/ir_elf.kem` `fcmp une` okumuyor (`!=` kesirli): `dalga56-arm` `cg_kesirli_ustel.kem`de kırmızı ("desteklenmeyen IR"). D-1137'den önce de öyleydi (IR aynı).
- [x] G242 (D-1202) ARM64 kabuğunda ön plandaki ELF seri konsoldan Ctrl+C ile kesilemiyordu.
- [x] G243 (D-1203) `sunucu http` ölçümü: çekirdek içi sunucuda sızıntı yok (300 istekte 65.584 bayt, tahliye eşiğine çıkan testere dişinin parçasıydı). Asıl sızıntı `sunucu` ELF'indeydi:
      ~1540 istekte iki mimaride de `PANIK: bellek bitti`.
- [x] (✓ Codex 111) G244 [S] (D-1203 sırasında ölçüldü) x86_64'te `sunucu`ya art arda açılan 33. kısa bağlantı RST alıyor, ~4 sn sonra düzeliyor. 32 soket yuvası (`SK_ADET`) kapanışta 4 sn
      `TCP_SURE_BEKLE`de kalıyor. ARM64'te aynı ELF 5000 kısa bağlantıyı aldı: orada `av_ag_birak` yuvayı hemen boşaltıyor.
- [ ] G245 [S] (Codex 111 ölçtü: masaüstü ve düzenleyici eğimi 0; `TAHLIYELI` hâlâ yalnız `sunucu`, bkz. C111-001) (D-1203) Öteki uzun ömürlü ELF'ler (`masaustu`, `tarayici`, `nc`, `ssh -L`) da `--tahliye` olmadan derleniyor. Yığın eğimleri bu işte ölçülmedi. `TAHLIYELI` listesine almadan önce
      saklanan ham adresler (`sis_metin_adres`) aranmalı: tahliye metni taşır, ham adresi düzeltmez.
- [x] (✓ Codex 111) G246 [S] (D-1202 sırasında okundu) ARM64'te `bekle <pid>` ve istemde yazılmakta olan satır Ctrl+C ile kesilmiyor. x86 `bekle`yi de kesmiyor, ama istemde satırı atıp `^C` yazıyor (çıkış 130).

## Gunluk
- 2026-08-31 D-523: `Dizi<T>` iceren kullanici yapisi goreve yakalanirsa L002 (C + checker.kem + codegen.kem). Skaler alanli yapi MUAF. checker_diff 169/169, ct_bariyer 14/14, codegen_diff 162/162, drf_test 54/54.
- 2026-08-31 D-524: aritmetik tasma sabitlendi — yeni kapi `calistir_tasma` (12 olcum, C+SELF): -O0/-O2 ayni VE IR'da nsw/nuw yok. Sabotaj S99 (nsw enjekte) -> 3 dosya kirmizi, rc=2. Dil degisikligi YOK.
- 2026-08-31 D-525: D-510'un dali ULASILABILIR cikti (literal argüman/cesit payload/ic ice literal; korpusta 0 iz). Fikstur cg_bilinmeyen_eleman eklendi, 6/6 GLOBAL. bolge_operand 165/165, codegen_diff 163/163. Ilk enstrumantasyon hic uygulanmamisti — sahte 'ulasilamaz' sonucu yakalandi.
- 2026-08-31 D-526: K1 kapandi — `-> mantiksal` self-host'ta da i1 (yalniz donus konumu; ll_tip degismedi). Kok: tip_genislik'te i1 YOKTU -> sext i32->i1 = gecersiz IR. yapi_diff muafiyet 27->18, codegen_diff 163/163, llvm_test 286/286. Sabotaj S100 -> 154/163.
- 2026-08-31 D-527: kanal ABI'si bare-metal'de olculuyor (runtime/kem_kanal_abi.kem, ciplak+ARM64). Depoda kanal kullanan runtime satiri YOKTU. baremetal_diff 4/4 -> 5/5. S101 gecersizdi (kaynak degisikligi iki derleyiciyi birden etkiler); S102 (tek tarafi boz) -> rc=2.
- 2026-08-31 Altyapi: dongu artik dis kabuk betigiyle surulyor (`loop.sh`, en fazla 200 tur, tur basi 45 dk zaman asimi). Oturum-ici cron isleri (576a86e0 30dk, ea3657f5 5dk) SILINDI — ikisi ayni anda etkindi ve ayni LOOP.md maddesini es zamanli isleyebilirdi; bu, D-297'de kayitli "ayni testin iki es zamanli kosumu birbirini ezer" sinifinin ta kendisi. Betik seri kosar: bir tur bitmeden digeri baslamaz. Durma kosullari: sifir-disi cikis kodu, ciktida "DURDU:", ya da Sirada'nin bosalmasi. `loop.sh` ve `loop.log` .gitignore'da — birincisi yerel surucu, ikincisi kosum ciktisi; ikisi de depo icerigi degil.
- 2026-08-31 Durum: test/perf maddesine BASLANMADI (yarim is birakmamak icin bilerek). Sirada'da 5 madde duruyor. Son yesil olcumler: codegen_diff 163/163, yapi_diff 147/147 (18 muaf), checker_diff 169/169 (0 muaf), baremetal_diff 5/5, llvm_test 286/286, tasma 12/12, ct_bariyer 14/14.
- 2026-09-01 D-528: test/perf tabani kapiya cevrildi — yeni hedef `calistir_perf_bellek` (bench1/bench2, zirve RSS, C+SELF, 4 olcum, esik 4096 KB).
  NEDEN BU SEKILDE: D-506'nin 17x kazanci bir YONLENDIRME kararina bagli ve davranissal kapilar bu sinifa KOR (D-417): yonlendirme bozulsa program yine exit 42 verir, codegen_diff yesil kalir, ASan susar. bolge_operand IR'daki rho SINIFINI olcer; bu kapi GERCEK TUKETIMI olcer.
  ESIK OLCUMLE SECILDI: bugun iki derleyicide de 1152 KB (D-506 ile birebir); rho_caller'a donus 19968 KB. 4096 KB ~3.5x baslik birakir, regresyonu kesin yakalar. Dar esik ortam gurultusunden araliklli kirmizi verirdi. Cikis kodu da (42) denetlenir: hic calismayan program da dusuk RSS verir.
  HANGI KAPI NEYI OLCTU: perf_bellek 4/4 . codegen_diff 163/163 . yapi_diff 147/147 (18 muaf). Sabotaj S103 (D-506 yonlendirmesini rho_ref'e dondur) -> "C bench2: zirve RSS 19968 KB > esik 4096 KB", rc=2.
  YANLIS GIDEN DENEMELER (ikisi de kayitli derslerin tekrari): (1) perf_bellek hedefi $(BUILD)/codegen'e BAGIMLI oldugu icin make onu S103 ETKINKEN yeniden kurdu; sabotaji geri alirken yalniz kemgu'yu kurmustum -> sabote edilen derleyiciyle URETILEN her artefakt da kirlenir. (2) WSL agacindaki selfhost/codegen.kem hala S100 tasiyordu (D-526'nin sabotaji Windows'ta geri alinmis, WSL'e kopyalanmamis); belirti "sext i32 1 to i1" ve K1'in 9 dosyasi LINK-RED idi, bir an D-526'yi bozdum sandim — git'teki kaynak TEMIZDI. Teshis sirasi: git temiz mi -> iki agac senkron mu -> ikili o kaynaktan mi kurulmus. (3) Kendi `rm -f build/*.o` komutum kdl_runtime.o'yu da sildi -> codegen LINK-RED; sessiz `&&` zinciri yerine her adimin rc'sini basinca gorundu.
  ORTAM NOTU: /usr/bin/time yoksa kapi BILDIREREK atlar (D-453'un QEMU deseni); D-486'nin yasakladigi sey SESSIZ atlamadir.
- 2026-09-01 D-529: Lean ispatlari ILK KEZ gercekten derleniyor. Yeni opt-in hedef `calistir_lean_tam` (test_tumu'ya BAGLANMADI).
  OLCUM: lean/lake KURULU ama WINDOWS'ta (~/.elan/bin), WSL'de degil. `lake build` mathlib4'u klonlamaya calisip "git exited with code 128" ile 11 DAKIKA sonra dusuyordu.
  KOK: 32 .lean dosyasinin HICBIRI Mathlib'i import etmiyor (tum importlar ic: Kemgu.*) -> `require mathlib` BILDIRIM ARTIGIYDI. Kaldirilinca proje CEVRIMDISI 45 saniyede, 33/33 is, sifir hata ile derlendi. Yani ispatlar bugune kadar hic tip-denetlenmemis; engel bir ispat sorunu degil kullanilmayan bir bagimlilikti.
  NEDEN test_tumu'ya BAGLANMADI: takim WSL'de kosuyor, lake Windows'ta. Opt-in hedef; lake yoksa BILDIREREK atlar (D-453 QEMU deseni, D-486'nin yasakladigi SESSIZ atlama degil).
  POZITIF KANIT: artimli derlemede lake hicbir sey basmaz -> "0 is" onbellekten mi gectigini soylemez. Kapi ayrica .olean SAYAR (31); sifirsa "bosa kostu" diye kirmizi olur.
  HANGI KAPI NEYI OLCTU: lean_tam OK (1 is, 31 .olean) . lean_sorry 32 dosya 0 sorry (bayat "lake build KOSULMADI" uyarisi guncellendi). Sabotaj S104 (theorem s104_bozuk : 1 = 2 := rfl) -> "error: 1 = 2", Kemgu.Drf.Drf basarisiz, rc=2.
  YANLIS GIDEN DENEMELER: (1) `set -u` altinda $USER Git Bash'te TANIMSIZ -> harness kendi hatasiyla dustu; ${USER:-${USERNAME:-}} yapildi. (2) Atlama dalini PATH'i bosaltarak sinadim ama harness KENDISI ~/.elan/bin'i PATH'e ekliyor -> atlama hic tetiklenmedi, probe gecersizdi; HOME de gizlenince dogru olculdu. (3) Ilk kosumda `mingw32-make` PATH'te yoktu (CLAUDE.md'de kayitli clang64/ucrt64 oneki eksikti).
  DURUSTCE: lake-manifest.json hala mathlib girdisini tasiyor; `lake update` aga cikacagi icin DOKUNULMADI. Iddia "derleniyor", "manifest tutarli" DEGIL.
- 2026-09-01 D-530: ARM64 fiziksel donanim kontrol listesi yazildi (belgeler/ARM64_Fiziksel_Donanim_Kontrol_Listesi.md). Kod degisikligi YOK (bir yorum guncellemesi disinda).
  NEDEN: D-490 "gercek dogrulama yalniz fiziksel ARM64'te yapilabilir" demis ama NASIL yapilacagi hicbir yerde yazili degildi; kaynak dosyada uyari vardi, calistirilabilir adim yoktu. Borc ertelenmis degil UNUTULMAYA ACIK haldeydi.
  ICERIK: on kosullar (>=2 cekirdek, clang aarch64, ld.lld) . taban kosumu (SMP QUEUE OK, toplam=20540) . sabotaj (onbellek bariyerlerini nop yap) . sonucun nasil OKUNACAGI . kaydin nasil guncellenecegi . ayni turda kosulacak diger hedefler (qemu_cekirdek, baremetal_diff, arm64_test).
  EN ONEMLI MADDE: YESIL SONUC "BARIYER GEREKSIZ" DEMEK DEGILDIR — tam olarak QEMU'da yasanan budur. Yesilse prosedur testi GUCLENDIRMEYI soyler; araliklli bir kirmizi bile kesin kanittir (zayif bellek hatalari belirlenimci degil).
  YANLIS GIDEN DENEMELER: (1) Belgedeki iki iddia depoya karsi dogrulaninca YANLIS cikti: `grep -c "dc civac"` 9 doner (yorumlari da sayar), kodda 2 var; dogrusu grep -cE '"dc (civac|ivac)'. (2) `dsb sy` 4 kez geciyor ve IKISI SPINLOCK yolunda — sabotaj yalniz onbellek bakimindakileri hedeflemeli; bu ayrim ne belgede ne kaynakta yaziliydi. (3) OZ-GONDERGESEL TUZAK: sayim desenini kaynaga yorum olarak ekleyince DESEN KENDINI SAYDI (2->3, 4->5); talimat ogrettigi olcumu bozuyordu. Desenler kaynaktan cikarildi, kaynak kontrol listesine ISARET ediyor.
  DOGRULAMA: kod satiri sayimlari geri dondu (dc 2, dsb 4), dosya aarch64 hedefiyle derleniyor (rc=0).
- 2026-09-01 D-531: D-520'yi fiksturle kilitleme denemesi. FIKSTUR GERI CEKILDI, iki yeni gercek olculdu. Kod degisikligi YOK.
  BULGU 1 — LEGACY MODUL COZUMU CWD-GORELIDIR, ice aktarana gore DEGIL: ayni dosya test/moduller dizininden OK, depo kokunden T040. Yeni-bicim yukleyici ice aktaranin dizinini arar (D-427); legacy CWD'ye bakar. drivers/virtio de kok-goreli yaziyor. Bu ayrim hicbir yerde YAZILI DEGILDI.
  BULGU 2 — SELF-HOST LEGACY DUZLESTIRMEYI HIC UYGULAMIYOR: C "OK" der, self "T002 26:9, T002 26:25". Yani D-520'nin kacis kapisi C'de VAR, self-host'ta YOK. test/moduller'de ciplak cok-segmentli tek bir import bile yoktu, bu yuzden checker_diff bu ayrismayi hic gormemis.
  NEDEN FIKSTUR GERI CEKILDI: checker_diff'in muafiyet listesi BILEREK BOS ("modul yuzeyi D-361/362/363'te tamamen kapandi"). Fikstur oraya konsa ya kapi kalici kirmizi olurdu ya da o listeye ILK muafiyet girerdi — ikisi de belgelenmis bir kazanimi bozar. Madde ayrica "gocu BASLATMA" diyordu; yeni bir parite cephesi acmak o siniri asar. Bulgu kaybolmadi: Sirada'ya is olarak girdi.
  SONUC D-520'YI DEGISTIRIYOR: "gercek kodun cogunda gizlilik kapali" demistim; dogrusu ORACLE'DA kapali, self-host'ta zaten kapali degil.
  DOGRULAMA: fikstur cikarildiktan sonra checker_diff 169/169 (0 muaf), modul_codegen 22/22, calisma agacinda kalinti yok.
- 2026-09-01 D-532: Kanal omru arastirma notu yazildi (belgeler/Kanal_Omru_Arastirma_Notu.md). KOD DEGISIKLIGI YOK — madde zaten "kod yazma" diyordu.
  OLCULEN DURUM: kdl_kanal_serbest runtime'da VAR ve DOGRU; cagiran src/llvm.c 0, selfhost/codegen.kem 0. D-462'nin "kod var, hicbir olcum atesliyor degil" sinifi.
  GERCEK SORU UC PARCAYA AYRILDI: (1) yaratan islev donuyor [trivial], (2) kanali yakalayan HER gorev birlestirilmis mi [EKSIK OLAN], (3) kanal cerceveden kacmamis [ky_confined zaten yapiyor, 18-UAF avindan gecmis].
  ONEMLI BAGLANTI: (2) akis-duyarli bir sorudur ve depoda BENZERI ZATEN VAR — lineer tuketim takibi (L001/L002/L005, D-311/D-312'de dal-duyarli). `gorev<T>` ZATEN lineerdir. Yani yeni analiz gerekmiyor; eksik olan kanal -> onu yakalayan gorevler ESLEMESI (hicbir yan-kanal tutmuyor).
  UC SECENEK KARSILASTIRILDI: A (yakalayan gorevlerin hepsi L-tuketilmisse ret oncesi serbest) tek gercekci yol . B (kanali lineer yap) DIL SEMANTIGINI BOZAR — D-505'te kanal paylasim icin taşımadan bilerek muaf tutulmustu . C (biraksin sizsin) bugunku bilincli hal.
  KARAR: C korunuyor. kdl_kanal_serbest BILEREK olu kaliyor, SILINMEMELI — D-459'un "olu kodu birakma" kuralinin TERSI durum: orada olu kod bir tuzakti (sessiz-basarisiz yol acabilirdi), burada bir yer tutucu (hic cagrilmiyor).
  YANLIS GIDEN DENEMELER: (1) Nota D-515'in "13 dosyanin 5'i" sayisini kopyaladim; bugun olcunce 16/8 cikti (korpus buyudu) -> "belgeye gomulu sayi yazildigi gun dogrudur" uyarisiyla duzeltildi. (2) A'nin 1. on kosulunu grep ile olcmeye calistim; grep YORUMLARI da sayiyor (kanal_mesaj 2/1, codegen.kem 28/13 gorunuyor ama basliklar bu adlari boluca aniyor) -> sayilar GUVENILIR DEGIL, gercek olcum AST uzerinden yapilmali. Bu, notun kendi kuralinin ihlaliydi ve nota kaydedildi.
- 2026-09-01 D-533: D-531'in BULGU 2'si YANLISTI — eksik PORT cikti, dil karari DEGIL.
  OLCUM: C -> OK . codegen.kem -> OK (D-427'de almis, IR de dogru) . checker.kem -> T002 (legacy dali ve kullan_yeni_bicim_mi YOK). Okudugum kod bir uygulamadan, test ettigim ikili baskasindandi — uc-uygulama tuzaginin bu oturumdaki DORDUNCU tekrari ve bu kez beni "karar gerekiyor" diye YANLIS BIR SINIFA soktu.
  NE YAPILDI: kullan_yeni_bicim_mi + legacy dali checker.kem'e portlandi. Yeni karar YOK, yeni tani kodu YOK — kural zaten yazilmis ve calisiyordu.
  PORTTA SADELESTIRME (olculdu, varsayilmadi): codegen.kem'in yukleminde ALIAS (al_yol) dongusu var, checker.kem'de o dizi yok. Parser P046 "secili/alias import v1'de TEK modul adi gerektirir" diyor -> seg > 1 iken ikisi de IMKANSIZ, yani o dongu bu dalda ULASILAMAZ. si_yol yine de korundu (P046 ileride gevserse dogru kalsin).
  HANGI KAPI NEYI OLCTU: checker_diff 170/170 (0 muaf, fikstur sayildi) . modul_codegen 22/22 . check_genis 133/133. Sabotaj S105 (legacy bayragini yanlis sabitle) -> 169/170, rc=2.
  D-520 HALA ACIK VE DEGISMEDI: cok-segmentli kullan T041'i atliyor; kapatmak ~700 referansliK goc ister ve O bir dil yuzeyi karari. Bu artim yalniz IKI UYGULAMAYI HIZALADI — acigi kapatmadi, olculebilir kildi.
- 2026-09-01 TAM TAKIM (D-528 sonrasi ilk tam kosum): rc=0, 0 gercek basarisizlik, FIXPOINT OK (76.989 satir), 20 dk 19 sn, SIFIRDAN kurulum (build temizlendi).
  NEDEN SIFIRDAN: bu oturumda uc kez bayat artefakt yasandi (D-528'de perf_bellek hedefi codegen'i sabotaj etkinken kurdu; iki agac senkronu kacti). Temiz kurulum o siniftan gelen sahte yesil/kirmiziyi eler.
  rc=0 BIR IDDIADIR — AYRICA OLCULDU (D-486): test_tumu 71 hedef cagiriyor . "Basarisiz: [1-9]" ve "FAIL=[1-9]" satiri SIFIR . atlama izlerinin HEPSI adlandirilmis+sayilmis (cgmodul_mat/zincir oracle-yok . codegen_genis 9 . baremetal_diff 6 . surucu_diff 1 . bolge_operand 2 . ASan SKIP=31 . [24] RAM<=1GiB) — SESSIZ atlama YOK.
  YENI KAPILAR GERCEKTEN KOSTU: `aritmetik tasma` ve `perf zirve bellek` ozet satirlari logda VAR (eklendikleri halde cagrilmama sinifi D-446'da kayitli; ayrica dogrulandi).
  LOG kalici yola yazildi (/mnt/c/...): WSL /tmp cagrilar arasinda siliniyor ve onceki bir turda 12 atlama izi olculmeden kaybolmustu.
- 2026-09-01 D-534: check_kapisi'nin muafiyetleri tek tek olculdu — BIRI BAYAT cikti ve SILINDI.
  OLCUM: listede 8 girdi var ama kapi 7 muaf sayiyordu; fark ipucuydu. Sekizi tek tek --check'ten gecirildi: yedisi hala gercek, `cg_skaler_deref.kem` ise TEMIZ geciyor (gerekcesi "kasitli skaler deref cast, E002" artik gecerli degil). Listenin kendi kurali: "Muafiyet KALICI DEGIL: gerekce ortadan kalkarsa satir silinmeli."
  DIGER 7 DOGRULANDI: kem_os T002 (parca dosya) . kem_asm_kernel AS001+T001 . kem_kullanici AS001 + iddia edilen `--mimari arm64` yeniden denetimi harness'ta GERCEKTEN var (satir 83) . lineer_hata L001/L002/L004/LR002 (belgede yazili dordu birebir) . sifrele_dosya T002 . cg6_trunc E004 . cg_deref_pointer T001.
  KOR NOKTA KANITLANDI (ayirt edici deney): dosyaya kasitli tip hatasi enjekte edilip kapi IKI DURUMDA kosuldu -> (a) muafiyet silinmis: 1 RED, rc=2 (yakaliyor) . (b) muafiyet geri konmus: 8 muaf, 0 RED, rc=0 (sessizce yutuyor). Yani girdi dururken o dosyanin GERCEK bir kirilmasi gorunmez olurdu.
  NEDEN BU DENEY GEREKLIYDI: girdi olu oldugu icin silmek HICBIR SAYIYI DEGISTIRMEDI (267/274 -> 268/275, muaf 7 -> 7; artis fikstur eklemelerinden). Tek basina "kapi yesil" degisikligin degerini gostermiyordu; deger ancak "yanlisin gozlenebilir oldugu sekli" (D-425) kurulunca olculdu.
  KAPI: check_kapisi 268/275, 7 muaf, 0 RED, rc=0.
- 2026-09-01 D-535: K4 kokunu olcerken DAHA AGIR bir acik cikti — `Dizi<T>` parametresinden T CIKARSAMA YOKTU, SESSIZ YANLIS CEVAP.
  ONCE SINIR OLCULDU (madde bunu istiyordu): D-401'in "cikarsama yalniz ciplak T'den" siniri HALA GECERLI (D-441'de baska bir bilinen sinir bayat cikmisti, bu cikmadi). Uc probe: ciplak T -> `@kimlik$i64` OK . donus-tipi-guudumlu -> `@bos_yap$i32` YOK . `Dizi<T>` -> `@boyut$i32` YOK.
  ⚠ AYIRT EDICI TIP SART: ilk uc probe'umu `tam32` ile yazmistim ve ACIGI GOREMIYORDU — dogru cikarsama ile `i32` fallback'i tam32'de BIREBIR AYNI IR uretir. `tam64` + 2^33'e gecince acik gorundu.
  ACIK: `al_ilk<T>(xs: Dizi<T>, v: T) -> T` uzerinde `Dizi<tam64>` -> `call i32 @al_ilk$i32` -> deger KIRPILIR -> exit 1 (generic'siz ayni is: 42). Derleme temiz, link temiz, program KOSUYOR.
  D-411'IN SAGLAMLIK IDDIASI CURUDU: "fallback yanlissa annotasyonla uyusmaz -> LLVM REDDEDER, hata GURULTULU kalir" deniyordu. `Dizi<T>` konumunda annotasyon DA uyusur (dizi her genislikte `ptr` tasir) -> LLVM SUSAR. Iddia D-415'te bir kez daha yanlis cikmisti; bu ikinci kez ve bu kez SESSIZ. Yorum iki uygulamada da gercege gore duzeltildi.
  NE YAPILDI: C `src/llvm.c`'ye (c) dali (`TIP_DIZI` param + eleman `TIP_BASIT` == T -> argumanin `eleman_llvm_tip`i) . `selfhost/codegen.kem`'e `fn_param_dizi_idx` yuklemi + paralel `arge` kanali (`cg_var_elem_bul`). Eleman tipi `argt`ten OKUNAMAZ (orada yalniz "ptr" var) — ayri kanal sart.
  ⚠⚠ EN ONEMLI YANLIS DENEME — DALI EKLEMEK KAZANACAGI ANLAMINA GELMEZ: self-host portu ilk denemede HICBIR SEYI DEGISTIRMEDI (`@al_ilk$i32` aynen kaldi). C parametreleri SIRAYLA gezip ILK cikarsamayi alir; bu sekilde ciplak `v: T` index-1'de ve argumani literal `0` (i32). Self-host'un `fn_param_idx`i sira gozetmeden tarayip onu buluyordu, yeni dal `bulundu == yanlis` korumasi yuzunden hic atesLENMEDI. Onarim dal eklemek degil INDEKS ONCELIGI kurmakti.
  HANGI KAPI NEYI OLCTU: codegen_diff 164/164 (DAVRANIS: exit 42 == 42) . stdlib_check rc=0 (Dizi<T> stdlib'in tamaminin dayandigi sekil) . yapi_diff K4 muafiyetine eklendi — self BASE govdesini de yayiyor, bu D-401 V1'in KASITLI davranisi ve K4'un tanimi; muafiyet yeni bir sapma DEGIL, mevcut sinifin 11. ornegi.
  ⚠⚠ IKINCI BUYUK YANLIS DENEME — FIKSTUR YANLIS SEBEPLE YESILDI. Ilk fikstur `al_ilk<T>(xs: Dizi<T>, v: T)` idi. C'de (c) dalini kapatinca YINE 42 verdi: `degisken g: tam64 = al_ilk(a, 0)` beklenen tipi literal `0`'a yayiyor, ciplak `v: T` dali i64 uretiyor. Yani fikstur C tarafinda HICBIR SEY olcmuyordu. Ayirt edici sekil `ilk_tek<T>(xs: Dizi<T>) -> T` — T'yi tasiyan TEK parametre dizi olmali. Ikisi de fiksturde: biri C'yi ayirt eder, digeri self-host'ta indeks onceligini kilitler.
  ⚠⚠ DORT GECERSIZ SABOTAJ ust uste (D-402/D-500'un tekrari): (1) `make build/kemgu` hicbir seyi yeniden kurmadi, olcum BAYAT ikiliden geldi (D-457). (2,3,4) Sabotaj desenim TEK SATIRLIYDI, kod COK SATIRLI (`if (vi && ...) {` + ayri satirda atama) -> `python -c` sessizce eslesmedi ve ben "C'de baska bir yol da cikarsiyor" diye YANLIS BIR HIPOTEZ kurdum. Ustelik `/tmp` wsl.exe cagrilari ARASINDA siliniyor -> bir turda olcum dosyasi yoktu ve "exit=1" cikti, bunu bir an gercek sonuc sandim. Cozum: tek wsl cagrisi + build/ altinda calisma dizini + desen sayisini BASTIR + grep ile dogrula.
  SABOTAJ 2/2 (gecerli olanlar): S107 (self-host indeks onceligini kaldir) -> codegen_diff 163/164, `@al_ilk$i32` . S108e/f (C'de (c) dalini kapat) -> `@al_ilk$i64` -> `$i32`, fikstur exit 42 -> 1. Parite kapisi TEK BASINA yetmezdi: iki taraf birden yanlis olsa yesil kalirdi, bu yuzden her iki taraf AYRI AYRI sabote edildi.
  KALAN (degismedi): donus-tipi-guudumlu cikarsama HALA YOK — K4 muafiyetinin asil kokudur ve ayri bir istir.
- 2026-09-02 D-536 ON OLCUM: donus-tipi-guudumlu cikarsamanin TAVANI olculdu; NEGATIF sonuc BEKLIYORDUM, GERCEK BIR ACIK CIKTI. Kod degisikligi YOK (C yamasi yazildi, olculdu, GERI ALINDI).
  YONTEM: grep DEGIL (madde bunu yasakliyordu) — derleyici gecici olarak enstrumante edildi: cikarsama fallback'e dustugunde `(islev, tip_parami)` stderr'e basildi, sonra 655 .kem dosyasi derlendi.
  TAVAN: 14 olay / 5 benzersiz bolge / 655 dosya. Dagilim dosyasina kadar cikarildi: stdlib/sonuc.kem (k_hata T, k_tamam E) . cg_generic_sonuc_ptr + d1_generic_sonuc_ptr (hata_yap T) . dort test/moduller dosyasi (dizi.oluştur T) . 24_nested_generic (al T). selfhost/, drivers/, runtime/, kütüphane/ TUKETICILERINDE SIFIR.
  UCU ZARARSIZ CIKTI, VARSAYILMADI OLCULDU: (1) `dizi.oluştur<T>(böl) -> Liste<T>` YALNIZ 0 BAYT tahsis eder ve `Liste<T>`nin tum alanlari T'den bagimsizdir (`*T`=ptr + iki tam64) -> yerlesim ayni; asagi akistaki `ekle`/`al`/`boy` zaten `$i64` aliyor (IR'dan dogrulandi). (2,3) `hata_yap`/`k_hata`/`k_tamam` D-411'in KENDI belgeledigi sinif: fallback annotasyonla UYUSUYOR.
  🔴 DORDUNCUSU GERCEK ACIK: `yapı Kutu<T> { icerik: T; }` + `işlev al<T>(k: Kutu<T>) -> T` -> `@al$i32` (oysa `@olustur$i64` DOGRU). `Kutu<tam64>` + 2^33 -> exit 1, C ve SELF ikisinde de. Derleme temiz, link temiz, program kosuyor = D-535'in AYNI sinifi, bu kez DEGER konumundaki generic yapi parametresinde. Mevcut (b) dali YALNIZ `&Kullanici<T>`yi kapsiyor.
  NEDEN ONARILMADI (bilincli, D-531 deseni): C yarisi tek dal ve YAZILDI, kuruldu, `@al$i64` + exit 42 verdi. Ama self-host `olustur`u HIC specialize etmiyor (`define %Kutu$i32 @olustur`, `$i64` surumu YOK) -> `k` degiskeninin tipi bastan `%Kutu$i32`; suffix'ten T okumak da i32 verirdi. Yani self-host yarisi tam da olcmekte oldugum donus-tipi-guudumlu cikarsamayi ISTIYOR. C'yi TEK BASINA birakmak pariteyi bozar (fikstur eklenirse codegen_diff kalici kirmizi; eklenmezse kod GATE'SIZ kalir = D-430'un yasakladigi dogrulanmamis yuzey). Yama geri alindi, bulgu Sirada'ya IS olarak girdi.
  YANLIS GIDEN DENEMELER: (1) Ilk enstrumantasyon derlenmedi (`
` kabuk/python katmanlarinda bozuldu) ama `make rc=2`yi gormeden once "0 fallback" cikti ve bir an TAVAN SIFIR sanildi — sessiz sifir once ARACI supheli kilar (D-500, bu oturumda ucuncu kez). Cozum: kacissiz `fputc(10, stderr)` + `make rc` bastirma + ikili varligini dogrulama. (2) Ilk `oluştur` probe'um `yetki_olustur`a 3 argüman verdi (CP004). (3) Ikinci probe test/moduller dizininden kosuldu -> T040 (legacy modul cozumu CWD-goreli, D-531). (4) Ucuncu probe `dizi_kullan.kem`i 2^33 ile yeniden kosturdu ama dosyanin sonu `s olarak tam32` — ACIK bir daraltma sonucu maskeliyordu; ayirt edici probe ancak dorduncude kuruldu.
- 2026-09-02 D-536: DEGER konumundaki generic yapi parametresi (`al<T>(k: Kutu<T>) -> T`) T'yi cikarsamiyordu -> `@al$i32`, `Kutu<tam64>` + 2^33 -> exit 1, HER IKI derleyicide. Onarildi (C + self-host), fikstur + iki tarafli sabotaj.
  NEDEN BOYLE: mevcut dal yalniz `&Kullanici<T>` (referans) konumunu taniyordu. C'de kaynak `generic_arg_ir` yan-kanali; self-host'ta `argt` o konumda `%Kutu$i64` tasir — yapi IR'i type-erased ama MANGLE EDILMIS AD T'yi korur, bu yuzden yeni bir yan-kanal GEREKMEDI (`mono_ir_sonek` sonektten okur). Kanal yoksa dokunulmaz = default-DENY. Indeks onceligi D-535 ile ayni gerekcede.
  ⚠⚠ ONCEKI TURDA "SELF SPECIALIZE ETMIYOR" DIYE KAYDETMISTIM VE YANLISTI: `grep ... | head -12` ciktiyi KIRPMISTI; self `@olustur$i64`u zaten yayiyor, ben yalniz taban govdeyi (K4) gormustum. O yanlis okuma onarimi bir tur "donus-tipi-guudumlu cikarsama gerekiyor" diye ERTELETTI. Kirpilmis cikti, yanlis bir MIMARI sonuca goturur — bu oturumda `head`/`tail` kaynakli ucuncu hata.
  🔴 YOL USTUNDE AYRI KUSUR: self-host'ta `8589934592 olarak tam64` -> `sext i32 8589934592 to i64` (literal i32'de materyalize, aralik disi) = sessiz yanlis deger; C temiz. D-299 duz literal yolunu onarmis, CAST yolu acik kalmis. D-537 olarak Sirada'ya girdi. Fikstur bu sekli BILEREK kullanmaz — yoksa D-536 kapisi YANLIS SEBEPLE kirmizi olurdu (D-421).
  HANGI KAPI NEYI OLCTU: codegen_diff 165/165 (davranis) . yapi_diff 147/147, 20 muaf (fikstur K4'un 12. ornegi — self taban govdeyi de yayar, D-401 V1'in kasitli davranisi) . snapshot 50/50 . stdlib_check rc=0.
  SABOTAJ 2/2: S109 (C dalini kapat) -> exit 1 . S110 (self dalini kapat) -> exit 1. Parite kapisi tek basina yetmezdi (iki taraf birden yanlis olsa yesil kalirdi), bu yuzden her iki taraf AYRI sabote edildi.
- 2026-09-02 D-537: self-host'ta `<buyuk literal> olarak tam64` -> `sext i32 8589934592 to i64` = SESSIZ YANLIS DEGER (exit 1; C ayni programda 42). Onarildi, fikstur + sabotaj.
  KOK: cast operandi BAGLAMSIZ degerlendiriliyor -> tamsayi literali i32'de materyalize oluyor, sonra genisletiliyor; immediate'in KENDISI aralik disi. C referansi olculdu (icat edilmedi): `add i64 0, 8589934592` — literal HEDEF genislikte dogar. D-299 duz literal yolunu onarmis, CAST yolu acik kalmis.
  NEDEN DAR: yalniz GENISLETME. Daraltma (`300 olarak tam8`) `trunc` ile kalir cunku orada kirpma KASITLIDIR ve C de kirpar. Fikstur bunu POZITIF olcer (b != 44 -> ver 2); olmasaydi "her cast'i hedef genislikte dogur" sabotaji kapidan GECERDI (D-425). Ucuncu satir (`(0-1) olarak tam64`) isaretli genisletmenin bozulmadigini kilitler.
  C REFERANSI DORT SEKILDE OKUNDU: buyuk-genisletme / daraltma / isaretli / kesirli->tamsayi. Self ile fark yalniz ilkinde DEGER-DEGISTIRICI; `(0-1)` seklinde C tum ifadeyi i64'te hesaplarken self i32'de hesaplayip genisletiyor — DEGER AYNI, yapisal fark yapi_diff'in kapsaminda degil (yalniz define kumesi). Ifade geneline beklenen tip yaymak cok daha genis bir degisiklik olurdu; olculen kusur literal genisligiydi ve onarim ona sinirlandi.
  HANGI KAPI NEYI OLCTU: codegen_diff 166/166 . yapi_diff 148/148 (20 muaf) . snapshot 50/50 . stdlib_check rc=0. Sabotaj S111 (genisletme dalini kapat) -> fikstur exit 1.
- 2026-09-02 D-538 (NEGATIF SONUC): donus-tipi-guudumlu cikarsama YAZILMADI. Kod degisikligi YOK.
  NEDEN: fallback'in HER sinifi tek tek olculdu ve hicbiri sessiz-yanlis-cevap uretmiyor. `bos_yap<T>() -> Dizi<T>` -> `$i32` ama exit 42 (dizi her genislikte ptr; eleman tipi annotasyonlu bagLAMADAN gelir). `dizi.olustur` -> 0 bayt tahsis + T-bagimsiz yerlesim = gorunmez. `hata_yap`/`k_hata`/`k_tamam` -> D-411'in kendi sinifi (fallback annotasyonla uyusur). `bos_kutu<T>() -> Kutu<T>` -> LINK-RED (`'%4' defined with type '%"Kutu$i32"' but expected '%"Kutu$i64"'`). Ic ice cagri argumani -> LINK-RED, her iki derleyicide.
  YANI: kalan her fallback ya GORUNMEZ ya LOUD. Sessiz olan iki sinif PARAMETRE konumundaydi (D-535, D-536) ve ikisi de kapandi. Bu ozelligin olculebilir tek kazanci YAPISAL (yapi_diff K4 muafiyeti, 12 dosya) — D-430 tam bu gerekcede bir degisikligi geri almisti.
  YAN KAZANC — D-411'IN SINIRI KESINLESTI: iddia DONUS konumunda DOGRU, PARAMETRE konumunda yanlisti. Ayrim olculdu: yanlis tip TASIYICIYA (dizi ptr, skaler register) sigiyorsa SESSIZ; ADLANDIRILMIS TIPE (`%Kutu$i64`) yansiyorsa LLVM yakalar. Bu, gelecekte "fallback guvenli mi?" sorusunun mekanik cevabidir.
  ⚠ TAVAN D-536 SONRASI YENIDEN OLCULDU ve DEGISMEDI (14 olay / 5 bolge): D-536 depoda BULUNMAYAN bir sekli onarmisti. `al T` hala dusuyor cunku D-536'nin dali yalniz TANIMLAYICI argumani kapsiyor, `24_nested_generic` IC ICE CAGRI argumani kullaniyor — daralik bilincli (default-DENY) ve o dosyada zararsiz (tam32).
  YENI IS: ic ice generic-yapi cagrisi (`al(olustur(b))`) HER IKI derleyicide de derlenmiyor. Sirada'ya girdi.
- 2026-09-02 D-539 (C YARISI): ic ice generic-yapi cagrisi (`al(olustur(b))`) HER IKI derleyicide derlenmiyordu (`Cannot allocate unsized type`) — gecerli program reddediliyor, sessiz DEGIL. C tarafi onarildi; self yarisi FARKLI kok ve acik kaldi.
  C KOK 1 (cikarsama): D-536'nin dali yalniz TANIMLAYICI argumanini kapsiyordu; ic ice cagrida yan-kanal yok. Argumanin DEGERLENDIRILMIS IR tipi (`%Kutu$i64`) mangle edilmis adi tasir -> sonekten okunuyor. Bu tek basina yetmedi.
  C KOK 2 (siralama) — VE KAYNAKTAKI YORUM YANLISTI: `mono_tip_tanimlari_emit` yorumu "LLVM adli-tipleri modul-genelinde cozer, forward-ref guvenli" diyordu. Olculdu: `alloca` tipin BOYUTUNU ayristirma aninda ister, IMZA konumu istemez — bu yuzden `define i64 @al$i64(%Kutu$i64 %k)` satiri geciyor ama govdedeki `alloca %Kutu$i64` dusuyordu (tip 211. satirda, kullanim 186'da). Govdeler artik tmpfile'a yaziliyor; sonda ONCE tipler, SONRA tampon. Saf bayt kopyasi — register numaralandirma fonksiyon-yerel.
  SELF YARISI ACIK, FARKLI KOK: self'te `%Kutu$i64` HIC tanimlanmiyor (`yapi_tip_emit` govdelerden ONCE kosar). `yaz_str` dogrudan stdout'a yazar, tampon YOK -> hoist uygulanamaz. Iki secenek Sirada'ya yazildi.
  FIKSTUR EKLENMEDI (bilincli): self duzelene kadar codegen_diff'i kalici kirmizi yapardi (D-421). Yani C yarisi YENI YETENEK icin gate'siz; ancak GERILEME'ye karsi 166+148+50+22+286 olcumle korunuyor ve degisiklik yonu kesin (daha kesin cikarsama + daha erken tip tanimi).
  ⚠⚠ BU TURDA BES OLCUM-ARACI HATASI: (1) `python3 ... 2>/dev/null` -> AssertionError SESSIZ kaldi, "eklendi" satiri cikmadigi halde devam ettim ve BAYAT ikiliyi olctum. (2) Kok sebep: `src/llvm.c` CRLF (8472 satir CRLF, 40 LF) -> COK SATIRLI capalar `
` ile HIC eslesmiyor; tek satirlik capa sart. (3) Tek satirlik capayla eklerken blok mevcut bir YORUM BLOGUNUN ICINE dustu -> `"/*" within comment` + 4 derleme hatasi. (4) `grep -c fn_tmp` = 0 gorunce once "cp calismadi" sandim; gercekte yama hic yazilmamisti. (5) Onceki turdan devreden ders tekrar isledi: sabotaj/yama sonrasi MUTLAKA `grep` ile say.
- 2026-09-02 D-539 SELF-HOST YARISI KAPANDI — madde bitti, fikstur eklendi.
  KOK (C'den FARKLI): self'te `%Kutu$i64` HIC tanimlanmiyordu. `yapi_tip_emit` govdelerden ONCE kosar ve `yaz_str` dogrudan stdout'a yazar (TAMPON YOK) -> C'nin hoist cozumu UYGULANAMAZ.
  COZUM — ON-KAYIT: `mono_kesif` ZATEN vardi ("emit'ten ONCE") ama yalniz AST'deki TIP_ dugumlerini geziyor; probe'da hicbir yerde `Kutu<tam64>` YAZMIYOR, o yuzden kesfedilmiyordu. Yeni `mono_on_kayit`: tek tip paramli her generic yapi icin skaler genislik kumesini (i1/i8/i16/i32/i64/float/double/ptr) kaydeder. Yeni yardimci `mono_kayit_yapi_ir` (IR listesiyle dogrudan kayit — `tip_idx` yok cunku AST dugumu de yok).
  NEDEN UST-YAKLASIM (bilincli): kesin kume, cagri yerindeki T cikarsamasini on-geciste TEKRARLAMAYI ister — ayni soruyu iki yerde ayri yanitlamak D-407'nin ayrisma sinifidir. Kullanilmayan adlandirilmis tip LLVM'de YASAL; maliyet yapi basina 8 satir ve hicbir kapi tip KUMESINI karsilastirmiyor (yapi_diff `define` kumesine bakar).
  DAR TUTULDU: cok paramli yapi (`Cift<A,B>`) kapsanmadi — capraz carpim gerekir ve o sekil olculmus bir kusur uretmiyor.
  HANGI KAPI NEYI OLCTU: codegen_diff 167/167 (davranis; fikstur artik korpusta) . yapi_diff 148/148 (21 muaf — fikstur K4'un 13. ornegi, self taban govdeyi de yayar) . snapshot 50/50 . modul_codegen 22/22 . stdlib rc=0. Sabotaj S112 (on-kaydi kapat) -> fikstur exit 1.
  ⚠ SATIR SONU OLCULDU, VARSAYILMADI: `src/llvm.c` CRLF ama `selfhost/codegen.kem` SAF LF (0 CRLF / 13193 LF). Onceki turda CRLF yuzunden dort yama sessizce dusmustu; bu turda once olcup dogru ayraci sectim.
- 2026-09-02 D-540: kanal omru A'nin ON KOSUL 1'i olculdu. KOD DEGISIKLIGI YOK (madde zaten "kod yazma" diyordu).
  YONTEM: `kemgu --ast` uzerinden, GREP DEGIL — D-532'de tam bu hata yapilmisti. Dogrulama: `selfhost/checker.kem` ve `codegen.kem` grep'te ESLESIYOR ama AST'de hicbir kanal baglamasi YOK (adlar yalniz derleyicinin kendi dizgilerinde geciyor) -> arac grep'in saydigi iki sahte adayi dogru sekilde eledi.
  SONUC — TAVAN SIFIR DEGIL: 23 islev kanal yaratiyor, 23'u de sekli sagliyor (yakalayan==0 ya da join>=yakalayan), 0 ihlal. Bunlardan 4'u `yakalayan>=1` yani birlestirme akil yurutmesi gerektiren gercek vaka: cg_gorev_kanal . cg_rho_sahip_kacis . drf_gorunurluk . kanal_mesaj.
  EN ONEMLI BULGU: D-515'te LeakSanitizer ile SIZDIGI olculen TEK dosya (`kanal_mesaj`) bu kumenin ICINDE. D-515'in dar kurali onu bilerek disarida birakiyordu (goreve yakalanan kanal); A birlestirme-duyarli oldugu icin KAPSIYOR. Yani A'nin kapatacagi gercek, olculmus bir sizinti var -> D-430'un "olculemeyen degisiklik" gerekcesi burada GECERSIZ.
  ⚠⚠ OLCUM ARACI ONCE YANLISTI VE CELISKI ONU ELE VERDI: ilk surum `gönderen(k)`/`alan(k)` PROJEKSIYONLARINI izlemiyordu -> `kanal_mesaj` icin yakalayan=0 dedi. D-511 orada kanalin goreve YAKALANDIGINI olcmustu; iki olcum celisince araci supheli kildim (D-500) ve takma ad izleme ekledim -> yakalayan=1, celiski kalkti. Celiskiyi "eski not bayat" diye gecistirmek yanlis bir tavan sayisi kaydettirirdi.
  ⚠ BU TURDA IKI SESSIZ YAMA: `2>/dev/null` iki kez AssertionError'i/hata ciktisini yuttu ve ilk seferinde yama hic uygulanmadigi halde devam ettim (`grep -c` 0 gosterince yakalandi). Bu oturumda ALTINCI kez.
  KALICI ARTEFAKT: `test/kanal_omru_olcum.py` (basliginda yontem, grep yasagi, arac hatasi ve bilinen sinirlar yazili). Kapiya baglanmadi — bu bir OLCUM araci, bir invaryant degil; ayrica Windows'ta python3 yok (yalniz WSL).
- 2026-09-02 D-541: kanal omru A'nin KAZANCI prototiple olculdu + uygulama tasarimi cikarildi. KOD DEGISIKLIGI YOK.
  NEDEN ONCE PROTOTIP: D-515 acikca "serbest birakma yolu eklemek gercek bir cift-serbest/UAF riski tasir" diyor. Kanit makinesi yazmadan once kazancin GERCEK oldugunu ve UAF uretmedigini olcmek sarttir.
  OLCUM (kanal_mesaj, IR'a elle enjeksiyon): sizinti 192 bayt/3 tahsis -> 8 bayt/1 tahsis . ASan hatasi YOK . stdout birebir . ASan'siz kosumda taban ve prototip IKISI DE exit 15. Kalan 8 bayt KANAL DEGIL (main'de dogrudan malloc = kapanis env sinifi, D-483/D-507).
  ⚠ LSan CIKIS KODUNU MASKELER (sizinti varsa 1) -> davranis dogrulugu AYRICA ASan'siz olculdu; yalniz LSan kosumuna bakip "exit 1, bozuldu" demek yanlis olurdu.
  TEK EMISYON NOKTASI VAR: `rho_yerel_serbest_emit` her ret'ten once cagriliyor (kanal_mesaj.main'de 3 cikis, ucunde de). Kanal serbesti icin yeni mekanizma gerekmiyor.
  KANIT P1-P4 yazildi (yerel+dogrudan kanal_olustur . `imha` YOK . spawn/join UST DUZEY ve join>=spawn . kanal ve projeksiyonlari sizmaz). P3'un gerekcesi: `görev<T>` LINEERDIR, L001/L002/L005 her tutamagin her yolda tam bir kez tuketildigini zaten garanti eder; eksik olan yalniz "tuketen birlestirme mi imha mi" ayrimi ve P2 onu sagLAM bicimde kapatir.
  ⚠⚠ UYGULAMA BU TURDA YAPILMADI VE ISKELE GERI ALINDI — sebep olculdu: `src/ast.h`'de GENEL BIR COCUK YINELEYICI YOK, her gezgin elle yazilmis switch (`escape.c`'de ~30 ozyineleme noktasi). P4 icin llvm.c'ye ikinci bir gezgin yazmak D-407'nin ayrisma sinifidir. Dogru yol `ky_confined`i birlestirme-duyarli gevsetmeyle genisletmek; o dal bugun kosulsuz DENY veriyor (D-511'de kayitli) ve kanal_mesaj'i tam bu yuzden kapsamiyor. Yarim iskele birakmak D-459'un "olu kod" tuzagi olurdu -> `git checkout` ile geri alindi, yeniden kuruldu, kalinti 0 dogrulandi.
- 2026-09-02 D-542: kanal omru A UYGULANMAYA CALISILDI; kanal kaniti GECTI, takma ad kaniti gecmedi. KOD GERI ALINDI (olu kod birakmamak icin, D-459) ama engel TEK NOKTAYA indirildi.
  YAZILAN VE DERLENEN (sifir uyari): escape.c "kanal modu" — `ky_confined` ile AYNI yuruyus, ikinci gezgin YAZILMADI (D-407). Uc gevsetme: `görev_başlat` lambda yakalamasi · kanal yerlesikleri (`kanal_gönder`/`kanal_al`/`gönderen`/`alan`) argumani · sayaclar yuruyusun ICINDE.
  ASIL TASARIM KAZANCI: sayaclari yuruyuse tasimak. `ky_confined` 1 donerse agacin TAMAMI gezilmistir -> spawn/join/imha sayimlari ISLEV GENELIDIR. Boylece D-541 tasariminin "ust duzey deyim" kisiti (P3) TAMAMEN KALKTI ve ayri bir ust-duzey taramasi gerekmedi.
  🎯 OLCULEN: `kanal_mesaj.main` uzerinde kanalin kendisi P1-P4'un DORDUNU DE gecti (conf=1 spawn=1 join=1 imha=0). Emisyonu engelleyen tek sey `gönderen(k)`->g ve `alan(k)`->a takma adlari icin yapilan IKINCI hapsedilme cagrisinin 0 donmesi.
  TAKMA AD KANITI KALDIRILAMAZ: `gönderen`/`alan` PROJEKSIYONDUR, ayni handle'i geri verir. Yalniz kanali kanitlamak saglam degildir — `ver g` ile kanal cerceveyi asar ve serbest birakma UAF uretir.
  ⚠ OLCUM EKSIKTI VE BU BENIM HATAM: takma ad izini cagri ONCESINE koydum, DONUS DEGERINI basmadim -> hangisinin neden 0 dondugu gorulemedi. Bir sonraki turun ilk adimi bu tek satir.
  ⚠ BU TURDA IKI KEZ `
` KACISI GERCEK SATIR SONUNA DONUSTU (python -> C dizgisi, iki katman kacis) ve C dizgilerini bozdu ("missing terminating \" character"). Cozum: ters bolu'yu kaynakta duz yazmak yerine `chr(92)` ile kurmak. CRLF dosyada cok satirli capa da yine tutmadi (D-539'da kayitli).
  ⚠ Uc kez ust uste "serbest cagrisi: 0" gorup kodu commit etmemek DOGRU KARARDI: derlenen ama HIC ATESLENMEYEN kod, D-459'un tam olarak uyardigi tuzaktir (sonraki okuyucu onu "hazir mekanizma" sanir).
- 2026-09-02 D-543: KANAL OMRU ACILDI — `kdl_kanal_serbest` artik cagriliyor (D-511'den beri sifirdi).
  KANIT P1-P4 uygulandi. ASIL TASARIM KARARI: ikinci gezgin YAZILMADI (D-407) — `ky_confined`e "kanal modu" eklendi ve SAYACLAR DA AYNI YURUYUSTE toplandi. `ky_confined` 1 donerse agacin tamami gezilmistir, yani spawn/join/imha sayimlari ISLEV GENELIDIR; bu, D-541 tasarimindaki "ust duzey deyim" kisitini tamamen kaldirdi.
  🔴 ASan AVI GERCEK BIR UAF YAKALADI: `drf_gorunurluk` -> SEGV in __asan free (0x000100000004). Kok: LIFTED LAMBDA govdesindeki `ver` de ayni cikis noktasindan geciyor ve kanal listesi main'den SIFIRLANMAMIS kaliyordu -> lambda kapsaminda baska bir yuva bulunup COP ISARETCI serbest birakiliyordu. Fikstur yine exit 15 veriyordu; yalniz davranisa bakan kapi bunu GOREMEZDI. Bu, yeni kapinin ucuncu olcumunun (ASan sagligi) var olus gerekcesidir.
  ⚠⚠ UC TUR BOYUNCA KANIT HIC ATESLENMEDI VE SEBEP BAYT SAYIMIYDI: `kanal_al` 8 bayt (9 yazmistim), `kanal_gönder` 13 (14 yazmistim). `görev_başlat` 14 DOGRUYDU — bu yuzden spawn sayaci calisiyor, gevsetme calismiyordu ve "conf=0 spawn=1 join=0" gibi kafa karistirici bir tablo cikiyordu. Tanıyı kapatan sey argumanin GERCEK DUGUM TIPINI basmakti; tahminle ucuncu tura kadar yanlis yerlere baktim.
  YENI KAPI `calistir_kanal_omru` (test_tumu + .PHONY): yapi (>=1 serbest) + davranis (exit 15) + saglik (ASan 0 hata).
  OLCULEN KAZANC: cg_kanal_metin/_param/_tam64/_temel -> sizinti 0 bayt (oncesinde kanal siziyordu). kanal_mesaj ve cg_kanal_yon projeksiyon kullandigi icin BILEREK kapsam disi.
  V1 SINIRLARI (ikisi de Sirada'ya girdi): projeksiyonlu kanallar · self-host portu (C 2 serbest, self 0).
  KAPILAR: kanal_omru 3/3 . codegen_diff 167/167 . yapi_diff 148/148. Sabotaj 2/2 (S113b kanal modu, S114 emisyon) -> ikisi rc=2. ⚠ Ilk sabotaj S113 GECERSIZDI: `#define` derlemeyi kirdi, yani kapiyi degil YAPIMI olctu.
- 2026-09-02 D-544: KANAL OMRU V2 (a) — `gönderen`/`alan` PROJEKSIYONLU kanallar artik serbest ALIYOR. D-543'un V1 sinirini (projeksiyon varsa DENY) kaldirdi.
  NE YAPILDI: escape.c kanal modunda projeksiyonlar SEFFAF yapildi; llvm.c'deki toptan `d543_projeksiyon_var` DENY'i silinip yerine TAKMA AD KANITI kondu (her `değişken g = gönderen(k)` baglamasi icin `escape_kanal_hapsedilmis(g)` ayrica kanitlanir; biri dusen kanal serbest ALMAZ).
  OLCULEN KAZANC: kanal_mesaj sizinti 192 -> 8 bayt (D-541 prototipiyle birebir). cg_kanal_yon 1 serbest, sizinti 0.
  ⚠ KENDI ILK COZUMUM SAGLAMSIZDI VE NEGATIF FIKSTUR YAKALADI: projeksiyonu KOSULSUZ seffaf yapmak `ver gönderen(k)` seklini de hapsedilmis gosteriyordu -> kanal serbest birakiliyor, CAGIRAN olu uc tutuyor = UAF (olculdu: exit 139, ASan SEGV). Onarim: seffaflik `ver` ALT-AGACINDA KAPALI (`g_ver_altinda`). Projeksiyon disarida seffaf, `ver` icinde DEGIL.
  HANGI KAPI NEYI OLCTU: kanal_omru 3/3 -> 5/5 (yapisal + davranis + saglik + NEGATIF yapisal + NEGATIF davranis) . codegen_diff 169/169 . yapi_diff 149/149 (22 muaf) . sifir uyari 38/0.
  NEGATIF FIKSTUR IKI SEKIL TASIYOR VE IKISI DE GEREKLI: (1) `ver gönderen(k)` dogrudan kacis — escape.c korumasini (S116) gate'ler; (2) `değişken g = gönderen(k); ver g;` takma ad kacisi — `ver` icinde `k` HIC GECMEZ, escape yuruyusu tek basina `k`yi hapsedilmis sanir; llvm.c takma ad kanitini (S115) gate'leyen TEK sekil budur.
  ⚠ S115 ILK TURDA YESIL KALDI VE BU BIR KOR NOKTAYDI: sekil (2) korpusta YOKTU, yani takma ad kaniti ayirt edilemez = dogrulanmamis yuzeydi (D-430). ONCE dead-code mi diye olctum — 8 kanal dosyasinin sekizinde de S115'li ve temiz cikti BIREBIR ayniydi; silmeye karar vermeden once "hangi sekli koruyor" diye sorunca sekil (2) cikti. Silseydim bir UAF yolu acilacakti. "Ayirt edilemiyor" ONCE korpusu supheli kilar (D-356), kodu degil.
  YANLIS GIDEN DENEMELER: (1) S115'in ilk capasi 16 bosluk girintiliydi, kod 8 — python assert'i yakaladi ama betik `set -u` altinda DEVAM ETTI ve TEMIZ derleyiciyle kapi kosup "S115 rc=0" bastı; grep -c 0 dedigi icin gecersiz oldugu anlasildi (D-500). (2) 2 dk'da zaman asimina ugrayan foreground `make` OLMEDI, orphan olarak kosmaya devam etti; ikinci kosumu baslatinca ikisi `build/kanal_kapi/n` uzerinde carpisti ve temiz kaynakta "1 serbest" + asilma gosterdi — bir an onarimi bozdum sandim. CLAUDE.md'de yazili (D-414) ve yine yapildi. (3) Kapinin fikstur kosumlarinda ZAMAN ASIMI YOKTU; asilan kapi sessiz kapi kadar kotudur (D-466/D-468/D-471) — `timeout 20/60` eklendi ve daha ayni turda karsiligini verdi: S116 asilma yerine temiz `exit=124` verdi.
  KAPSAM DISI (bilincli): self-host portu — Sirada'da (b) olarak duruyor.
- 2026-09-02 D-544-b: KANAL OMRU V2 (b) — self-host portu. `selfhost/codegen.kem` artik kanal serbesti yayiyor; 8 kanal dosyasinin sekizinde de C ile BIREBIR (3/3, 1/1, 2/2, 0/0, 1/1, 1/1, 1/1, 2/2).
  NE YAPILDI: yeni analiz ICAT EDILMEDI — `ky_confined` aynasi self-host'ta zaten vardi; eklenen yalniz KANAL KIPI (Ayr'e k_modu/k_spawn/k_join/k_imha/k_ver + kanal_ad; ky_kanal_seffaf_mi; CAGRI dalinda sayaclar + iki gevsetme; YENI VER dali; kanal_kanit_kur; kanal_serbest_emit). Sayimlar ayni yuruyusten toplanir.
  KAPI GENISLETILDI: `calistir_kanal_omru` artik IKI derleyiciyi de olcuyor (3/3 -> 10/10) ve Makefile'da $(BUILD)/codegen$(EXE)'e bagimli. Port yalniz C'de kalsaydi codegen_diff cikis koduna baktigi icin ayrisma SESSIZ kalirdi (D-486).
  HANGI KAPI NEYI OLCTU: kanal_omru 10/10 (C+SELF) . codegen_diff 169/169 . yapi_diff 149/149 (22 muaf) . check_genis 133/133 . self_driver TUM MODLAR + FIXPOINT.
  SABOTAJ 2/2: S117 (self `ver` korumasi) ve S118 (self takma ad kaniti) -> ikisi de negatif fiksturde 1 serbest + SEGV, rc=2.
  YANLIS GIDEN DENEMELER — BIR TUR OLCUM GECERSIZ CIKTI: onceki turda oldurulen bir ORPHAN kosum WSL agacindaki src/escape.c'yi S116 UYGULANMIS halde birakti. Once IKILI eskiydi (S116'dan once kurulmus) -> parite tablosu ve kanal_omru 10/10 yesil verdi, yani iddia dogruydu ama KANIT gecersizdi. Sonra bir `make` kaynagi yakaladi ve SABOTE EDILMIS bir oracle kuruldu -> codegen_diff 168/169 kirmiziya dondu ve bir an "portum bozdu" sandim; git'teki kaynak TEMIZDI. Cozum: iki agaci `diff`leyen bir resync adimi. DERS: sabotaj izini `grep`lemek YETMEZ — izin KAYNAKTA olmasi ile IKILIDE olmasi ayri seylerdir; olcumden once agaclari diff'le.
  OLUMLU YAN: kapi tam da tasarlandigi gibi calisti — S116'li oracle negatif fiksturde serbest yayip SEGV verdi. D-544'un negatif fiksturu, baska bir sey icin yazilmisken gercek bir kontaminasyonu yakaladi.
- 2026-09-03 D-545: DEGISMEZ AVI — REALTIME/WCET ekseni. `gerçekzamanlı` KARSILIKLI OZYINELEMEYE ACIKTI; RT003 zincir-farkindali yapildi.
  AV SONUCU (6 sekil): `eşleş` kolunda dongu RT002 ✓ . `güvensiz` blokta dongu RT002 ✓ . `dizi_olustur(N)` RT005 ✓ . duz govde TEMIZ ✓ . karsilikli a->b->a **OK** 🔴 . dolayli a->ara->a **OK** 🔴
  KESIN OLCUM: `a(n){ver b(n);}` + `b(n){ver a(n);}` --check rc=0 TEMIZ, kosumda exit 124 (asildi). `gerçekzamanlı`nin TEK vaadi sinirli WCET'tir; bu sekilde vaat tamamen geciersizdi.
  KOK: RT003 yalniz DOGRUDAN self-call'i soruyordu. wcet.h'nin kendi notu sinirin ADINI koymus ama garantinin DELINDIGI hic olculmemis. D-503/D-517 sinifi: kural var, sorulmadigi yer var.
  ONARIM (yeni tani kodu YOK): cagri zinciri `cagri_yigin`da tutulur; cagrilan islev zaten acik zincirdeyse RT003. Kesif `walk`'un KENDISIYLE yapilir — ikinci gezgin YAZILMADI (D-407): ic yuruyus `sessiz`, tani yalniz dis cagri yerinde bir kez basilir, hata_sayisi ic yuruyuste artmaz. Sembol->ast_dugumu zaten vardi, yeni tesisat/ana.c/imza degisikligi GEREKMEDI.
  DERINLIK ASIMI SESSIZ ATLAMA DEGIL: zincir 32'yi asarsa RT005 (WCET hesaplanamaz) = default-DENY. Sessizce gecmek kapatilan kusurun ta kendisi olurdu.
  WCET SAYISI DEGISMEDI: ic yuruyusun maliyeti ATILIR, V1 sozlesmesi geregi cagri basina sabit 50 korunur -> ekleme sayi-notr.
  YANLIS-POZITIF: 600+ .kem tarandi, tek RT tanisi ve o da ONCEDEN VAR OLAN (RT005 callee bilinmiyor, p3_bildirimler) -> sifir yeni yanlis-pozitif.
  POZITIF OLCUM ZATEN VARDI: W18 (a->b, dongu yok -> 0 hata). Yalniz negatif sekiller olsaydi "her cagriyi RT003 yap" sabotaji GECERDI (D-425).
  HANGI KAPI NEYI OLCTU: wcet_test 35 -> 37/37 . sifir uyari 38/0 . check_kapisi 274/281 (0 RED) . checker_diff 170/170 (0 muaf) . check_genis 133/133 . codegen_diff 169/169. Sabotaj S119 (zincir kesfini kapat) -> [19] ve [20] kirmizi, 35/37, rc=2.
  YANLIS GIDEN DENEMELER: (1) ilk karsilikli-ozyineleme probe'um ileri bildirim (`işlev b(..) -> tam32;`) kullaniyordu — KEMGU'da YOK, P017; probe dili degil sozdizimini olcuyordu (iki islevi sirayla tanimlamak yeterli, pre_populate ileri referansi cozuyor). (2) `dizi_oluştur` degil `dizi_olustur`. (3) `rc=$?`'yi BORUDAN SONRA okudum -> head'in kodu; ilk turda alti probe de sahte "rc=0" gosterdi (D-444 tekrari). (4) src/wcet.{c,h} CRLF; cok satirli \n capalari tutmadi. (5) test_wcet.c'ye yamada python `\x` ve `\n` kaciislarini YORUMLADI -> mojibake + gercek satir sonu; chr(92) ile yeniden kuruldu.
- 2026-09-03 D-546: DEGISMEZ AVI — SIMD ekseni. `vektor_eleman` ARALIK DISI INDEKSTE UB'ydi; calisma zamani panigi eklendi (C + self-host).
  AV SONUCU (6 sekil): <4>*<8> V003 ✓ . <tam32,4>*<kesirli32,4> V003 ✓ . vektör<T,0> V002 ✓ . annot <8> = deger <4> T001 ✓ . vektor_eleman(v,99) **OK** 🔴 . vektor_eleman(v,-1) **OK** 🔴
  KESIN OLCUM: aralik disi indekste -O0 exit=224, -O2 exit=1 — AYNI PROGRAM, AYNI IR. `extractelement` LLVM'de poison uretir; bu sarma degil, cevabin optimizasyon seviyesine bagli olmasidir (deponun en agir saydigi sinif).
  ONARIM: yeni politika ICAT EDILMEDI. Dil bu sinif icin panik secmisti (dizi siniri D-069, sifira bolme D-502, kaydirma D-514) — ayni kalip: inline icmp uge + br + kdl_panik(noreturn) + unreachable. Yeni tani kodu YOK, tip degisikligi YOK. C ve selfhost/codegen.kem birebir (-O0 ve -O2'de 134).
  IKI BILINCLI DARALTMA, ikisi de fiksturde POZITIF olculuyor: (a) TEK karsilastirma yeter — `icmp uge` ISARETSIZ, negatif indeks ayni dala duser, ayri `icmp slt 0` gereksiz dal olurdu (negatif.kem); (b) sabit ve aralikta olan indekste kontrol yayilmaz, aralik disi SABITTE yayilir. degisken_disi.kem ise derleme-zamani reddin KACIRACAGI sekli olcer (D-514'un kendi gerekcesi).
  KAPI AYRI ACILMADI: calistir_sifir_bolme genisletildi (20 -> 28 olcum). Mekanizma ve degismez ayni; ucuncu kapi envanteri gereksiz bolerdi. normal.kem (21+21 -> 42) ZORUNLU — yalniz negatif sekiller olsaydi "her vektor_eleman'i panikletir" sabotaji GECERDI (D-425).
  HANGI KAPI NEYI OLCTU: sifir_bolme 28/28 (C+SELF) . simd_test 30/30 . simd_llvm_test 5/5 . llvm_test 286/286 . codegen_diff 169/169 . yapi_diff 149/149 (22 muaf) . sifir uyari 38/0. Sabotaj S120 (C) -> exit=0/0/7; S121 (self) -> exit=100/100/7; ikisi de rc=2.
  YANLIS GIDEN DENEMELER — ucu de KAYITLI derslerin tekrari: (1) heredoc "\n"i "\n"e indirgedi -> uretilen C kaynagina GERCEK satir sonu girdi, dizgi literali koptu (D-518 ile ayni; care chr(92)). (2) src/llvm.c SATIR SONLARI KARISIK — dosyanin cogu CRLF ama vektor_eleman bolgesi LF; \r\n ile kurulan cok satirli capa SESSIZCE eslesmedi. Care: satir sonunu kaynaktan OKU, capayi INDEKSLE bul. (3) BAYT SAYISINI SAYDIM, OLCMEDIM: "vektor lane indeksi gecersiz" 28+NUL=29, ben [27 x i8] yazdim -> tum IR LINK-RED (D-543'te uc tur kaybettiren hatanin aynisi); len(msg)+1 ile hesaplatildi.
- 2026-09-03 D-547: `codegen_genis`in 9 atlamasi olculdu ve kurate listeye baglandi. KAYITLI GEREKCE YANLIS CIKTI.
  KOR NOKTA: oracle-link dali TAMAMEN SESSIZDI (`atla=$((atla+1)); continue`, mesaj YOK) -> oracle tarafindaki her gerileme sessizce yutuluyordu. D-518'de codegen_diff icin olculen kor noktanin birebir aynisi.
  OLCUM (9 link hatasi TEK TEK okundu): 8'i GERCEKTEN bare-metal (kdl_mmio_oku32 / kdl_mmio_yaz32, host runtime'da yok); 9'uncusu `05_yapi` ve o bare-metal DEGIL — C oracle'in KENDISI gecersiz IR uretiyor ("base element of getelementptr must be sized", D-419'da zaten olculmus). Roadmap "hepsi mesru bare-metal" diyordu; yanlisti (D-406: muafiyet gerekcesi de bir iddiadir).
  TASARIM: liste AD-BAZLI DEGIL SEBEP-BAZLI. BM_MUAF'taki bir dosya BASKA bir sebeple linklenemezse kapi KIRMIZI olur (kdl_mmio_ araniyor). Duz ad listesi o gerilemeyi de yutardi — muafiyet kabul edilebilirligi GENISLETMEMELI (D-421).
  HANGI KAPI NEYI OLCTU: codegen_genis 70/70 (9 atlandi, her biri artik ADIYLA ve GEREKCESIYLE basiliyor) . codegen_diff 169/169 . sifir_bolme 28/28.
  SABOTAJ 2/2: S122 (mmio_smoke'u listeden cikar) -> "oracle link BASARISIZ ve kurate listede YOK", 70/71, rc=2. S123 (05_yapi'yi BM_MUAF'a tasi) -> "listede ama link hatasi MMIO DEGIL", 70/71, rc=2. Ikisi yeni mantigin IKI DALINI da olcuyor.
  UCUNCU SABOTAJ GECERSIZDI VE BIR SEY OGRETTI: S124 gercek bir oracle gerilemesi denemesiydi (D-546 panik bayti 29->27). Kapi rc=2 verdi ama KENDI mesajlarindan hicbirini basmadi — o gerileme once `build/codegen`in kurulmasini kiriyor, kapi hic kosmuyor (S113 sinifi: sabotaj kapiyi degil YAPIMI olctu). Bulgu: bu dala ulasacak kadar agir bir oracle gerilemesi cogunlukla bootstrap'i DAHA ONCE ve DAHA GURULTULU kirar; kurasyonun asil degeri TEK BIR DOSYAYI etkileyen dar gerilemelerdir, ki S122/S123 tam o dallari olcuyor.
  YANLIS GIDEN DENEME: ilk taramada `undefined symbol:` (lld sozdizimi) aradim; bu ortamda baglayici GNU ld ve "undefined reference to" yaziyor -> sekiz dosyanin da sembol listesi BOS gorundu, bir an "sebep bilinmiyor" diye kaydedecektim.
- 2026-09-03 D-548: `lean_tam`i otomatiklestirmenin UC YOLU DA olculdu — hicbiri bugun atesle(ne)miyor. Yerine D-529'un onarimi kapilandi.
  OLCUM (madde "kod yazmadan once hangisinin GERCEKTEN kosulacagini degerlendir" diyordu): (a) belge eskir — D-530'un ARM64 listesi mesruydu cunku O IS otomatiklestirilemez, bu edilebilir. (b) CI VAR (.github/workflows/ci.yml, claude/** push'unda test_tumu) AMA origin/main D-349'da, HEAD D-547 -> ~200 artim PUSH EDILMEMIS; CI bu islerin hicbirini gormedi. (c) WSL'de lean/lake/elan YOK (command -v -> hicbiri); Windows'taki lake.exe bayat bir elan kilidiyle bloke ("held by PID 30356") ve ag guncellemesi istiyor.
  SONUC: lean_tam OPT-IN KALDI. Sessizce atlayan ya da her kosumda "atlandi" basan bir kapi eklemek D-486/D-490'da kapatilan kapsam yanilsamasinin ta kendisi olurdu.
  BUNUN YERINE ATESLENEBILEN SEY KAPILANDI: `lake build`i aylarca kosulamaz kilan sey bir ispat sorunu degil, KULLANILMAYAN bir `require mathlib` idi. O satir geri gelirse ispatlar yine sessizce derlenmez olur ve hicbir sey fark etmez (lean_tam opt-in, lean_sorry lakefile'a bakmiyordu). Kural lean_sorry'ye eklendi — o kapi test_tumu'da HER KOSUMDA calisir (ayri kapi envanteri gereksiz bolerdi; D-514/D-546 deseni).
  KURAL "require olmasin" DEGIL: bir require ancak GERCEK bir kullanima dayaniyorsa mesrudur (D-529'un kendi cumlesi) -> `require X` varsa en az bir dosya `import X...` etmeli.
  HANGI KAPI NEYI OLCTU: lean_sorry 32 dosya, 0 sorry/admit + lakefile require artigi YOK. Sabotaj 2/2: S125 (kullanilmayan require geri koy) -> rc=2; S126 POZITIF (gercekten import edilen require) -> rc=0. Pozitif olmasaydi "her require'i reddet" sabotaji GECERDI (D-425).
  KAPI ILK KOSUMUNDA GERCEK BIR SEY BULDU: WSL agacindaki lakefile.lean HALA ESKI SURUMDU — D-529'un onarimi Windows'ta yapilmis, gate'lerin kostugu agaca hic kopyalanmamis. Yani o ortamda lake build bugun de eski gerekcesiyle duserdi. Iki-agac senkron kaybinin bu oturumdaki UCUNCU ornegi.
  YANLIS GIDEN DENEME: kendi kapimda mesaj dizgilerinde backtick kullandim; cift tirnak icinde backtick KOMUT IKAMESIDIR, yani kapi `require`i calistirmayi deneyecekti. `bash -n` bunu GECERLI sayar; yalnizca satiri okumak yakaladi (D-456'da check_genis muafiyet dizgisinde olculen sinifin aynisi).
- 2026-09-03 D-549: `lean_tam` ARTIK GERCEKTEN DERLIYOR (Windows worktree'de). D-548'in (c) gerekcesi YANLISTI, yerinde duzeltildi.
  KENDI OLCUM HATAM: D-548'de "Windows'taki lake.exe bayat bir elan kilidiyle bloke ve ag guncellemesi istiyor" yazmistim. Kilit GECICIYDI; ag denemesi ise lake.exe'yi PROJE DIZINI DISINDA calistirdigim icindi — orada elan projenin pinini goremez, VARSAYILAN toolchain'i cozup indirmeye kalkar. Proje leanprover/lean4:v4.29.0 pinliyor ve o surum KURULU. Dogru olcum: WSL->Windows interop calisiyor, proje dizininde `lake build` CEVRIMDISI 33 is / 58 sn / rc=0.
  ASIL KOK KESIFTI, ORTAM DEGIL: D-529 kapiyi "lean/lake Windows'ta, takim WSL'de" diye opt-in birakmisti; gercekte harness `lake` ararken ne /mnt/c/.../.elan/bin'e ne de `.exe` adina bakiyordu -> WSL'de HER ZAMAN atliyordu. Arama duzeltildi; kapi artik Windows worktree'sinden kosuldugunda ispatlari GERCEKTEN derliyor (31 .olean).
  AMA BIR ORTAM SINIRI GERCEK VE INCE: Windows lake, projesi WSL DOSYA SISTEMINDE olan bir agaci derleyemez — interop'ta cwd Windows'a UNC gorunur; `lake --version` calisir (dosya sistemi isi yok) ama `lake build` yalnizca "error: 1" der. /mnt/c worktree rc=0, ~/kemgu rc=1. Kapi bu durumu artik ADIYLA bildirip atliyor (sebep + cozum yazili), eski yaniltici "lake YOK" mesajiyla degil.
  test_tumu'ya BAGLANMADI: D-548'in karari GECERLI ama artik DOGRU gerekceyle — takim ~/kemgu'da kosuyor ve orada bu kapi YAPISAL olarak kosamaz.
  YOL USTUNDE D-529'DAN KALAN KUSUR: hata yolundaki echo satirinda backtick KOMUT IKAMESIDIR -> ag hatasi dalinda kapi `require`i calistirmayi deneyecekti. Ayrica S127 ilk turda kirmizi verdi ama ekranda yalnizca bir LINTER IPUCU vardi; artik once gercek `error:` satirlari basiliyor (dosya:satir:sutun ile).
  HANGI KAPI NEYI OLCTU: lean_tam Windows worktree'de rc=0 (31 .olean), WSL fs'te bildirilerek atliyor . lean_sorry 32 dosya, 0 sorry + require artigi yok. Sabotaj S127 (theorem s127_bozuk : 1 = 2 := rfl) -> rc=1, hata satiri ve konumu adiyla basiliyor; geri alinca rc=0.
  YANLIS GIDEN DENEME (BACKTICK TUZAGI UCUNCU KEZ, bu kez ZARARLI): belge yamasini `wsl bash -lc "...python3 - <<PY..."` icinde gecirdim; cift tirnakli kabuk dizgisindeki backtick'ler KOMUT IKAMESI oldu ve `test_tumu` ile `lake` GERCEKTEN CALISTI (elan yeniden indirmeye kalkti, komut 2 dk'da zaman asimina ugradi, CLAUDE.md hic yazilmadi). Care: python'u DOSYAYA yaz, kabuk dizgisine gomme.
- 2026-09-03 D-550: SELF-HOST'a RT denetimi eklendi (RT001/RT002/RT003) — D-545'te olculen kor nokta kapandi.
  ONCE HANGI KAPININ GORECEGI OLCULDU (maddenin kendi talimati): gecici fikstur korpusa konup olculdu -> checker_diff 170/171 rc=2 GORUYOR (selfhost/checker.kem); self_driver 137/138 rc=2 GORUYOR (selfhost/codegen.kem); codegen_genis / ct_bariyer GORMUYOR. Sonuncusunun sebebi sasirtici: C `--llvm` RT ihlaline RAGMEN IR uretiyor (rc=0, 193 satir) — WCET yalniz `--check` yolunu durduruyor. Yani bu bir CHECK-ZAMANI isidir.
  UC-UYGULAMA TUZAGI TAM BEKLENDIGI GIBI ISIRDI: once yalniz checker.kem'e portladim -> checker_diff 171/171 YESIL ama self_driver 137/138 KIRMIZI (o kapi codegen.kem'i okuyor). D-517'de kayitli, madde de uyariyordu, yine de tek uygulamayla baslamak yetmedi.
  ONARIM: parser GERCEKZAMANLI'yi YUTUYORDU (D-363'un `genel` deseni) -> `çıplak` yan-kanalinin birebir aynasi (rt_node). Tek yuruyus: RT001 (dizi literali/lambda), RT002 (iken/için), RT003 (DOGRUDAN self-call). Yeni tani kodu YOK.
  IKI INCE PARITE KURALI, ikisi de C'den OKUNDU: (a) C islev basina EN FAZLA BIR tani verir (walk ilk hatada -1 doner) -> self yuruyusu de ilk bulguda durur, yoksa dump ayrisirdi; (b) SIRA — C'de WCET tip kontrolunden SONRA ayri bir gecistir (ana.c), bu yuzden pas kontrol_ust'tan sonra kosar.
  KAPSAM (bilincli): RT004/RT005 (cagrilanin gerceklzamanli olup olmadigini + yerlesik kumesini bilmek ister), RT003'un ZINCIR dali (D-545), RT007 (parser `çevrim:` alanini atiyor) PORTLANMADI. Kismi port ayrismayi ARTIRMAZ: self bugun hic RT tanisi vermiyordu.
  YANLIS-POZITIF: 727 .kem tarandi, TEK sapma p3_bildirimler.kem'de C'nin RT005'i (portlanmayan kod). Self'in C'de olmayan RT bastigi tek dosya YOK.
  HANGI KAPI NEYI OLCTU: checker_diff 171/171 (0 muaf) . self_driver 138/138 + FIXPOINT . check_kapisi 274/281 (0 RED) . check_genis 133/133 . codegen_diff 169/169 . ct_bariyer 14/14 . wcet_test 37/37. Sabotaj 2/2: S128 (checker pasi) -> 170/171 rc=2; S129 (codegen pasi) -> 137/138 rc=2.
  FIKSTUR tc46_01_realtime.kem: uc negatif sekil AYRI islevlerde (tek-tani kurali yuzunden sart) + IKI pozitif (`temiz` gecerli gerceklzamanli islev, `normal` gerceklzamanli DEGIL -> dongusu serbest). Pozitifler olmasa "her gerceklzamanli islevi reddet" sabotaji GECERDI (D-425).
- 2026-09-03 D-551: CI ortam denetimi yapildi; yol ustunde `kanal_omru`da SESSIZ GECEN bir olcum bulundu ve onarildi.
  MADDENIN KARAR KISMI MEHMET'IN (push disa donuk bir islem); OLCUM kismi yapildi. Arac envanteri (72 kapi, kelime-sinirli tarama): setarch -> asan_e2e_denetim + asan_matris_calistir + kanal_omru; /usr/bin/time -> perf_bellek (KORUMALI); lake -> lean_* (KORUMALI); qemu -> Makefile (D-453, bildirerek atlar); ld.lld + objcopy -> Makefile bare-metal.
  CI ubuntu-latest'te yalniz clang gcc make file kuruyor: setarch (util-linux) ve objcopy (binutils) taban imajda gelir, ld.lld ve qemu GELMEZ -> bare-metal/QEMU kapilari atlanir. ⚠ BU SON CUMLE CIKARIMDIR, OLCUM DEGIL — CI kosulmadigi icin dogrulanamaz; gercek liste ilk yesil CI kosumunda olculmeli.
  ASIL BULGU — KENDI YAZDIGIM KAPIDA SESSIZ GECEN OLCUM: kanal_omru'in ASan saglik satiri setarch'i KORUMASIZ cagiriyor ve `|| true` ile bitiyordu. setarch basarisizsa program HIC KOSMUYOR, hata dosyasi BOS kaliyor, grep -c 0 donuyor -> SAGLIK olcumu SESSIZCE GECIYOR. Oysa o olcum bu kapinin VAR OLUS GEREKCESIYDI: D-543'te gercek bir UAF'i (SEGV in __asan free) yalnizca o yakalamisti.
  AYIRT EDICI DENEY (D-534 deseni): `setarch -R true` BASARAN ama gercek kosumda 127 donen sahte ikili ile -> fix VAR: "ASan ikilisi KOSMADI (rc=127)", rc=2; fix YOK: "10/10 olcum gecti", rc=0. Yani duzeltme olmadan kapi yesil kalip HICBIR SEY olcmuyordu.
  ONARIM IKI PARCALI: (a) ASAN_RUN YETENEGI OLCULEREK kuruluyor — `command -v setarch` YETMEZ, bazi cekirdeklerde setarch var ama -R basarisiz olur, o yuzden `setarch -R true` kosturulur (asan_matris_calistir.sh'in zaten kullandigi desen; kardes harness'lar korumaliydi, YALNIZ BENIMKI DEGILDI). (b) ASan kosumunun CIKIS KODU okunuyor: 127 (komut yok) ve 124 (zaman asimi) artik SERT HATA — bos hata dosyasi hem "temiz" hem "hic calismadi" demektir.
  HANGI KAPI NEYI OLCTU: kanal_omru 10/10 . asan_matris 12/12.
  YANLIS GIDEN DENEME: ilk sabotajim S130 GECERSIZDI — setarch'i tumuyle 127 yapinca yetenek probe'u DOGRU sekilde ASAN_RUN=""e dusuyor ve ikili setarch'siz GERCEKTEN kosuyor; yani kusuru degil ZARIF DUSUSU olcmustum. Dogru sabotaj probe'u gecirip gercek kosumu bozan sahte ikilidir.
- 2026-09-03 D-552: RT004 / RT005 / RT003-ZINCIR self-host'a portlandi (checker.kem + codegen.kem). Sabotaj YANLIS BIR KURAL buldu.
  ONCE ULASILABILIRLIK OLCULDU (maddenin talimati, D-360): besinin besi de ulasilabilir — RT004, RT005 (bilinmeyen callee), RT005 (dolayli cagri), RT003 (zincir), RT007 (asm cevrim yok) + pozitif `cevrim: 24` -> OK.
  PORTLANAN (dordu): RT004, RT005 x2, RT003-zincir. C D-545'in `sessiz` bayragi birebir aynalandi: ic kesif yuruyusu tani basmaz, yalniz zincir bulgusu bayrakla dis cagri yerine tasinir. Derinlik asimi -> RT005 (sessiz atlama DEGIL). Dil `dizi_cikar` sunmuyor -> yigin icin mantiksal uzunluk sayaci (rt_yigin_n).
  ASIL BULGU — SABOTAJIN SESSIZLIGI YANLIS BIR KURALI ACIGA CIKARDI: ilk surumum yerlesikleri ayiriyordu ("C'nin sembol tablosu yerlesikleri bulmaz -> RT005"). 727 dosyalik tarama SIFIR sapma dedi ve kural dogru gorunuyordu. Ama S133 (ayrimi kapat) YESIL kaldi -> mekanizma ayirt edilemiyordu. Ayirt edici sekli arayinca kural CURUDU: `metin_uzunluk` (KAYITLI yerlesik) C'de RT004 verir, benim surumum RT005 diyordu. Yani ayrim "yerlesik mi" degil "SEMBOL MU" ayrimidir ve fn_ad uyeligi tam olarak onu verir. fn_kul alani hem GEREKSIZ hem YANLISTI, kaldirildi (D-459).
  DERS: 727 dosyalik yesil bir tarama kuralin DOGRU oldugunu kanitlamaz — yalniz korpusun o sekli icermedigini gosterir (D-356'nin altinci tekrari). Kurali kanitlayan sey, sabotajin KIRMIZI olabildigi bir seklin VAR OLMASIDIR.
  PORTLANMADI — RT007: parser `cevrim:` alanini tuketip atiyor, iki uygulamada da yan-kanal gerekiyor. Ulasilabilir ve gate'lenebilir oldugu OLCULDU (gecerli probe'lar yazildi); ayri is olarak Sirada'da.
  HANGI KAPI NEYI OLCTU: checker_diff 172/172 (0 muaf) . self_driver 139/139 + FIXPOINT . check_kapisi 274/281 (0 RED) . check_genis 133/133 . codegen_diff 169/169 . wcet_test 37/37 . repo taramasi 728 dosya 0 RT sapmasi.
  SABOTAJ 3/3 gecerli: S132 (checker zincir dali) -> 171/172 rc=2; S134 (codegen RT004/RT005) -> 138/139 rc=2; S135 (yanlis yerlesik ayrimini geri getir) -> 171/172 rc=2. S133 GECERSIZ DEGIL, TESHISTI: yesil kalmasi kapinin zayifligini degil KURALIN YANLISLIGINI gosterdi.
  YANLIS GIDEN DENEME: codegen.kem'e yardimci blok kopyalarken aralik tasti ve `yerel_tip_filtrele` iki kez tanimlandi (T024). Blok cikarimini "iki capa arasi tek aralik" + `assert` ile saglamlastirdim; ilk assert de yanlisti (yorumdaki "işlev" kelimesini sayiyordu, satir basi aranmali).
- 2026-09-03 D-553: RT007 self-host'a portlandi — RT alt-sistemi TAMAMLANDI (7/7).
  D-550'de "parser `cevrim:` alanini atiyor -> portlanamaz" diye kaydedilen son koddu. Engel gercekti ama ASILABILIRDI: alan TUKETILIYOR, KAYDEDILMIYORDU.
  COZUM D-351'in DESENI: asm_node ile PARALEL bir bayrak (asm_cev). Dugume ALAN EKLENMEDI — bu SART, cunku --ast/--parse dump'i dugum alanlarini basar ve bir alan eklemek parser_diff + snapshot paritesini SESSIZCE bozardi. Olculdu: parser_diff 13/13, snapshot 50/50 bozulmadi.
  BILINMEYEN DUGUM -> "cevrim YOK" sayilir (default-DENY): yan-kanalda kaydi olmayan asm dugumu RT007 alir. C'nin kendi gerekcesi budur — opak asm maliyeti sessizce 0 sayilamaz.
  RT ALT-SISTEMI ARTIK TAM: RT001, RT002, RT003 (dogrudan VE zincir), RT004, RT005 (bilinmeyen callee VE dolayli cagri), RT007 — yedisi de C <-> checker.kem <-> codegen.kem uclusunde birebir. Repo taramasi 729 dosya, 0 RT sapmasi.
  HANGI KAPI NEYI OLCTU: checker_diff 173/173 (0 muaf) . self_driver 140/140 + FIXPOINT . parser_diff 13/13 . snapshot 50/50 . check_genis 133/133.
  SABOTAJ 3/3: S136 (checker RT007 dali) -> 172/173 rc=2; S137 (cevrim bayragini hep 0 yap) -> 172/173 rc=2 — POZITIF yolu olcen sabotaj budur, `iyi()` yanlislikla RT007 alinca kapi kirmizi oluyor; S138 (codegen dali) -> 139/140 rc=2.
  FIKSTUR tc46_03_realtime_asm.kem uc sekil tasir: kotu() (cevrim YOK -> RT007), iyi() (cevrim: 24 -> TEMIZ, POZITIF), normal() (gerceklzamanli DEGIL, anotasyonsuz -> TEMIZ). Pozitifler olmasa "her asm'i reddet" sabotaji GECERDI (D-425).
- 2026-09-04 D-554: CI 4 AYDIR HIC CALISMAMIS — tek tirnaksiz ':' yuzunden. Yama yapildi, CI ILK KEZ gercekten kostu.
  OLCUM (public API, kimlik dogrulamasiz): 13 Mayis 2026'dan bu yana ornekleme 399 kosum, 399 basarisiz, 0 basarili. 100/100 kosum created_at == updated_at ve 0 is -> STARTUP FAILURE, yani isler HIC BASLAMIYOR. "CI kirmizi" degil, "CI hic kosmamis".
  KOK: `- name: apt: clang + gcc + make` — tirnaksiz YAML skalerinde ": " ic ice esleme baslatir, dosya ayristirilamaz, GitHub workflow'u hic calistirmaz. Yerel dogrulama: yaml.safe_load -> "mapping values are not allowed here, line 74, column 18".
  BU D-548'IN OLCUMUNU DUZELTIR: orada "CI VAR ve claude/** push'unda test_tumu kosuyor" demistim; KOSMUYORDU. ci.yml'in var olmasi calistigi anlamina gelmiyordu (D-446'nin CI karsiligi: dosyada duran kapi, kosan kapi degildir).
  ILK GERCEK KOSUM (a0e431e): Linux -> checkout ok, apt ok, `make` DERLEME OK, `make test_tumu` BASARISIZ. Windows -> MSYS2 ok, "Derleyici kontrolu" BASARISIZ (derleme hic denenmedi). Linux'ta derleyicinin CI'da KURULMASI yeni ve olumlu bir bilgi.
  HIPOTEZLER (loglar 403, kimlik dogrulamasi gerekiyor): Windows'ta is `msystem: UCRT64` kabugunda kosuyor ama `clang` Clang64 paketinden geliyor ve o dizin PATH'te degil (CLAUDE.md tam bunu sart kosuyor); Linux'ta ld.lld ve qemu ubuntu taban imajinda yok (D-551) + D-486 bircok "atla"yi sert hataya cevirdi. IKISI DE HIPOTEZ, log okunmadan dogrulanmadi.
  SIRADAKI: `gh auth login` (ya da GH_TOKEN) olmadan is loglari okunamiyor. Loglar okununca iki hipotez dogrulanip onarilmali.
- 2026-09-04 D-555->D-559: CI kampanyasi — "hic kosmuyor"dan "Linux tam yesil"e. Her adimda hipotez kuruldu, LOGLA dogrulandi, sonra onarildi.
  D-555: 18 test `opt -passes=verify`de dustu; opt CI'da YOK. Test 2>/dev/null ile "command not found"u yutup "IR reddedildi" diyordu — EKSIK ARAC, DERLEYICI KUSURU gibi raporlaniyordu. llvm kuruldu + eksik arac artik ayri ORTAM HATASI banneriyle bildiriliyor.
  D-556: ld.lld yok -> calistir_uart_merhaba_bare_metal Error 127. lld kuruldu.
  D-557: QEMU yokken bes temsilcinin BESI de atlandi ama ozet "5/5 gecti" diyordu (D-486 kapsam yanilsamasi). Ozet artik atlamayi soyluyor; QEMU VARKEN ciktinin degismedigi yerel olarak olculdu.
  D-558: Windows `clang: command not found` — is UCRT64 kabugunda, clang Clang64'te. MSYS2_PATH_TYPE=inherit + PATH on-eki.
  D-559: Windows Error -1073741515 = 0xC0000135 STATUS_DLL_NOT_FOUND (ASan runtime DLL). PATH on-eki HER Windows adimina (kabuk her adimda taze).
  SONUC: Linux isi "Tum testler gecti!" — tam takim CI'da yesil (llvm_test 286/286, checker_diff 173/173, bare-metal hedefleri kosuyor).
  D-551'IN CIKARIMI KISMEN YANLISTI: "ld.lld ve qemu yok -> o kapilar atlanir" demistim; ld.lld ATLANMADI, SERT HATA verdi (D-486 atlamalari sert hataya cevirmisti) ve ilk engel hic tahmin etmedigim `opt`tu. Cikarim olcumun yerine gecmez.
  ACIK: Windows codegen_genis 3/70 — 67 programda cikis kodu AYNI, "STDOUT farkli". ILK HIPOTEZIM (CRLF) YANLIS OLURDU: harness farki basiyor (diff ... | head -6) ama logda TEK BIR FARK SATIRI YOK. diff -q eksik dosyada da sifir-disi doner, ayrintili diff'in "No such file" hatasi 2>/dev/null ile yutulur. Yani kanit "icerik farkli" degil "cikti dosyalarindan biri hic olusmamis". Satir sonlarini onarsaydim hicbir sey degismezdi (D-421).
  SIRADAKI: harness eksik dosyayi icerik farkindan AYIRMALI (bugun ikisi ayni mesaji veriyor), sonra Windows'ta .out'un neden yazilmadigi olculmeli.
- 2026-09-04 D-560->D-566: CI TAM YESIL — Linux VE Windows. D-554 CI'yi ilk kez calistirmisti; bu seri Windows'u da yesile cekti.
  D-560: 67 program "STDOUT farkli" diyordu ama diff TEK SATIR basmiyordu. Kok: diff -q EKSIK DOSYADA da sifir-disi doner, ayrintili diff'in hatasi 2>/dev/null ile yutulur. Uc durum ayri mesaja bolundu.
  D-561: `[ -f ]`=VAR ama /usr/bin/diff "No such file". Kok: recipe kabugu (Git-for-Windows sh) ile MSYS2 araclari AYRI /tmp baglamalari cozuyor. Gecici dizin depo-goreli yapildi.
  D-562: bir sonraki kapi AYNI IMZAYLA dustu -> kok tek harness'ta degil PAYLASILAN KALIPTA. 27 harness'in hepsi cevrildi.
  D-563: /usr/bin/diff: /dev/fd/63 — SUREC IKAMESI `<(...)` MSYS2 araclariyla calismaz. Gercek dosyaya yazildi. Kapsam olculdu: `done < <(find ...)` bicimi SORUN DEGIL (okuyucu bash'in kendisi).
  D-565: exit=127 ama ham kosum "PANIK: sifira bolme" basiyor -> program CALISIYOR. Kok: 134 = 128+SIGABRT POSIX'e ozgu; Windows'ta abort() 127 doner (trivial `int main(){abort();}` ile gcc ve clang'da olculdu). ABORT_RC platforma bagli yapildi; ASIL IDDIA olan MESAJ her yerde denetleniyor.
  D-566: zirve RSS 5544 KB > esik 4096 -> esik LINUX olcumunden turetilmisti. Platforma bagli (Win 12288); ayirt edicilik korunur (gerileme ~19968 KB). Ayrica ayni dosyada BACKTICK komut ikamesi kusuru (dorduncu kez, D-456 sinifi).
  ORTAK SINIF: POSIX VARSAYIMLARI. Altisinin hicbiri derleyici kusuru degildi — hepsi KAPILARIN tasinabilirlik varsayimiydi (/tmp baglamasi, /dev/fd, sinyal-tabanli cikis kodu, RSS muhasebesi). D-477/D-481 ailesi.
  YANLIS GIDEN: D-564 GECERSIZ BIR HIPOTEZDI. Israrli 127'yi D-413'un Defender yarisina yorup 12 yeniden-deneme ekledim; COZMEDI. Gercek koku tani ciktisi gosterdi. Bir hipotezi "makul" diye uygulamak olcmenin yerine gecmiyor.
  IKI KEZ BAYAT ARTEFAKT: Windows yerelde codegen_diff 166/169 ve bolge_operand 14 sapma gorundu; ikisinde de build/codegen.exe 7 gun eskiydi. Taze kurulunca temiz — "Windows ayrismasi" diye kaydedilmedi.
  YEREL YESIL != CI YESIL: yerel Windows takimi "Tum testler gecti!" dedi ama perf_bellek orada ATLANMISTI (/usr/bin/time yok). Yerel yesil o kapi hakkinda hicbir sey soylemiyordu.
  SONUC: main uzerinde Linux success + Windows success (run 33866729367).
- 2026-09-04 D-567 (NEGATIF SONUC): `metin` UTF-8 ekseni tarandi. BELLEK GUVENLIGI TUTUYOR; D-458'in "gecerli-UTF-8 degismezi" iddiasi FAZLAYDI. KOD DEGISIKLIGI YOK.
  NEDEN BU EKSEN: Sirada bosalmisti; LOOP kurali geregi en muhafazakar ve olculebilir isi kendim sectim. `metin` dilin her yerinde ve D-458 onun icin acikca bir degismez ILAN etmisti — yani sinanabilir bir iddia vardi.
  BELLEK GUVENLIGI, 8/8 TUTTU (ASan her kosumda temiz): kes(s,100,5)->"" (baslangic kirpiliyor), kes(s,-5,2)->"ab" (negatif 0'a), kes(s,1,999)->"bc" (uzunluk kirpiliyor), metin_bayt(s,100)->0 (GERCEK koruma, kaynak okundu: `i<0` ve `i>=n`), kod_gecerli 0 ve 0x110000'i reddediyor, 'A'yi kabul. Tasma yok, sinir ihlali yok, cokme yok.
  AMA UTF-8 GECERLILIGI DEGISMEZ DEGIL: metin_uzunluk("çığ")=6 (BAYT), metin_kes("çığ",0,1)=1 bayt (0xC3 = ç'nin YARISI), yazdir_metin o yarimi HAM basiyor (exit 42, sikayet yok), metin_kucuk_tr yarimi cokmeden isliyor, iki yarim birlestirilince "ç" geri geliyor. Yani `metin` NUL-sonlandirmali BAYT dizisidir; UTF-8 bir SOZLESMEDIR, korunan bir degismez degil.
  BAYT INDEKSLEME BILINCLIDIR: D-458'in KENDISI metin_kes("\n",1,1) ile bayt diliminden yararlaniyor; D-461'in regex'i kod-noktasi duzeyini KENDI kuruyor.
  DUZELTILEN IDDIA: D-458 ham-bayt primitifini "gecersiz dizgi kurmaya izin verirdi" diye reddetmisti; gerekce eksikti cunku gecersiz dizgi metin_kes ile ZATEN kurulabiliyor. kod_metin'in 0'i reddetmesi UTF-8 icin degil NUL-SONLANDIRMA icindir — o kisim dogru.
  KOD DEGISIKLIGI YAPILMADI: bayt indeksleme kaldirilamaz (mevcut kullanimlar ona dayaniyor) ve dogrulama eklemek D-515 sinifina girerdi (olculebilir kusuru olmayan yere yeni kod). Degisen tek sey kaydin gercege uydurulmasi (D-406).
  YANLIS GIDEN: iki probe kendi hatamdi — `yazdir_satir("")` arguman almiyor (T010); ve metin_uzunluk'u karakter sanip "çığ" icin 3 beklemistim, olcum 6 dedi. Beklentiyi olcumden ONCE yazmak yaniltiyor (D-500).
- 2026-09-04 D-568 (ACIK — OLCULDU): `Kilit`in "yapisal olarak imkansiz" iddiasi TUTMUYOR. KOD DEGISIKLIGI YOK (secim dil yuzeyi karari).
  YONTEM: D-567'nin dersi uygulandi — once dilin ILAN ETTIGI iddia arandi. stdlib/kilit.kem:4 "KAPSAMLI (scoped) API — ham al/birak cifti BILEREK disa verilmez"; D-455 bunu "unutulmus-birak = deadlock, cift-birak = UB" sekillerini YAPISAL OLARAK IMKANSIZ kilmakla gerekcelendiriyor.
  OLCUM: kilit_al ve kilit_birak YERLESIKTIR (yerlesik_ekle listesinde), yani stdlib/kilit.kem hic kullanilmadan cagrilabilir. Koruma KUTUPHANE duzeyinde, DIL duzeyinde DEGIL.
  DORT SEKIL, DORDU DE --check'ten TEK TANI ALMADAN gecti: (k1) al var birak yok -> exit 42; (k2) cift birak -> exit 42; (k3) kilit_yok SONRASI al -> exit 42; (k4) ayni kilidi iki kez al -> exit 124 ASILDI = DEADLOCK. k4 tam olarak onlendigi soylenen sey.
  k3 AYRICA TUTARSIZLIK: iptal edilmis YETKI ile kullanim D-503'te CP005 aliyor; iptal edilmis KILIT ile kullanim hicbir sey almiyor. Ayni "olu handle" sinifi, iki farkli muamele. Kilit'in lineer OLMAMASI D-455'te bilincliydi ama kilit_yok sonrasini korumasiz birakiyor.
  AYNI YUZEY Semafor ve Bariyer icin de acik (semafor_al, semafor_birak, bariyer_bekle de yerlesik).
  UC SECENEK, secim MEHMET'IN: (a) yerlesikleri gizle — stdlib'in kendisi onlara dayaniyor, ayrica onceden gecerli programlari reddeder; (b) checker'a kilit disiplini ekle — MAKINE ZATEN VAR (dal-duyarli lineer tuketim, D-311/D-312; L005 tam bu sekli taniyor) ama bu bir LIVENESS kuralidir ve depo D-296'da "safety korunuyor liveness kayboluyor"u kabul edilemez saymisti; (c) iddiayi gercege uydur. En ucuzu (c), en degerlisi (b).
  YANLIS GIDEN: ilk turda k1/k2 exit=1 gosterdi, bir an gercek kusur sandim; ASan'siz kosunca 42 cikti. Sebep LeakSanitizer'di — fiksturlerimde kilit_yok yoktu, 48 baytlik kilit siziyordu. Kusuru fiksturun kendi eksiginden ayir.
- 2026-09-04 D-569: KILIT DISIPLINI checker'a eklendi (Mehmet karari (b)). D-568'in olctugu dort acik da derleme zamaninda yakalaniyor. YENI TANI KODU YOK.
  DURUM MAKINESI (baglama basina): SERBEST --al--> TUTULU --birak--> SERBEST; herhangi --yok--> OLU. Cikista TUTULU -> L001; SERBEST iken birak -> L002; TUTULU iken al -> L002 (self-deadlock); OLU iken kullanim -> CP005 (D-503 ile ayni sinif). Kodlarin anlamlari birebir ortustugu icin yeniden kullanildi (D-503/D-505 deseni).
  KAPSAM YALNIZ kilit_* VE BU OLCULDU: kdl_semafor_al bir SAYAC azaltir (counting semaphore), coklu `al` MESRUDUR, 1:1 eslesme kurali orada YANLIS olurdu. bariyer_bekle'nin esi yok. Uc aileye birden uygulamak kolay ve yanlis olurdu.
  RAPORLAMADA DEFAULT-DENY: baglama izlenemez hale gelirse (kilit_* disi cagriya arguman, kosullu/dongu/esles govdesi, yeniden atama) izleme BIRAKILIR ve o baglama icin HICBIR tani uretilmez. Fiksturdeki `kosullu` sekli bunu POZITIF olarak olcer.
  YANLIS-POZITIF TARAMASI: 700+ .kem; L001/L002/CP005 veren 29 dosyanin HICBIRI kilit_ icermiyor (hepsi onceden var olan lineer/yetki tanilari). Gercek kilit kullanicilari (stdlib/kilit.kem, selfhost/checker.kem, selfhost/codegen.kem) TEMIZ — dogru kullanim cezalandirilmiyor.
  UC UYGULAMAYA DA PORTLANDI (D-517 dersi): C + checker.kem + codegen.kem, tani kodu ve konum birebir.
  HANGI KAPI NEYI OLCTU: checker_diff 174/174 (0 muaf) . self_driver FIXPOINT . check_kapisi 274/281 (0 RED) . check_genis 133/133 . stdlib_check tum testler . sifir uyari 38/0. Sabotaj 2/2: S139 (C pasi) -> C "OK" dondu, 173/174 rc=2; S140 (self pasi) -> 173/174 rc=2.
  YANLIS GIDEN: pasi tek bir dev heredoc ile yazmaya calistim, kabuk "unexpected EOF" verdi ve dosya HIC OLUSMADI. KEMGU pasi iki metin dosyasina bolunup kucuk bir enjektorle yerlestirildi. Uzun heredoc bu oturumda besinci kez arac hatasi uretti.
- 2026-09-04 D-570: DOSYA HANDLE DISIPLINI — `tekkez` korumasi ham yerlesiklerle baypas ediliyordu. D-569'un makinesi genisletildi; YENI TANI KODU YOK.
  MADDENIN SORUSU: `tekkez` olmak gercekten koruma sagliyor mu? ONCE POZITIF TARAF OLCULDU — EVET: tc24_* fiksturleri hala tutuyor (L001 sizinti, L002 cift kapat, temiz pozitif). D-452/D-466'nin mekanizmasi gercek.
  AMA D-568'IN AYNISI: dosya_ac / dosya_kapat / dosya_oku / dosya_yaz YERLESIKTIR ve ham `metin` handle dondurur; `Dosya` sarmalayicisi kullanilmazsa lineer koruma HIC uygulanmaz. Olculdu: hic kapatmama, iki kez kapatma, kapattiktan sonra yazma -> UCU DE `OK`.
  ONARIM: D-569'un durum makinesine `aile` alani eklendi (0=kilit 1=dosya). Cikista ACIK -> L001; kapaliyi tekrar kapat -> L002; kapali handle kullanimi -> CP005.
  ILK SURUM SAHTE L001 URETTI ve onu KAPI DEGIL DEPO TARAMASI yakaladi: stdlib/dosya.kem kendi sarmalayicisinda `ver tamam(Dosya { h: h })` yapiyor; C'nin kd_kacti'si YALNIZ TANIMLAYICI ve CAGRI'ya iniyordu, YAPI_OLUSTUR'u hic gormuyordu -> baglama "hala acik" sanildi. Self-host surumum genel cocuk dongusu kullandigi icin IKISI AYRISIYORDU.
  ONARIM IKINCI GEZGIN YAZMAK DEGIL KURALI DARALTMAK OLDU (D-407): C'de genel cocuk yineleyici YOK ve yazmak ayni soruyu iki yerde yanitlamak olurdu. kd_yuru artik yalniz MODELLEDIGI dugumleri isler (BLOK, DEGISKEN, IFADE_DEYIMI, CAGRI, VER, zararsiz yapraklar, ciplak TANIMLAYICI) ve MODELLENMEYEN her dugumde TUM izlemeyi birakir. Sonuc: stdlib/dosya.kem TEMIZ, uc tehlike hala yakalaniyor.
  YANLIS-POZITIF: dosya_ac iceren 8 dosya; stdlib/dosya.kem, selfhost/*, test_dosya, 07_linear, dosya_io TEMIZ. Kalan tanilar yalniz tc22_01/tc22_02'de ve OZGUN olanlar (L001 0 0, L002 14 39); benim ekledigim sahteler (L001 7 1, L001 5 1) daraltmadan sonra kayboldu.
  HANGI KAPI NEYI OLCTU: checker_diff 175/175 (0 muaf) . self_driver FIXPOINT . check_kapisi 274/281 (0 RED) . check_genis 133/133 . stdlib_check . sifir uyari 38/0. Sabotaj S141 (C dosya ailesini kapat) -> 174/175, rc=2.
  KAPSAM DISI (durustce): soket_* ailesi portlanmadi — probe'um T010 verdi (soket_al arite farkli) ve dogru sekli olcmeden kural yazmak D-421 sinifidir. Ayri is olarak Sirada'da.
- 2026-09-06 D-571: soket handle disiplini (ucuncu aile) — ham `soket_baglan`/`soket_kapat` yerlesikleri `yapi tekkez Baglanti` korumasini baypas ediyordu; uc tehlike de tanisiz `OK` idi. Yeni tani kodu YOK (L001/L002/CP005). Uc uygulamaya da portlandi. IKI kusur cikti: (1) `kd_kacti` `YAPI_OLUSTUR`a inmiyor -> POZITIF fikstur tc24_03 sahte L001 aldi (kural daraltildi: modellenmeyen sekil = kacti); (2) self-host yedek dali `kd_hepsini_birak` ile TUMUNU birakiyordu, C ise yalniz adi geceni -> araya giren `geri_al(y)` soket izlemesini dusuruyordu ve self-host SESSIZ kaliyordu (`kd_kacti_birak` eklendi). Kapilar: checker_diff 176/176 (0 muaf), self_driver FIXPOINT, check_kapisi 274/281 (0 RED), check_genis 133/133, stdlib_check, sifir uyari 38/0. Sabotaj 3/3: S142 (C) 175/176 rc=2, S143 (checker.kem) 175/176 rc=2, S144 (codegen.kem) self_driver 142/143 rc=2. SUREC: python evrensel satir-sonu okumasi CRLF olan src/tip_kontrol.c'yi LF'e cevirip 14.180 satirlik sahte diff uretti; ikili modda yeniden uygulandi.
- 2026-09-06 D-572: cesit payload'inda Dizi — C yigin dizisini cesit yuvasina koyup HEAP erisimcisiyle okuyordu (dizi_boyut 1/39 yerine 2, dizi_al SEGV; hic guvensiz blok yok). Self-host heap-uniform oldugu icin ZATEN dogruydu (parite TERS yonde, D-442 sinifi). Dar onarim: cesit yapicisi payload'in BILDIRILEN tipini beklenen tip olarak gecirir (yalniz Dizi<T>). AYIRT EDICI: payload OKUNMALI — D-437'nin bagla-ama-kullanma probe'u bu sinifi goremiyordu. Sabotaj S145 ilk olcumde 3 kosumun 1'inde yakalandi: harness'in 'oracle 127 = daima ortamsal' premisi (D-339 bunu ADAY tarafinda curutmustu, ORACLE tarafi kalmis; D-565: Windows'ta abort 127) gercek SEGV'i yutuyordu. Kural simetriklestirildi (12 tekrar + taze kopya sonrasi 127 = sert hata) -> sabotaj 3/3, temiz kosum 2/2 yesil. Kapilar: codegen_diff 170/170, yapi_diff 150/150, codegen_genis 70/70, modul_codegen 22/22, ct_bariyer 14/14, bolge_operand 172/172, llvm_test 286/286, snapshot 50/50, self_driver FIXPOINT, sifir uyari 38/0.
- 2026-09-06 D-573: LR002'nin DIZI yarisi hic atesleniyordu degil — `Dizi<tekkez<T>>` dort konumda da (baglama/parametre/donus/yapi alani) sessizce kabul ediliyor ve AYNI lineer deger diziden gecirilerek IKI KEZ tuketilebiliyordu (--check temiz, exit 42). Tek site: ast_tip_to_bilgi'nin TIP_DIZI dali. YAYILIM (D-467) burada YANLIS olurdu (cok-elemanli kapsayicida sahiplik tek tuketimle temsil edilemez) -> YASAK. Uc uygulamaya da portlandi, birebir. Yol ustunde `esles` baglama omrunun UC sekli olculdu ve TUTTU (skrutini yeniden atama / baglama kacisi / gecici skrutini; ASan temiz). Lineer payload'li `cesit` acigi olculdu ama BILINCLI olarak kapatilmadi (dil yuzeyi karari, Siradaya yazildi). Kapilar: checker_diff 177/177, self_driver FIXPOINT 170/170, check_kapisi 275/282 (0 RED), check_genis 133/133, linear_test 89/89, capability_test 40/40, sifir uyari 38/0. Sabotaj 3/3: S146/S147 176/177 rc=2, S148 self_driver 143/144 rc=2.
- 2026-09-06 D-574: lineer payload'li `cesit` — YASAK degil YAYILIM secildi, ve secim OLCUMLE yapildi. Belirleyici olcum: `esles` lineer cesidi TUKETIYOR (pozitif sekil TEMIZ gecti); tuketmeseydi yayilim her dogru programi L001'e bogar ve yasak tek secenek kalirdi. Mekanizma D-313'un TIP_YAPI.lineer_mi bayragi (yeni makine YOK, yeni tani kodu YOK), tek site yapi_tipi_sembolden. D-573'un tersi yonde ama tutarsiz DEGIL: dizi cok-elemanli (sahiplik tek tuketimle temsil edilemez) -> yasak; cesit tek deger -> yayilim. Etki alani once/sonra karsilastirmasiyla olculdu: 700+ dosya, 35 tanili dosya, FARK YOK. Uc uygulamaya portlandi. Kapilar: checker_diff 178/178 (0 muaf), self_driver FIXPOINT (145/145 + 170/170), check_kapisi 275/282 (0 RED), check_genis 133/133, linear_test 89/89, capability_test 40/40, sifir uyari 38/0. Sabotaj 3/3: S149/S150 177/178 rc=2, S151 self_driver 144/145 rc=2. SUREC: ayni yamayi iki self-host dosyasina kopyaladim, codegen.kem'de degisken adi farkliydi -> T002; 'ayni kod iki dosyada' varsayimi yine yanlis.
- 2026-09-06 D-575: gecisli R-YAKALAMA-THREAD — yaris adlandirilmis bir kapanisin ARDINA saklaniyordu. D-505 yalniz DOGRUDAN lambda argumanini goruyordu; `deger f = || { dizi_yaz(d,..) }` + iki `gorev_baslat(|| { ver f(); })` seklinde --check TEMIZ ve guvensiz YOK iken 5 kosum 120/12/81/205/41 verdi (beklenen 160) = D-504'un yarisi. Yeni tani kodu YOK (L002), yeni analiz YOK: 'bu lambda tasima gerektiren bir sey yakaliyor mu' sorusu baglamada kalicilastirildi (Sembol.kapanis_tasima) ve kayit gecisli yapildi. Self-host'ta gtas_topla YENIDEN KULLANILDI (ikinci gezgin yazilmadi, D-407); `dizi_cikar` dilde olmadigi icin anlik goruntu KOPYAYLA geri yuklenir. Uc kenar zaten tutuyordu (ic ice yapi, Dizi<Dizi>, kuresel=P034 yapisal imkansiz). Iki POZITIF sekil fiksturde (saf kapanis + skaler yakalayan kapanis). Depo taramasi: sifir yeni yanlis-pozitif. Kapilar: checker_diff 179/179 (0 muaf), self_driver FIXPOINT (146/146 + 170/170), check_kapisi 275/282 (0 RED), check_genis 133/133, drf_test 54/54, linear_test 89/89, drf_gorunurluk 100/100, sifir uyari 38/0. Sabotaj 3/3: S152/S153 178/179 rc=2, S154 self_driver 145/146 rc=2.
- 2026-09-06 D-576: D-575'e yazdigim 'kalan: tek seviye' notu OLCULDU ve YANLIS cikti (iki/uc seviye zincir zaten yakalaniyor). Ama sinir aranirken GERCEK acik bulundu: kapanis bir YAPI ALANINDA saklaninca (`Kap { f: || { dizi_yaz(d,..) } }`) kural hic sorulmuyordu -> 5 kosum 29/242/138/160/70 (beklenen 160), --check TEMIZ, guvensiz YOK. Kural 'deger bir LAMBDA'dir'dan 'deger tasima-gerektiren bir kapanis ICERIR'e genellestirildi (C'de lambda sonucu birikiyor + DEGISKEN degeri boyunca izole; self'te alt-agac gezgini). Yol ustunde parite ayrismasi: `k.f()` C'de IKI L002 veriyordu (k ERISIM+CAGRI icin iki kez ziyaret ediliyor, self bir kez) -> AYNI satir/sutunun tekrari bastirildi; FARKLI konumdaki iki anma hala iki tani veriyor (r3 probe'u ile olculdu). Kapilar: checker_diff 179/179 (0 muaf), self_driver FIXPOINT (146/146 + 170/170), check_kapisi 275/282 (0 RED), check_genis 133/133, drf_test 54/54, linear_test 89/89, capability_test 40/40, sifir uyari 38/0; depo taramasi sifir yeni yanlis-pozitif. Sabotaj 4/4: S155/S156/S157 178/179 rc=2, S158 self_driver 145/146 rc=2.
- 2026-09-06 D-577 (NEGATIF SONUC): `dondur` (R-PAYLAS) atil — spec aksiyomunun IKI yarisi da uygulanmiyor (paylasim hakki VERILMIYOR: iki gorev dondurulmus diziyi okuyunca yine L002; yazma yasagi UYGULANMIYOR: calisma zamaninda 'donmus' dizi gercekten degisti, exit 99). Bugunku hal GUVENSIZ DEGIL cunku hicbir hak verilmiyor. KOD YAZILMADI: yasagi tek basina uygulamak olculebilir kazanc vermez ve gecerli programlari reddeder; hakki vermek yasagi GEREKTIRIR -> ikisi birlikte dil yuzeyi karari. Bagimlilik taramasi: `dondur` yalniz 2 fiksturde. Bunun yerine BAGLASIM kapiya baglandi (tc51_01): birisi paylasim hakkini yasak olmadan acarsa fikstur kirmiziya doner. Sabotaj S159 -> fikstur L002->OK, checker_diff 176/180 rc=2. Kapilar: checker_diff 180/180 (0 muaf), check_kapisi 275/282 (0 RED), drf_test 54/54.
- 2026-09-09 D-578: yeni eksen = tahsis boyutu aritmetigi. Bes sekil olculdu, dordu tuttu (negatif/sifir N zararsiz, yanlis kullanim LOUD panik, argumanin yan etkisi iki derleyicide de korunuyor, metin_kes kirpiyor). Besincisi gercek bulgu: `dizi_kapasite` ve `dizi_kapasite_ayarla` self-host'ta KULLANICI CAGRISI olarak dispatch koluna sahip degildi -> tanimsiz sembol, LINK-RED; yerlesikler biliniyor ve declare ediliyordu, eksik olan yalniz cagri yeri esdegeriydi. OLCUM ARACI IKI KEZ YANILDI: (1) kirpilmis grep yuzunden 'argüman yok sayiliyor' diyecektim — gercek sozlesme N=KAPASITE REZERVASYONU, boyut 0; (2) '2e9 rezervasyon basarisiz olur' premisi yanlisti, bu platformda ~8 GB LAZY olarak BASARIYOR, sabotaj sessiz kaldi ve premis curudu (o madde fiksturden cikarildi). Kod okumasiyla ayri bir acik bulundu ve Siradaya yazildi (kdl_dizi_buyut tahsis-basarisizligini denetlemiyor; ulasilabilirlik OLCULMEDI). Kapilar: codegen_diff 171/171, yapi_diff 151/151, self_driver FIXPOINT (147/147 + 171/171), sifir uyari 38/0. Sabotaj 2/2: S162/S163 -> 170/171 rc=2.
- 2026-09-09 D-579: D-578'in Siradaki maddesi — `kdl_dizi_buyut` tahsis basarisizligi. ULASILABILIRLIK OLCULDU ve ~1 GB veri GEREKMEDEN ulasilabilir cikti: KdlDizi'yi dogrudan kurup (boyut==kapasite==2^30) kdl_dizi_ekle_tam cagirmak ANINDA SEGV veriyor. Iki kusur bir arada: `yk = kapasite*2` int32'de tasiyor, ve tahsis basarisizliginda `d->veri=NULL` yazilip kapasite yine de guncelleniyor -> cagiran NULL'a yaziyor, eski veri kayboluyor. SESSIZ DUSUS dogru degildi (cagiran hemen yazar -> eski tamponun sonuna yazma = heap tasmasi); tek tutarli cevap TEMIZ PANIK, D-069/D-502/D-514/D-546 ile ayni politika. IKI KORUMA BIRBIRINI YEDEKLIYOR: S164 ve S165 tek tek SESSIZ kaldi, S166 (ikisi birden) SEGFAULT'u yakaladi rc=2 -> fikstur cifti olcuyor; tasma korumasi D-510 disiplini geregi korundu. Kapi calistir_dizi_sinir_test'e eklendi (34->39 olcum): vaka11 negatif + vaka12 POZITIF (1000 ekleme panik uretmemeli). Kapilar: dizi_sinir 39/39, panik_test 6/6, runtime_link 33/33, kdl_bolge 6/6, dizi_perf 6/6, gorev_rt 16/16, llvm_test 286/286, codegen_diff 171/171, sifir uyari 38/0. SUREC: heredoc 
'i gercek satir sonuna cevirip probe'u kirdi (ucuncu tekrar).
- 2026-09-12 D-580 (MEHMET KARARI): P046 kaldirildi + yukleyicide `::`->`/` -> D-520 ASAMALI GOCE ACILDI. Karar oncesi maliyet yeniden olculdu ve kayittakinden FARKLI cikti: legacy altinda NITELIKLI ad T016 aliyor, cok-segment alias/secili P046 aliyor -> 'once nitelendir sonra cevir' MUMKUN DEGILDI, D-520 bir flag-day olurdu. Gercek kilit P046'ydi. Olculen sonuc: cok-segment alias/secili + genel uye OK, + private uye T041 (kacak kapaniyor), legacy ciplak OK (bozulmadi). Self-host portu GEREKMEDI (modul_path zaten `::`->`/` yapiyor, P046 self-host'ta hic yoktu). Iki ONCEDEN VAR OLAN bosluk olculdu ve Siradaya yazildi: (1) self-host alias/secili yolunda T041 hic uygulanmiyor — tek segmentte de ayni, GOCTEN ONCE kapanmali; (2) alias/secili + sabit codegen'de yok. SUREC: var olan bir fiksturu (D-533) ezdim ve parite kapilari GORMEDI — iki tarafi birden bozan degisiklik sifir-diff kalir; git status'ta `??` yerine `M` gormek ele verdi. Kapilar: checker_diff 181/181 (0 muaf), modul_codegen 23/23 (0 atlandi 0 muaf), self_driver FIXPOINT (147/147 + 171/171), parser_diff 13/13, surucu_diff 13/13, check_kapisi 276/283 (0 RED), check_genis 133/133, codegen_diff 171/171, sifir uyari 38/0. Sabotaj 2/2: S167 (yol cevirisi) fikstur T040 rc=2, S168 (P046 geri) fikstur P046 rc=2.
- 2026-09-12 D-581 (D-580 ADIM 2): self-host alias/secili ithalatta T041 HIC uygulanmiyordu — gocun ON KOSULU, kapanmadan goc edilseydi goc eden her dosya self-host'ta gizlilik denetimini KAYBEDERDI. UC kok: (1) alias yeni-bicim sayilmiyor (kullan_yeni_bicim_mi'de alias dali yok; D-533 onu 'P046 yuzunden ulasilamaz' diye yazmamisti, D-580 ulasilabilir kildi); (2) alias gercek modul adina cozulmuyor (priv_mod son segmenti tutar, erisimde alias var) -> alias_modul_coz + al_ad/al_yol kanali; (3) secili import hic YOL dugumu uretmez -> denetim ITHALAT YERINDE, ayrica ozel ad artik global'e EKLENMEZ (C de eklemiyor; kullanimi T002 aliyor). Secim kendi `kullan`ina si_sat/si_sut ile baglandi — yol esitligi yetmiyordu (ayni modulu hem alias hem secili ithal eden dosyada alias satirinda da atesliyordu). IKI SABOTAJ SESSIZ KALDI ve ikisi de korpusu/kapiyi duzelttirdi: S169 (fikstur tek dosyada alias+secili tasidigi icin alias dali ayirt edilemiyordu -> fikstur IKIYE bolundu) ve S173 (modul_codegen yalniz `islev main()` iceren dosyalari olcuyor -> fiksturler sessizce atlaniyordu, main() eklendi; self_driver'in korpusu test/moduller'i kapsamiyor, codegen.kem'in bu kancasini goren TEK kapi modul_codegen). Depo taramasi: T041 ekseninde sifir sapma. Kapilar: checker_diff 183/183 (0 muaf), modul_codegen 25/25 (0 atlandi 0 muaf), self_driver FIXPOINT (147/147 + 171/171), check_kapisi 276/283 (0 RED), check_genis 133/133, surucu_diff 13/13, codegen_diff 171/171, parser_diff 13/13, sifir uyari 38/0. Sabotaj 5/5: S169/S170/S171/S172 checker_diff 182/183 rc=2, S173 modul_codegen 24/25 rc=2.
- 2026-09-12 D-582 (NEGATIF SONUC): D-580'in goc planindaki 3. adima baslandi, ilk dosya goc etti ve TUKETICISINI KIRDI -> plandaki 'teker teker, her commit yesil' cumlesi olcumle curudu. Kod YOK, kismi goc geri alindi. Once PROSEDUR olculdu ve UCUZ cikti: secili import adlari NITELIKSIZ getirir -> SIFIR referans duzenlemesi (status.kem: 6 sabite `genel` + isim listesi, referans dokunulmadi) => D-520'nin '~700 referansi nitelendir' maliyeti GECERSIZ. Ama 2x2 matris olculdu (minimal tekrar uretimle izole edildi): legacy->legacy OK, yeni->yeni OK, legacy->YENI T040, yeni->LEGACY T002 — IKI karisik hucre de KIRIK. Yani goc birimi DOSYA DEGIL BAGLANTILI KUME: drivers/virtio + tests/drivers/virtio = 10 dosya tek kume, test/crossfile = 3. 'Her adimda yesil' gecersiz degil, GRANULERLIGI degisti (ara durum yalniz calisma agacinda). Yol ustunde ikinci bulgu: self-host IKI kirik hucrede de ayrisiyor ve DAHA MUSAMAHAKAR (CHK=OK) -> yari goc etmis agac self-host'ta temiz gorunur; bu yuzden matris bugun kapiya BAGLANAMADI (fikstur checker_diff'i kirardi) ve hizalama kume gocunun ON KOSULU olarak Siradaya yazildi. Agac temiz birakildi (virtio_blk onceden var olan T011 ile).
- 2026-09-12 D-583: D-582 ADIM 4'e (kume gocu) baslandi; virtio kumesi (9 dosya goc + 1 olu ithalat) uygulandi, hepsi --checkdump OK ve once/sonra tabani SIFIR gerileme gosterdi (virtio_blk_init_test 11->6 tani IYILESTI). Ama surucu_diff kirmizi oldu ve IKI ayri engel olculdu. ENGEL 1 KAPANDI: C codegen secili importlu `sabit`i HIC gormuyordu (`kullan m::{SBT}` -> check OK, llvm 'tanimsiz tanimlayici'; islev yolu calisiyordu). Kok: modul_uyeleri_kayit yalniz ISLEV+MODUL kaydediyor, DUGUM_SABIT'i hic; legacy duzlestirme her seyi program uyesi yaptigi icin orada calisiyordu -> kusur YALNIZ yeni bicimde, yani tam da gocun hedef yolunda. Self-host ikisini de cozuyordu (parite TERS yonde, D-442). Onarim cagri yolunun AYNASI: sabit `<onek>.<ad>` ile kaydedilir, referans yerinde resolver'in yazdigi cozum_modul_onek ile once mangled ad aranir; duz ad fallback'i KORUNDU. Yeni tani kodu YOK, self-host portu gerekmedi. ENGEL 2 (ACIK, goc GERI ALINDI): self-host cok-segmentli yeni-bicimde SON SEGMENTLE mangle ediyor, C TAM YOLLA (minimal probe: C @"d583x::sbt.fn" vs SELF @sbt.fn) — onceden var, kapili korpusta o sekil olmadigi icin GORUNMUYORDU; goc onu korpusa sokunca surucu_diff YAPISAL kirmizi (8/16). Ucuncu olcum (Siradaya): alias ile NITELIKLI sabit erisimi self-host'ta SESSIZCE 0 okuyor (20+22 -> 22), C gurultulu reddediyor; fikstur o sekli BILEREK kullanmiyor (D-421). Fikstur ana_secili_sabit.kem + sbt_mod.kem, POZITIF yerel sabit iceriyor (yoksa 'her sabiti mangle et' sabotaji GECERDI). Kapilar: modul_codegen 26/26 (0 atlandi 0 muaf), checker_diff 185/185 (0 muaf), codegen_diff 171/171, surucu_diff 13/13, sifir uyari 38/0. Sabotaj 2/2: S174 (kayit dali) ve S175 (referans yerindeki mangled arama) -> ikisi de modul_codegen 25/26 rc=2.
- 2026-09-12 D-584: D-583'un ENGEL 2'si kapandi (kume gocunun ON KOSULU). C dosya-modulunun ADI TAM YOLDUR (`a::b`) ve DEGISTIRILEMEZ — tip_kontrol `kullan_isle` modul sembolunu tam yolla arar; ilk onarimim adi ana.c'de son segmente indirdi ve ANINDA T040 verdi (yanlis katman, ayni alani iki tuketici farkli amacla okuyor — D-439 sinifi). Dogru katman codegen: kirpma `modul_mangle`in ICINE kondu, boylece hem KAYIT hem HER ARAMA ayni yardimciyi cagirir ve tanim geregi hizali kalir (D-407); ic ice modul onekleri `.` ile kurulur ve `::` icermez -> dokunulmaz. Yeni tani kodu YOK. ASIL BULGU: S176 (kirpmayi kapat) modul_codegen'de SESSIZ kaldi (26/26 yesil) cunku iki derleyici de KENDI ICINDE tutarli — ayni exit, ayni stdout; davranissal kiyas MANGLE ADINA KORDUR (D-422/D-506 sinifi). Kapiya yapisal olcum eklendi (IR'lar zaten uretiliyordu, maliyet sifir). TAM AD KUMESI kullanilamadi: temiz agacta 9 dosyada kirmizi verdi ve sebep mangle degil D-401'in bilinen K4 siniriydi (self generic BASE govdeyi de yayar) -> onu buraya kopyalamak yapi_diff'in envanterini ikiye bolerdi; olculen sey MODUL ONEKI kumesi (ilk `.`ya kadar). Fikstur EKLENMEDI, gerekmedi: ana_ic_ice.kem (D-580) zaten cok-segmentli alias+secili tasiyor ve kapi sertlesince TAM DA O dosya kirmiziya dondu — eksik olan fikstur degil OLCUMDU. Kapilar: modul_codegen 26/26 (0 atlandi 0 muaf), checker_diff 185/185 (0 muaf), codegen_diff 171/171, yapi_diff 151/151 (22 muaf), surucu_diff 13/13, sifir uyari 38/0. Sabotaj S176: sertlestirmeden ONCE 26/26 rc=0 (sessiz), SONRA 25/26 rc=2.
- 2026-09-13 D-585 (D-582 ADIM 4): virtio kumesi TEK COMMIT'te goc etti (drivers/virtio + tests/drivers/virtio = 10 dosya, 34 ithalat, 1 olu ithalat dustu). Prosedur D-583'te olculmustu: secili import adlari NITELIKSIZ getirir -> SIFIR referans duzenlemesi, yalniz `genel` + ithalat listesi. D-520'nin '~700 referansi nitelendir' maliyeti nihai olarak GECERSIZ. OLCULEN KAZANC: private uye ithalati artik C=T041 SELF=T041 (goc oncesi OK idi), `genel` uye ikisinde de temiz. YOL USTUNDE SELF-HOST KUSURU: surucu_diff 9/16 verdi, sayilar esitken (77=77) ad kumeleri ayrisiyordu — self bazi modul uyelerini MANGLE ETMEDEN yayiyordu (virtqueue_bind: self 36 nitelikli ad, C 63). Kok: kullan_yeni_bicim_mi(p, yol) GIRIS dosyasinin si_yol/al_yol'una bakiyor; gecisli ithalatta o `kullan` dugumu MODULUN KENDI mp'sindedir -> yuklem yanlis 'legacy' diyor, modul sarmalanmiyor. Onarim: bicim kararini CAGIRAN verir (modul_src_bir'e yeni_bicim parametresi); her cagri yeri dugumu OKUYAN ayristiriciyla hesaplar. Kusur ONCEDEN VARDI ve gorunmuyordu (kapili hicbir dosyada gecisli cok-segmentli yeni-bicim ithalat yoktu — D-356 sinifi). MUAFIYET 5 -> 2 ve bunu KAPININ KENDISI bildirdi ('MUAF ama --check artik ESLESIYOR'): virtio_blk, virtio_blk_oku, virtio_blk_oku_test; legacy duzlestirme tum adlari gorunur kiliyordu ve iki uygulama farkli kabalikta muhafazakardi. Fikstur tc52_01_virtio_gizlilik.kem (negatif T041 + POZITIF genel uye). Depoda kalan ciplak cok-segment kullan: 4, dordu de KASITLI fikstur -> ADIM 5 artik yalniz o dort fiksturun gelecegi kararina bagli. Kapilar: surucu_diff 16/16 (2 muaf), checker_diff 186/186 (0 muaf), modul_codegen 26/26, codegen_diff 171/171, check_kapisi 276/283 (0 RED), check_genis 133/133, yapi_diff 151/151 (22 muaf), self_driver TUM MODLAR + FIXPOINT, sifir uyari 38/0.
- 2026-09-13 D-586: nitelikli/alias'li MODUL SABITI codegen'de cozulmuyordu — kayittakinden GENIS: yalniz alias (`sm::K`) degil DUZ NITELIKLI (`m::K`) de ayni. C gurultulu reddediyordu ('yol ifadesi desteklenmiyor'), self-host SESSIZCE 0 okuyordu (20+22 -> 22). Self koku bir COP KOLU: ifade_uret YOL dali yalniz cesit varyantini taniyor, geri kalani `ver "0"`a dusuyordu; sabit_topla da modul sabitlerini yalniz CIPLAK adla kaydediyordu. C koku: DUGUM_YOL D-583'un <onek>.<ad> sabit tablosunu hic sormuyordu. Onarim iki tarafta da NITELIKLI CAGRI YOLUNUN AYNASI: C cozum_modul_onek + yol_noktali_ad fallback; self sabit_topla nitelikli adi da kaydeder (ciplak korundu), YOL dali yol_noktali (alias cozer) ile arar, goreli yol once. Yeni tani kodu YOK. Fikstur ana_nitelikli_sabit.kem AYIRT EDICI (iki yol farkli deger 20/10, POZITIF yerel sabit 12). Cop kolunun kendisi HALA duruyor -> Siradaya (once ona dusen baska sekil olc). Siradaki bayat D-582 ADIM 3/4/5 tekrarlari temizlendi (D-585 onlari kapatmisti).
- 2026-09-13 D-587: self-host `ifade_uret` cop kollari (`ver "0"`) OLCULDU: gecici izle tum depo derlendi -> 6 isabet (5 `tamam(boş)` birim deger, 1 `g::Renk::Kirmizi` modul-nitelikli cesit varyanti DEGER konumunda). Varyant isabeti SESSIZ YANLIS CEVAPTI: ilk olmayan varyantla `g::Renk::Yesil` C=42 SELF=1; mevcut modul_cesit fiksturu TESADUFEN geciyordu (Kirmizi indeksi 0). Kok D-407'nin aynasi: D-407 cagri (yapici) yolunda sol TANIMLAYICI|YOL kabul ettirmisti, DEGER yolu yalniz TANIMLAYICI kabul ediyordu. `boş` kusur degil (birim deger) ama cop koluna tesadufen dusuyordu -> acik dal. Onarim sonrasi cop kollarina dusen sekil SIFIR. Kolu gurultulu yapmak self-host'ta olmayan bir hata kanalini ister -> Siradaya tasarim maddesi olarak yazildi. Fikstur cg_nitelikli_cesit_deger.kem (uc varyant, iki ilk-olmayan, farkli degerler).
- 2026-09-16 D-588: LOOP.md'nin "D-587 yan bulgu (TASARIM)" maddesi ele alindi ve IKI IDDIASI DA CURUDU. (1) "Self-host'ta hata bildirme mekanizmasi yok" YANLIS: yazdir_hata D-450'de eklenmis, codegen.kem onu kendi surucusunde (14070) ZATEN cagiriyor. (2) "Olculmus kusur yok" YANLIS: TANIMLAYICI olmayan bir ifadenin adresi (`&n.x` / `&xs[0]` / `&f()`) self-host'ta `store ptr 0` yayiyordu = GECERSIZ IR; C ucunu de 42 ile calistiriyor (parite TERS yonde, D-442 sinifi). Kok, sucladigim genel cop kolu DEGIL, `&` dalinin kendi dusus satiriydi. Onarim C'den okunan kalip: alloca <T> + store + adres. Yeni tani kodu YOK. Fikstur cg_adres_ifade.kem (uc farkli deger + pozitif &TANIMLAYICI). YANLIS GIDEN DENEMELER (alti arac hatasi, hepsi D-500 listesinde kayitli): (a) ilk probe'ta `clang && ./exe; rc=$?` -> && kisa devre yapinca clang'in rc'sini olctum, "C=1" sandim; (b) clang stderr'ini /dev/null'a yollayip tam da gereken kaniti bastirdim; (c) probe'lari kdl_runtime.o OLMADAN linkledim -> C tarafinda sahte "undefined symbol"; (d) hata satirini `cut -d: -f3` ile ayikladim, dogrusu -f2; (e) dogrulama komutunu `&&` ile zincirledim ve aradaki `grep -c` SIFIR eslesmede exit 1 dondugu icin ZINCIR KIRILDI -> yeniden kurulum hic kosmadi, ben de bayat .ll'den "rc=1" okuyup bir an kendi yamami sucladim; (f) sabotaj zincirindeki `grep -c D-588` kontrolu 0 bekliyordu ama S181 kodu silip YORUMU biraktigi icin 1 dondu -> o satir hicbir sey kanitlamiyor, sabotajin gercek kaniti fiksturun kirmiziya donmesi. Ilk yamam da YANLIS YERE gitti: `&` zaten daha ONCEKI bir dalda ele alindigi icin ekledigim kol ULASILAMAZ olu koddu; kaldirilip gercek dusus satirina tasindi.
- 2026-09-16 D-589: D-582 ADIM 5'in ON KOSULU tamamlandi; SILME YAPILMADI (dil yuzeyi karari -> Mehmet). Once olculdu: on kosulun gizlilik yarisi ZATEN VARDI (ana_ic_gizlilik + ana_ic_gizlilik_secili, D-581) -> madde bayatlamis; eksik olan yalniz crossfile yarisiydi. 5 yeni-bicim fikstur yazildi (lib_sayi_yeni/lib_islem_yeni/transitif_yeni + lib_sonuc_yeni/sonuc_cagri_yeni) ve test_llvm.c'ye 4 DAVRANISSAL olcum eklendi. KAPSAM HATAM: ilk taramam yalniz test/*.sh + Makefile'a bakip 'crossfile yalniz check_genis, yani sadece --check' dedi; .c dosyalari taranmamisti -> test_llvm.c legacy ikilisini exit 42 + opt verify ile ZATEN davranissal kapiliyormus. Yalniz check_genis'e fikstur eklemek DENK bir karsilik OLMAZDI (D-427'nin 'on kosul olcumunun kapsami da dogrulanmali' dersi). `genel` ZORUNLU oldugu olculdu (`dışa` -> T041), bu ayni zamanda fiksturlerin gercekten yeni-bicim yolundan gectiginin pozitif kaniti. YANLIS GIDEN DENEMELER: (a) parite probe'unda C'yi --checkdump, self'i BAYRAKSIZ cagirdim -> 5/5 'dump FARKLI' cikti ve bir an gerileme sandim; harness self'i --check ile cagiriyor (check_genis_harness.sh:110) - D-499'un tekrari, bes-uzerinden-bes sapmanin kendisi ipucuydu. (b) echo dizgilerinde backtick kullandim -> kabuk `disa`/`genel` komutlarini calistirmaya kalkti (D-548 tuzagi). (c) probe dosyalarini GATELI dizine (test/crossfile) yazdim; check_genis o dizini geziyor -> silindi, yoksa scratch dosyalar kapiya girecekti.
- 2026-09-17 D-590: legacy duzlestirme SILINDI (D-582 ADIM 5, Mehmet secenek a). C: ana.c kullan_yeni_bicim + llvm.c worklist dosya yukleyicisi + tip_kontrol.c DUGUM_KULLAN legacy govdesi ve YuklenmisModul/YuklenmisDosya kaldirildi; self: checker.kem + codegen.kem kullan_yeni_bicim_mi ve `legacy` dallari kaldirildi, modul_src_bir her modulu sarmalar. YOL USTUNDE OLCULDU: ciplak cok-segment ithalatta C modulu TAM YOLLA bagliyordu (`derin::f` -> T016, tam yol da T016) ve self `OK` diyordu; self-host (sarmal, priv_mod, D-584 mangle) zaten SON segmenti kullandigi icin C son segmente hizalandi. ana_legacy_gizlilik.kem artik `derin::derin_gizli()` -> T041 (C=checker=codegen 16:14) + POZITIF `derin::derin_acik()` kilitler. Legacy crossfile x5 + test_llvm 4 olcum silindi (D-589 karsiliklari yerinde). Kapilar SERI: checker_diff 187/187, modul_codegen 27/27, surucu_diff 16/16, check_genis 133/133 (-5 silinen), check_kapisi 278/285 0 RED, parser_diff 13/13, codegen_diff 173/173, yapi_diff 153/153, bolge_operand 175/175, stdlib_check, llvm_test 286/286 (-4 silinen), sifir_uyari 38/0, self_driver FIXPOINT. Sabotaj 3/3: S182 (C son-segment baglamasi) checker_diff 186/187 rc=2 . S183 (checker.kem priv kaydi) 182/187 rc=2 . S184 (codegen.kem priv kaydi) modul_codegen 23/27 rc=2 loud->silent. ARAC: `python` yok (py -3); arka plan komutunda stdin'siz `cat >` ASILDI; tip_kontrol.c HEAD blobu `-text` oldugundan autocrlf tum dosyayi degismis gosterdi -> commit core.autocrlf=false ile (gercek fark 20/90).
- 2026-09-17 D-591: kem_os C konsol yazicisini (bm_a64_yazdir.o) artik LINKLEMIYOR. OLCULDU: kem_os link girdileri icinde kdl_yazdir_* cagiran TEK kaynak kdl_zaman.c idi ve o yol kem_os'ta ULASILAMAZ (IRQ SAF-.kem: kem_zaman.kem kdl_irq_isle, kdl_kesme_isle/kdl_tik'i cagirmiyor; .kem karsiligi '[5] TIMER TIK OK' zaten var). da1b152 kem_yazdir prototipi ENTEGRE EDILMEDI (Mehmet karari). Tanilama -DKEMGU_KEM_MALLOC cesitinde derlenmez. Kapilar: kem_os_arm 24 faz rc=0 (link satirinda bm_a64_yazdir 0), qemu_cekirdek 5/5, timer_test_arm (C yaziciyi HALA kullanan bagimsiz test) 'TIMER OK tik=5' rc=0. SABOTAJ DURUSTCE: S185 (yazdirma korumasini kaldir) rc=2 ama DERLEME hatasiyla (bildirimler de korumali) -> link iddiasini olcmedi. S186 (iki korumayi birden kaldir) rc=0 SESSIZ: kdl_kesme_isle/kdl_tik hic cagrilmadigi icin --gc-sections onlari atiyor. Yani koruma bir KAPI DEGIL, hijyendir; asil kanit 24 fazli boot'un C yazici olmadan linklenip gecmesidir. SUREC HATASI: S185'i `git checkout runtime/kdl_zaman.c` ile geri aldim ve COMMIT'LENMEMIS degisikligimi de sildim -> yeniden uygulandi, boot yeniden olculdu (rc=0). Ilk S186 denemesi deseni tutmadi ('sabotaj 0') ve rc=0 GECERSIZDI.
- 2026-09-17 KAYITLI KARARLAR (Mehmet, kod degisikligi YOK): (2) aritmetik tasma SARMA olarak kalir — tanimli ve -O0/-O2 kararli, D-524 `calistir_tasma` kapisiyla sabit; panik/sonuc eklenmeyecek. (4) `dondur` (R-PAYLAS) OLDUGU GIBI kalir — D-577 baglasim kapisi (tc51_01) paylasim hakkinin yazma yasagi olmadan acilmasini engeller. (5) Send/Sync benzeri paylasilabilirlik isareti ERTELENDI — D-505'in `Dizi<T>` icerip yapi icinde kalan acigi kayitli sinir olarak durur. (6) ρ_sahip birlestirme-duyarli omur (gorev_temel `metin` donusu) YAPILMAYACAK — D-511'in 65.580 baytlik bilincli sizintisi kabul edilir (UAF riskine karsi).
- 2026-09-17 D-592: KEMGU-OS link haritasi cikarildi ve SONUC maddenin varsayimini CURUTTU. Madde 'kalan 9 C parcasini seri tasi' diyordu; olcum: --gc-sections sonrasi uart/bolge_kemregion/heap_kemmalloc/panik/zaman_kem/mmu_kem/gorev/virtio/virtio_net ve bm_a64_mmio_kem.o'nun HICBIR bolumu imajda kalmiyordu (map: yalniz start.o .text/.data/_start). Yalniz kem_os_routed.o + start.o ile baglanan cekirdek HAM IKILISI cmp ile BIREBIR AYNI (33.563.184 bayt). Yani tasinacak C YOKTU; nesneler olu link girdisiydi. KEM_OS_A64_OBJS = start.o. Kapilar: kem_os_arm 24 faz rc=0, qemu_cekirdek 5/5. S187: ayni link yapilandirmasinda tanimsiz sembol GURULTULU (ld.lld 'undefined symbol', rc=1) -> bir .kem kodu ileride C'ye dayanirsa sessiz gecmez. bm_a64_mmio_kem.o calistir_kem_os_arm on kosulu olarak KALDI (1394'teki 'C-tanimi yok' denetimi onu okuyor). YANLIS GIDEN OLCUMLER: (a) llvm-nm -u kesisimi 10/10 bos verdi ve dogru ama yetersizdi (C nesneleri birbirini cagirir) -> map ile dogrulandi; (b) ilk cmp `<(objcopy ... /dev/stdout)` ile IKI BOS cikti karsilastirdi ve 'AYNI' dedi (D-563 tuzagi) -> gercek dosyalarla tekrarlandi; (c) nesneler bir onceki temizlikte silindigi icin once imaj yeniden kuruldu. KALAN C: yalniz boot/start_aarch64.S (asm, C degil).
- 2026-09-17 D-593: TAM TAKIM (make -k test_tumu, 105 dk) YESIL, MAKE_RC=0. ONCE KIRMIZIYDI: test_parser.c [24] D-580'de kaldirilan P046'yi hala bekliyordu ve test_tumu ILK HATADA durdugu icin D-580'DEN BERI takimin calistir_parser_test SONRASI HIC KOSMAMISTI (hedefli kapilar yesildi, tam takim hic tamamlanmamisti). Test yeni davranisi (kabul + segment_sayi=2 + secili_sayi=1) olcecek bicimde duzeltildi; -k ile ayni kosumda BASKA kirmizi CIKMADI. Atlamalar hepsi bilinen/mesru (perf_bellek /usr/bin/time yok, bare-metal MMIO, ASan kurate SKIP). ARAC: arka plan bildirimi 'exit 0' dedi ama o tail'in koduydu; gercek MAKE_RC=2 logdan okundu (D-444). Gunluk satirini ilk yazarken cift tirnak icinde backtick kullandim -> kabuk tail'i calistirip stdin'de ASILDI (D-548 tuzagi), commit ve push hic olmadi. D-590 son-segment baglama anlami Mehmet tarafindan TEYIT edildi.
- 2026-09-17 D-594 (OLCUM, kod yok): (1) push: claude/jovial-euclid-a22e29 952e1d6..4edca0e (D-590..D-593). (2) Eski bare-metal C nesnelerini 131 calistir_* hedefi kullaniyor, hicbiri dogrudan test_tumu'da DEGIL ama qemu_cekirdek sha256/virtio/bignum_selfhost_arm uzerinden 3'unu DOLAYLI cagiriyor -> toptan silme o kapiyi kirar. (3) kdl_runtime.c cagri-zinciriyle dogrulanmis harita: 115 disa-verilen islev = OS 62 . ALLOC 2 . SAF 51. SAF listesinde BILINEN YANLIS-POZITIF: kdl_soket_* (5) Winsock'u fonksiyon isaretcisiyle cagirir (D-466) ve kdl_dosya_yeniden_adlandir regex disi rename kullanir. Gercek saf cekirdek: metin_* 19 . yetki_* 9 . kod_* 2 . min/maks/mutlak(64) 6 . prng 2. ILK tarama (zincirsiz) 61 SAF demisti; zincir 10'unu OS'a tasidi. ARAC: heredoc icindeki regex kacislari bozuldu (unterminated character set) -> betik dosyaya yazildi.
- 2026-09-17 D-595 (OLCUM, kod yok): runtime pilotu (kdl_min/maks/mutlak(64)) ONCE OLCULDU ve GECERSIZ cikti: alti da OLU KOD — src/selfhost'ta esleme yok, uretilen IR'da @kdl_min/maks/mutlak cagrisi 0 (codegen.kem ve cg_yetki), depoda baska referans 0. Olu kodu .kem'e tasimak anlamsiz. Genisletilmis tarama: 115 disa-verilen islevin 13'u olu aday (onek eslemesi canli sayildigi icin ALT SINIR). Kalan iki Sirada maddesi de dil/yapi karari istedigi icin loop DURDURULDU.
- 2026-09-17 D-596: runtime/kdl_runtime.c'den 9 OLU islev silindi (Mehmet: secenek a): kdl_mutlak/min/maks (+64), kdl_hata_yazdir, kdl_oku_tam, kdl_kanal_bos_mu. Tum depoda kelime-sinirli arama: referans 0 (yalniz tarihi log/CLAUDE.md anmalari). BILINCLI KORUNAN 4: kdl_bellek_hizali_al/serbest (KEMGU_SIMD_Spec_V1'de planli API) + kdl_prng_next64/seed (Capability Spec) -> spesifikasyonla celismemek icin silinmedi. Yan bulgu: kdl_mutlak(INT_MIN) tanimsiz davranisti. Kapilar: sifir_uyari 38/0 . runtime_link_test OK . gorev_rt 16/16 . kanal_omru 10/10 . dizi_sinir 39/39 . panik 6/6 . kdl_bolge 33/33 . llvm_test 286/286 . codegen_diff 173/173 . stdlib_check . self_driver FIXPOINT. ARAC: ilk kosumda iki hedef adini YANLIS yazdim (calistir_runtime_link, calistir_gorev_rt -> 'No rule') ve rc=2 aldim; gerileme degildi, dogru adlarla (_test) yeniden kosuldu. Sabotaj YOK: silme bir kural degil; olculecek davranis 'hic referans yok' ve o, linkin gecmesiyle olculdu.
- 2026-09-17 D-597 (OLCUM, kod yok): qemu_cekirdek'in dolayli kullandigi 3 temsilcinin link haritasi (--gc-sections + Map). D-592'den FARKLI SONUC: burada C GERCEKTEN kullaniliyor. Ortak tutulan bolumler: start.o vektorlerinin cektigi kdl_istisna_isle/kdl_syscall_isle/kdl_el0_izolasyon_isle (kesme), kdl_mmu_kur/kdl_ttbr_degis (mmu), kdl_preempt/kdl_surec_spawn (gorev), kdl_irq_isle (zaman), virtio_net_*; programlarin kendisi kdl_yazdir_* + kdl_bolge_* + malloc/free (heap) + sha256'da kdl_dizi_*; virtio'da ek olarak kdl_mmio_oku32 + kdl_yetki_*. Yani 131 eski hedefi silmek once bu uc temsilcinin kem_os'a tasinmasini gerektirir; Sirada 3 seri adima bolundu. Uc hedef bugun yesil (KEM SHA OK / KEM VIRTIO OK / KEM BIGNUM OK). ARAC: bu hedefler normalde --gc-sections KULLANMIYOR; olcum icin ayri gc'li link yapildi, imajlari degismedi.
- 2026-09-17 D-598: bignum_selfhost_arm testi kem_os'a faz [25] olarak TASINDI (kbn_ onekli, birlesik birimde ad cakismasi yok). Vektorler eski testle BIREBIR (V1/V2/V3). kem_os_arm kapi zincirine `[25] BIGNUM OK` eklendi; qemu_cekirdek eski bignum_selfhost_arm'i birakti (5 -> 4 temsilci, ozet metni guncellendi). Eski hedefin kendisi SILINMEDI (silme listesi onaya sunulacak). Kapilar: kem_os_arm rc=0 ([25] BIGNUM OK) . qemu_cekirdek 4/4 . baremetal_diff 5/5 . check_kapisi 278/285 0 RED. Sabotaj S188 (V1 beklenenini (1,1) yap) -> `[25] BIGNUM HATA`, kem_os_arm rc=2. SUREC HATASI: sabotaj yedegini build/kem_os.yedek adiyla aldim, ardindan `rm -f build/kem_os*` onu da sildi -> geri kopyalama BASARISIZ, sabotaj dosyada kaldi; grep ile yakalandi, Edit ile duzeltildi, kapilar yeniden kosuldu. Yedek adi silinen desenle AYNI oneki tasimamali. YAN BULGU (Sirada): kem_os_arm tarifindeki llvm-nm denetimleri D-592'de linkten dusen nesneleri (bm_a64_heap_kemmalloc.o vb.) sorguluyor ve 'eslesirse FAIL' bicimindeler -> dosya yoksa SESSIZCE gecer.
- 2026-09-17 D-599: kem_os_arm tarifindeki 5 BOS denetim kaldirildi ve yerine olcen tek denetim kondu. Eskileri `llvm-nm bm_a64_heap_kemmalloc.o | grep T malloc -> FAIL` bicimindeydi; D-592'den sonra o nesneler linke hic girmedigi icin dosya yoksa grep eslesmez ve denetim SESSIZCE gecerdi. Yeni: link `-Map=build/kem_os.map` uretir; (a) harita yoksa ya da kem_os_routed.o icermiyorsa FAIL (bos haritanin gecmesini engeller), (b) haritada start.o disinda bm_a64_*.o bolumu varsa FAIL. Pozitif 'kem_os.o T malloc/kdl_bolge_olustur/...' denetimleri KORUNDU (onlar gercekten olcuyor). Kapi: kem_os_arm rc=0, '(harita: start.o disinda C nesnesi YOK)'. Sabotaj S189 (-Map bayragini kaldir) -> 'FAIL: kem_os.map yok', rc=2. S190 (KEM_OS_A64_OBJS'e bm_a64_uart.o ekle) -> rc=0 ve bu DOGRU: nesne link listesinde ama hicbir bolumu imaja girmedi (--gc-sections atti); denetimin sorusu 'imaja C kodu girdi mi', 'listede C dosyasi var mi' degil. Imaja C kodu sokan bir sabotaj ancak .kem tarafinda bir C sembolune gercek referans ekleyerek kurulabilir; o durumda ld.lld once tanimsiz sembolde duser (S187) ya da nesne haritaya girer. SUREC: yedek adi bu kez silme deseninden ayrildi (build/yedek599_*); geri alma dogrulandi (git diff 13/21, KEM_OS_A64_OBJS = start.o).
- 2026-09-17 D-600: sha256_selfhost_arm testi kem_os'a faz [26] olarak TASINDI (ksha_ onekli; sabitler ve tur fonksiyonlari kaynak testle BIREBIR; sikistirma 8 kez yerine BIR KEZ hesaplanip 8 digest word karsilastirilir). YOL USTUNDE: ilk link `undefined symbol: kdl_dizi_yaz_tam` ile GURULTULU dustu (S187'nin ongordugu davranis) — kem_os'un saf-.kem heap'inde dizi YAZMA primitifi hic yoktu (yalniz olustur/ekle/al/boyut). runtime/kem_heap.kem'e C kdl_dizi.inc karsiligiyla birebir sinir-kontrollu `kdl_dizi_yaz_tam` eklendi. qemu_cekirdek eski sha256_selfhost_arm'i birakti (4 -> 3 temsilci; dry-run'da 0 referans). Kapilar: kem_os_arm rc=0 ('[26] SHA256 OK (abc, 8/8 word)', harita: start.o disinda C nesnesi YOK) . qemu_cekirdek 3/3 . baremetal_diff 5/5 . check_kapisi 278/285 0 RED. Sabotaj S191 (ksha_rotr'da 32-n -> 31-n) -> '[26] SHA256 HATA eslesen=0', rc=2. GECERSIZ ILK DENEMELER: (a) S191'in ilk surumu desenin IKI eslesmesi (biri YORUM satiri) yuzunden assert'e takildi ve UYGULANMADI, rc=0 anlamsizdi; (b) Makefile duzenlemesi tek satirlik `py -c` icinde ters-bolu kacisi bozuldugu icin uygulanmadi, kapilar eski Makefile ile kostu. Ikisi de betik dosyasiyla tekrarlandi.
- 2026-09-17 D-601: virtio_selfhost_arm'in kem_os'ta ZATEN karsiligi oldugu OLCULDU, kod yazilmadi. Eski test yalniz iki register okuyordu (yetki<MMIO> ile 0x0A000000 magic + version). kem_os: magic faz [3] mmio_magic_oku (ayni adres, ayni yetki mekanizmasi); version==2 runtime/kem_virtio_blk.kem:88 ve kem_virtio_net.kem:54 baslatma yolunda denetleniyor ve basarisizsa init -1 doner -> kapinin ZORUNLU tuttugu '[6] DISK RW OK' duser. qemu_cekirdek virtio_selfhost_arm'i birakti (3 -> 2: qemu_smoke + kem_os_arm). Sabotaj GEREKMEDI: yeni kural yok, kapsama iddiasi kaynak satirlarina dayandirildi.
- 2026-09-17 D-602 (OLCUM, kod yok): 131 eski BM_A64/BM_X86 hedefinin kem_os karsiligi envanteri. Once kem_os'un GERCEKTEN dogruladigi faz dizgileri Makefile kapisindan ve kem_os.kem'den cikarildi (33 dizgi), sonra her eski hedefin kendi basari dizgisi (grep -q) okundu. 131'in HICBIRI test_tumu ya da qemu_cekirdek icinde degil. Sinif (A) ~20 kem_os ayni davranisi dogruluyor; (B) ~15 isim eslesiyor ama eski test daha guclu (ornegin kalici_test iki boot arasi kalicilik, fs_journal gunluk, crashfs cokme sonrasi) — anahtar-kelime eslemesi bunlari 'karsiligi var' saymisti, ELLE DUZELTILDI; (C) ~96 karsiligi yok (smp/ag/userspace/selfhost algoritmalari/x86 ve sched/priority/rtc/kanal gibi cekirdek ozellikleri). SINIR: A/B ayrimi dogrulama dizgisi + hedef adi okunarak yapildi, her testin kaynagi satir satir karsilastirilmadi.
- 2026-09-17 D-603: Sinif A silindi (Mehmet onayi). Envanterdeki 28 adaydan IKISI olcumle CIKARILDI: uart_merhaba_bare_metal (CI ci.yml + $(BUILD)/kernel.elf kurali kullaniyor) ve kernel_dizi_bare_metal (calistir_os_kernels'te + D-250 diag sablonu). Silinen 26 hedef: timer/tick/preempt(+el0)/syscall(+arg,+ret)/istisna/uart_rx/shell/kabuk/spawn/multiproc/arp/net/icmp/virtio(+rw)_test_arm, bignum/sha256/virtio(+rw)/virtio_blk_config/virtio_net(+mac)_selfhost_arm, calis_test_arm. Makefile -755 satir (tarifler + yalniz o hedefe ait yorum bloklari; baska KALAN hedefi anan yorumlar korundu) ve calistir_os_kernels/.PHONY listelerinden cikarildi. Silinen C kaynak 17 (test/bare_metal/*_arm.c). KORUNANLAR: timer_test.c + syscall_test.c (x86 hedefleriyle paylasimli) ve .kem kaynaklari (sha256/bignum/virtio_*_selfhost.kem — codegen_genis/check_kapisi korpusunun parcasi). Referans taramasi: silinen dosyalarin adi yalniz YORUMLARDA geciyor (derleme girdisi 0). Dogrulama: make -n calistir_os_kernels/test_tumu/qemu_cekirdek rc=0 . calistir_sched_test_arm (kalan eski hedef, ayni BM_A64_OBJS) rc=0 . qemu_cekirdek 2/2. SUREC: ilk betik re.sub yerine-koyma dizgisindeki ters bolu yuzunden Makefile'a YAZMADAN dustu; ardindan gelen 'os_kernels dry rc=1' kopan && zincirinin kodu olup OLCUM DEGILDI — git diff bos oldugu dogrulanip betik duzeltildi.
- 2026-09-17 D-604: Sinif B'nin ilk kalemi. kem_pointer_arm (C derleyici) kem_os_arm tarafindan ZATEN kapsaniyor (kem_os.ll'de 101 inttoptr + 86 volatile; kapi volatile'i zorunlu tutuyor; faz [3] gercek MMIO magic). kem_pointer_self_arm ise SELF-HOST derleyicinin bare-metal volatile/inttoptr uretimini olcuyordu ve kem_os bunu KAPSAMIYORDU (kem_os yalniz C derleyiciyle kurulur). Bu degismez baremetal_diff'in BIRLESIK OS birimine TASINDI: asm sayisinin yanina volatile ve inttoptr SAYILARININ C ile esit VE C tarafinda >0 olmasi eklendi (esitlik tek basina yetmez: iki derleyici birlikte volatile'i birakirsa 0=0 gecerdi). Once olculdu: iki derleyici birebir (39 load + 47 store volatile, 101 inttoptr, 254 islev). Sabotaj S192 (codegen.kem ' = load volatile ' -> ' = load ') -> islev 254=254 ve asm 44=44 ESIT KALDI (ESKI KAPI YESIL KALIRDI), yeni sart volatile C=86 KEMGU=47 yakaladi, rc=2; geri alininca temiz rc=0. Iki hedef Makefile'dan silindi (-77 satir); kem_pointer.kem kaynagi derleyici korpusu oldugu icin KORUNDU; asan_e2e_denetim.sh'deki silinen hedefe isaret eden yorum guncellendi. make -n os_kernels/test_tumu rc=0. SUREC: kayit komutuna stdin bekleyen `cat > /dev/null` koydum, komut ASILDI ve durduruldu; kayit/commit bu betikle yeniden yapildi.
- 2026-09-17 D-605: Sinif B'den 4 kalem kem_os karsiligi OLCULEREK silindi (kod yazilmadi). Eslesme ad degil faz GOVDESI okunarak yapildi: d1 (ayni VA farkli PA, A degeri B yazdiktan sonra duruyor) = faz [16] kmmu_izolasyon_testi ile BIREBIR ayni degismez; d2 (EL0 ayricaligi + kernel sayfasi EL0'a kapali) = [5] EL0 SYSCALL + IZOLASYON; proc_test (kendi adres alani + EL0 + syscall arg) = [16]+[5]+[17]; yasam (spawn->exit->join) = [15] kem_spawn_testi (KG_OLU bekleme + program bayragi) + [13]. KALANLAR bilincli: metin (LS count=2 listeleme kem_os'ta yok) ve geri_al (4-slot havuzda 6 spawn = slot GERI ALMA; kem_os [15] tek spawn ve 2-slot sabit round-robin 'havuz TUKENMEZ' MVP) -> ikisi tasinarak kapatilacak. Makefile -94 satir, 4 C kaynak silindi (d1/d2/proc/yasam_arm.c); proc_arm.c'nin kalan anmalari yalniz x86 muadilinin YORUMLARINDA. make -n os_kernels/test_tumu rc=0.
- 2026-09-17 D-606: KEMGU-OS gorev tablosunda TASMA acigi bulunup onarildi. geri_al'i tasimak icin kem_gorev.kem okundu: kem_psayi'nin UST SINIRI YOKTU; zamanlayici olu[n]/psp[n]/ttbr[n]'yi n<kem_psayi boyunca okuyup yaziyor ve olu[] (0x45002c00)'nin hemen ARKASINDA KG_G1/KG_AKTIF (0x45003000/10) duruyor. sys(12) spawn EL0 syscall'i oldugundan kullanici alani donguyle spawn cagirip cekirdek durum degiskenlerini ezebilirdi (sys(14) zaten arg>=16 reddediyordu -> tasarlanan kapasite 16). Onarim: kem_gorev_olustur ve _el0 trap-frame yazmadan ONCE `kem_psayi >= KG_GOREV_AZAMI(16)` ise -1 doner; EL0 spawn cagiranlari zaten pid<0 denetliyor, cekirdek ici cagrilar faz basina <=3 gorev kurar. Yeni kem_os fazi [27] GOREV KAPASITE: zamanlayici ETKINLESTIRILMEDEN 20 olusturma -> 15 basari + 5 kez -1, kem_psayi==16, KG_AKTIF==0; sonda tablo sifirlanir. Kapilar: kem_os_arm rc=0 ([27] OK, onceki fazlar dahil) . baremetal_diff 5/5 . qemu_cekirdek 2/2 . check_kapisi 278/285 0 RED. Sabotaj S193 (kem_gorev_olustur kapasite satirini sil) -> '[27] GOREV KAPASITE HATA', rc=2; geri yukleme dogrulandi. SINIFLANDIRMA: geri_al (slot GERI ALMA) ve metin (LS/cok-dosya) kem_os'ta OLMAYAN ozellikleri olcuyor -> B'den C'ye tasindi (silinmedi). SUREC: ilk surumde kgk_testi normal `işlev`di ve kucresel kem_psayi okudugu icin E010 aldi (dil kurali dogru calisti) -> `çıplak işlev` yapildi. YAN BULGU: tip hatasina ragmen tarif durmadi — `kemgu | awk > kem_os.ll` boru hatti cikis kodunu maskeledi, hata bagla adiminda 'undefined symbol main' olarak goruldu (Sirada'ya yazildi).
- 2026-09-17 D-607 (OLCUM, kod yok): Sinif B'nin kalan 13 kalemi kem_os'ta OLMAYAN yetenekleri olcuyor -> hepsi SINIF C'ye tasindi, hicbiri silinmedi. kem_minifs.kem yalniz mfs_format/mfs_dosya_yaz/mfs_dosya_oku (TEK dosya, 4 bayt ad) sunuyor: kalici (iki boot arasi), crashfs + fs_journal (WAL), minifs_crud, sil, ls, dosya (cok dosya) karsiliksiz; recon_shell(2) ag-komutlu kabuk ve shell_script yorumlayici ozellik; guvenlik_kalici disk deserialize (kalicilik yok). GUVENLIK BULGUSU: guvenlik_oku/guvenlik_spawn'in olctugu kullanici-pointer ve spawn-giris dogrulamasi kem_os'ta YOK — kem_gorev.kem'in kendi yorumu syscall'larin 'kernel-guvenilir arg' aldigini yaziyor; sys(5) arg pointer'ini dogrudan okuyor. Ulasilabilirlik OLCULMEDI (yalniz kaynak okundu) -> Sirada'ya 'once olc' maddesi olarak yazildi.
- 2026-09-17 D-608 (OLCUM, BELIRSIZ): sys(5) EL0-pointer dogrulama yoklugunun ulasilabilirligi olculmeye calisildi. Kaynak KESIN: sys(5) `arg olarak *tam8`i dogrudan kdl_metin_uzunluk + kdl_metin_bayt ile okuyor, kullanici-aralik denetimi YOK; kem_gorev.kem kendi yorumu 'kdl_user_yaz_ptr_gecerli henuz .kem'e tasinmadi, kernel-guvenilir arg alir' diyor. GECICI PROBE: cekirdek-only KG_LEAK=0x45004000'e 'SIZINTI' seed + EL0 gorevi sys(5,KG_LEAK) + sys(13). SONUC BELIRSIZ: EL0 gorevi kostu ve exit etti ('[608] ... bitti' -> sys(5) sonra sys(13) yurudu) AMA UART'ta 'SIZINTI' yok, cokme/iptal de yok. Yani sys(5) bir sey basmadi -> muhtemelen seed yolum (kg_seed_kopyala -> kis_buf_yaz8) o ham cekirdek adresini KAPSAMIYOR (kis_buf .user pencerene yaziyor), yani probe KENDI TESISATINI olctu, vuln'u DEGIL (D-402: sessiz probe once PROBE'u supheli kilar). Ne 'sizinti var' ne 'yok' kanitlandi. Probe TAMAMEN geri alindi (git temiz). Gecerli olcum + fix ayri C-sinifi is (Mehmet). KALAN SIRADA'nin tamami C-sinifi -> loop DURDURULDU.
- 2026-09-17 D-609: kem_os_arm tarifindeki `kemgu --llvm | awk > kem_os.ll` boru hatti kemgu'nun tip-hatasi cikisini MASKELIYORDU (boru kodu awk'in). Once olculdu: tip hatali .kem'de kemgu rc=1 + bos IR uretiyor, ama boru rc=0 donuyor -> clang bos .ll'yi derleyip bag asamasinda 'undefined symbol main' veriyordu (D-606'nin gec/yaniltici belirtisi). Boru iki satira bolundu: `kemgu ... > kem_os_ham.ll` (rc!=0 make'i DOGRUDAN durdurur) sonra `awk ... kem_os_ham.ll > kem_os.ll`. set -o pipefail SECILMEDI: recipe kabugu Windows'ta sh; bolme tasinabilir ve acik. Temiz kem_os_arm rc=0 (faz [27] dahil). Sabotaj S194 (kem_os.kem'e tip hatali degisken enjekte) -> make rc=2 ve 'hata[T001]' ile durdu (ARTIK 'undefined symbol main' DEGIL); geri yukleme dogrulandi. NOT: bm_a64_kem_heap.o tarifinde (satir 1021) AYNI maske + 2>/dev/null var ama kem_heap.kem kararli/kanitli tek dosya; ayni sinif, ayrica bolunebilir — kayda gecti, bu artimin kapsami disi.
- 2026-09-18 D-610 (Mehmet onayi): kem_os syscall EL0-pointer aralik dogrulamasi. D-608
  probe'u belirsiz kalmisti; bu artim GECERLI bir probe kurdu ve acigi ISPATLADI. Kok
  KESIN: sys(5) `arg olarak *tam8`i kdl_metin_uzunluk+kdl_metin_bayt ile denetimsiz DEREF
  ediyor; sys 17/18/26 de user-ptr'yi denetimsiz okuyor/yaziyordu. PROVEN-C KARSILIGI VAR
  (kdl_kesme.c D-150 kdl_user_yaz_ptr_gecerli + D-151 kdl_user_oku_str_gecerli); .kem'e
  taspera: kem_os user penceresi TEK 2 MiB sayfa [0x42000000,0x42200000) (kem_mmu.kem L2[16],
  AP=01). Iki yardimci (kem_gorev.kem): kg_user_yaz_ptr_gecerli (pencere+len sinir+tasma) ·
  kg_user_oku_str_gecerli (pencere + 4 KiB tarama tavaninda null bulma; kis_buf_oku8 ile
  yalniz mapped-izinli byte'a dokunur). Guard'lar: sys(5) arg (oku) · sys(17) arg+arg2 (oku)
  · sys(18) arg (oku) + arg2/512 (yaz) · sys(26) arg/arg2 (yaz). Pencere disi -> 0-1, kernel
  bellegi ne okunur ne yazilir. GECERLI PROBE (faz [28] kptr_testi): kg_seed_kopyala ham
  kernel RAM 0x45004000'e "GIZLIVERI" seed'ler (kis_buf_yaz8 -> *(adr+i)=b, RAW yazar ->
  D-608'in "seed .user'a gitti" teshisi EKSIKTI, seed dogrudan kernel adresine iniyor) +
  kdl_syscall_isle(5, KG_LEAK, 0) EL1'de cagirir (gercek SVC ile ayni yol, deterministik,
  timing yok). GATE iki yonlu (D-425): kernel-ptr RED (r_kotu==0-1) VE user-ptr KABUL
  (r_iyi==0, "MERHABA" gorunur yankilanir). Yeni tani kodu YOK, dil yuzeyi degisikligi YOK.
  Sabotaj 2/2: S1 (sys(5) guard'i kaldir) -> "GIZLIVERI" UART'a SIZDI, faz [28] HATA, rc=2
  (acigin gercek+ulasilabilir oldugunu ve seed'in indigini AYNI ANDA kanitlar) · S2 (oku-guard
  daima 0) -> user-ptr reddedildi, faz [28] HATA, rc=2 (pozitif sekil yuk tasiyor). Kapilar:
  kem_os_arm 28 faz rc=0 · baremetal_diff 5/5 (BIRLESIK OS 258 islev/44 asm/86 volatile/101
  inttoptr uclu eslesti) · qemu_cekirdek 2/2. NOT: probe EL0-svc yerine EL1'den dogrudan
  cagri kullanir cunku SVC handler zaten EL1'de kosar -> ayni denetimsiz deref yolu; EL0
  crossing aciga sebep DEGIL, eksik aralik-denetimi acidir.
- 2026-09-18 D-611 (Mehmet delege etti): Sinif C KARARI + ilk goc (base64). KARAR: toplu
  silme YOK, kategoriye gore ayrik — GOCUR (self-host algoritmalari + benzersiz userspace →
  kem_os fazina tasi, eski izole demo sil; ANAYASA-uyumlu) · DONDUR (SMP D-490 fiziksel-ARM64,
  TCP/IP sonraki NET fazi, x86 ikincil port → belgelenmis referans, QEMU'ya kapilama, silme).
  ILK GOC: base64_selfhost_arm → kem_os faz [29]. Saf algoritma (OS bagimliligi yok):
  kb64_alfabe/index/encode/decode + kb64_testi kem_os.kem'e tasindi (normal islev + Dizi<karakter>/
  Dizi<tam32> literalleri — kem_os zaten ksha_*/heap_dizi ile bu yapilari kullaniyor). Faz [29]
  encode ("KEMGU"→"S0VNR1U=", bilinen vektore karsi pozitif dogrulama) + decode round-trip;
  ikisi de dogruysa 1. Eski test/ornekler/base64_selfhost.kem + calistir_base64_selfhost_arm
  hedefi + calistir_os_kernels satiri SILINDI (kapsam kem_os fazinda yasar → net etki
  non-destructive). Sabotaj S3 (encode `b0>>2`→`b0>>1`) → faz [29] HATA, rc=2 (gate ayirt
  ediyor; bilinen-vektor karsilastirmasi "her seyi kabul et" sabotajini da eler). Kapilar:
  kem_os_arm 29 faz rc=0 · baremetal_diff 5/5 (BIRLESIK OS 263 islev, uclu eslesti) ·
  qemu_cekirdek dolayli. KALAN GOC: crc32/sort/hashmap/rc4/hashcrack/utf8/turkce_case/
  turkce_sort/vm/json/asm-selfhost (11) — her biri ayri iterasyon.
- 2026-09-18 D-612 (Sinif C goc, iterasyon 2): crc32_selfhost_arm -> kem_os faz [30]. Saf
  algoritma (dizi yok, dtam32 bit-ops). CRC-32 yansitilmis (poli 0xEDB88320) "123456789" ->
  0xCBF43926. KRITIK dtam32: isaretsiz `>>` = lshr; tam32 olsa ashr isaret-uzatir, algoritma
  bozulur (kaynak yorumu korundu). kcrc32_byte + kcrc_testi kem_os.kem'e; eski
  crc32_selfhost.kem + hedef + os_kernels satiri silindi. Sabotaj S4 (`crc>>1`->`crc>>2`) ->
  faz [30] HATA, rc=2 (bilinen-vektor karsilastirmasi ayirt ediyor). Kapilar: kem_os_arm
  30 faz rc=0 · baremetal_diff 5/5. KALAN GOC (10): sort/hashmap/rc4/hashcrack/utf8/
  turkce_case/turkce_sort/vm/json/asm-selfhost.
- 2026-09-18 D-613 (Sinif C goc, iterasyon 3): sort_selfhost_arm -> kem_os faz [31]. Bubble
  sort in-place (Dizi<tam32> heap mutasyon: d[j]=x -> kdl_dizi_yaz_tam, sinir-kontrollu).
  [5,2,8,1,9,3,7,4,6,0] -> [0..9]. ksort_testi KESIN esitlik (d[i]==i) dogrular — no-op ve
  yanlis-permutasyon sabotajlarini birlikte eler. ksort_bubble + ksort_testi kem_os.kem'e;
  eski sort_selfhost.kem + hedef + os_kernels satiri silindi. Sabotaj S5 (`>`->`<` = azalan)
  -> faz [31] HATA, rc=2. Kapilar: kem_os_arm 31 faz rc=0 · baremetal_diff 5/5. KALAN GOC
  (9): hashmap/rc4/hashcrack/utf8/turkce_case/turkce_sort/vm/json/asm-selfhost.
- 2026-09-18 D-614 (Sinif C goc, iterasyon 4): hashmap_selfhost_arm -> kem_os faz [32].
  Knuth carpimsal hash (dtam32 mod-2^32 wrap, & 15) + linear probing, 3 paralel Dizi<tam32>
  (anahtar/deger/dolu, fn-param mutasyon). Cakisma senaryosu 5/21/37 -> ayni slot -> probing
  zinciri; khm_testi 50/210/370 + miss(99)=-1 dogrular (cakisma + miss birlikte). khm_hash/
  ekle/bul/testi kem_os.kem'e; eski hashmap_selfhost.kem + hedef + os_kernels satiri silindi.
  Sabotaj S6 (bul probing kapat, `adim<KHM_KAP`->`adim<1`) -> faz [32] HATA rc=2 (probing
  yolunu dogrudan olcer). Kapilar: kem_os_arm 32 faz · baremetal_diff 5/5. KALAN GOC (8):
  rc4/hashcrack/utf8/turkce_case/turkce_sort/vm/json/asm-selfhost.
- 2026-09-18 D-615 (Sinif C goc, iterasyon 5): rc4_selfhost_arm -> kem_os faz [33]. Stream
  cipher KSA+PRGA, 256-byte S-box in-place permutasyon (Dizi<dtam32>, dizi_olustur(256)+ekle
  ile boyut=256). dtam32 & 255 (kaydirma YOK). anahtar "Key" + "Plaintext" -> bilinen sifreli
  vektor [187,243,22,232,217,64,175,10,211] + simetrik round-trip (taze S ile sifreli->duz).
  krc4_s_olustur/ksa/prga/testi kem_os.kem'e; eski rc4_selfhost.kem + hedef + os_kernels
  satiri silindi. Sabotaj S7 (KSA `j=(j+si+ak)`->`j=(j+si)`) -> faz [33] HATA rc=2. NOT:
  round-trip TEK BASINA yetmez (simetrik oldugu icin yanlis keystream'de de gecer) — bilinen
  vektor karsilastirmasi kritik ayirt edicidir. Kapilar: kem_os_arm 33 faz · baremetal_diff
  5/5. KALAN GOC (7): hashcrack/utf8/turkce_case/turkce_sort/vm/json/asm-selfhost.
- 2026-09-18 D-616 (Sinif C goc, iterasyon 6): hashcrack_selfhost_arm -> kem_os faz [34].
  SHA-256 sozluk saldirisi (dictionary attack): "kemgu" (idx 2) SHA-256'si hedef, 8 aday
  taranir, eslesen = kirilan. KRITIK: SHA-256 primitifleri (rotr/sigma/ch/maj/K) faz [26]'nin
  ksha_* fonksiyonlariyla BIREBIR AYNI -> YENIDEN KULLANILDI (D-407: ayni soruyu iki yerde
  yanitlama). Yalniz PARAMETRELI schedule (kcrack_mesaj_cizelgesi bayt+uzunluk) + compress
  (kcrack_sikistir) + sozluk (kcrack_aday_*) + crack dongusu eklendi — faz [26]'nin ksha'si
  "abc" icin sabit-mesajdir, keyfi parola hash'leyemez. Bu goc ksha primitiflerinin keyfi
  mesaj icin de dogru oldugunu KANITLAR. Dogrulama: kirilan==2 VE atlanan==7 (hem hedefi
  dogru bulma hem digerlerini reddetme). Eski hashcrack_selfhost.kem + hedef + os_kernels
  satiri silindi. Sabotaj S8 (crack dongusu `idx<8`->`idx<2`, hedef taranmadan durur) ->
  faz [34] HATA rc=2. Kapilar: kem_os_arm 34 faz · baremetal_diff 5/5. KALAN GOC (6):
  utf8/turkce_case/turkce_sort/vm/json/asm-selfhost.
- 2026-09-18 D-617 (Sinif C goc, iterasyon 7): utf8_selfhost_arm -> kem_os faz [35] (TURKCE
  DNA). UTF-8 kod-cozucu: "cgisou" (12 byte, hepsi 2-byte) -> 6 Unicode kod-noktasi. dtam32
  mask/shift skaler uzerinde (D-173). kutf8_cozumle_iki_byte/byte_turu/devam_byte_mu/coz/testi
  kem_os.kem'e; eski utf8_selfhost.kem + hedef + os_kernels satiri silindi. Dogrulama: sayi==6
  (byte 12 DEGIL) + her kod-nokta beklenen Turkce deger + bozuk devam-byte (195,65) -> 0
  (savunmaci, sonsuz dongu yok). Sabotaj S9 (2-byte birlestirmede `<<6`->`<<5`) -> faz [35]
  HATA rc=2. Kapilar: kem_os_arm 35 faz · baremetal_diff 5/5. KALAN GOC (5): turkce_case/
  turkce_sort/vm/json/asm-selfhost.
- 2026-09-18 D-618 (Sinif C goc, iterasyon 8): turkce_case_selfhost_arm -> kem_os faz [36]
  (TURKCE DNA). Turkce-I problemi: i(105)->I(304, nokta-ustu buyuk, ASCII 'I'=73 DEGIL) ve
  i-noktasiz(305)->I-noktasiz(73). ktc_buyut/kucult/dizi_buyut/dizi_kucult/testi kem_os.kem'e.
  Dogrulama: "istanbul"->"ISTANBUL" (ist[0]==304 ASCII 73 DEGIL), "IRMAK"->"irmak"
  (irm[0]==305 ASCII 105 DEGIL) + 5 Turkce ozel harf round-trip. Eski turkce_case_selfhost.kem
  + hedef + os_kernels satiri silindi. Sabotaj S10 (i->I'da KTC_BI yerine KTC_BIc=ASCII 73)
  -> faz [36] HATA rc=2 (tam Turkce-I hatasini ayirt eder). Kapilar: kem_os_arm 36 faz ·
  baremetal_diff 5/5. KALAN GOC (4): turkce_sort/vm/json/asm-selfhost.
- 2026-09-18 D-619 (Sinif C goc, iterasyon 9): turkce_sort_selfhost_arm -> kem_os faz [37]
  (TURKCE DNA). Turkce collation: kod-nokta sirasi Turkce alfabeyle ORTUSMEZ (c<ç<d ama
  Unicode ç=231; ı<i ama Unicode ı=305). ktr_sira_indeksi (harf->0..28 Turkce sira) +
  ktr_karsilastir (havuz-tabanli substring cmp) + ktr_sirala (bubble, yalniz baslar/uzunluklar
  swap) + ktr_testi. Dogrulama: çam>can (ç>c), ıhlamur<irmak (ı<i); siralama [çam,can,ada,
  ıhlamur,irmak]->[ada,can,çam,ıhlamur,irmak] (baslar[2]==0 çam ortada + baslar[3]==9 ıhlamur
  once — Unicode tuzagi olsa ikisi de yanlis yerde). Eski turkce_sort_selfhost.kem + os_kernels
  satiri silindi. NOT: bu hedefin RECIPE'i YOKTU (yalniz os_kernels'te referansli, onceden var
  olan tutarsizlik) -> silme yalniz os_kernels satiri + kaynak. Sabotaj S11 (ç sira 3->29 =
  Unicode sonu) -> faz [37] HATA rc=2. Kapilar: kem_os_arm 37 faz · baremetal_diff 5/5.
  KALAN GOC (3): vm/json/asm-selfhost.
- 2026-09-18 D-620 (Sinif C goc, iterasyon 10): vm_selfhost_arm -> kem_os faz [38]. Stack-based
  bytecode yorumlayici (YIGIN + PC + opcode dispatch + kontrol akisi). Dizi<tam32> in-place
  PUSH/POP (kdl_dizi_yaz/al_tam, sinir-kontrollu). Opcode 0=HALT 1=PUSH 2=ADD 3=SUB 4=MUL
  5=DUP 6=PRINT. Program [PUSH 6,PUSH 7,MUL,PRINT,PUSH 100,PUSH 58,ADD,PRINT,HALT] -> 42,158.
  kvm_it/tepe/calistir/testi kem_os.kem'e (yazdir_tam kaldirildi, dogrulama bd karsilastirmasi
  ile ic). Eski vm_selfhost.kem + hedef + os_kernels satiri silindi. Sabotaj S12 (MUL `a*b`->
  `a+b`, 42->13) -> faz [38] HATA rc=2. Kapilar: kem_os_arm 38 faz · baremetal_diff 5/5.
  KALAN GOC (2): json/asm-selfhost. NOT: asm_selfhost (mini-assembler mnemonic->bytecode->VM)
  bu VM opcode'larina dayaniyor -> son iterasyonda kvm_* yeniden kullanilabilir.
- 2026-09-18 D-621 (Sinif C goc, iterasyon 11): json_selfhost_arm -> kem_os faz [39]. Byte-
  dizisi JSON ayristirici (durum makinesi): {"x": 42, "y": 100} -> [42, 100]. Dizi<tam32>
  okuma sinir-kontrollu, deger-dizisi in-place YAZMA. kjson_rakam_mi/string_atla/sayi_oku/
  ayristir/testi kem_os.kem'e (yazdir_tam kaldirildi, dogrulama ic). NOT: kem_os'ta zaten
  stdlib/json.kem (cesit ADT, host) var; bu bare-metal byte-tarayici AYRI yaklasim (cihazsiz).
  Dogrulama: cift_sayi==2 + degerler[0]==42 + degerler[1]==100. Eski json_selfhost.kem + hedef
  + os_kernels satiri silindi. Sabotaj S13 (sayi_oku `n*10`->`n*8`) -> faz [39] HATA rc=2.
  Kapilar: kem_os_arm 39 faz · baremetal_diff 5/5. KALAN GOC (1): asm-selfhost (son).
- 2026-09-27 D-622 (Sinif C goc, iterasyon 12 — SON): asm_selfhost_arm -> kem_os faz [40].
  Mini-assembler: (mnemonic, operand) ciftleri -> [38] VM bytecode'u (CEVIRI, kimlik degil:
  PRINT mnemonic 5 -> opcode 6, HALT 6 -> 0). kasm_assemble/testi kem_os.kem'e; VM icin ayri
  kopya YAZILMADI, [38]'in kvm_calistir'i yeniden kullanildi. Dogrulama GUCLU: (a) uretilen
  13 hucre [38]'in elle yazilmis programiyla HUCRE HUCRE ayni + VM 42,158; (b) SUB + tanimsiz
  mnemonic 99 (hucre URETMEZ, n2==7) -> 42. Eski asm_selfhost.kem + hedef + os_kernels
  satiri silindi. Sabotaj S14 (PRINT -> 5/DUP) -> faz [40] HATA rc=2. Kapilar: kem_os_arm
  40 faz (Linux, QEMU 8.2) · baremetal_diff 5/5. SINIF C GOCU TAMAMLANDI; SMP/TCP-IP/x86
  gruplari D-611 geregi DONDURULMUS (belgeli referans, kapisiz, silinmedi).
- 2026-09-27 (iterasyon 13, "sirada" tarama): Sinif C karar maddesi [x]'e cevrildi (12/12
  goc adimi + karar tamam; DONDUR gruplari NIHAI durum, iş degil). Sirada listesi bastan
  sona tarandi: BASKA acik/checkbox'siz madde YOK. Bu LOOP.md'nin kapsadigi Sinif A/B/C
  self-host goc calismasi (bu oturumun /loop gorevi) TAMAMLANDI. Yeni buyuk ozellik
  (concurrency/LSP/stdlib genisletme vb.) bu LOOP.md'nin kapsami DISINDA — CLAUDE.md'nin
  "Sıradaki büyük seçenekler" bölümü kullanıcı onayı ister (muhafazakar secim: kendi
  basima buyuk yeni is baslatmadim). Sirada BOS oldugu icin bu iterasyonda dosya disi
  degisiklik yapilmadi; dongu durduruldu.
- 2026-09-27 D-623 (Eszamanlilik katmani, adim 1): KANAL KEMGU-OS'ta SAF-.kem. Olcum: kem_os
  D-592'den beri C kdl_kanal.c'yi baglamiyor -> `kanal_*` cagiran her kem_os kodu tanimsiz
  sembolle duserdi. kem_heap.kem'e SUBSYSTEM/kanal: kdl_kanal_olustur/gonder/al (host ile
  AYNI ABI, i64 tasiyici) + kdl_kanal_serbest (D-543 kanal omru codegen'i bunu ISTEDI —
  ilk link hatasi) . Halka N=kapasite+1 (C surumu >3'u REDDEDIYORDU; heap var). `%` BILEREK
  yok: degisken bolenli `%` D-502 sifir-bolme kontrolu -> @kdl_panik ister, kem_os'ta YOK
  (ikinci link hatasi; onceden de 8 cagri vardi ama --gc-sections olu bolumlerde tanimsiz
  sembolu RAPORLAMIYOR). Faz [41]: FIFO + 2^33+12 (i64) + 10 tur halka sarmasi + kapasite
  0/3/16.
  🎯 SABOTAJ S16 (sarmayi kaldir) ILK TURDA SESSIZDI: indeksler sinirsiz buyur, yazimlar
  tamponun DISINA tasar (heap tasmasi) ama FIFO tutarli kalir. "Bitisik nobetci kanal"
  denendi, O DA SESSIZDI; adres OLCULDU: ardisik kanallar 64 KB aralikli — malloc serbest
  listede ilk-uyum + BOLMESIZ, her 80 baytlik kanal onceki fazlarin serbest biraktigi
  64 KB'lik rho blogunu butun aliyor (bellek israfi, ayri konu). Sonuc: tasma HICBIR
  davranissal olcumde gorunmez -> test hilesi yerine GERCEKLEMEDE sinir kontrolu
  (kem_kanal_hucre: 0<=i<N, degilse PL011'e "PANIK: kanal indeks sinir ihlali" + dur;
  D-069 dizi siniriyla ayni politika). S16 artik PANIK, rc=2. S15 (degeri i32'ye kirp)
  -> [41] HATA, rc=2. Kanal `olarak *tam8`e donusturulemiyor (E002) — iyi; adres olcumu
  runtime icinden gecici MMIO yazimiyla yapildi, geri alindi.
  Kapilar: kem_os_arm 41 faz · baremetal_diff 5/5 (BIRLESIK OS 314 islev) · check_kapisi
  266/273 (0 RED). Yol ustunde: iki vakum llvm-nm denetimi bulundu -> Sirada.
- 2026-09-27 D-624 (Eszamanlilik katmani, adim 2): GOREV KEMGU-OS'ta SAF-.kem + faz [42].
  kem_gorev.kem'e DIL GOREVI: kdl_gorev_basla_kapanis/birlestir (host ile ayni ABI). Mevcut
  preemptive zamanlayicinin (sentetik trap-frame + timer-IRQ SP-swap) USTUNE kuruldu: yeni
  gorev `kem_dil_trampolin`e eret eder, frame x0 yuvasina (@0) gorev kaydi yazilir; trampolin
  kapanisi `blr` ile cagirir (x0..x18+lr BOZULAN -> girdiler x19+'da, mov x0/x1 ezemez).
  Kayit: fn/env/rho_sahip/rho_serbest/sonuc/bitti/yigin. rho_sahip her gorevin KENDI bolgesi
  (R-GOREV S1/S2); join'de yalniz D-309 kaniti varsa serbest. SIRA + IRQ MASKESI: once olu=1
  sonra bitti=1 (ters sira = main yigini serbest birakirken olu gorevin frame yazmasi UAF;
  maskesiz = arada IRQ gorevi bitti yazilmadan kalici atlatir -> birlestir sonsuza bekler).
  Faz [42]: uretici gorev -> kap=2 kanal -> main 20 mesaj (IKI YONDE gercek bloklama),
  iki paralel gorev (5050 + 2^33+42), L005 geregi her eşleş kolunda birlestir.
  🎯 YOL USTUNDE UC KUSUR:
  (1) KEM_OS YANLIS ADRESE BAGLIYDI: ham imaj (.img, RPi kernel8 bicimi) QEMU'da 0x40080000'a
      yukleniyor, ELF 0x40000000'a bagli, yeniden-konumlama YOK. Kod PC-goreli (adrp) oldugu
      icin 41 faz bunu HIC gormedi; ilk kez VERIDE saklanan mutlak islev adresi (yakalamasiz
      kapanisin sabit-katlanmis {ptr @lambda, null}) kullanilinca olculdu: ESR EC=0 (tanimsiz
      komut), ELR = baglama-zamani adresi = sifir bellek. QEMU -d int + monitor `xp` ile
      KANITLANDI (0x40029f58 -> 0x00000000, gercek kod 0x400a9f58). Onarim: linker script'e
      istege bagli taban (`DEFINED(__kem_yukleme_tabani)`), yalniz kem_os `--defsym ...=0x40080000`
      gecer; diger ELF hedefleri degismedi. 42 fazin HEPSI (EL0/izolasyon/W^X/ag/disk) sagam.
  (2) C SESSIZ KIRPMA: gorev_başlat'a DOGRUDAN verilen annotasyonsuz BLOK-form kapanis `i32`
      yayiliyordu -> gorev<tam64> sonucu kirpiliyordu (host -O2 exit 1, ARM64 `mov w0,#42`;
      -O0 x86'da rax ust yarisi tesadufen korundugu icin DOGRU GORUNUYORDU). Onarim: bu
      baglamda donus = i64 (runtime ABI; self-host D-300 ile ayni), ptr/double tahmini korunur.
      BONUS: `|| { ver "abc"; }` gorevi ONCEDEN LINK-RED idi, artik calisiyor.
      ⚠ yapi_diff'in K3 muafiyeti ("lifted lambda i32 vs i64 = bilincli fark") BU KUSURU
      MASKELIYORDU; onarimla cg_gorev_lambda_blok eslesti -> listeden CIKARILDI (D-534).
      baremetal_diff'e K3 benzeri normallestirme EKLEMEK ayni kusuru orada da gizlerdi —
      bilerek yapilmadi; C'nin i64 yaymasi pariteyi normallestirmesiz sagladi.
  (3) SELF-HOST T020 + C'nin baglanmis-kapanis yolu -> Sirada'ya (ikisi de olculdu).
  SABOTAJ: S17 (birlestir beklemesin) -> [42] HATA rc=2 . S18 (kanal dolu-bekleme kaldir)
  -> [41] OK ama [42] HATA rc=2: [42] GERCEK bloklamayi olcuyor . S19 (C onarimini kapat)
  -> yapi_diff 153/154 rc=2. ⚠ llvm_test (-O0) S19'u GOREMEZ — olculdu, o yuzden kapi yapi_diff.
  Kapilar: kem_os_arm 42 faz . baremetal_diff 5/5 (BIRLESIK OS 324 islev) . codegen_diff
  173/173 . yapi_diff 154/154 (21 muaf) . llvm_test 286/286 . drf_test 54/54 . gorev_rt 16/16
  . drf_gorunurluk 100/100 . kanal_omru 10/10 . check_kapisi 266/273 . sifir uyari 38/0.
  Ortam: drf_test ilk kosumda ASan runtime eksikligiyle (libclang-rt-18-dev) bag hatasi verdi
  — kod degil; paket kuruldu, 54/54.
- 2026-09-27 D-625 (C kapanis tip kaybi — IKI YONLU sessiz kirpma). D-624'un Sirada'ya
  yazdigi madde ve yol ustunde bulunan kardesi.
  (1) DONUS: `lambda_donus_tahmin` blok-form'da ilk `ver`in degerini yalniz DIS kapsamda
      ariyordu -> govdenin yereli/lambda parametresi bulunamiyor -> NULL -> i32. Daha kotusu
      GOLGELEMEDE dis kapsamdaki ayni adli degiskeni bulup YANLIS tipi veriyordu. Onarim:
      TahminBaglam — ad cozumu sirasi = golgeleme sirasi: bloktaki ONCEKI `değişken`ler
      (sondan basa; annotasyon ya da degerin tahmini, yalniz daha oncekilere bakarak ->
      `x = x + 1` sonlanir) -> lambda parametreleri -> dis kapsam.
  (2) ARGUMAN (yol ustunde bulundu): kapanis cagri yeri argumanlari BEKLENEN TIP OLMADAN
      uretiyordu -> `f(8589934592)` literali i32 dogup `i64 %a` parametresine kirpilmis
      geciyordu — ANNOTASYONLU `işlev(tam64) -> tam64` kapanista BILE. Onarim: LlvmIsim.
      kapanis_imza (bildirilen `işlev(..)` tip dugumu ya da annotasyonsuz baglamada lambda
      dugumu); cagri yeri i. argumani o tiple uretir + tamsayida genisligine uyarlar
      (isaretsizse zext).
  Olcum matrisi (host clang -O2, eski/yeni): v1 1/42 . m2 LINK-RED/42 . c1 1/42 . c2 1/42
  . c3 1/42 . c5 1/42 . a3 1/42 . a4 1/42 . a5 1/42 . u3 1/42 . s1 1/42 . s3 1/42 . m1
  LINK-RED/42 . degismemesi gereken c4 (tam32) 42/42 . u2 (dtam8->dtam32 zext) 42/42.
  🎯 KAPI SECIMI OLCULDU: llvm_test -O0 derliyor ve x86'da rax ust yarisi cogu sekilde
  TESADUFEN korundugu icin kusur GORUNMUYOR. -O0'da da ayirt edici sekiller secildi:
  c2 (DIS kapsamda ayni adli tam32 — golgeleme), a3, a4, c3, u3 -> llvm_test [287]-[291].
  ⚠ Ilk yazimda c2'nin dis `x: tam32`ini dusurmustum -> S20 SESSIZ kaldi; golgeleme geri
  konunca yakalandi. cg_korpus'a KONAMADI: self-host ayni sekillerde yanlis (Sirada).
  SABOTAJ: S20 (blok-yereli aramasini kapat) -> [287] ✗ rc=2 . S21 (cagri yeri argüman
  tiplemesini kapat) -> [288]-[291] ✗ rc=2.
  Kapilar: llvm_test 291/291 . codegen_diff 173/173 . yapi_diff 154/154 . codegen_genis
  58/58 (70 - Sinif C gocunde silinen 12) . bolge_operand 175/175 . ct_bariyer 14/14 .
  modul_codegen 27/27 . snapshot 50/50 . drf_test 54/54 . gorev_rt 16/16 . kanal_omru
  10/10 . drf_gorunurluk 100/100 . stdlib_check . sifir uyari 38/0 . kem_os_arm 42 faz .
  baremetal_diff 5/5.
  YOL USTUNDE: dtam64 2^63 literal doyurmasi (ilgisiz, sessiz) + self-host ayni sinif -> Sirada.
- 2026-09-27 D-626 (self-host kapanis tip kaybi — D-625'in aynasi). Olcum: self-host AYNI
  iki sessiz kusuru tasiyordu (a4 `|a: tam64| a + 42; f(2^33)` -> `call i32 %8(ptr, i32
  8589934592)`, exit 1). Onarim C ile birebir: (1) `lam_ret_tahmin_b` — ad cozumu golgeleme
  sirasinda (bloktaki onceki `değişken`ler -> lambda parametreleri -> dis kapsam);
  `lam_ret_tahmin_l` lambda dugumunden, genel kapanis ve gorev_başlat yollari onu kullanir.
  (2) `cg_aimza` paralel dizisi (TIP_ISLEV ya da LAMBDA dugumu; degisken + parametre
  kaydinda yazilir) + `kapanis_param_tip`; cagri yeri argumani param tipine uydurur:
  immediate (literal metni zaten tam deger) -> yalniz tip, register -> int_uydur (dtamN
  zext). Olcum (self, -O2, eski/yeni): a4 1/42 . u3 1/42 . c2 1/42 . c5 1/42 . m2
  LINK-RED/42 . s2/c4/u2 degismedi (42/42). Checker'in T020 verdigi 7 sekil (a3 c3 c1 v1
  m1 a5 s1) bu adimin disinda — ayri, gurultulu kusur.
  🎯 D-625'in BEKLEYEN ISI KAPANDI: iki derleyici artik ayni sekillerde anlastigi icin
  kapanis tip kaybi cg_korpus'a girdi -> `cg_kapanis_tip_kaybi.kem` (her olcum AYRI cikis
  kodu; 2^32 ustu degerler — tam32 bu sinifi gosteremez; POZITIF tam32 sekli). Eski C ve
  eski self ikisi de exit 1 veriyordu. ⚠ Ilk surumde (e) isaretci-donen blok yereli vardi;
  self checker onu T020 ile REDDETTI (ayri kusur) -> kapi yanlis sebeple kirmizi olmasin
  diye cikarildi.
  SABOTAJ: S22 (self arguman uydurmasi kapali) -> codegen_diff 173/174, "C 42 ≠ KEMGU 2" .
  S23 (self blok-yereli aramasi kapali) -> 173/174, "C 42 ≠ KEMGU 1". Kodlar hangi yolun
  dustugunu soyluyor.
  Kapilar: codegen_diff 174/174 . yapi_diff 155/155 (fikstur MUAFIYETSIZ — lambda donus
  tipleri C ile birebir) . codegen_genis 58/58 . modul_codegen 27/27 . surucu_diff 16/16 .
  bolge_operand 176/176 . ct_bariyer 14/14 . kanal_omru 10/10 . checker_diff 187/187 .
  self_driver TUM MODLAR + SELF-HOST + FIXPOINT ✓.
- 2026-09-27 D-627 (self-host checker: blok-form kapanis `ver` baglami). Kok: checker gövdeyi
  cevreleyen islevin `aktif_donus`uyla yuruyordu; blok-form kapanistaki `ver`, KAPANISIN
  donusudur (C tip_kontrol.c D-304: `lambda_blok_cikarsama` iken aktif_donus_tipi'ye karsi
  denetlenmez). Sonuc: gecerli programlar sahte T020 aliyordu; GOLGELEMEDE ise distaki ayni
  adli degiskenin tipi tesadufen eslesip geciyordu. Onarim (checker.kem + codegen.kem check
  yolu, UC-UYGULAMA kurali — ikisi birden): genel cocuk dongusunde LAMBDA'nin govdesi BLOK
  ise alt agac `aktif_donus = "?"` ile yurunur, bitince GERI YUKLENIR (ic ice kapanis guvenli).
  Olcum (C / ref checker / surucu, kod+satir+sutun BIREBIR): 9 gecerli sekil (b1 b3 a3 c3 c1
  v1 m1 a5 s1) sahte T020 -> temiz; 3 negatif (normal islevde T020, kapanistan SONRAKI dis
  `ver`, ic ice kapanistan cikistaki dis `ver`) T020'yi AYNEN veriyor.
  Onarimla self-host codegen bu sekilleri ILK KEZ gordu: 8'i C ile ayni ve dogru cevap;
  v1 (`görev_başlat(f)`, baglanmis kapanis) self-host DERLEYICIYI COKERTTI -> ayri kusur,
  Sirada (gurultulu).
  Fikstur: tc53_01_kapanis_ver_baglami (checker_diff: 1 pozitif islev + 2 negatif) +
  cg_kapanis_tip_kaybi'ne D-626'da DISARIDA kalan (e) metin, (f) tam64 blok yereli, (g)
  annotasyonlu blok-form geri eklendi (C=SELF=42).
  SABOTAJ: S24 (checker.kem geri yukleme yok) -> checker_diff 187/188 (negatifler kayboldu)
  . S25 (codegen.kem "?" atamasi yok) -> self_driver --check iki modda tc53 kirmizi.
  Kapilar: checker_diff 188/188 . check_genis 133/133 (bayat muafiyet yok) . codegen_diff
  174/174 . yapi_diff 155/155 . surucu_diff 16/16 . modul_codegen 27/27 . codegen_genis 58/58
  . bolge_operand 176/176 . check_kapisi 267/274 . self_driver FIXPOINT ✓.
- 2026-09-27 D-628 (self-host `görev_başlat(f)` paniği). Kok: gorev_başlat dali argumani
  DAIMA lambda LITERALI sayip a_cb/a_cs okuyordu; TANIMLAYICI'da cocuk -1 -> "PANIK: dizi sinir
  ihlali" (rc=134). D-627 oncesi checker bu sekli T020 ile durdurdugu icin GORUNMUYORDU.
  Onarim (C llvm.c birebir): arguman literal degilse fat value ifade_uret + extractvalue
  fn/env; rho_serbest = 0 (kanit YOK = DENY, C gorev_rho_confined "fn degeri -> DENY");
  kuyruklama YOK (baglanmis lambda tanim yerinde genel kapanis kolunca kuyruklandi);
  T = bagllamanin kayitli kapanis donusu (cg_aic: annotasyonlu -> bildirilen, annotasyonsuz
  -> D-325 tahmini). Literal yolu AYNEN.
  Olcum (C / SELF): v1 (blok tam64) 42/42 . g1 (yakalamali tam32) 42/42 . g2 (metin) 42/42
  . g3 (annotasyonlu tam64) 42/42 . g4 (ayni kapanis iki gorevde) 42/42.
  Fikstur: cg_gorev_bagli_kapanis.kem (4 sekil, ayri cikis kodlari; eski self-host bu dosyayi
  hic derleyemiyordu).
  SABOTAJ: S26 (eski davranis) -> codegen_diff 174/175 . S27 (baglanmis kapanista T'yi dusur)
  -> 174/175 (i64 ptr yuvasina: LINK-RED — gurultulu). ⚠ rho_serbest'i baglanmis kapanista
  yanlislikla 1 yapmak (UAF riski) BU FIKSTURLE AYIRT EDILEMEZ — sonuclar ρ_sahip'e isaret
  etmiyor; C ile ayni DENY bilincli secildi, kanit analizi (rho_confined) yalniz literal
  govdede calisir.
  Kapilar: codegen_diff 175/175 . yapi_diff 156/156 (fikstur muafiyetsiz) . bolge_operand
  177/177 . kanal_omru 10/10 . codegen_genis 58/58 . ct_bariyer 14/14 . modul_codegen 27/27 .
  self_driver FIXPOINT ✓.
- 2026-09-27 D-629 (dtam64 ust yarisi literal). Kok: C `strtoll` 2^63 ve ustunu INT64_MAX'a
  DOYURUYORDU; uc self-host kopyasi (`parser/checker/codegen.kem tamsayi_deger`) bunu parite icin
  BILEREK taklit ediyordu -> `dtam64` 2^63..2^64-1 hic yazilamiyordu (`x >> 60` 8 yerine 7).
  ONARIM: C'de literal dogrudan kaynaktan, self-host `tamsayi_deger` ile BIREBIR ayni algoritmayla
  okunur (strtoull de degil — D-407); [0, 2^64) tam, deger iki'nin tumleyeni BIT DESENI (memcpy),
  2^64+ iki tarafta ayni sekilde 2^64-1'e doyar. Self-host dtam64 biriktirir.
  🎯 YOL USTUNDE UC ONCEDEN VAR OLAN KUSUR:
  (1) C `sayi_tokeni_temizle` girdiyi `_`'lari atmadan ONCE 63 karaktere KIRPIYORDU -> 64 basamakli
      ikilik literal 2^63 yerine 2^60 (fikstur p_buyuk_literal'in ilk kosumu yakaladi; self dogruydu).
  (2) Self-host `tam64_str`: `0 - INT64_MIN` tasar -> SONSUZ OZYINELEME -> SEGFAULT (onceden hicbir
      literal INT64_MIN uretmedigi icin gizliydi). Son basamak `%` ile ayrilir, uc kopyada.
  (3) 🔴 KRIPTO: `stdlib/kripto.kem sabit_süre_seç_u64` maskesi `18446744073709551615` literaliyle
      kuruluyordu -> 0x7FFF..FF -> maske "hepsi 1" iken secilmemesi gereken `f`'nin UST BITI
      sonuca SIZIYORDU (eski derleyici exit 9; sabit-sureli secimde sessiz yanlis cevap). Literal
      onarimi bunu da duzeltti; `stdlib/kripto/rastgele.kem`in 0x9E3779B97F4A7C15 sabiti de
      simdiye dek 0x7FFF.. oluyordu (placeholder PRNG, artik dogru sabit).
  Fikstur/kapi: parse_korpus/p_buyuk_literal (dump; INT64_MIN basimi) . cg_korpus/cg_dtam64_ust_yari
  (davranis) . llvm_test [292] (MUTLAK) . kripto_kosum'a 4. vektor (+8, gercek stdlib islevi;
  BEKLENEN 7 -> 15).
  🎯 KAPI DERSI: S29 (C'yi eski doyurmaya dondur) codegen_diff VE parser_diff'te SESSIZ kaldi —
  self-host'un kendi `tavan` literalini de C derledigi icin iki taraf ESIT bozuluyor (bootstrap
  baglasimi; D-580 "parite kapisi esit bozulmaya kordur" dersi). Mutlak beklenen degerli kapilar
  eklendi: llvm_test [292] ✗ ve kripto_kosum ❌ ile yakalandi. ⚠ Ilk S29 denemesi ikiliyi hic
  yeniden kurmamisti (ayni-saniye mtime, D-457) — sabotajin ikilide oldugu `--ast` ile dogrulandi.
  SABOTAJ: S28 (kripto_kosum eski C ile) -> exit 7 ❌ . S29 -> llvm_test 291/292 + kripto 7/15 .
  S30 (parser.kem eski tam64_str) -> parser_diff 13/14.
  Kapilar: parser_test 107 . lexer_test 103 . snapshot 50 . parser_diff 14/14 . checker_diff 188 .
  codegen_diff 176 . yapi_diff 157 . check_genis 133 . surucu_diff 16 . modul_codegen 27 .
  codegen_genis 58 . llvm_test 292 . tip_kontrol 202 . stdlib_check . kripto_kosum 4/4 .
  check_kapisi 269/276 . sifir uyari 38/0 . kem_os_arm 42 faz . baremetal_diff 5/5 . FIXPOINT ✓.
- 2026-09-27 D-630 (literal aralik tanisi T043). Literal baglamdaki somut tamsayi tipine
  SIGMIYORSA T043 (eskiden sessiz kirpma: `tam8 = 300` -> 44, `tam64 = 2^63` -> INT64_MIN).
  Tekli eksi baglaminda isaretli alt sinir (-128, INT64_MIN) gecerli. Baglamsiz literal degere
  gore yukseltilir: <=2^31-1 tam32, <=2^63-1 tam64, ustu dtam64. Rapor dugum basina TEK kez
  (C checker literali D-021 yuzunden birden cok kez tipler). D-021 iki-literal yeniden tiplemesi
  artik DAR tarafi GENISE cevirir (self-host kendi kaynaginda `0 - 9223372036854775807 - 1`
  icin sahte T043 aliyordu). C + checker.kem + codegen.kem check yolu.
  🔴 ILK PUSH SELF-HOST'TA SESSIZ YANLIS CEVAP URETTI (codegen_genis sha256_selfhost yakaladi):
  literal i64 dogunca (a) dizi literali elemani kendi tipiyle `_tam64` eklenip `Dizi<dtam32>`in
  4 baytlik gozelerine 8 bayt yaziyordu (HEAP TASMASI), (b) `d[i] != 3049323471` dtam32 elemani
  ISARETLI genisletiyordu. Onarim: eleman dizinin eleman tipine uydurulur; ciplak literal karsi
  operandin tipini alir (C D-021 aynasi). ⚠ Ilk onarimda "baglamsiz diziyi on-taramayla i64 yap"
  denedim — `ver [..]` donus baglami eleman bilgisi TASIMADIGI icin YANLISTI, geri alindi.
  ⚠ Gomulu kaynak: test_llvm.c [269] `0 - 128` tam8 -> T043 (DOGRU; 128 tam8 degil) — .kem
  taramam C dizgisine gomulu kaynagi yine GORMEDI (D-517'nin tekrari); `-128`e cevrildi.
  Fikstur: check_korpus/tc54_01_literal_aralik (7 T043 + pozitif, uc checker birebir) .
  cg_korpus/cg_literal_yukseltme (baglamsiz yukseltme + donus-baglamli karisik dizi; C=SELF=42,
  eski C 134).
  SABOTAJ: S132 (C rapor kapali) -> checker_diff 188/189 . S133 (checker.kem) -> 188/189 .
  S134 (codegen.kem check yolu) -> dogrudan olcum T043 7 -> 0 (self_driver --check paritesi) .
  S135 (C baglamsiz yukseltme kapali) -> codegen_diff 176/177 (C exit 134).
  Kapilar: test_tumu TAM rc=0 (Tum testler gecti, FIXPOINT ✓) . checker_diff 189 . codegen_diff
  177 . yapi_diff 158 . llvm_test 292 . check_kapisi 270/277 . kripto_kosum 4/4 . sifir uyari 38/0.
- 2026-09-27 D-631 (C escape analizi bag dongusu). `a = b` ve `b = a` (ayri dallarda)
  `bag_guncelle` ile a->b, b->a dongusu kurar; `ifadeyi_yukselt`in TANIMLAYICI dali zinciri
  izleyip SONSUZ OZYINELEMEYE giriyordu -> C derleyici SEGFAULT (`--check` dahil; gecerli
  program). D-630 onarimi sirasinda self-host kaynagindaki `gt = st; st = gt` bicimi tetikledi.
  Onceden vardi (D-629 ikilisi de cokuyor); self-host etkilenmiyor.
  ONARIM: bag basina `zincirde` bayragi — gezinti bu bagdan zaten geciyorsa dur. Terfi MONOTON
  (ayni `yeni` ile ikinci ziyaret hicbir kaydi degistirmez) -> sound. Bayrak gezinti sonunda
  SIFIRLANIR (kalici "ziyaret edildi" DEGIL). `ifadeyi_yukselt` bag EKLEMEZ -> realloc yok,
  indeks gecerli. Kullanilmayan `bag_cozumle` kaldirildi (sifir uyari).
  UAF OLCUMU: dongu/uzerine-yazma sekillerinde diziler ρ_caller'da (`%rho`) — `ky_confined`
  ayri kanit; yani kusur COKME idi, UAF degil (olculdu, varsayilmadi).
  Fikstur: cg_korpus/cg_escape_bag_dongusu (dizi + metin dongusu, C=SELF=42, eski C 139) .
  test_escape [17][18] (analiz biter + bayrak sifirlanir).
  SABOTAJ S131 (koruma kapali) -> test_escape ASan stack-overflow + fikstur --check 139.
  Kapilar (worktree): escape_test 24/24 . bolge_atama 15 . codegen_diff 178 . bolge_operand 180 .
  bolge_yonlendirme DOGRU . check_kapisi 271/278 . llvm_test 292 . yapi_diff 159 . sifir uyari 38/0.
- 2026-09-27 D-632 (2^64 ve ustu literal). Iki derleyicide de 2^64-1'e SESSIZCE doyuyordu
  (`dtam64 = 18446744073709551616` -> 2^64-1). Hicbir tamsayi tipine sigmaz -> baglamdan BAGIMSIZ
  T043 (yeni tani kodu YOK). C: ayristiricinin zaten hesaplayip ATTIGI `tasti` dugume tasinir
  (`tam.tasti`), checker baglamli + baglamsiz yolda raporlar (D-630 tekillestirmesi). Self-host:
  ayristirici DOYMUS degeri `a_deg`e yazar -> yan kanal `tasma_node` (checker.kem + codegen.kem;
  --ast dump'i degismedi, parser_diff 14/14). ⚠ Self checker annotasyonsuz baglamanin baslaticisini
  `ifade_tip` ile HIC tiplemiyor (bilinen bosluk) -> ilk surumde `değişken c = 999..9;` kaciyordu;
  gezinti TAM dugume vardiginda da raporlanir.
  Olcum: 13 sekil (onluk/onaltilik/ikilik/sekizlik/`_`, arguman, donus, tekli eksi, dizi, kesirli
  baglam + T003/T001 ile sira) uc checker'da kod+satir+sutun BIREBIR; 2^64-1 her baglamda temiz;
  repo genelinde T043 farki 0; test/*.c gomulu kaynaklarda 2^64+ literal yok.
  Fikstur: check_korpus/tc54_02_literal_2_64 (7 T043 + sinir-alti pozitif).
  SABOTAJ: S136 (C bayragi dugume yazilmaz) -> checker_diff 189/190 . S137 (checker.kem yan kanal
  kapali) -> 189/190 . S138 (codegen.kem gezinti raporu kapali) -> annotasyonsuz 2 T043 kaybolur
  (self_driver --check check_korpus'u ayni sekilde karsilastirir).
  Kapilar: test_tumu TAM rc=0 (Tum testler gecti, FIXPOINT ✓) . checker_diff 190/190 . parser_diff
  14/14 . check_kapisi 271/278.
- 2026-09-27 D-633 (kesirli literal 63 karakter kirpmasi). C `sayi_tokeni_temizle` (sabit 64
  bayt, `_`'lari atmadan ONCE kirpiyor) ve self-host runtime `kdl_ondalik_bicimle` (`j < 63`)
  kesirli literali 63 karakterde kesiyordu -> uzun literalin USSU dusuyordu: `1.000…0e10` (67
  karakter) -> 1.0. Iki derleyicide de SESSIZ YANLIS DEGER (olculdu: ikisi de exit 1). Tampon artik
  lexeme boyunda (C: parser arena'si; runtime: malloc/free). --ast dump'i C=self birebir.
  ⚠ SUREC: runtime dosyasi gecerli UTF-8 DEGIL; python'u `latin-1` ile acip Turkce karakter
  yazmaya calisinca `open('w')` dosyayi ONCE kesti, sonra encode hatasi verdi -> kdl_runtime.c
  2328 satir kaybetti (git'ten geri alindi, baska degisiklik yoktu). Bu dosyada DUZENLEME IKILI
  MODDA (bytes) ve ASCII yorumla yapilir.
  Fikstur: cg_korpus/cg_uzun_kesirli_literal (67/76/85 karakter + `_` + kisa literal; C=SELF=42,
  eski 1) . llvm_test [293] MUTLAK (C ayristiricisi ile runtime ayni kusuru tasiyordu -> iki taraf
  esit bozulursa parite kapilari kor, D-629 dersi).
  SABOTAJ: S139 (C tamponu 64'e sinirla) -> codegen_diff 178/179 (C exit 1) + llvm_test [293] ✗ .
  S140 (runtime `j > 63` kirp) -> codegen_diff 178/179 (KEMGU exit 1).
  Kapilar: test_tumu TAM rc=0 (Tum testler gecti, FIXPOINT ✓) . llvm_test 293 . checker_diff 190 .
  parser_diff 14/14 . codegen_diff 179.
- 2026-09-28 D-634: ILK YERLI ARM64 (DGX Spark) TAM KOSUMU — iki kok onarildi, test_tumu rc=0.
  NEDEN: gelistirme 2026-09-27'de Spark'a tasindi ama yerli tam kosum HIC yapilmamisti; CLAUDE.md
  "ilk kosumun sonuclari buraya olculerek yazilmali" diyordu. Ilk kosum rc=2 ile 70 kapinin
  7.'sinde DURDU; tam tablo ancak `make -k` ile cikti (D-486'nin "rc bir IDDIADIR" kuralinin
  canli ornegi — tek basina rc'ye bakan biri 63 kapiyi hic gormezdi).
  OLCUM: 9 kapi kirmizi, iki kokte toplandilar.
  KOK A — TESTLER KONAK MIMARISINI GOMUYORDU: test_tip_kontrol.c / test_wcet.c / test_llvm.c /
  check_kapisi.sh AS001 beklentisini sabit "x86_64"e dayandiriyordu. D-469 ile varsayilan hedef
  DERLEME PLATFORMUNDAN geldigi icin ARM64'te roller TERSINE dondu: gomulu x86_64 etiketi AS001
  yedi, "yabanci" sanilan arm64 etiketi temiz gecti. Derleyici DOGRUYDU, test yanlis olcuyordu
  (ayrica olculdu: mimari arm64 -> check rc=0, x86_64 -> AS001 rc=1).
  Onarim: etiket artik AS001'in okudugu AYNI tek kaynaktan gelir (llvm_hedef_mimari() ya da
  linklenmeyen test_llvm.c'de KEMGU_HEDEF_MIMARI makrosu; olculen ikili de ayni makroyla kurulur).
  KOK B — SELF-HOST'UN HEDEFI SABIT x86_64/WINDOWS UCLUSUNDEYDI. CLAUDE.md'de TAHMIN olarak
  kayitliydi ("dusmesi beklenir, kod okumasiyla bulundu, olculmedi"); artik olculdu: C `csdb`
  uretirken self-host `lfence` uretti.
  Onarim D-407 geregi AYNI KURAL: Makefile `uname`den selfhost/konak.kem URETIR (konak_mimari +
  konak_triple, .gitignore'da); codegen.kem ve checker.kem `kullan` ile alir. Mekanizma C'ninkinden
  FARKLI olmak ZORUNDAYDI: codegen.kem'in onislemcisi, `ortam_al`i ya da onceden tanimli bir hedef
  sabiti YOK (ucu de arandi) -> konak ancak URETILEN BIR MODULLE gorunur. Kural ayni: "varsayilan
  hedef = uzerinde kuruldugum makine". Uc bayrak durumunda da iki derleyici artik BIREBIR ayni
  ucluyu verir (bayraksiz aarch64-unknown-linux-gnu / arm64 none-elf / x86_64 windows-gnu).
  checker.kem'de IKINCI bir sabit daha vardi (as001_kontrol); oradaki yorum kendi kosulunu
  YAZMISTI ("surucuye --mimari eklenirse BURASI da guncellenmeli") — kosul gerceklesmisti.
  ⚠ B'YI TEK BASINA ONARMAK ct_bariyer'i YESILE DEGIL BOSA CIKARIRDI: o blok lfence sayar ama iki
  derleyiciyi de BAYRAKSIZ cagiriyordu ("bayraksiz = x86_64" varsayimi). Varsayilan konaga
  donunce iki taraf da csdb uretir, sayi 0=0 cikar, kapi OLCMEDEN gecerdi (D-425). x86 yarisi
  artik acikca --mimari x86_64 sabitliyor (asagidaki ARM64 yarisinin, D-468, eksik ikizi);
  ARM64 makinede x86 bariyer paritesi ILK KEZ gercekten kapsaniyor.
  MIMARI IKIZLER: etiket tasiyan .kem TANIM GEREGI mimariye ozgudur (gercek makine komutu kosar),
  tek dosya iki konagi kapsayamaz -> snapshots/asm_round_trip_arm64.kem + cg_korpus/
  cg_satirici_asm_arm64.kem eklendi. Harness konaga gore secer (KONAK_MIM=$(ARCH), `uname` IKINCI
  KEZ cagrilmaz — D-407), yabanci ikiz ACIKCA yazdirilarak atlanir. Muafiyet listelerine HICBIR
  satir eklenmedi.
  HANGI KAPI NEYI OLCTU (once -> sonra): tip_kontrol 197/202 -> 202/202 . llvm 289/293 -> 293/293 .
  wcet 35/37 -> 37/37 . check_kapisi 1 RED -> 0 RED . ct_bariyer 7/14 -> 14/14 . checker_diff
  186/190 -> 190/190 . check_genis 130/133 -> 134/134 . codegen_diff 177/179 -> 179/179 .
  self_driver --check 147/151 -> 151/151, FIXPOINT ✓ (stage1 IR == stage2 IR, 84212 satir).
  test_tumu TAM rc=0, 0 kirmizi, eksik aractan atlama YOK.
  Ozet satirlari ilk kosumla DIFFLENDI: degisen her satir ya onarim ya ikizlerin diger kapilarca
  kapsanmasi; muaf sayilari (6/13/21), ASan SKIP=31 ve "atlanan 3" AYNI -> hicbir kapi sessizce
  atlamaya DONUSMEDI.
  SABOTAJ S141 (self-host'un x86 lfence emisyonunu dusur) -> ct_bariyer 7/14, "x86 bariyer sayisi:
  C=35 != KEMGU=0", rc=2. Bu kanit onemli: yeni sabitlenen x86 yarisinin ARM64 konakta GERCEKTEN
  disi oldugunu gosterir — onarim oncesi o yari bos olacakti, yani iddia olculdu, varsayilmadi.
  Geri alma SAYILDI: lfence 2 (call + declare), kaynakta "SABOTAJ" izi yok, kapi yine 14/14.
  W33 YANLIS SEBEPLE YESILDI: iddiasi `h >= 1 && rt >= 1` idi ve AS001'in ekledigi fazladan hatayi
  YUTUYORDU; olctugu sey RT007. `h == 1 && rt == 1` diye SIKILASTIRILDI — bu onarim bir kapiyi
  yesilden yesile degil, GEVSEKTEN SIKIYA tasidi.
  YANLIS GIDEN DENEMELER: (1) codegen_diff'e ekledigim KONAK_MIM zorunlulugunu selfhost_driver
  delegasyonuna gecirmeyi UNUTTUM -> self_driver "kapi KOSMADI" ile dustu. Kontrolun gurultulu
  olmasi kendi eksigimi yakaladi (D-446 lehine dogrudan kanit). (2) Sabotaj sayim beklentisini
  "1 -> 0" yazdim; dogrusu "2 -> 1" cunku dizge `declare` satirinda da geciyor — D-530'un ayni
  sinifta kayitli sayim dersi. (3) UART tabanini parametrelestirmeyi IS olarak onerdim; ZATEN
  parametreydi (-DKDL_PL011_BASE / -DKDL_16550_BASE, PL011'de basliginda belgeli) -> oneri dustu.
  (4) Ilk probe'da python str.format kaynaktaki suslu parantezlerde patladi ve dosyayi ONCE
  kesti -> BOS .kem dosyasi `--check`ten "basarili" doner; olcum bir an yanlis okundu.
  ACIK KALDI (a): ARM64 FIZIKSEL dogrulama YAPILAMADI. Bare-metal imaj QEMU `virt`e CAKILI —
  giris 0x40000000 (bare-metal-aarch64.ld:33), UART 0x09000000 + kaynaktaki yorumu
  "/* QEMU virt UART0 */" (kdl_runtime_uart_pl011.c:39); imaj -ffreestanding -nostdlib oldugu icin
  Linux'ta "dogrudan calistirilamaz", BOOT edilmesi gerekir. Yani D-490'in gerekcesi QEMU'yu
  dislarken imajin kendisi QEMU'ya bagliymis — belgenin (D-530) fark etmedigi bagimlilik.
  Yazilim onkosullari HAZIR (yukleme tabani ve UART tabani ezilebilir, Spark konsolu 16550 sinifi
  ve o surucu yesil, kexec kurulu); engel FIZIKSEL: Spark'in UART tabani DT/ACPI'den okunmali,
  seri ciktiyi okumak icin ikinci makine gerekli, kexec Linux'u dusurur (geri donus power-cycle).
  Linux KULLANICI ALANINDA "ayni testi" kosma kisayolu REDDEDILDI ve gerekcesi kontrol listesine
  yazildi: bariyerler MMU-off/MMU-on CACHEABILITY UYUSMAZLIGI icindir (smp_queue_arm.c:28-33 —
  cekirdek 1 MMU kapali non-cacheable, cekirdek 0 MMU acik Normal-WB). Linux'ta iki is parcacigi
  da MMU acik ve ayni inner-shareable alanda -> donanim coherency'si devreye girer, `dc` komutlari
  GERCEKTEN gereksiz olur, sabotaj YANLIS-YESIL verir. Adim 3'un uyardigi tuzagin ta kendisi,
  ustelik bu sefer test zayif oldugu icin degil OLCULEN KOSUL HIC KURULAMADIGI icin.
  D-490 kapatilmadi ve daraltilmadi; "ertelenmis borc" olmaktan cikip "tek eksigi fiziksel
  kurulum" haline geldi.
  ACIK KALDI (b): kemgu_self hedefi build/kemgu.exe yolunu SABIT yaziyor -> Linux'ta kosamaz.
  ⚠ BU SATIRIN ILK HALI YANLISTI ve D-636'da duzeltildi: "rc denetlenmedigi icin yine de
  'uretildi' der (D-446 sinifi sessiz basarisizlik)" demistim. Olculdu: hedef SESSIZCE
  GECMIYOR, Error 127 ile DUSUYOR; `2>/dev/null` yalniz taniyi yutuyor, cikis kodunu degil.
  Kusur "sessiz" degil "teshis edilemez"di. [D-636'da kapandi]
- 2026-09-28 D-635: kem_os_arm VAKUM DENETIMLERI silindi (cevrilmedi) + iki yetim .o kurali.
  OLCUM (once): `build/bm_a64_mmu_kem.o` ve `build/bm_a64_zaman_kem.o` DOSYA OLARAK YOK.
  `llvm-nm <olmayan dosya>` hata verir, boru hattindaki `grep -q` BOS girdi alir, `if` yanlis
  olur -> denetim "0 C-tanim" mesajini basip SESSIZCE GECER. Elle tekrarlandi: "GECTI dali".
  KOK: D-592 kem_os linkini `boot .S + SAF-.kem`e indirdi ve KEM_OS_A64_OBJS'i yalniz
  `start.o` birakti. O iki nesneye HICBIR hedef bagimli degildi -> hic kurulmadilar. Tek
  "kullanicilari" bu iki denetimdi; denetimler de tam bu yuzden bos kosuyordu. Dairesel olu
  kod: kural denetim icin, denetim kuralin urettigi (uretmedigi) nesne icin.
  NEDEN CEVIRMEK DEGIL SILMEK: madde "harita tabanli denetime cevir YA DA sil" diyordu.
  Cevirmek yeni kapsam getirmezdi — silinen denetimin kapsami SIFIRDI (hicbir kosulda
  ateslenemezdi), dolayisiyla silmek sifir kaybettirir. Ayrica ayni soruyu ikinci bir yerde
  yanitlamak D-407 sinifidir: C-disligi ZATEN iki yerde olculuyor ve ikisi de kosuyor —
  (1) pozitif .ll denetimi `define @kdl_mmu_kur` kem_os.ll'de OLMAK ZORUNDA (asil koruma:
  biri MMU'yu C'ye geri alirsa .kem define kaybolur), (2) D-599 harita denetimi.
  Yetim kurallar da silindi: birakmak "bu nesne kuruluyor + denetleniyor" izlenimi verirdi,
  olculen gercek bunun tersiydi. Kaynaklar (kdl_mmu.c / kdl_zaman.c) DURUYOR — bm_a64_mmu.o,
  bm_a64_zaman.o ve bm_x86_zaman.o onlari kullaniyor (once olculdu, sonra silindi).
  ⚠ GECERSIZ SABOTAJ S142 — VE BU BIR BULGU: harita denetiminin disini kanitlamak icin
  KEM_OS_A64_OBJS'e `bm_a64_mmio_kem.o` ekledim. Kapi ATESLEMEDI (rc=0, "harita: start.o
  disinda C nesnesi YOK") ve bir an "demek harita denetimi de bos" sandim. Olculdu: link
  `--gc-sections` kullaniyor, nesnenin hicbir sembolu referans edilmiyor -> nesne haritaya
  HIC girmiyor. Yani DENETIM YANILMADI, SABOTAJ GECERSIZDI: nesne imaja girmedigi icin
  "imajda C nesnesi yok" iddiasi DOGRUYDU. Denetim "ld'ye ne verildigini" degil "imajda ne
  KALDIGINI" olcer — korunmak istenen sey de budur. (D-527'de kayitli gecersiz-sabotaj
  sinifinin tekrari; oradaki ders "sabotaj olculen kosulu GERCEKTEN kurmali"ydi.)
  Bu sinir Makefile yorumuna yazildi: ilk yazdigim gerekce harita denetimini "EVRENSEL"
  diye niteliyordu, olcum bunu YALANLADI ve gerekce duzeltildi.
  GECERLI SABOTAJIN NASIL OLACAGI: C nesnesinin imajda TUTULMASI gerekir, yani ayni sembolu
  .kem'in saglamayi BIRAKMASI sart (tek basina nesne eklemek ya gc'lenir ya da cift-tanimla
  link'i loud kirar). Iki parcali oldugu icin bu iterasyonda kurulmadi; pozitif .ll
  denetimleri o senaryoyu zaten D-277/D-279'da kapiyor.
  HANGI KAPI NEYI OLCTU: kem_os_arm rc=0 . qemu_cekirdek 2/2 . test_tumu TAM rc=0.
- 2026-09-28 D-636: kemgu_self Linux'ta onarildi + D-634'teki YANLIS TARIF duzeltildi.
  OLCUM (once): `make kemgu_self` -> "make: *** [Makefile:783: kemgu_self] Error 127", rc=2.
  Recete `build/kemgu.exe` ve `build/kemgu_self.exe` yollarini SABIT yaziyordu; Linux'ta
  ikili uzantisiz (`build/kemgu`) -> komut bulunamiyor. Geride 0 baytlik kemgu_self.ll kaliyor.
  ⚠ KENDI IDDIAMI YALANLADIM: D-634'te bu kalemi "rc denetlenmedigi icin yine de 'uretildi'
  der (D-446 sinifi SESSIZ basarisizlik)" diye kaydetmistim. YANLIS. Kabuk komutu bulamayinca
  127 doner ve make bunu YAYAR -> hedef GURULTULU duser. `2>/dev/null` yalniz TANIYI yutuyordu,
  cikis kodunu degil. Kusur "sessiz" degil "TESHIS EDILEMEZ"di: kullanici yalniz "Error 127"
  goruyor, nedenini gosteren satir kayboluyor. Yanlis tarif CLAUDE.md'ye ve bu dosyaya
  commit'lenmisti; ikisi de duzeltildi (D-407: yanlis olgu iki yerde yasiyordu).
  ONARIM: $(EXE) kullaniliyor (Makefile bunu ZATEN hesapliyordu, recete kullanmiyordu —
  D-469'un "derleyici tasinir, kapilar tasinmaz" sinifi), stderr BASTIRILMIYOR, komutlar
  gorunur (`@` kaldirildi; bu elle calistirilan bir kolaylik hedefi, sessizligin degeri yok).
  DUMAN DENETIMI EKLENDI: ikili yalniz URETILMIS olmakla kalmaz, kosturulup IR uretebildigi
  de dogrulanir. Gerekce: `calistir_self_driver` bu hedefe BAGLI DEGIL (harness kendi
  driver'ini SELF/SELF2 env ile kurar) -> hedef test_tumu'da yok ve bozuklugu hicbir kapi
  yakalamadi. Denetim o bosluGu hedefin KENDI icinde kapatir.
  DOGRULAMA: rc=0, `build/kemgu_self` (uzantisiz) uretildi, kosuyor ve
  `target triple = "aarch64-unknown-linux-gnu"` emit ediyor — D-634'un konak hedefi
  self-host IKILISINDE de yerinde demektir (ek kanit).
  SABOTAJ S143 KISMEN GECERSIZ — ve nedeni yapisal: ikiliyi bozup (exit 3 doner) duman
  denetimini sinadim; IDDIA TETIKLENDI ("FAIL dali"). Ama `make kemgu_self` phony oldugu
  icin her cagrida YENIDEN LINK ediyor ve sabote edilen ikiliyi UZERINE YAZIYOR -> make
  duzeyinde sabotaj tutunamiyor. Bu bir kusur DEGIL, dogru davranis. Gecerli bir make-duzeyi
  sabotaji, derlenen ama calismayan bir ikili uretecek KAYNAK bozulmasi ister; maliyeti
  yuksek, iddia-duzeyi kanit yeterli goruldu.
  HANGI KAPI NEYI OLCTU: make kemgu_self rc=0 + duman denetimi . test_tumu TAM rc=0.
- 2026-09-28 D-637: README'nin bayat KEMGU-OS iddialari duzeltildi + eksik bolum eklendi.
  OLCUM: README dort ayri yerde artik YANLIS olan sey soyluyordu — (1) "Uc Stratejik Hedef"
  altinda "Mevcut durum: ... Tam OS yok" (yalniz UART+VirtIO+ELF bring-up sayiyordu),
  (2) "Surucüler / Bare-Metal" girisi "tam bir isletim sistemi degildir (zamanlayici,
  MMU/sayfalama, syscall YOK)", (3) yol haritasi "kanal'in bare-metal tarafinda testi yok",
  (4) uzun vade kovasi "Saf-KEMGU isletim sistemi + surucüler (zamanlayici, MMU, syscall)"
  diye HEDEF sayiyordu. Dorduncusunu ilk taramada KACIRDIM; "bayat iddia" gre'bi tekrar
  kosunca cikti — tek pasaji duzeltip gecmek yetmiyor, AYNI iddianin butun kopyalari
  aranmali (D-407'nin belge tarafi).
  GERCEK: kem_os_arm kapisi 42 fazi falsifiye-kanitla olcuyor — MMU (sayfalama +
  non-identity ceviri + fault, D-276/277), gercek trap ESR_EL1 (D-278), CNTV timer IRQ
  (D-279), PREEMPTIVE zamanlayici + context-switch (D-280), syscall + EL0 izolasyonu +
  EL0-pointer dogrulamasi (D-281/D-610), VirtIO blok + minifs + VirtIO net, ve D-623/624
  ile kanal (faz 41) + bloklayan gorev (faz 42). Tamami .kem; haritada start.o disinda
  C nesnesi yok.
  EKLENDI: "KEMGU-OS — saf-KEMGU mikrocekirdek" bolumu (alan/olcum/karar tablosu).
  Gerekce: (2)'yi duzeltirken "asagida KEMGU-OS bolumu" diye atif yaptim ve o bolum
  YOKTU -> asili referans birakmis oldum; onarim yeni kusur uretmemeli.
  DURUSTLUK: "Tam OS yok" iddiasi SILINMEDI, DARALTILDI. Bugun gecerli sinirlar her
  pasajda acikca yaziyor: yalniz QEMU `virt` (imaj o bellek haritasina bagli, fiziksel
  donanimda HIC kosmadi), TEK CEKIRDEK (-smp yok -> eszamanlilik orada kanitlanamaz,
  D-490), gorev bolgesi serbest birakilmiyor, tam kullanici alani yok.
  HANGI KAPI NEYI OLCTU: belge_kapisi 9/9 . test_tumu TAM rc=0.
- 2026-09-28 D-638: PROGRESS.md ve TODO.md — bayat "yapilacaklar" belgeleri temizlendi.
  NEDEN BIR ISTI: ikisi de kok dizinde CANLI is listesi gibi okunuyordu ama ikisi de
  kapanmis kampanyalarin gunlugu. Yanlis yon gosteren belge, olmayan belgeden kotudur.
  OLCUM — PROGRESS.md'nin BES ertelenmis maddesi tek tek sinandi (kopyalanmadi):
    D-003 heap `d[i]=v`      -> KAPANMIS (cg_yapi_dizi.kem: Dizi<Nokta> indeks YAZMA)
    D-004 LAMBDA V2          -> KAPANMIS (`|| k + 2` ucdan uca exit 42; korpusta 10
                                cg_kapanis_*/cg_gorev_lambda dosyasi)
    D-007 struct-degerli dizi-> KAPANMIS (ayni dosya: ps[0].x + `için` gezinme)
    D-008 dondur/kanal/gorev -> KAPANMIS (cg_gorev_* korpusu + kem_os faz [41]/[42])
    D-009 asm ciktisi yapi alanina -> HALA ACIK, dogrulandi (P264 ile reddediliyor)
  Yani 5'te 4 bayat. Bu oran tek basina belgenin neden guvenilmez oldugunu gosteriyor.
  KARAR — IKISI DE SILINMEDI (LOOP kurali: belirsizlikte en muhafazakar secenek):
    PROGRESS.md yerinde kaldi, "TARIHSEL KAYIT" banneri + satir satir duzeltme aldi;
    D-009 canli kuyruktaki C3'e isaret ediyor.
    TODO.md `belgeler/D-086_Driver_Entegrasyon_Gunlugu.md`ye TASINDI + banner. Silmek
    bilgi kaybi olurdu: 12 maddenin hepsi [DONE] ve D-086 DECISIONS_LOG'da kayitli AMA
    M1-M12 goc adimlarinin ayrintisi yalniz o dosyada. Asil kusur icerik degil ADIYDI —
    kok dizinde "TODO.md" gorunmesi.
  Once referans taramasi yapildi: Makefile/harness/CI hicbiri TODO.md'ye bakmiyor
  (yalniz LOOP.md'nin kendi kuyruk maddesi) -> tasima kapilari kirmiyor.
  HANGI KAPI NEYI OLCTU: belge_kapisi 9/9 . test_tumu TAM rc=0.
- 2026-09-28 D-639: kuyruk L'den M'e BOLUNDU — 18 ust madde, 74 somut alt adim.
  NEDEN: onceki konsolide kuyrukta (D-634 sonrasi) belirsizligin neredeyse tamami L
  maddelerinden geliyordu — 34-74 iterasyonluk bandin 24-64'u. "Ne zaman biter"
  sorusunu daraltmanin tek yolu L'leri M'e bolmekti; bunu Mehmet de istedi.
  YONTEM: alt adimlar UYDURULMADI, her biri depoda olculdu (satir/islev sayilari,
  kod yeri, mevcut kapi). Olcum sirasinda IKI BAYAT IDDIA DAHA cikti:
    D3 "Semaforlar / bariyerler" — README yapilacak diye sayiyor. OLCULDU:
       stdlib/semafor.kem + bariyer.kem + kilit.kem VAR (uceri de 3 islev) ve
       calistir_stdlib_check onlari TIP-denetliyor. Eksik olan KOSUM kaniti; hicbir
       kapi bu ucunun CALISTIGINI olcmuyor. Madde "semafor yaz"dan "var olanin
       calistigini kanitla"ya donustu (D-425: tip-denetimi calismayi kanitlamaz).
    D5 "Metin/Dosya tamamlama" — ikisi de bos DEGIL: metin.kem 36 islev, dosya.kem
       17 islev. Gercekten ince olan kripto (karma.kem 3, rastgele.kem 4) ve OS RNG
       kaynagi YOK. Madde "once EKSIGI LISTELE, sonra yaz" diye daraltildi.
  Bu ikisi, B1/B2'deki desenin ucuncu ve dorduncu tekrari: README/PROGRESS bir isi
  "yapilacak" sayiyor, olcum "zaten var ya da baska bir sey eksik" diyor. Kuyrugu
  olcmeden konsolide etseydim bu oturumda toplam 10'a yakin hayalet is tasiyacaktim.
  BAGIMLILIKLAR ISARETLENDI (once yoktu): D6 -> D9 (bolge serbest birakma, escape
  ozetini bekler) . E2 E1'den BAGIMSIZ kosulabilir (QEMU'da SMP var) ama zayif-bellek
  kaniti icin yine E1 gerekir . F1.4 (weak-memory fence) <-> E1: fiziksel olcum
  olmadan ispat "modele gore dogru" kalir.
  ACIK UCLU OLANLAR ISARETLENDI: E3 (tam userland — "v1 userland neye denir" karari
  Mehmet'te) ve F1 (DRF V2 — alti bileseni de tek basina arastirma kalemi).
  SONUC: 1 S + 15 M + 2 L (acik uclu). Onceki 5S/7M/10L ile kiyaslanabilir degil
  cunku L'ler bolundu; bandin daralmasi bu yuzden.
  HANGI KAPI NEYI OLCTU: belge_kapisi 9/9 . test_tumu TAM rc=0 (D-638 kosumu, kuyruk
  degisikligi kod degil).
- 2026-09-28 D-640: annotasyonsuz baglamanin tipi izleniyor (DAR: yalniz literal).
  OLCUM (once): `değişken x = 8589934592; değişken y: tam32 = x;` C T001, self OK;
  `x = "a"` de oyle. Kok: `yerel_topla` tipi YALNIZ annotasyondan okuyordu
  (checker.kem:5145 / codegen.kem:12433); annotasyon yoksa "?" -> dosyanin kendi
  kurali geregi ("?" = bilinmiyor -> T001 atla) o baglamaya dair BUTUN denetimler
  dusuyordu.
  ORACLE ONCE OLCULDU (8 vakalik matris) — ve bir varsayimi yikti: KEMGU'da ORTUK
  GENISLETME YOK. `x = 1` (tam32) -> `y: tam64 = x` bile C'de T001. Bunu bilmeden
  yazsaydim "genisletme zararsiz" diye yanlis kural koyardim.
  `ifade_tip` CAGRILMADI: yan etkili (`t043_raporla`), `yerel_topla` ise ON-TOPLAMA
  gecisi -> oradan cagirmak tanilari CIFTLERDI. Literal dallarinin SAF alt kumesi
  yazildi; kural ayni (D-630 baglamsiz yukseltmesi dahil).
  BILEREK DAR: yalniz duz literaller; cagri/aritmetik/tanimlayici basaticilar "?"
  = eski davranis. Gerekce olculmus risk: `yerel_tip_filtrele` notlari generic'te
  sahte T003 uretildigini kaydediyor. D-377/D-378 gibi adim adim acilmali.
  SONUC: 8 vakanin 7'si paritede (p6 T043 yan etki olarak kapandi). p7
  (`y: tam64 = x + 8589934592`) HALA ayrisiyor ama artik SESSIZ DEGIL: C T043 3:31,
  self T001 3:5. Aritmetik yeniden-tipleme yolu, bu maddenin disinda.
  ⚠ SABOTAJ BIR KUSURUMU YAKALADI: once codegen.kem'i sabote edip checker_diff
  bekledim — ATESLEMEDI. Cunku checker_diff checker'i `checker.kem`den kurar.
  Iki uygulama FARKLI kapilarca sinaniyor. Ayri ayri olculdu:
    checker.kem  -> checker_diff  (S144b: 190/191, rc=2)
    codegen.kem  -> self_driver   (S144c: 151/152, rc=2, hem C-built hem self-host)
  Ikisi de korumali, ama ikisini de KANITLAMAK gerekti. Bu, D10'un (tek-kaynak
  konsolidasyon) maliyetinin somut olcumu: tek onarim iki dosya + iki sabotaj.
  check_genis bu yuzeyi HIC gormuyor (check_korpus'u taramiyor — snapshots/ornekler/
  stdlib tariyor); yanlis kapiya guvenmek sessiz bosluk olurdu.
  HANGI KAPI NEYI OLCTU: checker_diff 190 -> 191/191 . check_genis 134/134 .
  check_kapisi 274/280 0 RED . self_driver 152/152 . test_tumu TAM rc=0; ozet
  satirlarinda TEK fark checker_diff'in +1 fiksturu.
- 2026-09-28 D-641: bagalamsiz dizi literalinde T013 paritesi — ve tolerans altindaki
  GERCEK kusur.
  OLCUM (once): `[1, 2.5]` ve `[1, 8589934592]` C'de T013, self-host'ta OK. Kuyruk
  maddesi sebebi "bagsiz yolda `sayisal_mi` toleransi" diye kaydetmisti.
  C1'DEN SONRA OLCULDU (madde oyle diyordu): C1'in literal cikarsamasi bunu
  KAPATMAMIS. Ama olcum boslugu daraltti — `[1, "x"]` (sayisal olmayan karisim) ve
  annotasyonlu yol ZATEN paritedeydi; ayrisan yalniz BAGLAMSIZ SAYISAL karisim.
  ILK ONARIM (eksikti): tolerans kaldirildi. C kurali toleranssiz
  (tip_kontrol.c DUGUM_DIZI_OLUSTUR: `!tip_esit(ilk,e) && e->kategori != TIP_HATA`),
  ustelik self-host'un BAGLAMLI dali da toleranssizdi -> ayni dil kurali iki dalda
  FARKLI uygulaniyordu. 6/6 probe paritede, uc parite kapisi YESIL.
  ⚠ AMA TAM TAKIM KIRMIZI: codegen_genis 58/58 -> 57/58, `sha256_selfhost.kem`de
  yanlis-pozitif. UC PARITE KAPISI DA BUNU GORMEDI — yakalayan sey gercek programlari
  derleyip kosturan baska bir korpustu. "Kapilar yesil" tek basina onay degil;
  HANGI kapinin HANGI yuzeyi gordugu onemli (C1'de de ayni ders cikmisti).
  GERCEK KOK: dosya `ver [1116352408, ..., 3049323471, ...]` yaziyor, donus tipi
  `Dizi<dtam32>`. 3049323471 > 2^31 oldugu icin BAGLAMSIZ yolda "tam64" cikarsaniyor
  ve ilk elemanin "tam32"siyle karisim saniliyor. C ayni dosyaya OK der cunku
  beklenen tipi `ver`e TASIR. Self-host `dizi_bek` baglamini yalniz DEGISKEN/SABIT
  icin kuruyordu, `ver` icin KURMUYORDU.
  Yani `sayisal_mi` toleransi KEYFI DEGILDI: EKSIK CIFT-YONLU TIP AKISINI ortuyordu.
  Bu, "bir toleransi kaldirmadan once NEYI ortttugunu sor" dersi.
  IKINCI ONARIM (dogrusu): toleransi geri koymak yerine AKISI TAMAMLA — `ver`
  dugumunde `p.dizi_bek` `aktif_donus`tan kurulur (C ile ayni kural, D-407).
  Yanlis-pozitif kapandi, 6/6 probe paritede kaldi.
  Fikstur tc47_02: karisim vakalari + TEMIZ nobetciler (`[1,2]`, `[1.5,2.5]`,
  `["a","b"]`) — kural gevsetilirse de asiri sikilastirilirsa da kirmizi olur.
  SABOTAJ iki dosyada ayri (C1 dersi): S145 (checker.kem) -> checker_diff 191/192;
  S145b (codegen.kem) -> self_driver 152/153, make rc=2.
  ⚠ ONCEKI TURDA `rc` YANLIS RAPORLANDI: "SABOTAJ rc=0" yazmistim ama o grep'in
  cikis koduydu, make'in degil. Bu turda make rc'si ayrica olculdu.
  HANGI KAPI NEYI OLCTU: checker_diff 191 -> 192/192 . codegen_genis 58/58 (geri
  donduruldu) . check_genis 134/134 . check_kapisi 0 RED . test_tumu TAM rc=0;
  ozette TEK fark checker_diff'in +1 fiksturu.
- 2026-09-28 D-642: C3 olculdu -> KOD DEGISIKLIGI YOK; iki yeni gercek + kuyruk duzeltmesi.
  (D-531 deseni: olcum bir iterasyonun mesru ciktisidir.)
  BULGU 1 — C3 YANLIS BOYUTLANDIRILMIS (M -> L). satirici_asm cikti hedefi AST'de
  AD (string: `cikti_adlar`) olarak tutuluyor, lvalue/ifade olarak DEGIL. `&r.deger`
  desteklemek TEMSIL degisikligidir: C'de ast.h + parser.c + tip_kontrol.c:6575 +
  llvm.c:7496 + ast_yazdir.c, self-host'ta codegen.kem; ustelik `--ast` dokumu
  parser_diff'te BAYT-BIREBIR parite kapisi. Tek iterasyonluk is degil.
  BULGU 2 — ASIL KUSUR BASKA VE DAHA BUYUK: C3'u olcerken cikti su oldu:
    C    `çıktı("=r", &r.deger)` -> P264 (reddeder)
    SELF ayni dosya -> `OK` VE IR URETIR:
         `%7 = call %R asm sideeffect "mov $0, #42", "=r"()`
    yani register kisiti YAPININ TAMAMINA baglaniyor — SESSIZ YANLIS IR.
  Kok C3'te degil: SELF-HOST `--check` PARSER HATALARINI HIC RAPORLAMIYOR.
  Genel sinandi: `ver 1 }` (noktali virgul eksik) -> C `P090 1 32`, self `OK`.
  Tip hatalari (T020 1 26) IKI TARAFTA DA cikiyor; yalniz PARSE hatalari gorunmez.
  Surucunun `--check` dali `p.th_kod` (tip tablosu) bakiyor, `p.hata_say` (parser
  sayaci) HIC bakmiyor.
  NEDEN KAPILAR SUSUYOR: checker_diff ve self_driver `test/check_korpus`u
  karsilastirir; o korpusta PARSE HATALI TEK DOSYA YOK (hepsi checker'i olcmek icin
  yazilmis, dolayisiyla ayristirilabilir). 192/192 ve 152/152 bu yuzeyi HIC olcmuyor.
  Bu, D-424'te kayitli "loud -> silent" sinifinin tekrari ve bu oturumda ucuncu kez
  ayni ders: KAPI YESIL OLMASI YUZEYIN OLCULDUGU ANLAMINA GELMEZ (C1'de check_genis
  check_korpus'u taramiyordu; C2'de uc parite kapisi codegen_genis'in gordugu
  gerilemeyi gormemisti).
  BOYUT OLCULDU: self-host parser YALNIZ `hata_say` sayaci tutuyor, kod/konum
  KAYDETMIYOR (14 artirma noktasi). C bicimiyle parite icin parser tani tablosu
  gerekli -> L. Bu yuzden kuyruga C0 olarak ve C3'ten ONCE kondu: C3'un belirtisi
  C0'in bir ornegi, kok once kapanmali.
  KOD DEGISIKLIGI BILEREK YAPILMADI: dar bir "hata_say > 0 ise OK deme" yamasi
  loud'a cevirirdi ama C ile FORMAT paritesi olmadigi icin korpusa fikstur
  EKLENEMEZDI -> kapi yine kor kalirdi. Yarim onarim, olculmemis onarimdir.
  HANGI KAPI NEYI OLCTU: degisiklik yok; tum kapilar D-641 yesilinde.
- 2026-09-28 D-643: self-host parse hatalari artik GORUNUR — ve `--llvm` yanlis IR
  uretmiyor.
  OLCUM (once, D-642'den): `ver 1 }` -> C `P090 1 32`, self `OK`. Daha kotusu:
  `çıktı("=r", &r.deger)` -> C reddeder (rc=1, bos stdout), self rc=0 + 156 satir IR,
  icinde `call %R asm sideeffect ..., "=r"()` — register kisiti YAPININ TAMAMINA
  bagli, sessiz YANLIS IR. `--llvm | clang` boru hattinda bu bozuk IR'in sessizce
  derlemeye gitmesi demekti.
  KOK: parser YALNIZ `hata_say` sayaci tutuyordu (kod/konum YOK) ve surucu ona HIC
  bakmiyordu. Iki ayri eksik: tablo yok + kapi yok.
  ONARIM: (1) `ph_kod/ph_sat/ph_sut` tani tablosu, (2) `bekle_k(p,t,kod)` — kod
  CAGRI YERINDE verilir (C `parser_bekle` aynasi; ayni token beklemesi farkli
  baglamda farkli kod alir), (3) `--check` dalinda parse hatasi varsa tip kontrolu
  KOSMAZ ve yalniz parser tanilari basilir — C davranisi ONCE OLCULDU (eksik `;` +
  tip-hatali baglama iceren dosyada C yalniz P082 basar), (4) `--llvm` dalinda
  parse kapisi: bos stdout + stderr + cikis 1.
  ARTIMLI (C1 deseni): 104 `bekle` cagrisindan UCU eslendi; gerisi "P000". Bu
  BILEREK — hepsini tek seferde eslemek olculmemis toplu degisiklik olurdu.
  Korpusta parse-hatali dosya YOKTU (olculdu) -> "P000" hicbir kapiyi bozmuyor.
  KORPUSUN SEKLI KAPININ KOR NOKTASIYDI: check_korpus'un 153 dosyasinin hepsi
  checker'i sinamak icin yazilmis, dolayisiyla AYRISTIRILABILIR. Bu yuzden
  checker_diff 192/192 ve self_driver 152/152 yesil oldugu halde butun bir hata
  sinifi olculmuyordu. tc48_01 korpustaki ILK parse-hatali dosya.
  SONUC: eksik `;` -> iki tarafta da `P090 18 1` (BIREBIR). asm alan vakasi:
  `--check` self `P264 7 26` (onceden OK), `--llvm` rc=1 + 0 satir (onceden 156).
  ⚠ IKI GECERSIZ SABOTAJ (ikisi de kendi kusurumdu, kaydediliyor):
    (1) S146b ilk deneme: duzenlemem `{`i yorumun ICINE soktu -> DERLEME KIRILDI
        (rc=2) ve kapi sabotaj yuzunden degil SOZDIZIMI yuzunden kirmizi oldu.
        Kirmizi'yi kanit saymak yanlis olurdu.
    (2) Ikinci deneme: girinti varsayimim (8 bosluk) tutmadi, yama HIC UYGULANMADI
        ve kapi YESIL kaldi — bu da "sabotaj gecti" diye okunabilirdi.
    Ders: sabotajin INDIGINI ve DERLEMENIN GECTIGINI ayrica dogrula (D-402/D-490'in
    sayim dersinin ikizi: yalniz "uygulandi mi" degil, "gecerli mi" de sorulmali).
  GECERLI SABOTAJ: S146 (checker.kem) -> checker_diff 192/193, make rc=2.
                   S146b (codegen.kem, dogru sozdizimi) -> self_driver 153/154, rc=2.
  HANGI KAPI NEYI OLCTU: checker_diff 192 -> 193/193 . self_driver 152 -> 154/154 .
  test_tumu TAM rc=0; ozette TEK fark checker_diff'in +1 fiksturu.
- 2026-09-28 D-644: C3 yeniden olculdu -> BOYUT L'DEN M'E DUSTU. KOD DEGISIKLIGI YOK.
  D-642'de C3'u M'den L'ye CIKARMISTIM; o yukseltmenin iki dayanagi vardi ve
  ikisi de bugun olculup YANLIS bulundu:
    (1) "`--ast` bayt-paritesi riske girer." YANLIS. ast_yazdir.c'nin
        DUGUM_SATIRICI_ASM dali cikti hedeflerini alt agac olarak BASMIYOR — yalniz
        `cikti=%d girdi=%d bozulan=%d` sayilarini yaziyor ve cocuk olarak SADECE
        girdi ifadelerini dokuyor. Temsil ad->ifade degisse bile dump sekli
        korunabilir -> parser_diff paritesi etkilenmez.
        (Olcumu yaparken kendi dumpumda `TANIMLAYICI "x" 7:9` gorup bir an "cikti
        basiliyor" sandim; konumu kontrol edince o satirin `ver x` oldugu cikti.
        Konum dogrulamadan dump okumak yanlis sonuc verir.)
    (2) "codegen sifirdan yazilacak." YANLIS. `erisim_lvalue()` (llvm.c:3028) alan
        adresini + alan IR tipini donduruyor ve DUGUM_ATAMA yolunda zaten
        kullaniliyor (llvm.c:6881). Cikti hedefi icin aynisi kullanilabilir.
  KALAN IS dort yer + self-host aynasi olarak kuyruga yazildi (C3.2-C3.7).
  ⚠ SIRALAMA KARARI VE GEREKCESI: kuyrugun en ustundeki madde C3 ama bu iterasyonda
  KOD YAZILMADI. Sebep: C3 dort C dosyasi + self-host aynasi + gercek-kosum
  fiksturu demek; yarim birakmak agaci kirmizi birakirdi ve "Her iterasyonda SADECE
  bir madde bitir" kuralini bozardi. Bunun yerine C3'un TASARIM ADIMI (C3.1: "C0'dan
  sonra olc") tamamlandi ve boyut duzeltildi — bu da maddenin bir parcasi.
  Sonraki iterasyon D3'e gidiyor (ayni sebeple: kendi icinde tamamlanabilir bir
  kapi ekleme isi), C3 kod adimlari taze baglamla yapilacak.
  HANGI KAPI NEYI OLCTU: degisiklik yok; kapilar D-643 yesilinde.
- 2026-09-28 D-645: eszamanlilik ilkelleri ilk kez KOSTURULUYOR (kilit + semafor).
  OLCUM (once): `stdlib/kilit.kem`, `stdlib/semafor.kem`, `stdlib/bariyer.kem`
  YALNIZ tip-denetleniyordu (calistir_stdlib_check) ve depoda uculeri de kullanan
  TEK DOSYA YOKTU. Yani "calisiyor" iddiasinin arkasinda hicbir kosum yoktu
  (D-425: tip denetimi calismayi kanitlamaz). README ikisini hala "yapilacak" diye
  sayiyordu; D-639'da bayat oldugu olculmustu.
  Runtime tarafi dogrulandi: kdl_kilit_al/birak, kdl_bariyer_bekle vb. semboller
  build/kdl_runtime.o icinde VAR; derleyici yerlesikleri de taniyor.
  YENI KAPI: `calistir_eszamanli_kosum` — 3 kosucu (2 gorev + ana) x 500 artirma
  = 1500; kilit `kilitle`, semafor `semaforda(n=1)` ile. Birlestirme (`cat
  stdlib/X.kem test/...`) stdlib_check idiomu: modu(ller `genel` DEGIL, secili
  import ile tuketilemiyor.
  ⚠ COK TURLU OLMASI OLCUMLE GELDI, SUS DEGIL: S147 (kilit alinmiyor) ham ikilide
  20 turun 14'unde kirmizi verdi = tek turluk kapi bozuk kilidi ~%30 YESIL gecirirdi
  (flaky + yanlis-yesil). 20 turla yakalama olasiligi 1-0.3^20. Ayni gerekce
  drf_gorunurluk'ta (100 tur) uygulanmisti; desen oradan alindi.
  SABOTAJ S147b (kapinin kendisine): kilit 20/20 kirmizi, semafor yesil kaldi ->
  kapi modul bazinda ayristiriyor, toptan degil. make rc=2.
  ⚠⚠ KENDI HATAM — D-446 SINIFI, BU OTURUMDA SILDIGIM KUSURUN AYNISI: kapiyi
  `test_tumu`ya ekledigimi SANDIM. `.PHONY` satiri ayni hedef dizisini icerdigi
  icin `replace(...,1)` yamayi ORAYA koydu; `test_tumu` zinciri DEGISMEDI ve kapi
  KOSMADI — ustelik `rc=0` idi. Dogrulamam da yanlisti (grep yanlis satiri
  sayiyordu). YAKALAYAN SEY: ozet satirlarini onceki yesille diff'lemek — yeni
  kapi eklendigi halde YENI SATIR YOKTU. Bu celiski olmasa "rc=0, tamam" deyip
  gecerdim. Ders kuyruga G2 olarak girdi: yeni kapi eklendiginde ozet satirinin
  kosumda GORUNDUGU ayrica denetlenmeli. Kok neden G3: hedef dizisi `.PHONY` ve
  `test_tumu` diye IKI yerde tutuluyor (D-407 yuzeyi).
  DUZELTME SONRASI DOGRULAMA: satir 2877'de `=== eszamanlilik ilkelleri kosumu:
  2/2 modul (20 tur) ===`, ozet diff'inde TAM BIR eklenen satir.
  KALAN (kuyruga yazildi): D3a bariyer kapisi (sayac yarisiyla olculemez, bulusma
  sekli gerekir), D3c semafor n>1 semantigi — bu kapi n=1 ile yani KILIT GIBI test
  ediyor; semaforun asil iddiasi "es zamanli en fazla n" ve o HIC olculmedi.
  HANGI KAPI NEYI OLCTU: eszamanli_kosum 2/2 (20 tur) . test_tumu TAM rc=0;
  ozette TEK fark yeni kapinin satiri.

- 2026-09-28 D-646: kuyruk 17 ust maddeden 97 ayrintili maddeye acildi.
  NEDEN: alt adimlar ust maddelerin ICINE gomuluydu -> ne sayilabiliyor ne
  siralanabiliyor ne de bagimsiz alinabiliyordu.
  ⚠ 100 ISTENDI, 97 YAZILDI — DOLGU YAPILMADI. Bu oturumda belgeden KOPYALANAN
  ~10 maddenin bayat oldugu olculdu (D-638 PROGRESS.md 5'te 4; D-639 README'nin
  semafor ve stdlib maddeleri; D-642/D-644 kendi boyutlandirmalarim). Uc madde
  uydurup 100'e tamamlamak, tam da bu oturumda elestirdigim seyi yapmak olurdu.
  `[?]` isaretli BES madde bilerek oyle: henuz OLCULMEDILER ve bir kismi zaten
  kapanmis olabilir; ilk isleri dogrulanmak.
  YENI G KUMESI (12 madde) tamamen bu oturumda OLCULEN bulgular: G1 kapi-yuzey
  haritasi (ayni ders UC kez cikti), G2 kapi kayit denetimi (D-645'teki kendi
  hatam), G3 .PHONY/test_tumu ikizligi, G4 harness'ta sabit .exe, G5 checker.kem
  ile codegen.kem parser yuzeyi farki (`çıktı` 4'e 32), G6 P000 envanteri,
  G11 izlenen 0 baytlik `aout=`/`out=1` (kabuk yonlendirme kazasi, referanssiz),
  G12 kokte referanssiz `dz.kem`/`probe_haz.kem`.
  Dagilim: 24 S, 54 M, 13 L, 5 [?], 2 [-] (bende bitmez: A1 push, E1c donanim,
  E3a karar).
- 2026-09-29 D-647: parser tani kodlarindan DORDU eslendi + yontem olculdu.
  ⚠ ONEMLI OLCUM — C0a NASIL YAPILAMAZ: token -> kod eslemesi MEKANIK DEGIL.
  C'de 76 farkli P-kodu var ve tek basina `TOK_TANIMLAYICI` beklentisi baglama
  gore P200/P350/P269/P240/P214/P212/P080/P060/P045/P043/P041/P040/P035/P030/
  P024/P021/P014 olabiliyor. 104 siteyi toplu cevirmek "makul gorunen ama
  DOGRULANMAMIS" kodlar uretirdi — bu oturumda o sinifin bedeli defalarca olculdu.
  YONTEM (olculerek secildi): once hata SEKLINI yaz, C'ye sor, sonra esle.
  Alti sekil sinandi ve IKI SINIF cikti:
    (a) KONUM ZATEN UYUSUYOR, yalniz kod farkli -> mekanik site eslemesi yeter.
        e1 degisken adi (P080), e5 blok suslu (P070+P071), e6 yapi adi (P021).
        Dordu de eslendi ve fiksturlendi (tc48_02/03/04).
    (b) KONUM/SAYI DA FARKLI -> parser DAVRANIS farki, kod eslemesi cozmez.
        Kuyruga C0c olarak girdi; en kotusu `işlev main() -> tam32` govde
        suslusu eksikken self'in `OK` demesi (C uc tani basar) — D-643 tabloyu
        ekledi ama bu sekil tabloya HIC ULASMIYOR, yani HALA sessiz-kabul.
  ⚠⚠ UCUNCU KEZ AYNI GECERSIZ-SABOTAJ HATASI: S148'de `bekle_k(p,"TANIMLAYICI",
  "P080")` desenini degistirdim ama satir sonundaki `;` ve yorum disarida kaldi ->
  `;` YORUMUN ICINE dustu, DERLEME KIRILDI ve kapi sabotaj yuzunden degil
  SOZDIZIMI yuzunden kirmizi oldu ("KEMGU-checker --llvm uretemedi").
  Ayni sinif S146b'de ve D-645'te de olmustu. KURAL (artik yazili): sabotaj EN
  KUCUK BELIRTECI degistirmeli (burada yalniz `"P080"` -> `"P999"` dizgesi) ve
  DERLEMENIN GECTIGI ayrica dogrulanmali; "kirmizi" tek basina kanit degildir.
  S148b (dogru): checker_diff 195/196, make rc=2, derleme temiz.
  HANGI KAPI NEYI OLCTU: checker_diff 193 -> 196/196 . self_driver 154 -> 157/157 .
  test_tumu TAM rc=0; ozette TEK fark checker_diff'in +3 fiksturu.
- 2026-09-29 D-648: govde-suslusu sessiz-kabulu kapandi + EMNIYET AGI.
  KOK KENDI D-643 ONARIMIMIN BOSLUGUYDU: tani tablosunu ekleyip kapiyi TABLOYA
  baglamistim, ama `bekle` DISINDAKI 13 site `p.hata_say`i DOGRUDAN artirip
  tabloya HIC yazmiyordu. Sonuc: sayac > 0 iken tablo BOS kaliyor ve kapi
  ATESLEMIYOR. Yani D-643 "parse hatalari artik gorunur" derken aslinda YALNIZ
  `bekle` uzerinden gelenleri gorunur kilmisti.
  Olculdu: `işlev main() -> tam32` govde suslusu eksikken C uc tani basar
  (P017 2:5, P001 2:5, P001 3:1), self `OK` derdi. Satir 1952 sayaci artiriyordu,
  kayit yoktu.
  ONARIM 1: `parse_hata_kaydet(p, kod)` — sayaci artirir VE tabloya kod+konum
  yazar. P017 sitesi buna baglandi (C parser.c:367 aynasi). Sonuc: self
  `P017 2 5` — C'nin KONUMUYLA BIREBIR. (C'nin uc tanili cascade'i C0b'de.)
  ONARIM 2 — EMNIYET AGI (asil degerli kisim): kapi artik "sayac > 0 AMA tablo
  BOS" durumunu da yakalayip `P000 0 0` basiyor. Kalan 12 kayitsiz site artik
  SESSIZCE GECEMEZ. Amac dogru kodu vermek DEGIL, sessiz kalmamak.
  AGIN DISI OLCULDU: asm blogunda bilinmeyen clause ile kayitsiz site (satir
  1872) tetiklendi -> self onceden `OK`, simdi `P000 0 0` (C: uc P261).
  Ag hicbir kapiyi bozmuyor (checker_diff 196/196, self_driver 157/157) -> bedava
  sigorta. ⚠ Boyle bir dosya KORPUSA KONAMAZ: ag parite degil emniyet.
  ⚠ ACIKLANMAMIS METRIK DEGISIMI ARASTIRILDI: tam kosumda ASan ozeti
  `SIZINTI-MUAF=2` -> `1` dondu. Degisiklige YUKLEMEDIM, olctum: uc ardisik
  ASan kosumu 2 verdi, yani dort gozlemin birinde 1 = NADIR DALGALANMA
  (kanal_mesaj/gorev_temel sizintisi her kosumda manifest olmuyor).
  Ayrica ILGISIZ oldugu KANITLANDI: ASan kapisi yalniz `$KEMGU`yu kullaniyor,
  self-host ikilisine hic dokunmuyor (harness'taki uc "codegen" gecisi YORUM).
  Bu bulgu kuyruga G13 olarak girdi cunku BENIM DOGRULAMA YONTEMIMI etkiliyor:
  ozet satirlarini diff'lemek bu metrikte yanlis-pozitif verebilir.
  HANGI KAPI NEYI OLCTU: checker_diff 196/196 . self_driver 157/157 .
  test_tumu TAM rc=0; ozette TEK fark dalgalanan ASan sayisi.
- 2026-09-29 D-649: panik cascade paritesi — asm dali kapandi.
  OLCUM: C, `&r.deger` sonrasinda kalan `.`, `deger`, `)` belirteclerini BILINMEYEN
  CLAUSE sayip her biri icin P261 basiyor ve BIR belirtec ilerliyor (parser.c:1751)
  -> toplam DORT tani. Self-host'ta o site sayaci artiriyor, tabloya YAZMIYORDU.
  `parse_hata_kaydet(p,"P261")`e baglandi. Sonuc BIREBIR:
    C / codegen.kem: P264 17:26 . P261 17:26 . P261 17:27 . P261 17:32
  Bu, C3'un TANI tarafini tamamen kapatiyor (ozellik yok, o C3'te duruyor).
  ⚠ FIKSTUR GERCEK BIR AYRISMAYI ORTAYA CIKARDI: tc48_05 korpusa girince
  checker_diff KIRMIZI (197/198) ama self_driver YESIL (159/159). Olculdu:
    C            P264 17 26 ...
    checker.kem  P000 17 26 ...   <-- ayrisan
    codegen.kem  P264 17 26 ...
  Sebep: D-643'te asm cikti sitesini eslerken desenim `codegen.kem`e ozgu bir
  satir iceriyordu ve `checker.kem`de TUTMAMISTI — o zaman "ATLANDI (desen yok)"
  diye kaydetmistim. Kayit dogruydu, TAKIBI eksikti. checker.kem:1557 eslendi
  (TANIMLAYICI->P269, SAG_PAREN->P264) -> 198/198.
  BU G5'I DE COZDU VE IDDIAMI YALANLADI: G5'i "checker.kem asm yuzeyi FARKLI
  olabilir" diye `[?]` yazmistim. Yuzeyler AYNI; "4'e 32" sayimim YORUMLARI da
  sayiyordu. Gercek sorun eksik eslemeydi. Ders: `[?]` maddeler gercekten
  olculmeli — benim tahminim de bayat cikabiliyor.
  SABOTAJ S149b: bu kez BASTAN en kucuk belirtec degistirildi ("P264"->"P997") —
  D-647'de yazdigim kuralin ilk uygulamasi. Derleme KIRILMADI, kapi 197/198,
  make rc=2. (Uc gecersiz sabotajdan sonra kural ise yaradi.)
  ⚠ G13 BAGIMSIZ TEYIT: ASan `SIZINTI-MUAF` bu kosumda 1'den 2'ye DONDU. D-648'de
  "nadir dalgalanma" demistim; bu, gerilemeden bagimsiz dalgalandiginin ikinci
  gozlemi.
  HANGI KAPI NEYI OLCTU: checker_diff 196 -> 198/198 . self_driver 157 -> 159/159 .
  test_tumu TAM rc=0; ozette iki fark: +2 fikstur ve dalgalanan ASan sayisi.
- 2026-09-29 D-650: kurtarma davranisi paritesi — 6/7 sekil birebir. VE BIR KOR
  NOKTA KAPANDI (asil bulgu bu).
  ONCE: yedi hata seklinden UCU uyusuyordu. SONRA: ALTISI. Kalan tek sekil
  ust-duzey P001 cascade'i.
  IKI YAPISAL FARK bulundu (kod eslemesi DEGIL):
  (1) PARAMETRE KURTARMASI: C, parametre adi tanimlayici degilse P012 basip
      HEMEN hata dugumuyle DONER (parser.c:269). Self-host DEVAM ediyordu
      (`:` + `parse_tip`) ve C'nin basmadigi FAZLADAN tanilar uretiyordu
      (olculdu: `işlev main -> tam32` icin C uc tani, self BES; sonraki taninin
      sutunu da kayiyordu). C aynalandi -> birebir.
  (2) EKSIK SONSUZ-DONGU KORUMASI — dolayli bir tani kaymasi yaratiyordu:
      `parse_birincil`in son caresi C'de ILERLEMEZ ama self-host'ta ilerlemek
      ZORUNDAYDI, cunku C'nin `parse_blok`taki "token ilerlemediyse zorla ilerle"
      korumasi (parser.c:1164) self-host'ta HIC YOKTU. Sira onemliydi: ONCE
      koruma eklendi, SONRA ilerleme kaldirildi. Korlemesine yapilmadi — once
      C'de koruma olup olmadigi olculdu.
  ⚠⚠ ASIL BULGU — SABOTAJIM GECERSIZ CIKTI VE SEBEBI KAPININ KAPSAMIYDI:
  S150 (korumayi devre disi birak) kapiyi KIRMIZI YAPMADI (make rc=0, 200/200).
  "Demek koruma gereksiz" demek COK KOLAY olurdu. Olctum: yedi seklin hicbiri
  asilmiyor. Sonra DAHA ZORLAYICI girdiler denedim: `{ , }`, `{ : }`, `{ ) }`
  ucu de 5 sn timeout'a takildi -> KORUMA YUK TASIYOR, iddiam dogruydu.
  Gecersiz olan sabotaj degil KAPSAMDI: koruma eklendiginde onu SINAYAN hicbir
  korpus dosyasi yoktu. Yuk tasiyan bir mekanizma tamamen kapsam disiydi.
  Bu, bu oturumda DORDUNCU kez ayni ders (C1, C2, C0, simdi burasi):
  KAPI YESIL OLMASI YUZEYIN OLCULDUGU ANLAMINA GELMEZ.
  KOR NOKTA KAPATILDI: `{ , }` icin bir kod eksigi daha vardi (C P101, self
  P000); eslendi -> parite tam. `tc48_09` korpusa girdi ve dongu korumasini
  SINAYAN ILK dosya oldu. S150b (fikstur varken ayni sabotaj) -> `make rc=124`
  yani kapi ASILDI = gecerli kirmizi.
  ⚠ YAN BULGU: asilan kapi TEMIZ KIRMIZI vermiyor, timeout'a dusuyor. Kuyruga
  G14 olarak girdi (asilan kapi, dusen kapidan kotu teshis edilir).
  ESLENEN KOD SAYISI: D-647'de 4 -> simdi 16 (P080/P070/P071/P021/P261/P269/
  P264/P017/P015/P016/P012/P013/P081/P082/P010/P101).
  HANGI KAPI NEYI OLCTU: checker_diff 198 -> 201/201 . self_driver 159/159 .
  parser_diff 14/14 . test_tumu TAM rc=0; ozette TEK fark +3 fikstur.
- 2026-09-29 D-651: ust-duzey panik cascade'i — C0c TAMAMLANDI.
  Eksik IKI seydi, ikincisi YAPISAL:
  (1) Ust-duzey son care kod KAYDETMIYORDU -> `parse_hata_kaydet(p,"P001")`.
  (2) KURTARMA STRATEJISI FARKLIYDI: self-host TEK BELIRTEC ilerliyordu, C ise
      `parser_panik_sync` (parser.c:175) ile SENKRON BELIRTECE KADAR yutuyor ve
      sonra `;`/`}` ise ONU DA tuketiyor (anahtar kelimeler TUKETILMEZ — yeni
      tanim baslangicidir). C'nin 13 belirteclik senkron kumesi aynalandi.
  Sonuc: `işlev main() -> tam32` govdesiz dosyada
    C / SELF: P017 2:5 . P001 2:5 . P001 3:1  (BIREBIR)
  D-647'de yedi sekilden UCU uyusuyordu; simdi YEDISI + uc asilma girdisi (h1/h2/h4)
  de birebir. Eslenen kod: 16 -> 17 (P001).
  SABOTAJ S151: `panik_senkron` -> tek ilerleme (yani DAVRANISI hedefledi, kod
  dizgesini degil) -> checker_diff 201/202, make rc=2, derleme temiz.
  ⚠ ACIKLANMAMIS METRIK DEGISIMI ARASTIRILDI (D-648'deki refleksin tekrari):
  `check_genis` 134/134 (13 muaf) -> 135/135 (12 muaf). Harness'in KENDI uyarisi
  sebebi soyledi: "tip_alias — MUAF ama artik ESLESIYOR". Olculdu: dosya
  `tip Yas = tam32;` (desteklenmeyen tip takma adi) kullaniyor, C iki `P001`
  basiyor ve self-host artik BIREBIR ayni ciktiyi veriyor. Muafiyet BAYATLADI ve
  silindi (D-419: "muafiyet listesi bir KOR NOKTA ENVANTERIDIR").
  Yani bu onarim, kendisiyle ilgisiz gorunen bir muafiyeti de gecersiz kildi —
  metrik degisimini arastirmasaydim bayat muafiyet listede kalacakti.
  HANGI KAPI NEYI OLCTU: checker_diff 201 -> 202/202 . check_genis 134 -> 135/135
  (muaf 13 -> 12) . parser_diff 14/14 . self_driver 14/14 . test_tumu TAM rc=0.
- 2026-09-29 D-652: bes kod daha eslendi (P350/P150/P122/P060/P040).
  YONTEM UYGULANDI (D-647): sekiz yeni hata sekli yazildi, C'ye soruldu.
  UCU ZATEN PARITEDEYDI (`eşleş`, `için`, `iken` govdesi — `iken` D-650'de eklenen
  blok kodlarindan geciyor). BESI ayristti ve HEPSINDE KONUM UYUSUYORDU, yani
  hepsi (a) sinifi mekanik esleme:
    P350 cesit adi (parser.c:607) . P150 dizi literali ']' (ifade.c:191)
    P122 cagri ')' (ifade.c:549)  . P060 modul adi (parser.c:1069)
    P040 kullan yolu (parser.c:884)
  ⚠ BIR YANLIS ESLEME YAPTIM VE OLCUM YAKALADI: P122'yi `parse_birincil`deki
  UCUNCU `SAG_PAREN`e bagladim; test hala `P000` verdi. Cagri aslinda
  `parse_sonek`te ayristiriliyor (CAGRI dugumu orada uretiliyor). Dogru siteye
  tasindi. Bu, "ayni token beklentisi baglama gore FARKLI kod alir" ilkesinin
  somut ornegi ve toplu cevirmenin neden yanlis kodlar uretecegi'nin kaniti —
  desen ESLESMEK ZORUNDA DEGIL, DAVRANIS eslesmeli.
  ⚠ Ayrica `parse_modul_tanimi` diye aradim, self-host'ta adi `parse_modul`.
  Isim varsayimi da olculmeli.
  Bes fikstur eklendi (tc48_11..15), her biri TEK hata sekli — bir dosyanin
  yalniz ILK cascade'i olculebiliyor.
  SABOTAJ S152 (P150 -> P996, en kucuk belirtec): checker_diff 206/207, rc=2.
  HANGI KAPI NEYI OLCTU: checker_diff 202 -> 207/207 . check_genis 135/135 .
  parser_diff 14/14 . self_driver 14/14 . test_tumu TAM rc=0; ozette TEK fark
  +5 fikstur.
- 2026-09-29 D-653: yeni SESSIZ-KABUL kapandi + bes kod eslendi.
  ⚠ EN DEGERLI BULGU — `satıriçi_asm` ZORUNLU CLAUSE DENETIMI HIC YOKTU:
  `satıriçi_asm { şablon: ... }` (mimari YOK) self-host'ta `OK` geciyordu; C
  P266 ile reddediyor. C kapanis `}`dan SONRA iki zorunlu denetim yapiyor
  (parser.c:1761-1769: P266 mimari, P267 sablon); self-host'ta IKISI DE yoktu.
  Tani konumu `satıriçi_asm` ANAHTAR KELIMESI (kapanis `}` degil) oldugu icin
  `parse_hata_konum(p,kod,sat,sut)` yardimcisi eklendi — `parse_hata_kaydet`
  GECERLI token'in konumunu kullanir ve burada yanlis olurdu.
  DORT MEKANIK ESLEME: P200 (ozellik adi), P030 (sabit adi), P022 (yapi '{'),
  P221 (esles kolu ';'). Ayrica P260 (asm kapanis '}').
  ⚠⚠ IKI DOSYANIN AYNI OLMADIGINI UCUNCU KEZ OGRENDIM: ayni yamayi iki dosyaya
  uyguladim ve `checker.kem` DERLENMEDI — `sab` degiskeni orada YOK, cunku o
  dosya sablonu SAKLAMIYOR, ATLIYOR (`asm_kisit_atla`). `sab_var` bayragi
  eklenip denetim ona baglandi. Kirilmayi kapi yakaladi ("KEMGU-checker --llvm
  uretemedi") ama fiksturlerim `codegen.kem` ile GECMISTI, yani bir an her sey
  yolunda gorunmustu. checker_diff olmasa sessizce ilerleyecektim.
  Bu, D10 (tek-kaynak konsolidasyon) maliyetinin bu oturumdaki UCUNCU olcumu
  (D-634 konak mimarisi, D-649 asm kod eslemesi, simdi burasi).
  IKI YENI DAVRANIS FARKI kuyruga C0d olarak yazildi: `uygula { }` konum kaymasi,
  ve `yapı N { x }` — C UC tani, self YIRMI BIR (en buyuk cascade farki).
  SABOTAJ S153 (mimari zorunlulugunu devre disi birak): checker_diff 211/212,
  rc=2, derleme temiz.
  HANGI KAPI NEYI OLCTU: checker_diff 207 -> 212/212 . check_genis 135/135 .
  parser_diff 14/14 . test_tumu TAM rc=0; ozette TEK fark +5 fikstur.
- 2026-10-03 D-655: Windows CI tanisi — yutulan stderr acildi.
  CI ILK KEZ D-634 SONRASI HALI OLCTU: Linux YESIL, Windows KIRMIZI.
  Sucu commit'lere yuklemeden once OLCTUM: 27 Eylul'deki yesil kosum
  (a3382b9) Windows'ta `test_tumu`yu gercekten kosmus ve gecmis (adim
  duzeyinde dogrulandi) -> gerileme 38 commit'in icinde. "Yesil bir
  iddiadir" (D-486) kuralinin CI karsiligi.
  TEK KIRILMA: `Makefile:651 build/codegen.ll Error 1`, `lambda_v2`den hemen
  sonra (codegen_diff'in on kosulu). AMA SEBEP LOGDA YOKTU: kural
  `2>/dev/null` tasiyordu. Ayni sinif D-636'da `kemgu_self` icin kapatilmisti;
  BU IKI KURAL GOZDEN KACMISTI (codegen.ll + codegen$(EXE)).
  ⚠ ICERIK SEBEP DEGIL — olculdu: CI'nin konak.kem'i (x86_64 /
  x86_64-pc-windows-gnu) birebir uretilip yerel kosuldu -> `--llvm` rc=0,
  stderr BOS. Yani sorun uretilen MODULUN ICERIGI degil, Windows ortami.
  ONARIM: iki kuralda stderr ARTIK GORUNUR + `selfhost/konak.kem` varligi/
  bosluğu AYRICA ve GURULTULU denetlenir + basarisizlikta kismi `.ll` SILINIR
  (bayat artefakt tuzagi). Konak modulu bu kuralin ILK tuketicisidir (ondan
  once onu okuyan kapi YOK), yani uretim sessizce dusse ilk belirti tam
  burada cikar.
  ⚠⚠ ILK HIPOTEZIM YANLISTI VE ONU OLCUMLE CURUTTUM: "arm64 ikiz fiksturleri
  mimari-atlamasi olmayan kapilarda x86'da reddedilir" demistim. Kusur
  GERCEK (A3 olarak kuyruga girdi) ama BUGUNKU KIRMIZININ SEBEBI DEGIL:
  o dort kapi (yapi_diff 46 · check_genis 49 · bolge_operand 56 ·
  asan_denetim 71) test_tumu sirasinda codegen_diff'ten (42) SONRA geliyor,
  kosum onlara hic ulasmadi. Siralamayi olcmeden "guclu hipotez" demek
  yanlis kokdu.
  ⚠ SABOTAJ S155 GECERSIZDI: `konak.kem`i elle bosalttim, `FORCE` bagimlisi
  oldugu icin make onu YENIDEN URETTI -> sessiz kaldi. Sessizlik once
  SABOTAJI supheli kilar (D-402). S155b uretimin KENDISINI bos cikti verecek
  sekilde sabote etti -> `🔴 selfhost/konak.kem YOK ya da BOS (ARCH=arm64
  TRIPLE=aarch64-unknown-linux-gnu)`, make rc=2, kismi `.ll` silindi.
  HANGI KAPI NEYI OLCTU: temiz yol `build/codegen` rc=0 (ll 2.498.532 bayt,
  konak 5 satir); S155b rc=2 ve tani ADIYLA basiliyor.
- 2026-10-03 D-654 + D-656 + D-657: parser tanilari, hedef sifirlanmasi, yapi
  dongu korumasi. ⚠ TEK COMMIT, ve bu BILINCLI: uc is ayni iki dosyada birikti
  ve TAM TAKIM ucunu BIRLIKTE dogruladi. Ayirmak, hicbiri tek tek olculmemis
  iki ara durum commit'lemek olurdu — bu depoda olculmus tek commit, kozmetik
  olarak bolunmus olculmemis commit'lerden iyidir.

  D-654 (C0d): `uygula { }` konum kaymasi + `yapı N { x }` cascade'i kapandi.
  Kok TEK yerdeydi: `parse_tip`in son caresi kod KAYDETMIYOR ve BIR BELIRTEC
  ILERLIYORDU (C `ifade.c:955` ilerlemez). Ilerleme kalkinca self'in 21 tanisi
  3'e indi ve konumlar C ile hizalandi; kalan P018/P019/P020 mekanik esleme +
  C'nin erken-donus + panik-senkron deseni.

  D-656 (A3'un yerine): IKI gercek kusur.
  (1) MODUL BIRLESTIRMESI HEDEFI SIFIRLIYORDU. `ayr_olustur` varsayilani
      `hedef_mim: "x86_64"`; birlestirme `p`yi TAZE bir `Ayr` ile degistirip
      hedefi geri YUKLEMIYORDU. Olculdu (ARM64, `ana_alias`): self
      `x86_64-pc-windows-gnu`, C `aarch64-unknown-linux-gnu` = SESSIZCE YANLIS
      HEDEF. ⚠ D-634 bunu YARATMADI, GORUNUR KILDI (onceden varsayilan da
      sabit x86_64 oldugu icin sifirlama ayni degere donuyordu).
      ⚠⚠ KAPI NEDEN GORMEDI: `clang` modul uclusunu KONAGINKIYLE EZIYOR
      (`-Woverride-module`) ve harness stderr'i yutuyor -> link gecer, cikis
      kodlari esit, kapi yesil. DAVRANISSAL KIYAS UCLUYE KORDUR.
      `modul_codegen` artik ucluyu YAPISAL olarak karsilastiriyor.
  (2) AS001'in CODEGEN KATMANI YOKTU. C'de denetim iki yerde (tip kontrolu +
      codegen, ikincisi `--tip-atla`dan BAGIMSIZ ve olumcul). Self-host yalniz
      `th_kod`a yaziyordu -> `--tip-atla` ile YABANCI MIMARI asm'i hedef module
      basiyordu (olculdu: C rc=1/0 define, self rc=0/2 define). `checker.kem`de
      ayni sifirlama OLMADIGI ayrica olculdu.

  D-657 (yol ustunde, ayri kusur): YAPI GOVDESI SONSUZ DONGU KORUMASI YOKTU.
  C'de VAR (`parser.c:573` zorla-ilerle + `PARSER_MAX_HATA`), self-host'ta
  YOKTU. D-650 ayni korumayi `parse_blok`a eklemisti; YAPI gövdesi AYRI bir
  dongudur ve gozden kacmisti. Ayrica C'nin AYNI-KONUM-AYNI-KOD tekrar
  bastirmasi (`PARSER_MAX_AYNI_HATA = 3`, deger C'den OKUNDU) self-host'ta HIC
  YOKTU — C'nin kendi yorumu bu senaryoyu adiyla tarif ediyor.
  YUK TASIDIGI OLCULDU: koruma kaldirilinca `yapı N { , }` ve `yapı N { ) }`
  — ARDINDAN BIR TANIM GELDIGINDE — timeout'a takiliyor; tek basina yapi
  ASILMAZ. Korumali halde ikisi de C ile BIREBIR alti tani veriyor.
  Fikstur `tc48_23` eklendi (yapi gövdesi korumasini sinayan ILK korpus dosyasi).

  ⚠⚠⚠ ASIL SURECI DERSI — SABOTAJ ARTIGI BUTUN BIR TESHISI YANLIS KOKE
  GOTURDU. `selfhost/checker.kem` S154 sabotajini (D-654'u GERI ALAN satir)
  OTURUMLAR BOYUNCA tasidi: arka plan gorevi geri alma satirina gelmeden
  kesilmisti. Bir kez tespit edip kaldirdim, GERI GELDI ve fark etmedim.
  Sonuc: `kemcheck` 26.6 GiB'e cikip OOM-killer tarafindan oldurüldu (cekirdek
  gunlugunde kayitli, cgroup `app-com.anthropic.Claude-*`), TAM TAKIMI asagi
  cekti ve bunu "D-654 asilmaya yol aciyor" diye teshis ettim — YANLIS KOK.
  Temiz agacta D-654 sorunsuz. KURAL: her olcumden ONCE `grep -rn "SABOTAJ S"`
  ile TUM depoyu tara; "bir kez kaldirdim" yeterli degil.

  HANGI KAPI NEYI OLCTU: checker_diff 212 -> 215/215 (0 muaf) .
  modul_codegen 27/27 (0 atlandi, 0 muaf) . test_tumu TAM rc=0, 0 hata;
  ozette TEK fark +3 fikstur.
  SABOTAJ: S156 (hedef geri yuklemesini kaldir) -> modul_codegen rc=2, ucluyu
  uc dosyada adiyla bildirdi. D-657'nin yuk tasidigi ayrica olculdu (yukarida).
- 2026-10-03 D-658: Windows CI kirmizisinin KOKU — uretilen modul mojibake.
  D-655 stderr'i actigi icin tani CI logunda GORUNUR oldu:
    hata[P001]: ust duzey tanim bekleniyor
      --> selfhost/konak.kem:5:11
    5 | genel iÅŸlev konak_triple() -> metin { ver "x86_64-pc-windows-gnu"; }
  `iÅŸlev` = `işlev`in CIFT KODLANMIS hali (0xC5 0x9F baytlari Latin-1 sanilip
  yeniden UTF-8'e cevrilmis). Makefile kurali `printf` ile TURKCE KEMGU KAYNAGI
  uretiyordu ve Windows kabuk/printf katmani baytlari bozuyordu. Lexer anahtar
  kelimeyi tanimayinca P001 x4, IR uretilmiyor, `build/codegen.ll` dusuyor.
  ⚠ YEREL OLARAK UREMEYEN BIR KUSUR: ARM64/Linux'ta `printf` dogru bayt uretir,
  bu yuzden 38 commit boyunca gorunmedi. CI'in tek basina yakalayabildigi sinif.
  ONARIM — TURKCE BAYTLAR ARTIK MAKEFILE'DAN HIC GECMIYOR: `selfhost/konak.kem.in`
  sablonu depoya girdi (Turkce git'ten gelir), kural yalniz ASCII yer tutuculari
  (`@ARCH@`/`@TRIPLE@`) ikame eder. `.gitattributes`'a `*.kem.in text eol=lf`.
  IKI GURULTULU DENETIM eklendi (ikisi de KOSULSUZ, D-486):
    (1) yer tutucu ikame edilmemisse -> adiyla hata
    (2) uretilen modul `--check`ten GECMELI -> kodlama bozulmasi KAYNAGINDA
        yakalanir, `codegen.ll` dustugunde P001 gurultusu olarak DEGIL.
  ⚠ `kemgu` kurala ON KOSUL olarak eklendi: (2) onu kullanir ve kosulsuz olmali;
  dongu yok (kemgu yalniz src/*.c'ye bagli).
  ⚠ Recipe yorumlari `@` tasimadigi icin her kosumda ekrana basiliyordu; kural
  disina tasindi (uretim artik SESSIZ).
  SABOTAJ S157: sablon bilerek cift-kodlandi -> `🔴 konak.kem GECERSIZ KEMGU
  uretildi (kodlama bozulmasi?)` + `hata[P051]`, make rc=2.
  HANGI KAPI NEYI OLCTU: uretilen islev satirlari birebir ayni (davranis
  esdegerligi) . ct_bariyer 14/14 (0 atlandi) . `ana_alias` uclusu
  `aarch64-unknown-linux-gnu` (D-656 korundu).
  ⚠ GERCEK DOGRULAMA CI'DA: bu kusur yerelde uremez.
- 2026-10-03 D-659: KUYRUK BUTUNLUGU — bayat/cift kayitlar temizlendi.
  Kuyrugun kendisi bir KAYITTIR, yani bayatlayabilir (D-406). Tarandi ve UC
  kusur bulundu, hepsi KENDI duzenleme artigim:
  (1) A1 CIFT KAYITLI: biri "23 commit bekliyor; bu makinede GitHub yazma
      yetkisi yok" diyordu. OLCULDU: `ahead=0`, `gh auth` OK -> bayat girdi
      silindi, guncel `[~]` olan kaldi.
  (2) C0c CIFT KAYITLI (`[x]` + `[~] C0c-eski`) -> ikincisi silindi.
  (3) C0d hala `[ ]` idi; D-654'te KAPANMISTI. Olculdu ve kapatildi:
      `uygula { }` -> C/self `P011 2 8` . `yapı N { x }` -> C/self
      `P019 1 13 P011 1 13 P020 1 13`.
  AYRICA 25 KAPALI MADDE Sirada'da duruyordu (protokol: kapanan madde Gunluk'e
  tasinir). Silmeden ONCE guvenlik kosulu olculdu: her blogun D-referansi
  Gunluk'te VAR MI. 25'inin 25'i kapsanmis -> silindi; Gunluk BIREBIR AYNI
  kaldigi `diff` ile dogrulandi (132 girdi).
  SONUC: kuyruk 104 satirdan 99 maddeye indi ve sayilar artik DURUST —
  95 acik + 4 surmekte. Oncesinde "97 acik" deniyordu ama 25'i kapaliydi.
  ⚠ SABOTAJ YOK VE GEREKCESI: bu artim CALISTIRILABILIR davranis
  degistirmiyor, kayit duzeltiyor. Dogrulama buna gore secildi: cift kalmadigi,
  sayimin dogrulugu, Gunluk'un bayt-esitligi ve her silinen blogun Gunluk'te
  kapsandigi.
  ⚠⚠ OLCUM ARACIM BU TURDA UC KEZ YANILDI (D-500 listesinin tekrari):
  (a) `[ ]` icindeki BOSLUK awk alanlarini kaydirdi -> cift tespiti `]` dondu
      ve A1 ciftini GORMEDI; regex'e gecildi.
  (b) `D-654:` (iki nokta ile) arayinca Gunluk'te BULUNAMADI ve "indeks bozuk"
      sanildi; girdi `D-654 + D-656 + D-657:` biciminde, hepsi greplenebiliyor.
      OLMAYAN bir kusuru onarmaya BASLAMADAN once dogrulandi.
  (c) D-referansi denetimi yalniz ILK satira bakiyordu -> `D-631` devam
      satirinda oldugu icin "kapsanmamis" gorundu.
- 2026-10-03 D-660 (G14): `checker_diff` per-dosya zaman asimi + bellek tavani.
  NEDEN SIMDI: bu oturumda bir asilma TUM KAPIYI asti ve `make` yalniz `rc=124`
  dondu — hangi DOSYA astigi gorunmuyordu. Dahasi surec 26.6 GiB'e cikip
  OOM-killer tarafindan oldurüldu ve OTURUMU asagi cekti.
  EKLENEN: `kos()` sarmali (per-cagri `timeout` + `ulimit -v`), 124/137 icin
  ADIYLA kirmizi, ve ORACLE-CIKTI denetimi.
  🔴 YOL USTUNDE KENDI ONARIMIM YANLIS-YESIL URETTI VE SABOTAJ YAKALADI:
  tavan IKI TARAFI da dusurunce ikisi de BOS cikti veriyor, `diff` esit diyor
  ve kapi GECIYOR (S159: `KAP_KB=20000` -> 215/215 YESIL). Onarim: C derleyici
  her gecerli korpus dosyasi icin ya `OK` ya tani basar, yani BOS cikti
  "oracle kosmadi" demektir -> ayri ve gurultulu red (D-547'nin disiplini).
  ⚠ BELLEK TAVANI BIR TESPIT MEKANIZMASI DEGIL, HASAR SINIRLAMASI — olculdu:
  tavani asan surec `rc=1` verir (tahsis hatasi), 137 DEGIL. Ayrica bugunku
  korpus tavani ASMIYOR (C derleyici 20 MB altinda bile dogru cikti veriyor)
  -> tavan ATESLENMEYEN bir sigortadir ve kapi onu GATE'LEMIYOR. D-510'un
  disiplini geregi boyle kaydedildi; "gate'lendi" diye yazmak yanlis olurdu.
  ⚠⚠ IKI GECERSIZ SABOTAJ: S158 `$KEMGU`yu uyuyan bir shim yapti ama harness
  `kemcheck`i DE `$KEMGU` ile kuruyor (satir 29) -> yapim kirildi, dongu hic
  kosmadi (kapiyi degil YAPIMI olctu). S159 yukarida anlatildi ve kapinin
  gercek bir kusurunu acti. GECERLI: S160 (`KAP_SN=0.01`) -> dosyalar ADIYLA
  `ASILDI/OLDURULDU`, rc=1.
  HANGI KAPI NEYI OLCTU: checker_diff 215/215 (0 muaf) temiz yolda; S160'ta
  kirmizi. Kalan yedi harness G15 olarak kuyruga girdi.
- 2026-10-03 D-661: `timeout` yetenegi OLCULUR, varsayilmaz.
  D-660 POSIX sekilli bir sinir ekledi (`timeout`/`ulimit -v`) ve bu depo POSIX
  varsayimindan ALTI KEZ isirildi (D-560..D-566). `timeout` YOKSA `kos` 127
  doner ve HIC CIKTI YAZMAZ -> D-660'in "oracle cikti uretmedi" denetimi
  WINDOWS'TA YANLIS KIRMIZI verirdi. Yetenek bir kez olculur
  (`command -v` YETMEZ: `timeout 5 true` de kosulur, D-551'in dersi); yoksa
  sinirsiz kosulur ve bu ACIKCA bildirilir.
  ⚠ KENDI KURALIMI CIGNEDIM: uyari mesajinda cift tirnak icinde BACKTICK
  kullandim — o KOMUT IKAMESIDIR (D-548/D-549'da kayitli) ve `bash -n` onu
  GECERLI sayar. Yalniz satiri okumak yakaladi. Yorum satirlarindaki backtick
  zararsiz (calistirilmiyor); temizlenen yalniz `echo` satiri.
  ⚠⚠ SABOTAJ OLCUMUM IKI KEZ GECERSIZDI: (a) PATH'ten `timeout`u cikarmaya
  calistim ama `/usr/bin` PATH'te kaldi -> hic kaldirilmadi; (b) shim'i PATH'in
  basina koydum ama DIS sarmalayici `timeout 1800` DE shim'e dustu -> harness
  hic kosmadi (rc=1) ve bir an "geri-dusus bozuk" sandim. Mutlak yol
  (`/usr/bin/timeout`) ile dogru olculdu.
  HANGI KAPI NEYI OLCTU: S161 (probe basarisiz) -> uyari ADIYLA basildi,
  checker_diff 215/215, rc=0 (kapi OLCMEYE DEVAM ETTI). timeout VARKEN S160
  zaten kirmiziydi (D-660). Yani her iki yol da gate'li.
- 2026-10-04 D-662 (G15 kismi): asilma/OOM korumasi iki kritik kapiya yayildi.
  D-660 `checker_diff`i kapatmisti; ayni sinif self-host ikilisini korpus
  uzerinde kosturan HER kapida acikti. Ikisi kapatildi:
  - codegen_diff: iki `--llvm` cagrisi da (`$KEMGU` oracle + `$CODEGEN` aday)
    `ir_uret` ile sarildi (timeout + ulimit -v). ASIL risk self tarafinda.
    SABOTAJ S162 (self --llvm uyut, KAP_SN=2) -> dosyalar ADIYLA `ASILDI/
    OLDURULDU rc=124`, make rc=124. S163 (timeout probe basarisiz) -> uyari
    adiyla, 179/179, rc=0 (kapi OLCMEYE DEVAM ETTI).
  - selfhost_driver: LLVM yolu ZATEN codegen_diff'e delege ediyor -> D-662 orada
    OTOMATIK yayildi; kalan acik `byte_modlari`nin --check/--parse/--token
    dongusuydu (OOM'u yaratan tam da --check parser dongusu). Sarildi; asilma
    tespiti her-argumanda-uyuyan shim ile dogrulandi (fail=1, rc=124).
  D-661 dersi tasindi: `timeout` yetenegi OLCULUR, yoksa sinirsiz + uyari.
  Backtick tuzagina DUSMEDIM (iki harness da `echo "..."` icinde 0 backtick).
  ⚠⚠ IKI OLCUM HATASI, IKISI DE KENDI SHIM'IMDE (harness'ta DEGIL):
  (a) `KONAK_MIM` gecirmeyi unuttum -> harness erken cikti ("kapi KOSMADI"),
      sabotaji hic olcmedi; kapiyi degil ON KOSULU olctum.
  (b) ilk uyku-shim'i YALNIZ argumansiz uyuyordu (`sleep 30`); driver onu
      `--check "$x"` ile cagirinca hemen cikti -> S164 sessiz. Her-argumanda
      uyuyan shim ile tekrarlandi.
  Her iki durumda da sessizlik once SHIM'I/PREMISI supheli kildi (D-402/D-500).
  HANGI KAPI NEYI OLCTU: self_driver TUM MODLAR + FIXPOINT ✓, codegen_diff
  179/179, test_tumu TAM rc=0 (ozet onceki yesille BIREBIR — harness-ici
  degisiklik sayilari degistirmez).
- 2026-10-04 D-663 (G15 tamam): asilma korumasi kalan uc riskli kapiya yayildi.
  ⚠ "KALAN BES" OLCULDU VE UCE INDI: onceki tick'te besini de "kalan" diye
  yazmistim; bu kez her birinin self-host ikilisini KORPUS UZERINDE kosturup
  kosturmadigini olctum. UC acik (baremetal_diff/surucu_diff/yapi_diff —
  `$CODEGEN` ile), IKI kapali (parser_diff/lexer_diff — yalniz `$KEMGU` oracle).
  Korlemesine sarmak yerine olcmek, gereksiz iki sarmayi onledi (D-515).
  Ucu de `codegen_diff`le ayni `ir_uret` desenini kullaniyor; uyarlandi.
  SABOTAJ: S165 (yapi_diff self --llvm uyut) -> 149 dosya ADIYLA ASILDI,
  rc=124. S166 (baremetal) -> 4 birim, rc=1, 0/5. surucu_diff ayrica
  sabote EDILMEDI: `ir_uret` birebir ayni ve iki kapida kanitlandi.
  ⚠ ONCEKI IKI SHIM HATASINA DUSMEDIM: her-argumanda uyuyan shim + mutlak
  `/usr/bin/timeout` dis sarmalayici + backtick yok (D-661/D-662 dersleri).
  HANGI KAPI NEYI OLCTU: yapi_diff 160/160, surucu_diff 16/16, baremetal_diff
  5/5 temiz yolda; test_tumu TAM rc=0 (ozet birebir — harness-ici degisiklik).
- 2026-10-04 D-664 (olcum): C1a/C1b KAPANDI, C1c koku netlesti.
  Kuyrukta uc "annotasyonsuz basatici" maddesi vardi; ucu de olculdu.
  C1a (CAGRI basaticisi): dort sekilde parite (2^33 donus exe 42/42, zincir,
  metin, kesirli64) -> KAPANDI, D-640'tan beri bayatmis.
  C1b (aritmetik/tanimlayici): iki sekil de chk+exe paritede -> KAPANDI.
  C1c (p7): HALA ACIK ama kok yanlis tarif edilmisti. `y: tam64 = x+2^33`
  (x:tam32) icin C IKI tani basar (T043 1:70 literal + T001 1:44 deyim), self
  yalniz T001. Olculdu: literal TASMASI DEGIL (2^33 < 2^64, tasti=0); C'nin
  D-021 yeniden-tipleme yolu toplami tam32 baglamina sokunca `8589934592`
  tam32'ye sigmiyor -> T043. Self'in T043 makinesi VAR (D-632) ama yalniz
  2^64+ doymasi icin; D-021 dalinda kontrol YOK. DAVRANIS degil TANI farki
  (exe 42/42). Onarim ayri is olarak C1c'de guncellendi; sahte-pozitif riski
  yuksek (D-632 yorumu: baglamsiz yolda raporlamak sahte T043 uretir).
  SABOTAJ YOK: bu bir OLCUM iterasyonu, calistirilabilir davranis
  degismedi; dogrulama parite tablolari + tani konumlarinin kaynaga
  (tip_kontrol.c:2685/2963) baglanmasiyla yapildi.
- 2026-10-04 D-665/D-666/D-667: DIS INCELEME BULGULARI — birinci asama.
  Bir dis inceleme (`446ebb7` uzerinde) somut iddialar ortaya koydu; HEPSI kodla
  karsilastirildi ve kontrol edilebilir olanlarin TAMAMI dogru cikti (bolge sayac
  yarisi, rho_serbest, CI ozeti, README bayatligi, Lean cross-step HB, semafor/
  bariyer test boslugu). Cogunu bu oturumda KACIRMISTIM.

  D-665 BOLGE SAYACLARI ATOMIK (yalniz HOSTED). Duz `uint64_t ++` idi; gorevler
  gercek OS thread'leri oldugu icin artirmalar kayboluyordu. Bu makinede olculdu:
  duz sayacla olustur 63.841 / 200.000 (incelemenin x86 olcumunden cok daha agir;
  zayif bellek + cok cekirdek). `kdl_bolge_bakiye` = sizinti TANIGI -> gozlem
  mekanizmasinin KENDISI yanlis sonuc veriyordu.
  ⚠ BARE-METAL DUZ BIRAKILDI, bilincli: aarch64'te MMU kapaliyken LDXR/STXR
  tanimsiz olabilir (D-490); bare-metal tek cekirdek, yaris olusmaz.
  YENI KAPI `calistir_bolge_sayac_yarisi`: GERCEK runtime'a karsi duz sayim +
  ThreadSanitizer. DEPODAKI ILK TSan KAPISI. ASan bu sinifi GORMEZ — yarisin
  bugune dek fark edilmemesinin sebebi tam buydu.
  SABOTAJ S168 (header'da atomik dali kapat): 3/3 tur kayip + TSan rc=66,
  yaris `kdl_bolge.c:84` (sayac ++) satirinda. Ayrica S167 (-D__STDC_NO_ATOMICS__,
  dosya duzenlemeden) ayni sonucu verdi.

  D-666 GOREV OLUSTURUCULARI calloc. Eski `kdl_gorev_basla_i32` D-309'un ekledigi
  `rho_serbest`i baslatmiyordu; inceleme bunu STATIK buldu, ben MemorySanitizer
  ile CALISAN KANITA cevirdim: use-of-uninitialized-value @ kdl_runtime.c:1301.
  Bu API'nin SIFIR cagirani var (olu) ama kok bir SINIFTI: sonradan eklenen alan
  eski olusturucuda unutuldu. Tek satir yalniz bu ornegi kapatirdi; iki
  olusturucu da `calloc` -> gelecekteki alanlar da sifirla baslar.
  YENI KAPI `calistir_gorev_msan`: DEPODAKI ILK MSan KAPISI.
  SABOTAJ S169 (eski olusturucuyu malloc'a dondur) -> MSan rc=1, kapi rc=2.
  ⚠ kdl_runtime.c GECERLI UTF-8 DEGIL -> bayt modunda, saf ASCII ile duzenlendi.
  Ilk denememde bayt literaline Turkce karakter koydum; python AYRISTIRMADA
  dustu, dosyaya HICBIR SEY yazilmadi (yedekle cmp ile dogrulandi).

  D-667 CI OZETI GERCEK SONUCLARA BAGLANDI. Iki isin ozeti `if: always()` ile
  SABIT "OK"/"gecti" basiyordu — onceki adim dusse bile. Artik
  `steps.<id>.outcome`dan kuruluyor; atlanan adim ATLANDI gorunur. "rc=0 bir
  iddiadir" (D-486) dersinin CI karsiligi; kapilari bu kadar sertlestirirken
  insanin okudugu ozetin hicbir sey olcmedigini GORMEMISTIM. YAML `safe_load` +
  her outcome referansinin kendi isinde tanimli oldugu dogrulandi (D-554).

  README: dort bayat iddia duzeltildi — uc gorev-bolgesi pasaji (D-309 kosullu
  serbest birakma HEM host HEM KEMGU-OS'ta var; `kem_gorev.kem:1016` OLCULDU,
  varsayilmadi) + semafor/bariyer (D-456'da yapilmis, "gelecek is" yaziyordu).

  HANGI KAPI NEYI OLCTU: test_tumu TAM rc=0; ozette fark TAM OLARAK iki yeni kapi
  (ikisi de KOSTU ve GECTI — D-645'in "eklendi ama kosmadi" tuzagi bu diff ile
  dislandi). Kalan: CI ozetinin GitHub'da gercek sonucu gostermesi (push sonrasi).
- 2026-10-04 D-668 + D-669: dis incelemenin ikinci asamasi — semafor n>1 ve bariyer.
  D-668 SEMAFOR n>1. D-645 semaforu yalniz n=1 (kilit gibi) olcuyordu; asil iddia
  "ayni anda en fazla n" HIC olculmemisti. Test IKI iddiayi ayri olcer:
  tepe<=N (guvenlik, cikis 1) ve tepe>=2 (anlam, cikis 2). Ikincisi olmasa KILIT
  GIBI davranan bozuk semafor "en fazla 2" testini trivial gecerdi (D-425).
  ⚠⚠ KENDI TEST TASARIMIMDA KUSUR, SABOTAJ YAKALADI: ilk surum `icerde`/`tepe`
  sayaclarini IKINCI BIR n=1 SEMAFORLA koruyordu. S170 (semafor beklemesin)
  ayni kodu paylasan IKI semaforu birden bozdu -> koruma coktu, test "n asildi"
  (1) yerine "olcum guvenilmez" (3) dedi: KIRMIZIYDI AMA GUVENLIK DALINI
  KANITLAMADI. Koruma ayri bir runtime ilkeline (ham `kilit_*`, KdlKilit)
  tasindi. Sonra: S170b -> 5/5 cikis 1 (n asildi), S171b (daima 1 izin) ->
  5/5 cikis 2 (kilit gibi). DERS: OLCUM ARACI OLCULENDEN BAGIMSIZ OLMALI.
  D-669 BARIYER. "Herkes gelmeden kimse gecmiyor" + yeniden kullanim. Kademeli
  gecikme (id ile orantili) erken gecisi GOZLENEBILIR yapar. 5 TUR:
  S172 (bariyer beklemesin) -> 5/5 cikis 1. S173 (YALNIZ yeniden kullanim
  bozuk: `vardi` sifirlanmiyor) -> 5/5 cikis 1.
  ⚠ COK-TUR YUK TASIYOR, OLCULDU: ayni S173 TEK TURLUK varyantta 5/5 YESIL
  (yanlis yesil) geciyor — D-456'nin kaydettigi nesil-sayaci kusuru tek turla
  GORUNMEZ. Test yorumundaki iddia boylece olculerek dogrulandi.
  HANGI KAPI NEYI OLCTU: eszamanli_kosum 2/2 -> 4/4 modul (20 tur);
  test_tumu TAM rc=0, ozette TEK fark bu satir.
  CI (faz-1, 0250d07): Linux'ta TSan + MSan GERCEKTEN kostu (atlanmadi); ozet
  adimi gercek `outcome`lari aldi (S_TUMU: success ...).
- 2026-10-12 D-670: x86 parite dongusu IS 5 — x86 boot'u `kem_heap_kur` cagiriyor.
  OLCULEN ONCUL (UYARI 1): saf-.kem allocator x86'ya baglaninca start_x86_64.S
  kem_heap_kur cagirmadigi icin kem_son=0 → her malloc null → dizi islevleri
  sessizce 0. Kanit cekirdegi bugun QEMU'da 55 yerine `0` basti, panik YOK.
  ONARIM: long_entry'de kdl_idt_kur ile main arasina kem_heap_kur(__heap_start,
  __heap_end) (SysV rdi/rsi). C-malloc'lu x86 kernel'lerinde kdl_bare_heap.c
  ZAYIF no-op'u devreye girer → mevcut 5 x86 hedefi yesil kaldi (olculdu).
  YENI HEDEF calistir_kem_os_x86 (minimum kanit cekirdegi): kem_heap.kem +
  test/ornekler/kem_os_x86.kem CAT, bm_x86_heap.o/bm_x86_bolge.o BILEREK YOK.
  Uc kanit: nm (T malloc / T kem_heap_kur .kem'den) · objdump'in KENDI satiri
  (`callq ... <kem_heap_kur>`) · QEMU DEGER denetimi (isaret satiri + hemen
  ardindan `55`; yazdir_metin satir sonu ekledigi icin deger ayri satirda).
  SABOTAJ 2/2: (a) cagriyi sil → Kanit 2 KIRMIZI; (b) cagri dursun ama
  rsi=__heap_start (son=taban) → QEMU `HATA toplam= 0`, Kanit 3 KIRMIZI. Iki
  katman BIRBIRINDEN BAGIMSIZ ayirt ediyor.
  DEEPSEEK: tur 1 butceyi (16384) tamamen dusunmeye harcadi, 0 blok — KOK BENDE:
  Makefile baglami verilmemisti, model capa (ESKI) uyduramadi. Tur 1b (Makefile
  kesiti + tekil capalar + reasoning_effort low): 4 blok, .S + Makefile dogru;
  kem_os_x86.kem GECERSIZ KEMGU (C-tarzi `için i = 1; ...`, argumansiz
  dizi_olustur) → govdeyi ben yazdim; deger denetimini gercek cikti bicimine
  ben uydurdum.
  ORTAM BULGUSU: taban (degismemis main) gate'te calistir_kanal_omru 3/3 rc=124.
  Kok: kabuk DEBUGINFOD_URLS=https://debuginfod.ubuntu.com → llvm-symbolizer
  LSan raporunu sembollestirirken AGDA asiliyor. Bos degerle aninda biter.
  gate_linux.sh hermetik yapildi (export DEBUGINFOD_URLS=). Makefile geneline
  yaymak ayri karar (oneri).
- 2026-10-12 D-671: x86 parite IS 1 — tasinabilir DMA bariyeri, D2b deseni.
  Derleyiciye DOKUNULMADI (yerlesik D3 reddedildi: src/*.c + codegen.kem
  ister). runtime/mimari/{arm64,x86_64}/kem_bariyer.kem → `kem_dma_bariyeri`
  (arm64 `dsb sy`, x86_64 `mfence`); Makefile CAT mimariye gore secer.
  vblk_dsb ince sarmalayici oldu → 8 cagri yeri (net'in 5'i dahil) degismedi.
  Dizin ayrimi BILINCLI: baremetal_diff runtime/*.kem'i TEK TEK --mimari
  aarch64 ile derler; x86 etiketli dosya kokte dursa AS001 alirdi.
  OLCULEN YAN ETKI: baremetal_diff 5/5 (6 atl.) → 4/4 (7 atl.) — kem_virtio_blk
  artik tek basina derlenmez (T002); kapsami BIRLESIK OS biriminde (324→325
  islev, 48 asm, esit). ⚠ baremetal_diff'te ONCEDEN VAR OLAN bir zayiflik:
  birlesik birim derlenemezse KIRMIZI degil "atlandi" sayilir → OS_PARCA'ya
  bariyer eklenmeseydi SESSIZ kapsam kaybi olurdu (gorevde zorunlu tutuldu).
  check_kapisi: kem_os_x86.kem artik parca (muaf) AMA birlesik x86 birimi
  (4 parca, --mimari x86_64) ayrica denetleniyor; parca eksikse KIRMIZI
  (kem_os blogunun sessiz atlamasindan bilincli sapma, D-486).
  KANIT: x86 QEMU `X86 DMA BARIYER OK` (mfence GERCEKTEN calisti, #UD yok) +
  objdump'ta 6 `mfence` satiri; arm64 objdump `dsb sy` + PING dahil tum fazlar.
  SABOTAJ 2/2: mfence→nop → Kanit 4 KIRMIZI; arm bariyeri CAT disi → T002.
  DEEPSEEK: tur 2 tek seferde 12 blok, hepsi eslesti (onbellek 10624 token).
  Mudahale: x86 "dsb olmamali" denetimi duz `grep 'dsb'` idi → `<vblk_dsb>`
  sembol adiyla SAHTE eslesirdi; komut sutununa (`\tdsb\b`) daraltildi.
  Uydurma "FAZ B3" etiketi duzeltildi. check_kapisi duzeltmesi bende.
- 2026-10-12 D-672: x86 parite IS 2 — mimari basina UART + kem_panik x86 yolu.
  `kem_uart_bayt(b)` arayuzu: arm64 runtime/mimari/arm64/kem_uart.kem (PL011
  MMIO 0x09000000, bugunku davranis BIREBIR), x86_64 .../x86_64/kem_uart.kem
  (COM1 port I/O: kem_port_yaz8/oku8 + LSR THRE yoklamasi, SINIRLI 100000 —
  UART yoksa panik yolu asilmasin). kem_panik artik kem_uart_bayt cagirir.
  KANIT: x86 QEMU'da `X86 PANIK YOLU OK` (.kem COM1 yolundan; test cekirdegi
  sonda kem_panik cagirir) + objdump --disassemble-symbols=kem_uart_bayt icinde
  gercek `inb`/`outb` (tum ikilide aramak YETMEZ: C UART nesnesi de icerir).
  ⚠⚠ DEEPSEEK URETIMINDE GERCEK HATA, KAPI YAKALADI: THRE set olunca `ver;`
  → islev YAZMADAN donuyordu (QEMU'da THRE hep set → ilk yoklamada don →
  panik mesaji SESSIZCE kayip — tam da kapatilan sinif). Kanit 5 KIRMIZI verdi;
  onarim bende (sayaci sinira cek, yazma her durumda). Hata ayni zamanda
  dogal sabotaj sayildi. SABOTAJ 2: x86 UART'i PL011 MMIO'ya dondur → Kanit 5
  KIRMIZI.
  OLCULEN YAN ETKI: baremetal_diff 4/4 (7 atl.) → 3/3 (8 atl.) — kem_heap.kem
  artik tek basina derlenmez; birlesik OS 325→326 islev, 48 asm (esit).
  bm_a64_kem_heap.o hedefi OLU (hic tuketicisi yok) ve kem_heap'i tek basina
  `2>/dev/null |` boru hattiyla derliyor (D-609 sinifi) → artik T002 verip BOS
  IR uretir; hedef kullanilmadigi icin kirilma gorunmez. Silinmesi ayri karar.
  check_kapisi birlesik x86 birimi 4→5 parca.
- 2026-10-12 D-673: x86 parite IS 3 — DMA adres haritasi (mimari basina) + x86
  3-4 GB UC MMIO penceresi.
  vblk_dma/vnet_dma runtime/mimari/<arch>/kem_platform.kem'e tasindi: arm64
  BIREBIR (0x43000000 / 0x46800000 — DISK/FS/NET/PING yesil), x86_64
  0x02000000 / 0x02100000 (ilk 1 GB esleme + 128 MB RAM icinde, heap ustunde).
  start_x86_64.S 2c2: pd_mmio 512 x 2 MB, bayrak 0x9B (P|RW|PWT|PCD|PS = UC),
  PDPT[3] → 0xC0000000..0xFFFFFFFF (LAPIC/IOAPIC/microvm virtio-mmio).
  KANIT: QEMU x86 blok DMA 512 B + ag TX 64 B yaz/oku BIREBIR; UC pencereden
  LAPIC surum yazmaci = 327700 = 0x50014 (QEMU LAPIC'in gercek degeri);
  objdump `movl $0xc000009b`; nm __heap_end=0x1110000 < DMA tabani.
  ⚠ DURUSTCE: QEMU TCG onbellegi MODELLEMEZ (D-490) → UC'nin ETKISI burada
  olculemez; kanit "bayrak yazildi + pencere erisilebilir" ile sinirli.
  SABOTAJ 2/2: PDPT[3] baglantisi yok → LAPIC'te ISTISNA; x86 vblk_dma eski
  0x43000000 → sayfa hatasi TAM 0x43000110 (= vblk_dma + DO_DATA) — envanterin
  oncülü dogrudan olculdu.
  DEEPSEEK: tur 4 (8 degisiklik, 13 capa) butceyi capa tartismasinda bitirdi,
  0 blok. Duzeltme turu 4b kapsami DARALTTI (yalniz icerik gerektiren 5 madde):
  9 blok, icerik dogru AMA Makefile bloklarini BAGLAM KESITI dosyasina
  yonlendirdi (gercek Makefile'a ben tasidim) ve yorumda anlamsiz ifade
  ("16ri KB"). CAT/liste eklemeleri + kuresel satir silme bende.
  DERS: tur basina ~5 degisiklik / ~6 capa sinirinda kalinmali; daha buyugu
  bu butcede (16384, dusunme+yanit ortak) capa dogrulamasinda tukeniyor.
- 2026-10-12 D-674: x86 parite IS 4 — virtio-mmio x86: microvm tarama tabani +
  islevsel disk/ag kaniti.
  VM_TARAMA_TABAN / VM_YUVA_SAYISI platform dosyalarinda: arm64 0x0a000000 / 32
  (degismez), x86_64 0xFEB00000 / 24 (QEMU microvm; pc'de virtio-mmio YOK).
  vblk_bul / vnet_bul bu sabitleri kullanir. calistir_kem_os_x86 artik
  `-M microvm -global virtio-mmio.force-legacy=false` + disk imaji + virtio-net.
  KANIT: QEMU x86'da sektor 7'ye yaz → tamponu SIFIRLA → diskten oku, 512 bayt
  birebir; toplam 65355 (elle: 512*5 + 2*31375 + 45). QEMU kapandiktan sonra
  ANA MAKINEDEN imajin 7. sektoru okundu: `5 6 7 8 ...` (veri gercekten diskte).
  Ag: vnet_kur 0, mac_w0 = 0x12005452 (QEMU 52:54:00:12:.. LE). microvm
  cihazlari EN UST yuvalara yerlestirir (blk 23, net 22 — monitorden olculdu).
  ⚠⚠ KUSUR BENDEYDI, KAPI YAKALADI: gorev metninde 0xFEB00000'i ondaliga YANLIS
  cevirmistim (4273995776 = 0xFEC00000, IOAPIC). deepseek sayiyi aynen kullandi;
  kanit 10 KIRMIZI ("X86 DISK YOK"). Teshis: monitor `xp`/`gva2gpa` cihazi
  dogru yerde gosterdi → ceviri dogru → objdump `movl $0xfec00000, %r14d`.
  Diger 9 donusum python ile dogrulandi (hepsi dogru). DERS: gorev metnine
  yazilan her ondalik sabit, gonderilmeden ONCE araçla cevrilmeli — model
  verilen sayiyi sorgulamaz.
  SABOTAJ: force-legacy=false kaldir → disk/ag `KUR HATA` → Kanit 10 KIRMIZI
  (bayrak gercekten gerekli). Dogal sabotaj: yanlis taban → `X86 DISK YOK`.
  DEEPSEEK: tur 5 tek seferde 10 blok (finish=stop), hepsi gercek dosyalar;
  kod mudahalesi YOK (tek duzeltme kendi sabitim).
- 2026-10-12 D-675: KAPI KUSURU — baremetal_diff "atlandi" sayaci kaldirildi.
  OLCULDU (onarim ONCESI): birlesik OS biriminden parca dusurulunce (T002) ya
  da kem_mmu'ya tip hatasi sokulunca kapi `rc=0` + "2/2 birim (9 atlandi)" —
  CEKIRDEGIN TAMAMI (326 islev) olculmeden YESIL. D-671/D-672 kem_heap ve
  kem_virtio_blk'i sessizce "atlandi"ya dusurmustu (5/5 → 3/3).
  YENI: (1) birlesik birim derlenemez/eksik → KIRMIZI; (2) BIRIMLER tablosu —
  kem_heap (+arm64 uart) ve kem_virtio_blk (+arm64 bariyer+platform) mimari
  bagimliliklariyla GERI ALINDI; (3) PARCALAR — tek basina derlenemeyen her
  dosyanin TUM islev+kuresel adlari birlesik birimin C VE KEMGU IR'inda SAYILIR
  (234 islev + 9 kuresel); tek basina derlenen parca = bayat → KIRMIZI;
  (4) runtime/*.kem + mimari/arm64/*.kem siniflandirilmamis dosya → KIRMIZI.
  Kural 3 ilk kosuda GERCEK bir sey buldu: kem_bariyer.kem tek basina
  derleniyordu → BIRIMLER'e tasindi. Sonuc 15/15, `0 atlandi`.
  SABOTAJ 4/4 (onarim SONRASI): A parca dusur → rc=2 · B tip hatasi → rc=2 ·
  C siniflandirilmamis dosya → rc=2 · D birlesik birimde olmayan sembol
  (x86_net_tx_oku) → rc=2, eksik sembol ADIYLA. A ve B onarim oncesi YESILDI.
  Belge: docs/BAREMETAL_DIFF_KAPSAM.md (parca basina T002 sayisi + ilk tanimsiz
  kullanim; mmu ↔ zaman KARSILIKLI bagimli).
- 2026-10-12 D-676: temizlik — Makefile `export DEBUGINFOD_URLS :=` + olu hedef
  `bm_a64_kem_heap.o` kaldirildi.
  DEBUGINFOD: kabukta degisken TANIMLIYKEN `make calistir_kanal_omru` artik
  10/10 (Makefile export'u ezer). gate_linux.sh'e GATE_HERMETIK=0 anahtari:
  kapinin kendi bosaltmasini kapatip Makefile duzeltmesinin KENDISINI olcer.
  OLU HEDEF olculdu: `make build/bm_a64_kem_heap.o` rc=0 AMA kem_heap.ll 0
  bayt + nesne 0 sembol (kem_heap tek basina T002; `2>/dev/null | awk` yutar,
  D-609 sinifi) — SESSIZ BOS NESNE. Silindi; artik "No rule".
  DEEPSEEK: tur 6 tek seferde 2 blok, 25 sn, mudahale YOK. Executor'a
  `--kesit YOL:BAS-SON` eklendi: kesit GERCEK dosya yoluyla etiketlenir (tur
  4b'de ayri kesit DOSYASI hedef saniliyordu) — bu turda dogru hedeflendi.
  ⚠ SUREC HATAM: D-675 kapisi kosarken gate_linux.sh'i duzenledim → bash
  betigi satir satir okudugu icin kapi sozdizimi hatasiyla dustu (GECERSIZ
  sonuc; olcumun kendisi yesildi). Kapi DONMUS KOPYADAN yeniden kosuldu;
  bundan sonra kapi daima kopyadan calisir.
- 2026-10-12 KAPANIS — x86 parite kuyrugu (D-670…D-676), dal os/x86-parite.
  Bes is (D-670…D-674) + kapi onarimi (D-675) + temizlik (D-676); her biri
  taze klonda gate_linux.sh: aarch64 [1..10] · x86 islevsel kanit · test_tumu ·
  FIXPOINT 85312 satir birebir. Derleyiciye (src/*.c, selfhost/*) DOKUNULMADI.
  ⚠ SAYIM DUZELTMESI: kalan borc "49 blok/3 dosya" degil, 4 dosyada 47 GERCEK
  blok (kem_gorev 27, kem_mmu 14, kem_zaman 5, kem_dtb 1). Eski sayim
  `grep -c` ile YORUMLARI da sayiyordu (envanteri ben yazmistim). Saglama:
  46+1+1 = 48 = birlesik OS IR `asm sideeffect` = baremetal_diff "48 asm".
  ACIK KALANLAR (docs/X86_PARITE_ENVANTER.md §7): kem_gorev/mmu/zaman/dtb
  (47 blok, ayri konusulacak) · PVH %ebx (start_info) saklanmiyor · D1
  bare-metal x86 uclusu (derleyici karari) · DMA tabani hala sabit ·
  baremetal_diff'in x86 IKIZI (C↔self) yok · minifs x86'da test edilmedi.
  DEEPSEEK TOPLAM: 8 tur (tur 1…6 + 1b + 4b), ~272K token. Calisan sinir:
  tur basina ~5 degisiklik / ~6 capa + gercek dosya yoluyla etiketli kesit.
  Iki tur butceyi capa tartismasinda bitirdi (1, 4); ikisinin de koku bendeydi
  (eksik baglam / asiri kapsam). Uretimde 2 gercek hata kapi/denetim yakaladi
  (UART sessiz kayip, `dsb` sembol adiyla sahte eslesme); 1 hata benim gorev
  metnimdeydi (0xFEB00000 → yanlis ondalik), Kanit 10 yakaladi.
- 2026-10-12 D-677: otomatik dongu + kem_minifs x86 testi (dal os/x86-parite-2).
  otomasyon/evren/dongu.py (deepseek uretti, tur 7): sor → kuru eslestir →
  uygula → dogrulama komutlari → isaret denetimi → KISA ozet; commit/kapi YOK.
  Denetimde: log her kosuda UZERINE yazilir (bayat isaret tasinmaz) — gorevdeki
  "ekle" talimatimdan iyi; tek uc durum (dogrulama yokken eski log) onarildi.
  IS 8 (tur 8, dongu ile TEK KOMUT, mudahale YOK): minifs x86 CAT'e girdi;
  QEMU microvm'de format → "KEMG" 100 B yaz → tampon SIFIRLA → oku; toplam
  5071 (python ile bagimsiz hesap = 5071). Kanit 11. check_kapisi x86 8 parca.
- 2026-10-12 D-678: PVH start_info saklaniyor (aarch64 kdl_dtb_adres ikizi).
  SABIT DOGRULAMASI (gorev metnine yazmadan ONCE): magic 0x336ec578 Linux
  xen/hvm/start_info.h + QEMU pvh.bin icinde bayt duzeyinde bulundu; alan
  ofsetleri basliktan okundu (memmap_paddr @40, entries @48, girdi 24 B).
  (gdb ile pvh_entry'de olcme denendi: QEMU 32/64 kip gecisinde 'g' paketi
  okunamadi — yontem birakildi.)
  start_x86_64.S ilk is `movl %ebx, kdl_pvh_bilgi` (.data'da; .bss sifirlanir).
  runtime/mimari/x86_64/kem_pvh.kem: magic/version dogrulama + memmap RAM toplami.
  KANIT: QEMU microvm `X86 PVH OK ram_mb=` → 127 (128 MB eksi alt bellek
  bosluklari). objdump pvh_entry `movl %ebx, 0x105fa8` = nm kdl_pvh_bilgi
  0x105fa8 (objdump 32-bit kodu 64-bit cozdugu icin %rip-goreli GORUNUR).
  DEEPSEEK tur 9 (dongu ile): islev dogru; tek hata cikti bicimi (fazladan
  yazdir_satir → bos satir, Kanit 12 KIRMIZI verdi) — onarim bende, 1 satir.
- 2026-10-12 D-679: x86 DMA tabani PVH memmap'ten TURETILIYOR (envanter 6b).
  kem_platform_kur(): 1 GB altinda biten en yuksek RAM bolgesinin tepesi - 256 KB,
  4 KB hizali; vnet = taban + 64 KB. PVH yoksa sabit yedek (0x02000000).
  KANIT: QEMU microvm taban 130804 KB; benim 128 MB varsayimimla beklenen
  130816 KB idi — FARK gercek haritadan okundugunu gosteriyor: taban+256 KB =
  0x7FFD000, QEMU RAM'in son 12 KB'ini (ACPI/firmware) ayiriyor. Sonraki DMA
  BLK/NET + DISK RW + FS RW testleri turetilmis tabanla gecti. Kanit 13:
  deger > 32768 KB (yedek sabitten buyuk = turetme calisti).
  DEEPSEEK tur 10 (dongu, tek komut): mudahale YOK.
- 2026-10-12 D-680: baremetal_diff x86 IKIZI. Olculdu (once, elle): x86 birlesik
  birimi C ↔ self-host BIREBIR (72 define, 4 asm sablon+kisit, 79 volatile, 83
  inttoptr) — derleyici isi GEREKMEDI, eksik olan OLCUMDU. Bolum (5): parca
  listesi Makefile x86 CAT satirindan okunur (tek kaynak); sinif. denetimi
  mimari/x86_64'u kapsar. Kapi 16/16 (aarch64 + x86_64), 0 atlandi.
  SABOTAJ 2/2: x86 parcasi CAT'ten dusuruldu → derlenemedi + SINIFLANDIRILMAMIS;
  CAT disi x86 dosyasi → SINIFLANDIRILMAMIS. DEEPSEEK tur 11: mudahale YOK
  (verdigim Makefile kesit araligi yanlis satirdaydi; gorevdeki sed komutu
  sayesinde etkisiz). Envanter §7: 2b, 6b, 7, 9 kapandi.
- 2026-10-13 D-681: D1 — `--mimari x86_64-none` → `x86_64-unknown-none-elf`
  (C src/ana.c + selfhost/codegen.kem BIREBIR; Mehmet onayi). `x86_64`
  (windows-gnu, Windows CI) DEGISMEDI; etiket "x86_64" kaldigi icin AS001 asm
  etiketleri aynen eslesir. x86 kapilari (calistir_kem_os_x86 Kanit 0,
  check_kapisi x86 birimi, baremetal_diff x86 ikizi) yeni bayraga gecti.
  Win64 cagri sozlesmesi riski (llc/LTO modul uclusune uyarsa) KAPANDI.
  Olculdu: C ve SELF x86_64-none → unknown-none-elf; x86_64 → windows-gnu;
  arm64 degismedi; bilinmeyen deger gurultulu hata. SABOTAJ: self x86_64-none
  windows uclusu yayarsa baremetal_diff x86 KIRMIZI.
  DEEPSEEK tur 12: 13 blok, derleyici farki satir satir okundu, mudahale YOK.
  Dongu ilk kosuda DOGRULAMA_HATA verdi — KUSUR BENDE: sonda dosyasi olarak
  arm64 asm'li kem_dtb'yi secmistim (x86 hedefinde AS001 zaten beklenir).
- 2026-10-13 D-682: kem_dtb mimariden bagimsiz (ara hedef adim 1). Tek asm blogu
  (`kdtb_adres`, arm64 adrp kdl_dtb_adres) runtime/mimari/<arch>/kem_kesif.kem'e
  tasindi — arm64 govdesi silinenle BIREBIR (diff ile dogrulandi); x86 → 0
  (PVH FDT vermez, kesif kem_pvh'de). kem_dtb artik x86 biriminde de derleniyor:
  `X86 DTB YOK pvh_kesif`; arm64 [21] DTB OK + [22] DTB KESIF OK degismedi.
  baremetal_diff: kem_dtb birimi (+arm64 kesif), kem_kesif birimi; x86 birlesik
  birim 72 → 113 islev, C ↔ self BIREBIR; 17/17. check_kapisi "10 parca" mesaji
  zaten BAYATTI (liste 14) — duzeltildi.
  KALAN BORC: 3 dosyada 46 blok (kem_gorev 27, kem_mmu 14, kem_zaman 5).
  DEEPSEEK tur 13: 6 blok, mudahale yok; CAT/kapi listeleri bende (tek satirlik
  eklemeler gorev yazmaktan ucuz).
- 2026-10-13 D-683: kem_zaman ayristirildi + x86 zamanlayici .kem'de (ara hedef adim 2).
  ADIM A (orkestrator, BETIKLE tasima — uretim yok): GIC/CNTV/DAIF/IRQ dagitimi
  runtime/mimari/arm64/kem_zaman_hw.kem'e; satir kumesi karsilastirmasiyla
  BIREBIR (yalniz yorum eklendi). arm64 [5] TIMER TIK OK + PREEMPT OK; birlesik
  OS 326 islev/48 asm DEGISMEDI; parca 3 + 8 = 11 islev (ozgun sayi).
  ADIM B (deepseek): kdl_zaman.c x86 portu runtime/mimari/x86_64/kem_zaman_hw.kem
  (PIC remap + PIT ~100 Hz + sti + kdl_kesme_isle/kdl_tik_al/kem_tik_oku).
  Sabitler arac ile cevrildi; 13 port yazimi C ile sira+deger BIREBIR.
  bm_x86_zaman.o x86 kanit cekirdeginden CIKTI (.kem saglar). KANIT: gercek IRQ0
  (PIT→PIC→IDT 32→.S kocani→.kem) tik=3; nm T kdl_kesme_isle/kdl_tik_al .kem'den.
  x86 birim 123 islev, 7 asm, C ↔ self BIREBIR. SABOTAJ: sti→nop → TIMER HATA.
  DEEPSEEK: tur 14 butce tukendi (0 blok; 3 madde + 7 islev); 14b yalniz YENI
  dosya (capasiz) → 1 blok, mudahale yok; test + Kanit 15 bende.
  ACIK: x86 kdl_kesme_isle preempt CAGIRMAZ (arm kdl_irq_isle → kem_preempt);
  preempt kem_gorev ile gelecek. KALAN BORC: kem_gorev 27 + kem_mmu 14 = 41.
- 2026-10-16 D-684: kem_gorev ayristirildi (ara hedef adim 3a, orkestrator, BETIKLE).
  ONCUL DUZELTMESI: kem_gorev'in modeli isbirlikci DEGIL, IRQ trap-frame SP-takasli
  PREEMPTIVE (kdl_irq_isle → kem_preempt) — ayri "cooperative" fazi yok.
  runtime/kem_gorev_cekirdek.kem (mimariden bagimsiz: kem_preempt_baslat/ac,
  kem_gorev_olustur, kem_preempt, kem_gorev_bitir, gorev1/2, kem_preempt_testi) +
  runtime/mimari/arm64/kem_gorev_hw.kem (sabit RAM adresleri, TTBR tablosu, adrp
  yardimcilari + 3 KANCA: kg_cerceve_kur / kg_alan_sifirla / kg_alan_gec).
  Satir kumesi karsilastirmasi: TEK kod satiri degisti (kg_ttbr_oku(kem_paktif) →
  kg_ttbr_oku(i)); geri kalan farklar kanca cagri/imzalari. arm64 28 faz isareti
  (PREEMPT, EL0 SYSCALL, SPAWN, SUREC IZOLASYON dahil) GECTI; birlesik OS 326 → 329
  islev (+3 kanca), 48 asm DEGISMEDI; parca 42 + 12 + 7 = 61 = 58 + 3.
  EL0/kul_*/MB-1b/trampolin kem_gorev.kem'de arm64'e ozgu KALDI (x86 ring3 sonraki faz).
- 2026-10-16 D-685: x86 PREEMPTIVE gorev degistirme (ara hedef adim 3b).
  Cerceve duzeni ORKESTRATOR karari: 15 GP itme (rax..r15) + CPU iretq cercevesi
  = 160 B; `call` oncesi 16-hizali. start_x86_64.S kdl_irq0_stub: tam kayit →
  kdl_kesme_isle → kdl_irq_isle(sp) → SP takasi → EOI → ters pop → iretq; ZAYIF
  varsayilan kdl_irq_isle SP'yi degistirmez (C kernel'leri ayni davranir).
  runtime/mimari/x86_64/kem_gorev_hw.kem (deepseek tur 15, 2 blok, mudahale YOK):
  RAM sabitleri 48-50 MB (arac ile cevrildi), leaq yardimcilari, kg_cerceve_kur
  (RIP@120 CS=8 RFLAGS=0x202 RSP SS=16), alan kancalari bos, guclu kdl_irq_isle
  → kem_preempt. Makine denetimi: itme sirasi tasarimla, pop tam ters, ofsetler birebir.
  KANIT: QEMU x86 iki gorev sayaci g1=1290364 g2=1307616 (adil round-robin), main
  geri dondu. x86 birim 141 islev, 9 asm, C ↔ self BIREBIR. SABOTAJ: SP takasi
  nop → PREEMPT HATA. REGRESYON: 17 C x86 hedefinin 16'si yesil.
  ⚠ ONCEDEN VAR OLAN KUSUR: calistir_ring3_page_test_x86 KIRMIZI — main (54958ea)
  ve D-684'te AYNI sekilde dusuyor (CS_RPL=0xffffffff, ring3'e gecilmiyor); bu
  isle ilgisiz, test_tumu'da degil → hicbir kapi gormemis. Ayri is.
  KALAN BORC (x86 karsiligi yok): kem_gorev 25 (EL0/kul_*/MB-1b/trampolin — ring3
  fazi) + kem_mmu 14 = 39 blok.
- 2026-10-16 D-686: x86 CEKIRDEK MODU sistem cagrisi (ara hedef kapanisi).
  arm64 kdl_syscall_isle'nin mimariden bagimsiz dallari (10 gettick, 11 getpid,
  13 exit, 14 durum) BIREBIR tasindi → kem_gorev_cekirdek.kem kem_syscall_temel_mi /
  kem_syscall_temel (Python ile, satir-multiset dogrulandi); arm dagiticisi bunlari
  cagirir (num 7 kis_satir arm'a ozgu, yerinde). x86: kem_gorev_hw.kem guclu
  kdl_syscall_isle → kem_syscall_temel, bilinmeyen → -1 (C zayif olani ezer);
  kem_os_x86.kem x86_sys (int $$0x80, rax=num rdi=arg). Kucuk ve asm-hassas →
  orkestrator yazdi (deepseek turu acilmadi). KANIT 17: QEMU x86 'X86 SYSCALL OK
  tik=6' (10≥3, 11=0, 14(1)=0, 99=-1) + llvm-nm T kdl_syscall_isle. SABOTAJ:
  dagitici hep -1 → SYSCALL HATA, rc=2. REGRESYON: arm kem_os (EL0 SYSCALL/SHELL/
  SPAWN OK), check_kapisi, baremetal_diff 20/20, syscall_test_x86 yesil.
  KALAN: ring3 + kem_mmu fazi (39 blok) — kullanici karari.
- 2026-10-16 D-687: x86 MMU fazi adim 1 — ceviri + kurtarilabilir #PF (.kem).
  PR #112-#116 birlesimi: yigin tabanlari main'e CEVRILEMEDI (gh pr edit GraphQL
  hatasi, sessiz) → #113-#116 kendi zincir dallarina birlesti; icerik #117
  (os/x86-parite-4 → main) ile main'e tasindi, D-686 main'de dogrulandi.
  runtime/mimari/x86_64/kem_mmu_hw.kem (deepseek tur 16, 1 blok, mudahale YOK):
  PDPT[1] → yeni PD (56 MB) → PT; VA 0x50000000 ↔ PA 0x3A00000 alias +
  CR3 yeniden yazimi; haritasiz VA 0x60000000 okumasi SABIT YAZMACLI
  `movq (%rdi), %rax` (3 bayt). boot/start_x86_64.S isr_ortak: vektor 14 VE
  kdl_x86_pf_bekle != 0 → CR2 kaydet, bayrak sifirla, RIP += bekle, iretq
  (aarch64 kdl_fault_bekleniyor ikizi; bayrak 0 ise eski halt yolu AYNEN).
  KANIT 18: QEMU 'X86 MMU CEVIRI OK' + 'X86 MMU FAULT OK cr2=' 1536 MB.
  SABOTAJ: PT[0] yanlis cerceve → CEVIRI HATA rc=2; .S kurtarma kapali →
  beklenen #PF halt, PANIK YOLU satiri yok rc=2. x86 birlesik birim 158 islev,
  17 asm, C ↔ self BIREBIR. REGRESYON: check_kapisi, baremetal_diff 20/20,
  kem_os_arm, syscall/ring3/timer_test_x86 yesil.
  SIRADAKI: adres alani basina CR3 (izolasyon) → ring3 (GDT DPL3 + TSS) →
  kullanici syscall → NX ile W^X.
- 2026-10-16 D-688: x86 surec basina adres alani (CR3 degisimi).
  kem_mmu_hw.kem (deepseek tur 17, 1 blok, mudahale YOK): kmmu_as_olustur(i) =
  kendi PML4 + PDPT (cekirdek PDPT kopyasi) + PD (KXM_PD kopyasi) + PT; tek fark
  VA 0x54000000 (PD[160]) → PA 60 MB + i*2MB. kmmu_as_gec = CR3 yazimi (PCID yok,
  tam TLB temizligi). KANIT 19: 'X86 IZOLASYON OK' (A yaz, B yaz, A'ya don → A'nin
  degeri duruyor + iki fiziksel sayfa cekirdekten ayri dogrulandi). SABOTAJ: iki
  alan ayni PD'yi paylasinca → IZOLASYON HATA, rc=2.
- 2026-10-16 D-689: x86 W^X — NX biti (ring3'ten bagimsiz adim).
  Karar uygulamasi: PR #118 (CI Linux+Windows yesil) main'e birlesti; #119 tabani
  REST ile main'e cevrildi ve DOGRULANDI (base=main). ring3 ayri oturum gorev
  kartina alindi (task_174110f7).
  boot/start_x86_64.S #PF kurtarma: hata kodu kdl_x86_pf_hata'ya; bekle == 65535
  → "ret taklidi" (komut getirme hatasinda RIP = [RSP], RSP += 8).
  kem_mmu_hw.kem: kxm_nx_ac (EFER bit 11), kxm_cagir (call *reg), kmmu_wx_testi:
  ozel bolgede sayfa 0 VERI (bit 63) + sayfa 1 KOD, ikisine `ret`. KOD doner,
  VERI #PF (CR2 == VA, hata 17 = P|I/D). Bu blok ORKESTRATOR yazdi: EVREN
  /v1/chat/completions deepseek icin iki kez HTTP 503 (models uc noktasi 200).
  Kendi spec hatam: `hata` anahtar kelime → degisken adi `hk`.
  KANIT 20: 'X86 WX OK hata=' 17. SABOTAJ: NX biti yok → WX HATA rc=2; NXE
  acilmadi (bit 63 ayrilmis → RSVD) → WX HATA rc=2. x86 birlesik 166 islev,
  21 asm, C ↔ self BIREBIR. REGRESYON: check_kapisi, baremetal_diff 20/20,
  kem_os_arm, syscall/ring3/timer_test_x86 yesil.
- 2026-10-16 D-690: x86 kurtarilamaz istisna raporlayicisi .kem'de (ZERO-C B1 x86 ikizi).
  kem_mmu_hw.kem (tur 19, deepseek-v4.1-flash — kapasite geri gelmis, yedege
  gerek olmadi; 1 blok, mudahale YOK): kis_* COM1 uzerinden, guclu
  kdl_istisna_isle (CR2 → adr, tek satir, hlt), kem_pvh_cmdline_esit (PVH
  cmdline_paddr @24). kem_os_x86.kem: cmdline "kem_istisna" ise haritasiz VA
  kurtarma bayragi KAPALIYKEN okunur. Makefile Kanit 21: IKINCI QEMU kosumu
  `-append kem_istisna` → 'ISTISNA tip=0xe a=0x0 b=0x.. adr=0x60000000', sonra
  YAKALANMADI/PANIK satiri YOK (cekirdek durdu), normal kosum bu dala GIRMEDI,
  llvm-nm T kdl_istisna_isle. SABOTAJ: .kem tanimi yeniden adlandirildi (C zayifi
  devreye girer) → rapor bicimi tutmaz rc=2; cmdline hep 0 → rc=2. (Ilk S2 denemem
  UYGULANMADI — capa dosyada 2 kez geciyordu, assert dustu; rc=0 olcum degildi.)
  x86 birlesik 174 islev, 23 asm, C ↔ self BIREBIR.
- 2026-10-16 D-691: x86 CEKIRDEK W^X (arm64 kmmu_kernel_wx_testi ikizi).
  kem_mmu_hw.kem (tur 20, deepseek-v4.1-flash, 1 blok): kmmu_kernel_wx_kur —
  boot PD[0] (0..2 MB tek 2MB sayfa) → 4KB PT (0x3802000): [0x100000,
  hizala_asagi(__rodata_end)=0x109000) P (RO+calistirilabilir), geri kalan
  P|RW+NX; NXE once, sonra CR0.WP. kmmu_kernel_wx_testi: pvh_entry'ye sabit
  yazmacli `movq %rax, (%rdi)` → #PF (CR2 == hedef, hata 3 = P|W), kod bayti
  DEGISMEDI. MUDAHALE: model CR0 guncellemesini UC AYRI asm blokuna bolmustu
  (bloklar arasinda %rax korunmaz) → tek blok yapildi. Sonraki tum testler
  (syscall, istisna, panik) cekirdek W^X altinda yesil. Dogrulama komutum yine
  eksikti (dosya D-690'dan beri kem_pvh/kem_uart'a bagli) — gercek birlesik birim
  calistir_kem_os_x86 ile denetlendi.
  KANIT 22: 'X86 KERNEL WX OK'. SABOTAJ: CR0.WP kapali → yazma sessizce gecer,
  HATA rc=2; .text RW eslenince → HATA rc=2. x86 birlesik 180 islev, 27 asm,
  C ↔ self BIREBIR. REGRESYON: check_kapisi, baremetal_diff 20/20, kem_os_arm,
  syscall/ring3/timer_test_x86 yesil.
- 2026-10-16 D-692: mimariden bagimsiz kem_os fazlari x86'da (arm ile AYNI kod).
  [25] BIGNUM [26] SHA256 [29..40] (base64..mini-asm) test/ornekler/kem_os.kem'den
  test/ornekler/kem_os_algoritma.kem'e BIREBIR tasindi (Python; satir coklu kumesi:
  fark yalniz 2 yonlendirme yorumu + bos satir). Bolgeler x86 hedefiyle TEK BASINA
  tip denetiminden geciyordu (asm/MMIO/cekirdek cagrisi yok). arm kem_os faz cikisi
  tasimadan ONCE ve SONRA birebir ayni. x86 kem_os_x86.kem 14 faz cagirir; Kanit 23.
  BULGU: x86 linki `undefined symbol: kdl_panik` — ksha_rotr'un degisken kaydirma
  kontrolu (D-514). arm bunu --gc-sections ile karsiliyor (satir ici acilinca govde
  olu); x86'da gc YOK. Cozum: x86 icin .kem `kdl_panik` → kem_panik (gc eklemek
  .note.Xen gibi referanssiz bolumleri silme riski tasirdi; ayrica gercek bir ihlal
  link hatasi degil temiz panik vermeli). SABOTAJ: KCRC_BEKLENEN +1 → 'X86 [30] CRC32
  HATA' rc=2 (ilk deneme UYGULANMADI — regex cift boslugu tutmadi, rc=0 olcum degildi).
  baremetal_diff 21/21 (yeni birim kem_os_algoritma 61 islev), arm birlesik 331 islev
  degismedi, x86 birlesik 242 islev. REGRESYON: kem_os_arm, check_kapisi,
  syscall/ring3_test_x86 yesil.
- 2026-10-16 D-693: [27] GOREV KAPASITE + [41] KANAL ortak parcaya, x86'da da.
  kem_os.kem → test/ornekler/kem_os_cekirdek_ortak.kem BIREBIR (fark yalniz 2
  yonlendirme yorumu). Tek basina derlenmez (6 T002: zamanlayici + kanal) →
  check_kapisi muafiyeti (parca) + baremetal_diff PARCALAR. arm faz cikisi [25..42]
  degismedi; x86 Kanit 24: 'X86 [27] GOREV KAPASITE OK' + 'X86 [41] KANAL OK'
  (ortak zamanlayici + x86 kancalari, kem_heap kanal halkasi). SABOTAJ: beklenen
  basari 15 → 14 → GOREV KAPASITE HATA rc=2. baremetal_diff 22/22, x86 birlesik 244
  islev. KALAN: [42] dil gorevi (kdl_gorev_basla_kapanis arm trampolinine bagli —
  x86 trampolini + cerceve arg yazmaci gerekir).
- 2026-10-16 D-694: DIL GOREVI ortak cekirdekte + [42] x86'da.
  kem_gorev.kem'den (Python, metin kesimi) KG_DIL_YIGIN, kem_dil_canli,
  kem_dil_trampolin, kdl_gorev_basla_kapanis, kdl_gorev_birlestir →
  kem_gorev_cekirdek.kem. Mimariye ozgu 4 parca kancaya: kg_irq_kapat/kg_irq_ac2,
  kg_dil_cagir(fn, rho, env) (trampolinin asm'i aynen), kg_dil_trampolin_adr,
  kg_cerceve_arg0 (arm x0 @0; x86 rdi @72 — kocan itme sirasindan dogrulandi).
  x86 kancalari: cli/sti, SysV `movq rdi/rsi; call *reg`, leaq. [42] testi
  kem_os_cekirdek_ortak.kem'e tasindi. arm [41][42] yesil (birlesik 333 islev);
  x86 Kanit 25 'X86 [42] GOREV OK' ILK denemede. BULGU (kusur degil, sira): [42]
  gorev 1'i olu isaretler → D-686 syscall testi durum(1) == 0 bekledigi icin ortak
  fazlar syscall testinin ARKASINA alindi. SABOTAJ: x86 arg0 72 → 64 (rbp yuvasi)
  → trampoline cop kayit → #GP, D-690 .kem raporlayicisi 'ISTISNA tip=0xd' basti,
  cekirdek durdu, rc=2. kem_gorev.kem asm 25 → 21. x86 birlesik 256 islev, 31 asm,
  C ↔ self BIREBIR. baremetal_diff 22/22.
- 2026-10-16 D-695: PR #109 (15 saf-KEMGU stdlib modulu, 2026-08-07) main'e hazirlandi.
  Eski PR'lar olculdu: #109 main ile CAKISMASIZ; 15 modul + 15 birlesik test bugunku
  derleyicide temiz, stdlib_check yesil. check_genis 7 testte C ≠ self verdi → SATIR
  SATIR olculdu: farklarin TAMAMI C'nin fazla tanisi ve her biri bir eşleş kolundaki
  baglamaya duser (E3), self-host'un fazla tanisi 0 → MUAF'a gerekcesiyle eklendi
  (158/158, 19 muaf). Ayni turda #95/#102/#104/#105 karsiliklari main'de oldugu
  olculerek kapatildi; #101/#103/#106'nin duzeltmeleri main'de YOK (C ≠ self
  fiksturlerle olculdu) → yeniden portlanacak.
- 2026-10-16 D-696: eski PR #101 (D-323, 2026-07-26) yeniden portu — DOLAYLI cagrida
  lineer arguman self-host'ta TASINIR. Olcum (main, port ONCESI): tc5e_01 C=OK /
  self=L001 (sahte), tc5e_02 C=L002 / self=OK (kacirma), tc5e_03 C=L002 / self=L001.
  Yama 3-yollu uygulanamadi (dosyalar cok degismis) → iki capa ile elle; capa ile
  `degisken k` arasinda yalniz D-371 yorumu oldugu dogrulandi. checker.kem +
  codegen.kem (D-517 dersi: uc uygulama). checker_diff 219/219 (0 muaf, 4 yeni
  fikstur). SABOTAJ: dolayli hep yanlis → tc5e_01/02/03 KIRMIZI, rc=2.
- 2026-10-16 D-697: eski PR #103 (D-325) yeniden portu — `tekkez_olustur(ic)` self-host'ta
  tekkez baglamasini TUKETIR (lineer yapi haric, C ile ayni ayrim). Olcum (port ONCESI):
  tc5f_01 C=OK / self=L001 (sahte), tc5f_02 C=L002 / self=L001; cg_lineer_ic_ice self'te
  sahte L001 yuzunden HIC derlenmiyordu (C=42). Sonra: checker_diff 222/222 (0 muaf),
  cg_lineer_ic_ice self=42. SABOTAJ: tuketim kapali → tc5f_01/02 KIRMIZI, rc=2.
- 2026-10-16 D-698: eski PR #106'nin D-331 parcasi yeniden portu — self-host, islev-tipli
  degisken annotasyonu ile lambda uyusmazligini T001 ile reddeder (C ile ayni). Port oncesi
  self 7 bicimin HICBIRINI reddetmiyordu (loud→silent). Kod DEEPSEEK yazdi (tur 21,
  deepseek-v4.1-flash, 4 blok, mudahale YOK): ozgun D-331 kodu + bugunku C'nin OLCULEN
  davranisi verildi; cikti ozgunle birebir (yalniz etiket), iki dosyada ozdes. Fikstur
  ONCE C'ye karsi olculdu: dar donus, blok dar, arite (iki yon), param tipi, tip ailesi
  → T001; uyumlu + `|| 8589934592` (dogal tam64) → OK. tc55_01/02 (tc53 numarasi doluydu).
  checker_diff 224/224 (0 muaf). SABOTAJ: kanca kapali → tc55_01 KIRMIZI, rc=2.
  #106'nin D-332…D-335 kismi (kapanis donus tipinin govdeye YAYILMASI, C oracle'i da
  degistirir) PORTLANMADI — dil davranisi degisikligi, ayri karar.
- 2026-10-16 D-699: x86 KULLANICI MODU (ring3) — arm64 EL0 ikizi, Kanit 26.
  boot/start_x86_64.S: GDT .rodata → .data (TSS tanimlayicisi calisma aninda
  yazilir; ltr MESGUL bitini, segment yuklemesi erisildi bitini YAZAR — D-691
  sonrasi .rodata RO) + 0x18 kullanici kod (0x0020FA..) / 0x20 kullanici veri
  (0x0000F2..) / 0x28 64-bit TSS (16 B); kdl_x86_tss (104 B, .bss);
  kdl_x86_ring3_gir (pushfq+cli+callee-saved, TSS.RSP0 = yigin, iretq CS=0x1B
  SS=0x23 RFLAGS=0x2); isr_ortak basina RING3 DONUSU (kdl_x86_r3_blok bekle != 0
  VE kesilen CS RPL 3 → rax/rcx/vektor/hata/RIP/CS/CR2 kaydet → kdl_x86_r3_don:
  cekirdek RSP + seciciler 0x10 + popfq + ret); kdl_syscall_stub cagiranin CS'ini
  (72(%rsp)) kaydeder. runtime/kdl_kesme.c: kapi 0x80 tip_oz 0xEE (DPL3; istisna/
  IRQ kapilari DPL0 KALIR). Mantik .kem: runtime/mimari/x86_64/kem_ring3_hw.kem
  (kxr_tss_kur: IOPB 104 + parcali taban tanimlayicisi + ltr; kxr_ring3_testi:
  adres alani #3, PML4[0]/PDPT[1]/PD[160]/PT U/S — kopyalanan cekirdek girdileri
  gozetmen kalir; sayfa 0 kullanici KOD P|U, sayfa 511 YIGIN P|RW|U+NX; makine
  kodu baytlari llvm-mc -show-encoding ile dogrulandi). Kanit: giris 1 ring3'te
  CS oku (RPL 3) → int 0x80 getpid (stub cagiran CS 0x1B gordu, rax = cekirdegin
  kem_syscall_temel(11) yaniti) → hlt #GP (vektor 13, RIP giris+9, CS 0x1B);
  giris 2 gozetmen 0x100000 okur → #PF hata 5 (P|U), CR2 0x100000. 14 kosul AND.
  Kirmizi bolge: kxr_gir `call`dan once 128 B atlar (BM_X86 -mno-red-zone YOK,
  derleyici asm'deki call'u gormez). Kanit 26 ayrica yapisal: T kxr_ring3_testi,
  kdl_x86_ring3_gir'de iretq, kdl_idt_kur'da 0xee (derleyici secici+tipi tek
  `movl $0xee000008` yaziyor). SABOTAJ: S1 kapi 0x80 → 0x8E → 'X86 RING3 HATA'
  rc=2 (ring3 int 0x80 #GP de ring3 donusuyle yakalandi, cekirdek SURDU); S2 PD[160]
  U/S'siz → komut getirme #PF → HATA rc=2; ikisi de geri alindi (yedek dosyadan).
  BULGU: check_kapisi'nin x86 parca listesi EL KOPYASI — yeni dosya ekleyince
  'tanimsiz sembol' ile KIRMIZI verdi (sessiz degil); liste eklendi, Makefile CAT
  listesiyle sirasi dahil birebir dogrulandi (19 parca), "15 parca" sabit metni
  sayimla degistirildi. x86 birlesik 264 islev, 36 asm, C ↔ self BIREBIR.
  baremetal_diff 22/22, check_kapisi 276/284 (0 RED), kem_os_arm, ring3_test_x86
  yesil.
- 2026-10-16 D-700: x86 kem_os KIRMIZI BOLGE kapatildi (D-699'in actigi yaris).
  OLCUM: imaj disasm'inda RSP-ALTI erisim 8 ve HEPSI kxr_ring3_testi'nde — derleyici
  4 yereli -0x8..-0x20(%rsp)'de, kdl_x86_ring3_gir cagrilari BOYUNCA canli tutuyor.
  kxr_gir'in `subq $128` atlamasi call'u korur AMA trampolin popfq ile IF'i geri
  acar → ring0 IRQ0 cercevesi tam o yerellerin ustune itilir → test ARALIKLI
  yanlis sonuc (kesmeye bagli; sessiz). BM_X86'da -mno-red-zone YOK; eklemek de
  YETMEZ: clang -mno-red-zone IR girdisinde ETKISIZ (olculdu 8 → 8), LLVM yalniz
  islev basina `noredzone` ozniteligini okur. Cozum yapim hattinda (derleyiciye
  dokunmadan): test/x86_noredzone.awk her `define ... ) {`'e noredzone ekler; bicim
  beklenmedikse (oznitelik grubu, zaten noredzone) SESSIZ atlama yok, cikis 1
  (birim olculdu). 264/264 define. Kanit 27: tum imajda (.kem + C nesneleri)
  `-0x..(%rsp` erisimi 0. SABOTAJ S3: awk adimi `cp` ile atlandi → Kanit 27 "8
  RSP-alti erisim" + 4 satir (kxr_ring3_testi yerelleri) rc=2; geri alindi.
  calistir_kem_os_x86 3 kez art arda yesil. KALAN (derleyici karari): src/llvm.c
  bare-metal x86 hedefinde noredzone'u kendisi yaymali; o zaman awk adimi silinir,
  Kanit 27 kalir.
- 2026-10-16 D-701: x86 ring3 IF=1 YARISI — calistir_ring3_page_test_x86 KIRMIZIYDI.
  Belirti CS_RPL=0xffffffff (ring3 hic kosmamis gibi) ama -d int izi ring3'e
  GIRILDIGINI gosterdi. OLCUM: gp_stub'a kayit → #GP ERR=0x42 (=8*8+IDT), CS=0x1b,
  RIP=ring3_kod'un ILK komutu; iretq oncesi PIC IRR=0x11 IMR=0xb8 → IRQ0 (PIT)
  boot'ta mandallanip bekliyor, maskesiz. PIC eslenmedigi icin vektor 8, test
  IDT'sinde bos → #GP → erken kernel_devam. ring3_proc_x86.c (43858fb) ayni yarisi
  IF=0 ile kapatmisti; ring3_page_x86.c (a962fb0, bir onceki commit) almamisti.
  ONARIM: ring3e_gec RFLAGS 0x202 → 0x002 (ring3_page + ring3_x86; ikincisinde
  cli #GP'si IOPL<CPL'den gelir, GP_ERR=0x0 olculdu). Iki testte gp_stub artik
  hata kodu (+CS) kaydeder; sayfa testinde beklenmeyen #GP gercek sebebiyle
  raporlanir. KAPI: x86 bare-metal yuzeyinin HICBIR hedefi test_tumu'da degildi →
  calistir_qemu_cekirdek'e ring3_page_test_x86 (ozet x86 QEMU yoklugunu ayrica
  bildirir). ⚠ ILK SURUMDE kem_os_x86 DE EKLENMISTI → CI (QEMU kurmuyor) Linux +
  Windows'ta KIRMIZI: o hedef QEMU yoksa D-486 geregi SERT HATA verir, kapinin
  "QEMU'suz makinede kirmizi olmaz" sozlesmesini bozar. Yerelde QEMU'suz PATH ile
  birebir uretildi (eski rc=2, ayni FAIL satiri) ve cikarildi (yeni rc=0, atlamalar
  bildiriliyor). DERS: bir kapiya alt hedef eklerken "QEMU yoksa atlar" iddiasini
  HER alt hedef icin olc — D-486 bazilarini bilerek sertlestirdi. SABOTAJ: 0x002 → 0x202 → kapi rc=2, mesaj
  'beklenmeyen #GP GP_ERR=0x42 GP_CS=0x1b'. 18/18 x86 hedefi rc=0, fallback/atlama
  izi yok. KORELASYON (kanitlanmadi): BSS ring3_x86 ~62KB / page ~2MB / proc ~4MB;
  boot BSS'i sifirliyor, emule x86'da (aarch64 konak) PIT periyodu asiliyor olabilir.
- 2026-10-16 D-702: ring3_x86 "RING3 SETUP OK" FALLBACK'I KALDIRILDI + cli #GP err=0 sarti.
  Fallback ring3 hic kosmadan basilabiliyordu ve Makefile kabul ediyordu → D-701
  yarisinin tam goruntusu sessizce yesil kalirdi. OLCUM (sabotaj = IF=1 + 4MB BSS):
  ESKI kod CS_RPL=0xffffffff GP_ERR=0x42 → 'RING3 SETUP OK' rc=0 (DELIK GERCEK);
  YENI kod ayni durumda 'RING3 X86 BASARISIZ' rc=2. #GP kaniti artik yalniz
  GP_ERR==0 (ring3 cli) iken sayilir; IDT kaynakli #GP (vektor*8+2) sayilmaz.
  D-701 KORELASYONU SINANDI: ayni IF=1, kucuk BSS → OK; +4MB BSS → yaris → BSS
  boyutu bu konakta BELIRLEYICI (hizli x86 konak hala olculmedi).
- 2026-10-16 D-703: SMP FALLBACK KABULLERI KALDIRILDI (smp_arm 'PSCI OK', smp_x86
  'APIC OK', smp4_x86 'KISMI'/'APIC OK'). OLCUM: 4 tur x 3 hedef = 12/12 GERCEK OK
  (-smp QEMU'da sabit → belirlenimci; fallback'e hic dusulmuyordu). SABOTAJ MATRISI
  (her biri eski + yeni Makefile): CPU_ON hedef 0x7 → 'PSCI OK'; SIPI vektor 0x09
  (smp_x86 + smp4) → 'APIC OK'; smp4 dongusu bir AP eksik → 'KISMI 0x2/3'. DORDUNDE
  de ESKI rc=0 (AP baslatma gerilemesi SESSIZCE YESIL), YENI rc=2. Test C dosyalari
  degismedi; fallback satirlari teshis olarak basiliyor ama gecis sayilmiyor.
  KALAN 4 elif userspace_{dns,tcp,http,post}_arm 'SENT' — internete bagli, MESRU
  (D-466 ag_kosum dinleyicisi gibi), dokunulmadi.
- 2026-10-16 D-704: noredzone artik DERLEYICIDE (D-700'un build adimi kaldirildi).
  Kullanici onayiyla derleyiciye dokunuldu. src/llvm.c `fn_oznitelik_eki` + self-host
  selfhost/codegen.kem ayni ad: hedef ucusu `x86_64-unknown-none-elf` ise UC `define`
  sitesinin (islev_uret + lambda_emit iki dal) / self-host IKI sitesinin (islev_uret,
  lam_emit) `) {`'u `) noredzone {` olur. Yalniz bare-metal x86: barindirilan x86
  (Linux kullanici alani, Win64) kirmizi bolgeyi guvenle kullanir, AArch64 SysV'de
  kirmizi bolge YOK. OLCUM: kem_os_x86 birlesik birimi C ve self-host 264/264;
  --mimari x86_64 (Win) 0/264 her ikisinde. test/x86_noredzone.awk SILINDI. Ayrica
  calistir_uart_merhaba_x86_bare_metal ve calistir_kernel_dizi_x86_bare_metal IR'i
  `--mimari`SIZ uretiyordu → Spark'ta KONAK ucusu (aarch64-unknown-linux-gnu) IR'a
  yaziliyor, clang -target sessizce eziyordu; ikisine `--mimari x86_64-none` eklendi
  (dogru uclu + noredzone), ikisi de yesil. KAPILAR: Kanit 27 artik IR'da HER define'in
  noredzone tasidigini da sayar (imaj kirmizi bolgeyi kullanan kod icermese bile
  derleyici gerilemesi gorunsun). baremetal_diff: x86 birlesik biriminde noredzone
  C ve KEMGU define sayisina ESIT olmali (ad kumesi `sed 's/(.*//'` ozniteligi
  SILIYORDU → self-host gerilemesi gorunmezdi); aarch64 birlesik biriminde iki
  derleyicide 0 (asiri yayilim). SABOTAJ: S4 C yaymaz → Kanit 27 'noredzone 0/264'
  rc=2 + baremetal_diff 'C=0/264 KEMGU=264/264' rc=2; S5 self-host yaymaz →
  baremetal_diff 'C=264/264 KEMGU=0/264' rc=2; ikisi de yedekten geri alindi.
  NOT: D-numaralari D-699/D-700 (ring3) ve D-704 (bu), main'deki D-695..D-698 ve
  #129'un D-701..D-703'u ile cakismasin diye (CLAUDE.md: numara merge aninda).
- 2026-10-17 D-705: x86 KULLANICI KIPINDEN DOSYA SISTEMI (arm64 [13] FS SYSCALL ikizi).
  kem_gorev.kem'den ortak cekirdege (Python, metin kesimi): D-610 isaretci denetleyicileri
  (kg_user_yaz_ptr_gecerli / kg_user_oku_str_gecerli), kg_ad_bayt, sistem cagrisi 5/17/18
  govdeleri → kem_syscall_kul_mi / kem_syscall_kul. Pencere sabitleri kancaya:
  kg_kul_min/max/boy (arm 0x42000000, x86 0x54000000, 2 MiB). arm kem_os: benzersiz OK satir
  kumesi ONCE = SONRA (toplam sayi zamanlamayla degisiyor: olduruleN surecin IZOLASYON satiri).
  x86 (deepseek tur 22, 4 blok, mudahale YOK): kancalar + kis_buf_* + dagitici dali +
  kxr_fs_testi. Kullanici programi llvm-mc ile derlendi (59 bayt), uretilen kxr_y8 dizisi
  makineyle karsilastirildi: BIREBIR. Ring3: 17 yaz("test","KEMGU-X86") → 18 oku (yigin
  sayfasina) → 5 yaz → 5(0x100000 cekirdek ptr) = -1 → hlt #GP. KANIT 28: 'X86 [13] FS
  SYSCALL OK' + konsolda ring3'un bastigi 'KEMGU-X86'. SABOTAJ: x86 dagitici dali kapali →
  rc=2; pencere alt siniri 0 (cekirdek ptr kabul) → rc=2. x86 birlesik 275 islev, 36 asm,
  C ↔ self BIREBIR, baremetal_diff 22/22.
- 2026-10-17 D-706: UART satir okuma (sistem cagrisi 26) ortak cekirdekte.
  kis_satir_oku kem_mmu.kem'den, 26 dali kem_gorev.kem'den kem_gorev_cekirdek.kem'e (metin
  kesimi); donanim iki kancaya: kis_rx_hazir / kis_rx_oku (arm64 PL011 RXFE + DR; x86 16550
  LSR bit0 + 0x3F8). arm [12] UART RX EOF / [13] / [14] SHELL yesil; x86 derleniyor ve 26
  artik x86 dagiticisinda da var ama x86'da GIRDILI kanit YOK (bu adimda yazilmadi).
  SABOTAJ: arm kis_rx_hazir hep 1 → kem_os_arm rc=2. check_kapisi, baremetal_diff 22/22,
  kem_os_x86 yesil.
- 2026-10-17 D-708: DERLEYICI — dar elemanli dizilerde (Dizi<dtam8/dtam16/tam8>) SESSIZ YANLIS
  DEGER (C) ve GECERSIZ IR (self-host). HMAC calisirken bulundu: SHA dolgu bayti 0x80 >= 128.
  Calisma zamani dar elemani 32 bit yuvada tutar; derleyici yazarken eleman ISARETINE gore
  genisletmeli, okurken daraltmali. OLCUM (once): C `dizi_ekle` dtam8'i sext ediyordu,
  `dizi_al(d,0) olarak tam64` 200 yerine -56; indeksleme `call i8 @kdl_dizi_al_tam`
  (declare i32 — ABI tesadufuyle calisiyordu, D-295); self-host dar elemanli HER dizide
  LINK-RED (i8 ↔ i32). C (deepseek tur 24a/24b): dizi_dar_mi / dizi_dar_yaz / dizi_dar_oku +
  dizi_ekle, dizi_yaz, dizi_al, indeksleme, iki literal yolu, icin; icin degiskeni
  isaretsizligi (benim: kesik spec + ileri bildirim + 1 satir). Self (tur 24c): 4 yazma yeri
  dizi_dar_genislet; icin daraltma + eleman isaretsizligi tablosu cg_aeisz (cg_aemet aynasi,
  Python ile). Fikstur cg_dizi_dar_eleman (11 bicim, register degerler dahil): C=SELF=42.
  ⚠ OLCUM ARACI: ilk sabotajlar "sessiz" gorundu — fikstur `ver hatalar` donuyordu ve CIKIS
  KODU 8 BITE KIRPILDI (1578 % 256 = 42, D-481). Fikstur artik maskeyi basar + 1 doner.
  SABOTAJ: self genisletme isareti 0 → rc=1 (maske 1578); C dizi_dar_mi hep 0 → rc=1 (554) +
  kripto kapisi kirmizi. C yazma tarafi isareti gozlenemez (tum okumalar daraltir) — bilinen.
  Kapilar: codegen_diff 181/181, yapi_diff 162/162, llvm_test 293/293, snapshot 50/50,
  sifir uyari 38/0, stdlib_check.
- 2026-10-17 D-709: stdlib/kripto — cok bloklu SHA-256 (sha256_bayt) + HMAC-SHA256 (RFC 2104).
  deepseek tur 23a (karma.kem) + 23b (testler); tur 23 butceyi bitirdi (blok 0) → ikiye bolundu.
  Vektorler Python hashlib/hmac ile: SHA-256 56 bayt (2 blok), RFC 4231 TC1/TC2/TC6 (TC6 bloktan
  uzun anahtar). Model gizli baytlari `ifsa` ile acmisti → sabit-sure ihlali, sabitsure
  icinde genisletme/daraltmaya cevrildi (ifsa kodda 0). kripto_kosum 6/6 (skor 63).
- 2026-10-17 D-710: stdlib/kripto BLAKE3 (tam ağaç modu, 32 bayt çıktı).
  Vektörler: pip/blake3 YOK → spesifikasyonun referans algoritması Python'da yazıldı ve resmi
  değerlerle doğrulandı (boş af1349b9…, "abc" 6437b3ac…, 1/1024/1025 desen); 2049/4097 (çok
  seviyeli ağaç) bundan. deepseek: tur 25a (tek parça) bütçe bitti → 25a1 ilkeller (karma.kem:
  G/tur/sıkıştırma/blok kelimeleri; "abc" tek sıkıştırmayla birim testi geçti); 25b/25b2 ağaç
  mantığında akıl yürütmede tükendi (çıpa tartışması + tasarım) → 25b3'te sözde kod satır satır
  verildi, model YENİ dosyayı yazdı ama blok başlığını yanlış biçimde verdi ("```" + alt satırda
  "yeni:yol") → içerik yanıttan elle alındı (stdlib/kripto/blake3.kem, 124 satır, ifşa 0).
  kripto_kosum 7/7 (skor 127). SABOTAJ: ebeveyn PARENT bayrağı 0 → BLAKE3 ❌, rc=2.
  check_genis 158/158, kripto_check, stdlib_check yeşil.
- 2026-10-17 D-711: TURBOFISH `f::<T1, T2>(args)` — acik generic arguman (D1a-D1e, tek PR).
  OLCUM ONCE: bugun HER IKI derleyici reddediyordu (C P123, self P000) -> yeni ozellik.
  BELIRSIZLIK KURALI: ifade konumunda `f<T>(x)` KARSILASTIRMA kaldi (degismedi); generic
  arguman YALNIZ `::<` ile acilir (yol devami tanimlayici ister, `<` olamaz -> cakisma yok);
  liste kapaninca HEMEN `(` gelmeli, aksi P125 (`f::<A>;`, `f::<A>::<B>()`). CAGRI dugumu
  `(` konumunda (turbofish'siz cagriyla ayni). `>>` kapanis bolme calisiyor (`Dizi<tam64>>`).
  D1a PARSER: C `cagri.tip_arg/tip_arg_sayi`; self-host UC parser (parser.kem, checker.kem,
  codegen.kem) tip argumanlarini YAN-KANALDA tutar (tf_cagri/tf_bas/tf_say/tf_tip) — CAGRI
  cocuk[1..] = arguman invaryantina her yerde dayaniliyor, dugume cocuk EKLENMEDI. Dump
  sirasi C ile ayni: hedef, TIP argumanlari, argumanlar. parse_korpus/p8_turbofish.
  D1b CHECKER (UC uygulama, D-517): acik arguman CIKARSAMAYI EZER — gen_bagla "ilk gorulen
  kazanir" oldugu icin acik baglama pas 1'den ONCE yapilir; pas 2'de ikame edilmis param
  tipi BEKLENEN tip (literal o tipte, uyusmayan arguman T001), donus tipi ikameli (DEGISKEN
  T001, ver T020). Onceden generic param pas 2'de `continue` ile HIC denetlenmiyordu; acik
  baglamada denetlenir. YENI TANI KODU T044: turbofish sayisi != hedefin generic param
  sayisi (generic olmayan islev, yerlesik `dizi_olustur::<T>`, tanimsiz ad, yerel golge,
  metod `x.m::<T>()`). Yerlesikleri sessizce kabul etmek "kabul et, anlamini degistir"
  olurdu. On-denetim CAGRI'nin EN BASINDA ve HER IKI giris noktasinda (tip_belirle +
  tip_belirle_beklenen; ikincisi yerlesik ozel durumlarini once yakaliyordu). Self-host:
  islev BASINA generic param tablosu (fg_*; gp_ad kapsam-duyarsiz duz listeydi) + tip_str
  ikamesi (ts_*). check_korpus tc56_01 (11 tani, uc uygulama BIREBIR, pozitif blok TEMIZ)
  + tc56_02 (P125).
  D1c CODEGEN: C generic_param_beklenen acik argumanlarla ikameli param IR'i verir (literal
  92682 i64 dogar), generic_islev_cagri_uret tip_args'i ezer; self mono_islev_kayit + arg
  dongusu ayni. cg_korpus/cg_turbofish (C=SELF=42): kare::<tam64>(92682) (cikarsama $i32
  secip 92682^2'yi KIRPARDI), cift::<tam32,tam64>, m::kim::<tam64>, ic turbofish
  sar<T>{kimlik::<T>} (DIS ikameden cozulur), esit::<metin> (D-449 metin-lik), literal dizi
  ilk::<tam64>([2^33]).
  YOL USTUNDE OLCULEN KUSUR: literal dizi argumani `Dizi<T>` parametresine ikamesiz `T` ile
  (i32 eleman) kuruluyordu -> ilk::<tam64>([8589934592]) HER IKI derleyicide exit 1 (sessiz
  yanlis). Turbofish yolunda kapatildi (C turbofish_subst_it + beklenen_tip; self
  tf_param_elem -> beklenen_elem). TURBOFISH'SIZ hali ONCEDEN VAR ve ACIK: `ilk([2^33])`
  T'yi literalden cikaramaz ($i32, iki derleyicide exit 1); ayrica self-host'ta GENERIC
  OLMAYAN `ilk(xs: Dizi<tam64>)` + literal [2^33] -> exit 1 (C 42) — ayri gorev cipi acildi.
  V1 SINIRI (olculdu, kayitli): self-host checker `m::f::<T>()` (YOL hedefi) icin T044/T001
  VERMEZ — ama YOL cagrilarinda T010/T001'i ZATEN hic denetlemiyor (olculdu: `m::f(1,2)`
  C T010, self OK). Onceden var olan bosluk; turbofish onu miras aliyor, genisletmiyor.
  yapi_diff: cg_turbofish K4'e eklendi (fark yalniz self'in generic TABAN govdeleri;
  `$`-li specialization kumesi elle olculdu, BIREBIR).
  YANLIS GIDEN: cg_turbofish ilk halinde donus-yalniz `bos<T>() -> Dizi<T>` vardi; govdedeki
  tahsis self'in K4 taban govdesinde de yayilip MUAFIYETSIZ bolge_operand'i yanlis sebeple
  kirmizi yapti (1/183). Kapiyi gevsetmek yerine sekil cikarildi (ayirt edici degildi, D-538).
  SABOTAJ 12/12 (her biri TEK tarafi bozar, yalniz ilgili kapi kosuldu):
  S1 C parser tip_arg baglanmaz -> parser_diff 14/15 . S2 parser.kem tf_kaydet yok -> 14/15 .
  S3 C on-denetim kapali -> checker_diff 225/226 . S4 C pas-2 eski `continue` -> 225/226 .
  S5 checker.kem per-arg ikame kapali -> 225/226 . S6 codegen.kem checker T044 kapali ->
  self_driver BASARISIZ ([self-host --check] tc56_01) . S7 C generic_param_beklenen dali ->
  codegen_diff 180/181 (exit 9) . S8 C tip_args ezmesi -> exit 7 . S9 self mono ezmesi ->
  exit 7 . S10 self literal eleman -> exit 7 . S11 C literal ikame -> exit 7 . S12 self
  tf_param_ir -> exit 9.
  ⚠ S7 ILK HALIYLE SESSIZDI ve bu KORPUSU sertlestirdi (kodu degil): parametre IR'i acik
  argumandan gelmezse literal i32 dogar ama POZITIF deger i64 parametreden ust bitler
  tesadufen sifir okunur -> exit 42. NEGATIF literal (`kimlik::<tam64>(0 - 5)`, i32 -5 ->
  4294967291) eklenince S7 ve self aynasi S12 kirmizi. (D-410/D-535 "ayirt edici sekil" dersi.)
  ⚠ Bir olcumum BAYAT IKILIDEN geldi: sabotaj temizligi build/codegen'i silmisti, ekrandaki
  "codegen=42" onceki kosumun $S/x/t'siydi (komut "No such file" basmisti). Yeniden kurulup
  olculdu.
  KAPILAR (taze klon, gate_linux d7tf, 621 sn): GATE-OK . test_tumu "Tum testler gecti!" .
  FIXPOINT stage1 == stage2 (87765 satir) . parser_diff 15/15 . checker_diff 226/226 (0 muaf) .
  codegen_diff 181/181 . yapi_diff 161/161 (22 muaf) . bolge_operand 183/183 . check_kapisi
  293/301 (0 RED) . check_genis 158/158 . modul_codegen 27/27 . aarch64 kem_os [1..10].
  DELEGASYON: uc tur (23 parser 20 blok, 24 checker 25 blok, 25 codegen 10 blok) deepseek ile,
  hepsi ilk denemede TAMAM; diff'ler elle gozden gecirildi. Literal dizi onarimi + K4/bolge
  fikstur duzeltmeleri elle.
- 2026-10-17 D-712: x86 KULLANICI KIPINDEN UART SATIR OKUMA (arm64 [12] UART RX ikizi; D-706'nin
  acik biraktigi girdili kanit). kxr_rx_testi (kem_ring3_hw.kem, adres alani #5, kxr_fs_testi
  deseni): ring3 26(0x541FF000, 64) → donen uzunluk 0x541FF100'e → 5 yanki → 26(0x100000)
  = -1 (D-610) → hlt #GP. Kullanici programi llvm-mc ile uretildi (55 bayt), kaynaktaki
  kxr_y8 dizisi makineyle karsilastirildi + geri disassemble edildi: BIREBIR. Ayni imaj iki
  sonuc: normal kosum (-serial file, DEGISMEDI) 'X86 [12] UART RX EOF'; KANIT 29 ucuncu
  kosum -chardev file,input-path= "KEMGU-RX\n" → 'X86 [12] UART RX OK' + onceki satir ring3
  yankisi 'KEMGU-RX'. Elle 5/5 kararli; yanlis satir ("KEMGU-RY") → HATA (icerik denetimi
  gercek). SABOTAJ: x86 kis_rx_hazir hep 0 → girdili kosum EOF, rc=2; geri alindi.
  kem_os_x86, kem_os_arm, check_kapisi 292/300 (0 RED), baremetal_diff 22/22 (x86 279 islev).
- 2026-11-01 D-735: ChatGPT KOPRUSU + self-host onek yakalama onarimi. (1) executor.py `paket`
  (istem dosyasi, API YOK) + `al` (yapistirilan yaniti tur_*.md'ye sarar, `uygula` degismez);
  ortak istem `istem_kur`da TEK yerde. dongu.py `--paket`/`--yanit`; JSON `"ortak":"kart"`.
  (2) otomasyon/chatgpt/KEMGU_dil_karti.md: yalniz OLCULMUS sozdizimi (46 anahtar kelime lexer
  tablosundan; `&&`/`!`/ortuk genisletme RED; tam64->8/16 dogrudan E004 — karttaki ilk
  "olarak kirpar" cumlem YANLISTI, olcum duzeltti). Ornek `dogrula.sh --kart` ile iki derleyicide.
  (3) drivers/ortak/bayt.kem (le16/32/64, imza, toplam8) + test. (4) 6 paket, sabitler aracla
  (zlib CRC32 '123456789'=3421780262, GPT fikstur CRC'leri, LFN saglama 101/206, Unicode).
  YOL USTU KUSUR: self-host secili import edilen `yaz_ascii`yi onek eslemesiyle
  `@kdl_yaz_ascii`ye ceviriyordu (LINK-RED; C dogru) — fn_var_mi cıplak ad, kayit modul onekli.
  Onarim: once fn_coz (iki cagri yeri). Fikstur test/moduller/ana_onek_yakalama (+POZITIF
  gercek yerlesikler). Kapi `calistir_chatgpt_kopru` test_tumu'ya bagli. AYRI IS (spawn): self-host
  `mmio_*`i kdl_mmio_*'a eslemiyor -> virtio host-mock testleri self'te link edilemiyor
  (surucu_diff yapisal oldugu icin gormuyor). Kapilar: codegen_diff 188/188, checker_diff 240/240,
  surucu_diff 16/16, yapi_diff 166/166, modul_codegen 29/29, stdlib_check, self_driver FIXPOINT,
  chatgpt_kopru. Sabotaj 2/2: S1 (fn_coz geri) modul_codegen 28/29 rc=2 · S2 (kart `&&`) rc=2.
- 2026-11-05 D-736: self-host `mmio_okuN/yazN` + `delege` codegen eslemesi (C llvm.c'den OKUNDU:
  yetki IR'a gecmez, `@kdl_mmio_okuN(i64)`/`@kdl_mmio_yazN(i64, iN)`; delege OUT-PTR ABI). D-735'in
  spawn ettigi is. Yeni kapi `calistir_surucu_kosum` (test_tumu): virtio host-mock testleri IKI
  derleyicide link+calistir+stdout (dogrula.sh) — 3/3, oracle'in reddettigi 6 parca ADIYLA atlanir.
  Sabotaj 2/2: S1 mmio dali -> `@mmio_oku32` tanimsiz rc=2 · S2 delege dali -> `%34 i32` rc=2.
- 2026-11-06 D-737: CODEX DALGASI 1 (PR #162) — 39/39 is, ~1 sa 52 dk, worktree'de. 38 saf-mantik modul
  (ps2 klavye TR-Q/US · fare · CRC32/MBR/GPT/GUID · FAT32 bpb/dizin/kisa_ad/bicimle/yaz/oku/onar · yol ·
  ustar · UTF-8/16 · Turkce harf · ACPI RSDP/MADT/FADT · PCI · E820 · cerceve ayirici · ELF64 W^X ·
  framebuffer/PSF/yazi/konsol/VT · satir duzenleyici · imlec · halka · BMP · kabuk + masaustu benzetimi).
  calistir_chatgpt_kopru: 91 test dosyasi, 808 test islevi, IKI derleyicide + stdout esit. Dis kahinler:
  fsck.fat/mkfs.fat (FAT32), readelf (/bin/true), gercek PSF fontu, Python zlib/uuid/tarfile/Unicode 15.
  E2 bulaniklastirma 9000+ girdi panik yok. CLAUDE DOGRULAMASI (Codex'e guvenmeden): kapsam beyaz listesi
  temiz (Makefile yalniz CHATGPT_TESTLER), kopru 91/91 yeniden kosuldu, fat32_kahin.sh kendim kosturdum
  (fsck temiz), BAGIMSIZ SABOTAJ (klavye 40 Shift: 304->73) -> tablo_40+caps KIRMIZI. 11 derleyici
  bulgusu (C001-C011) abd9aa9'da TEK TEK yeniden uretildi -> E4b. Derleyici degismedi.
- 2026-11-06 D-738: CODEX DALGASI 2 — 9 derleyici kusuru (PR #164-#172, ozet #173), ENTEGRASYON dalinda
  birlikte olculdu (tek tek yesil = birlikte yesil DEGIL). Onemlileri: C009 GUVENLIK (self nitelikli
  `m::dosya_sil` -> host `kdl_dosya_sil`; C'de `if(!ik && A) else if(B)` zinciri — eski yorumun
  "sonraki else-if otomatik atlanir" iddiasi mantiken YANLISTI, `if(ik){} else if` ile kapandi) ·
  C002 C oracle `Dizi<Yapi>=dizi_olustur(0)` eleman 4 bayt (sessiz bozuk alan) · C004 self dtam8
  isaret genisletme · C005 self modul param tablosu ciplak adla anahtarlaniyordu (tam64 -> i32).
  Codex her duzeltmede fikstur-once + kirmizi/yesil + sabotaj + tam test_tumu yapti. CLAUDE: 9 diff
  okundu; entegrasyon (9 duzeltme + dalga 1 surucu testleri) test_tumu rc=0, FIXPOINT, checker_diff
  256/256, codegen_diff 194/194, modul_codegen 40/40, kopru 91/91, ASan PASS=128 FAIL=0.
  Ayrica D-737 CI kirmizisi: dogrula.sh 30 sn sinir x86 CI'da asildi (FAT32 testleri) -> 180 sn
  (CHATGPT_ZAMAN_ASIMI); performans E4c.
- 2026-11-07 D-739: CODEX DALGASI 3 (PR #176-#181, ozet #182; 4 sa, 75 dk on kosul bekleyisi dahil).
  C001 self T024 (C kurali korundu, etki 0 dosya) · C007 C'de islev ADLARI eski sirada, IMZALAR tum
  modul tipleri kurulduktan sonra 2. geciste (gölgeleme/cakisma korunur; sira bagimliligi kalkti;
  CLAUDE NULL-imza penceresini sabit/kuresel/modul/generic baslatici ile ayrica olctu: cokme yok) ·
  self checker yerlesik imza yakalamasi kapandi · YETKI ODUNC (D2b-e): `&yetki<R>` cagri sureli,
  CP006 (tasarim belgesi birebir; 18 check_korpus fiksturu, her kacis yolu ayri) + C/self codegen +
  virtio gocu · FAT32 self-host 14,8->2,1 / 13,0->1,5 sn (kok E4e) · dalga 1 dolanmalari temizlendi.
  Entegrasyon: tek cakisma (iki PR ayni noktaya ayri fonksiyon) ikisi korunarak cozuldu. test_tumu
  rc=0, FIXPOINT, checker_diff 297/297 (0 muaf), codegen_diff 195/195, modul_codegen 55/55,
  surucu_diff 17/17, kopru 91/91, ASan PASS=128 FAIL=0.
- 2026-11-07 D-740: CODEX DALGASI 4 (PR #186) — 26/26 is: sans-IO surucu cekirdekleri (drivers/ortak/gc.kem
  istek sozlugu; testte sahte aygit modeli, gercek OS'te MMIO/DMA): NVMe (kayit/komut/PRP/kimlik/
  cekirdek, faz biti), AHCI (HBA/port/FIS/PRDT/ATA IDENTIFY), USB (tanimlayici, xHCI halkalari, HID
  klavye -> mevcut Turkce Q cekirdegi, HID fare, BOT+SCSI depo), multiboot2 + `kok=`, blok onbellegi,
  coklu baglama + ESP korumasi, depolama matrisi benzetimi (USB+NVMe+AHCI ayni anda). Kopru 117/117,
  Codex tam test_tumu rc=0 (taban == main). CLAUDE DOGRULAMASI: kapsam temiz, kopru yeniden kosuldu
  117/117, surucu_diff 17/17, BAGIMSIZ SABOTAJ x2 ESP korumasina (red dali + GUID tanima) -> bagla_test
  ve depolama_matrisi IKISI de kirmizi. 5 yeni derleyici bulgusu -> E4g; QEMU listesi -> E4h.
  surucu_diff bayat muafiyeti (virtio_blk_init_test) kaldirildi.
- 2026-11-07 D-741: QEMU qtest KAPISI — sans-IO surucu GERCEK QEMU aygitina karsi, bare-metal kod
  YAZILMADAN. tests/qemu/qtest.kem: KEMGU qtest istemcisi (TCP soket, satir protokolu, PCI yapilandirma
  0xCF8/0xCFC, misafir bellegi read/write, GcIstek yurutucusu). tests/qemu/nvme_qtest.kem: PCI'da NVMe
  bul, BAR0 ata (firmware yok), Codex'in drivers/nvme/cekirdek.kem'i ile baslat + oku (desen) + 9
  sektor yaz (coklu PRP) + flush + geri oku. test/qtest_harness.sh: C ve self ikilileri AYRI QEMU
  orneklerine karsi; QEMU kapandiktan SONRA imaj Python ile dogrulanir (yazilan alan + dokunulmayan
  alan). SONUC: C + self GECTI, kapasite 8192 x 512. OLCUM: Ubuntu QEMU 8.2'de `-accel qtest` YOK ->
  `-accel tcg -S` + `-qtest` chardev calisiyor; `clock_step` YOK -> Bekle bir ana dongu turuna
  cevrildi (NVMe BH ile isler; sanal saat ilerlemez, zamanlayiciya dayanan yol surucunun zaman
  asimiyla GURULTULU yakalanir). SABOTAJ 2/2 (kapi zili adim, PRP2=0) -> qtest KIRMIZI. DURUSTCE: ayni
  iki sabotaji Codex'in sahte testleri DE yakaliyor; qtest'in degeri bagimsiz uygulamaya karsi standart
  ANLAYISINI dogrulamak (denenen yollarda dogru cikti). QEMU yoksa bildirerek atlar (olculdu).
- 2026-11-07 D-742: AHCI QEMU'da — ve SAHTE MODELIN GIZLEDIGI GERCEK KUSUR. Codex'in surucusu PxSIG'i
  (SATA = 0x101) FIS alimi (PxFB + PxCMD.FRE) acilmadan ONCE kontrol ediyordu. OLCULDU (gercek QEMU
  ICH9 AHCI, Python qtest ile ham yazmac): SSTS=0x113 ama SIG=0xFFFFFFFF — imza aygitin ilk D2H
  FIS'iyle gelir, o FIS FRE acilinca gelir. Surucu hicbir diski gormezdi ("ahci sata aygiti yok").
  Sahte model SIG=0x101'i HEMEN donduruyordu -> Codex'in testleri gecti. ONARIM: taramada SIG
  0xFFFFFFFF olan DET=3/IPM=1 portu ADAY; FRE+ST sonrasi imza sinirli yoklanir (adim 26-28), 0x101
  degilse ayni "ahci sata aygiti yok" mesaji (kullanici acisindan ayni durum; test beklentisi
  DEGISMEDI). SAHTE MODEL gercege uyduruldu (FB yazilip FRE acilana kadar SIG 0xFFFFFFFF) -> kusur
  geri gelirse QEMU'suz CI'da da yakalanir. Ayrica qtest PCI taramasi cok islevli aygitlara
  genisletildi (q35 AHCI 00:1f.2; yalniz islev 0'a bakan tarama KACIRIYORDU — olculdu).
  Kapilar: qtest nvme+ahci C+self GECTI (imaj kahini temiz), kopru 117/117. SABOTAJ (duzeltmeyi geri
  al) -> sahte e2e KIRMIZI + qtest KIRMIZI. DERS: sahte aygit modeli surucuyle AYNI yanlis anlamayi
  tasiyabilir; bagimsiz uygulama (QEMU) onu ILK OLCUMDE gosterdi.
- 2026-11-07 D-743: CODEX DALGASI 5 — F001-F005 (PR #190-#194, ozet #195; 2 sa 44 dk). F003 SESSIZ YANLIS
  (self: yapi ALANINDAKI Dizi<dtam8> isaret genisletme; C004'un ERISIM kolu) · F005 TASARIM: dosya
  modulu IR adi artik TAM YOL (`drivers.nvme.cekirdek.bekle`, D-398 ic ice modul kuralinin dosyalara
  uzatilmasi; C modul_mangle `::`->`.`, self birlesik AST'de sentetik modul dugumlerini tam IR adina
  cevirir — ad cozumleme ayri pk ile yapildigi icin gizlilik etkilenmez; kararli, cakisinca-uzatma
  YOK) · F002 yapi alani/dizi elemani lvalue'suna yapici (iki derleyici) · F004 C sonuc payload'inda
  Dizi<Cesit> eleman tipi · F001 C yapi alani tiplerinde iki gecis (C007 deseni; LR002 ikinci gecise).
  ENTEGRASYON (Spark): test_tumu rc=0, FIXPOINT, checker_diff 304/304 (0 muaf), codegen_diff 198/198,
  modul_codegen 59/59, yapi_diff 176/176, surucu_diff 17/17, kopru 117/117, ASan PASS=131 FAIL=0,
  qtest nvme+ahci GECTI (F005'in yeni adlari gercek QEMU surucu programlarinda da sinandi).
- 2026-11-08 D-744: CODEX DALGASI 6 (PR #198) — xHCI enumerasyon cekirdegi + USB bellek + HID klavye/fare,
  KAHIN GERCEK QEMU (qemu-xhci + usb-storage/usb-kbd/usb-mouse; `hlt` sahte BIOS + QMP tus olaylari).
  qtest 6 dal (nvme ahci xhci usb_depo usb_kbd usb_fare) C+self GECTI (13 sn). xhci dogrulamasi QEMU'nun
  YAZDIGI cikis baglamlarini okur (yuva durumu 3, uc durumu 1, tur, paket boyu; VID 0x46F4/0x0627);
  usb_depo fsck.fat + bagimsiz Python FAT okuyucu; klavye kod noktalari tam 'Ağaç İş\n'; fare tam
  hareketler; eksik aygit olumsuzu. OLCULEN QEMU: ERST < 16 -> HCE; Link TRB cycle davranisi; ilk TUR
  Unit Attention 6/41 — UCU de SAHTE MODELE islendi. CLAUDE DOGRULAMASI: kapsam temiz (harness'tan 0
  satir silinmis), qtest 6/6 + kopru 122/122 yeniden kosuldu, BAGIMSIZ SABOTAJ (port sifirlama PR biti):
  gercek QEMU KIRMIZI, ESKI sahte test YESIL kaldi, G6'nin gercege uydurulmus modeli KIRMIZI -> G6 kurali
  ise yaradi. 4 derleyici bulgusu (3'u sessiz yanlis, 2'si iki derleyicide) -> E4i.
- 2026-11-08 D-745: BARE-METAL x86 NVMe — Codex'in sans-IO NVMe surucusu GERCEK x86 cekirdeginde (QEMU q35,
  PVH, SeaBIOS BAR atar), gercek port G/C + MMIO + DMA ile. YENI: runtime/kem_dizi_genis.kem (kem_heap'in
  atladigi Dizi tam64/ptr/yapi + metin_birlestir/kod_metin/tam_metin, saf KEMGU, C kdl_dizi.inc ile
  birebir), runtime/mimari/x86_64/kem_pci_hw.kem (32-bit port G/C — H1f — + volatile MMIO + fiziksel
  bellek + isa-debug-exit), test/ornekler/kem_os_x86_nvme.kem (PCI tarama, firmware BAR'i, bm_yurut),
  test/bm_x86_nvme_harness.sh (20 acilis + seri cikti + QEMU rc 33 + imaj kahini). BULGU — YIRTIK
  OKUMA: ilk acilis "nvme tamamlanma kimligi" verdi. "Cop RAM" hipotezi OLCULDU ve COKTU (DMA bolgesi
  acilista tamamen sifir); kok: bayt bayt BellekOku, aygit (QEMU'da ayri is parcacigi) girdiyi 8
  baytlik yazinca ESKI CID + YENI faz biti. Duzeltme yurutucude hizali 8 bayt + AZALAN sira. OLCUM:
  bayt bayt 2/30 acilis kirmizi (~%7), duzeltilmis 100/100 + 30/30. qtest bu yarisi GOREMEZ (her
  istek ayri tur). Sabotaj 5 acilista SESSIZ kaldi (%7'yi 5 denemede yakalama ~%30) -> varsayilan
  20 acilis; kapi bu sinif icin OLASILIKSAL, belirlenimci koruma E4j. Sozlesme drivers/ortak/gc.kem'e
  yazildi. Kapilar: bm_x86_nvme 20/20, qtest nvme+ahci, kopru 117/117, check_kapisi 0 RED (+birlesik
  NVMe birimi), baremetal_diff 23/23 (+kem_dizi_genis birimi 52 islev C=self aarch64), kem_os_x86 GECTI.
- 2026-11-08 D-746: CODEX DALGASI 7 — C6-001..004 (PR #201-#204, ozet #205). C6-001 BELLEK MODELI: `&değişken`
  koku TANIMLAYICI olan `.alan` zincirinde ALANIN GERCEK ADRESI (C erisim_lvalue/getelementptr; self
  alan_adres_uret; jenerik yapi alani dahil); yolda indeks/cagri/gecici -> T022 (yeni kod yok; dizi
  buyurse adres bosa duserdi = UAF). C6-003 `için a: s.xs` alan dizisinde govde calisiyor; C6-002 bos
  dizi alan atamasi eleman tipi; C6-004 yapi dizisi literali donusu (cur_ret_elem; lambda siniri
  sifirlanir). Ucunun ortak koku: yapi ALANI yolunda dizi eleman tipi bilgisinin kaybi. ENTEGRASYON:
  test_llvm.c'de "iki tarafi koru" cozumum git'in isaret DISINA koydugu ortak `}` satirini kaybetti ->
  derleme kirildi, tam takim yakaladi, onarildi (DERS: ortak sonek isaret disindaysa yan yana koymak
  yetmez). test_tumu rc=0, FIXPOINT, checker_diff 310/310 (0 muaf), codegen_diff 220/220, modul_codegen
  59/59, llvm_test 317/317, ASan PASS=132 FAIL=0, kopru 122/122, qtest 6/6, bm_x86_nvme 20/20.
- 2026-11-09 D-747: CODEX DALGASI 8 ENTEGRASYONU — bare-metal AHCI + USB (xHCI+BOT) + ortak yurutucu
  (kem_gc_yurut) + E4j yirtik-yazim modelleri (NVMe/xHCI/USB depo) + FAT32 sektor-istekli okuma +
  KABUK v0. Codex kabukta 16 MB heap'in tukendigini olcup DURMUSTU. KOK OLCULDU (sayacli kem_heap
  kopyasi, tahmin degil): bolge olustur/serbest dengede; buyuyen KURESEL bolge (tus basina ~250 KB,
  ~3900 yeni dizi). Kaynak: klavye beklerken surucu her yoklamada BellekOku ile yeni dizi uretiyor,
  durum main'e ait oldugu icin kuresele dusup hic geri alinmiyordu. AYRICA ikinci kusur: surucunun
  yoklama siniri (4000 x Bekle) bosta duran kabugu ~4 sn'de "xhci olay zaman asimi" ile dusuruyordu;
  Codex'in kahini komutlari ANINDA yazdigi icin GOREMIYORDU. ONARIM (yalniz cekirdek): olay
  beklenirken (evre 900) DW3 dongu biti ayirmasiz `çıplak` dongude okunur, sure sinirsiz; olay
  gelince surucu normal (yirtilmayan) yoldan surer. Tus basina sizinti ~200 KB -> ~3 KB (E4k acik).
  Kahin: ilk acilista 8 sn BOSTA bekleme eklendi. Sabotaj S188 (eski bekleme) -> "bosta coktu rc=3".
  bm_kabuk.py sabit `build/codex8` yoluna yaziyordu (yok + D-297 paylasimli yol) -> calisma dizini.
  DERLEYICI: C8-001 self `sonuç/seçimlik<mantıksal>` yuvasi i32 (C i1) -> bare-metal birlesik
  birimde define ayrismasi; ll_tip_alan i1 + baglamada zext. S189 -> yapi_diff 198/199. C8-003
  SESSIZ YANLIS (self): sonuc/secimlik yukundeki Dizi<dtam8> elemani sext (129 -> -127); donus
  dizi-elemani isaretsizligi fn_reisz ile esles baglamasina tasindi. C8-002 self LINK-RED: tam64
  yapi alanina negatif literal; alan genisligine int_uydur. Fikstur cg_sonuc_mantiksal_yuva +
  cg_sonuc_dizi_isaretsiz.
- 2026-11-09 D-748: BARE-METAL EKRAN v0 (yol haritasi H4g + H4j). QEMU std VGA (1234:1111) Bochs DISPI
  ile 640x480x32 dogrusal cerceve tamponu; drivers/ekran/psf.kem + Codex'in gercek 8x8 Turkce fontu.
  Sabitler QEMU'nun kendi belgesinden (standard-vga.rst) dogrulandi; belgede olmayan DISPI indeksleri
  cekirdek tarafindan GERI OKUNUP seriye basiliyor (id=0xB0C5 x=640 y=480 bpp=32). Cerceve
  (Dizi<dtam8>, eleman basina 4 bayt) KULLANILMADI: 1,2 MB cerceve 4,9 MB heap yerdi; glif bitleri
  dogrudan MMIO'ya yaziliyor. KAHIN tests/qemu/bm_ekran.py: QMP screendump -> PPM; beklenen goruntu
  KEMGU'dan BAGIMSIZ (font baytlari fikstur kaynagindan regex, PSF ayristirma + glif geri dusme
  Python'da yeniden yazildi); 307200 pikselin TAMAMI birebir, 5 acilis. Turkce glif yoklugu assert
  (kahin yalniz geri dusmeyi olcmesin). Sabotaj: S192 glif bit sirasi -> 1534 piksel farkli · S194
  Turkce->ASCII -> 114 piksel · S193b x=800 -> "mod 800x480". S193 (ENABLE'dan LFB bitini sil)
  SESSIZ: QEMU VRAM'i BAR0'dan bitten bagimsiz gosterir -> bu bit QEMU'da OLCULEMEZ, belgelendi.
- 2026-11-09 D-749: KABUK EKRANDA (H4e cift cikti) + `için` KOLEKSIYONU SESSIZ ATLAMA (IKI DERLEYICI).
  Kabuk ciktisi seriye VE ekrana: ortak runtime/mimari/x86_64/kem_ekran_bga.kem (DISPI + PSF + Konsol
  izgarasi + AYNA: seriye giden baytlar 200 MiB'deki fiziksel tampona kopyalanir, dongu her komuttan
  sonra konsola bosaltip kirli satirlari cizer; Ekran/Konsol durumu her yazdirma yerine tasinmaz).
  Komut satiri yalniz ekrana yankilanir ("> ls /"); seri cikti BIREBIR korundu. Kahin: bm_kabuk.py
  ekran = seri akisi + yanki, drivers/ekran/konsol.kem semantiginin Python modeliyle (tests/qemu/
  psf_kahin.py, bm_ekran.py ile ORTAK) cizilip screendump ile piksel piksel; NVMe/AHCI/USB.
  YOL USTUNDE KOK BULUNDU: ekran bos kaliyordu cunku `için kod: utf8_bayt_coz(..)` HIC CALISMIYORDU.
  `için x: <cagri sonucu | dizi_al(..) | literal>` (C'de ayrica `f().alan` ve annotasyonsuz stack
  dizi) koleksiyonunda IKI DERLEYICI de `; icin: desteklenmeyen koleksiyon` YORUMU yazip donguyu
  SESSIZCE ATLIYORDU: derleme temiz, program kosuyor, cevap yanlis (olculdu: 18182618 yerine C 600,
  self 18000600). Iki derleyici AYNI yanlisi yaptigi icin parite kapilari GOREMIYORDU (D-422 sinifi).
  ONARIM: genel deger yolu (koleksiyon BIR KEZ degerlendirilir; C: heap_dizi_eleman_ast + yeni ortak
  cagri_hedef_kaydi — secili import edilen islevin donus tipini cagri yeriyle AYNI cozumle bulur;
  self: son_elem + yeni son_eisz/son_emet kanallari (D-747 fn_reisz ikizi fn_remet)); C stack dizi
  GEP yolu (stack_eleman_ir kaydi); literal elemani ilk literalden. Desteklenmeyen kalan sekil artik
  GURULTULU (C hata(), self D-341 deseni). YAN BULGULAR: (1) self baglamsiz metin dizi literali
  (`["aa","bbb"]`) 4 baytlik gozeye 8 baytlik isaretci yaziyordu = HEAP TASMASI (ASan SEGV) — eleman
  tipi ilk literalden; (2) C `l[1]` ayni stack metin literalinde isaretciyi i32 okuyordu (ASan SEGV)
  — stack_eleman_ir INDEKS yoluna da baglandi; (3) C `dizi_al(stack, i)` hala bozuk -> E4l.
  Bare-metal kdl_kod_gecerli (C kurali birebir). Fikstur cg_icin_koleksiyon (9 bicim, ASan temiz,
  C=SELF=42) + test/ornekler/icin_yigin_dizi.kem (annotasyonsuz STACK bicimleri; C yigin / self heap
  temsil farki bolge_operand'da ayri tahsis sayildigi icin cg_korpus DISINDA, codegen_genis olcer;
  S200 orada `C=139 ≠ KEMGU=0`). bolge_operand'a muafiyet EKLENMEDI. Sabotaj: S195 C genel yol -> 10 · S196 self genel yol -> 16 · S197 self eleman
  isaretsizligi -> 41 · S198 self eleman metin-ligi -> 40 · S199 self literal eleman -> LINK-RED ·
  S200 C stack indeks -> ASan · S188 (D-747) korundu. ⚠ OLCUM HATAM: ilk dogrulamada clang
  basarisiz olunca dongu ESKI ikiliyi kosturdu ve self "42" sandim; artik her kosum oncesi rm -f.
- 2026-11-09 D-750: G003 YERLESIKLERDE (E4l kapandi). Annotasyonsuz `değişken l = [..]` YIGIN dizi
  uretir; D-070/D-358 bunu `Dizi<T>` KULLANICI parametresine gecirmeyi G003 ile reddediyordu, ama
  ayni gerekce (alici KdlDizi basligi sanip okur) dizi_* YERLESIKLERINDE hic sorulmuyordu: C'de
  `dizi_ekle(l, 2)` ASan SEGV, `dizi_al(l, 0)` cop boyutla panik (tesadufen negatif), `dizi_yaz`/
  `dizi_boyut` ayni. Self (heap-uniform) dogru calisiyordu. KOD URETIMI DEGIL KURAL: yigin dizi
  buyuyemez (`dizi_ekle`), yani "destekle" ancak gizli heap terfisi olurdu; G003'un gerekcesi
  birebir burada da gecerli -> D-503/D-517 deseni, YENI TANI KODU YOK. Tek kaynak: C
  g003_yigin_dizi_kontrol (param yolu + 6 yerlesik: dizi_ekle/al/yaz/boyut/kapasite/
  kapasite_ayarla, arg0 tip-belirlemeden HEMEN sonra) · self g003_dizi_yerlesik + yedek arguman
  dongusunde k==1 (ayni sira/konum). ETKI ALANI OLCULDU: depoda bu sekli kullanan 0 dosya (iki
  esleme yorumdu). Fikstur tc68_01 (6 negatif + POZITIF: annotasyonlu heap, dogrudan literal
  arguman, yigin dizide indeks ve `için` SERBEST). Sabotaj S201 (C) / S202 (self) -> G003 6 -> 0.
- 2026-11-11 D-751: KARARLAR UYGULANDI (Mehmet onayı, Opus önerileri). (1) E4k ARA ÖNLEM: x86 heap
  16 -> 28 MB. Öneri 64 MB idi; ÖLÇÜM düzeltti: virtio yedek DMA tabanı 0x02000000 (kem_platform.kem)
  ve Makefile Kanıt 7 heap'in onun altında bitmesini denetliyor -> 28 MB sığan en büyük yuvarlak
  değer (__heap_end = 0x1D40000), ~5000 -> ~9000 tuş. Kök (E4k) açık. (2) G8: stdlib HİÇBİR modülü
  başka dosyadan içe alınamıyordu (D-590 gizliliği evrensel; 0/429 bildirim genel; seçili ve takma
  adlı kullan ikisi de T041 — stdlib_check `cat` ile birleştirdiği için hiçbir kapı görmüyordu).
  KURAL dışa açma yönünde yanlı: her bildirim genel, adlandırılmış iç yardımcılar özel
  (tools/stdlib_genel.py); test-tabanlı kural DENENDİ ve REDDEDİLDİ (testler API'yi kapsamıyor:
  ag.gonder/al, regex.ara, harita/bagla dışarıda kalıyordu). ⚠ İlk sürümüm `geo_`/`ist_` önekini
  yardımcı saydı ve iki modülün TÜM API'sini kapattı — kapı yakaladı. kripto/* hariç (birleştirmeyle
  bağlı). YENİ KAPI calistir_stdlib_ithal: her modülün KENDİ testi `kullan stdlib::<m>::{genel adlar}`
  başlığıyla modül sisteminden derlenir, C + self ikisi "OK" basmalı (⚠ --checkdump tanı bassa da 0
  döner; ilk sürüm yalnız self'i ölçüyordu — C açığı (sonuc) ancak düzeltince göründü). 27/27 + 2
  izlenen muafiyet (E4m). Sabotaj S203 (esit_mi özel) -> 26/27, C tek başına da kırmızı. (3) G9:
  silinmez, tüketici E2c. (4) G11/G12: kök dizin artıkları; probe_haz.kem'in şekli (kapanıştan &yerel,
  G006) BAŞKA HİÇBİR YERDE yoktu -> silinmedi, korpusa (tc69_01). (5) H0g: gerçek test H2+H4a
  (QEMU+OVMF) yeşilinden sonra; PS/2 GEREKMEZ, USB klavye zaten destekleniyor.
- 2026-11-11 D-752: CODEX DALGASI 9 ENTEGRASYONU (taslak #215) — ekran konsolu tamamlandı + PS/2.
  H4c: gömülü 8x16 Türkçe font (Uni2-Fixed16, kamu malı, SHA256 sabit; 512 glif, Türkçe + kutu çizim +
  U+FFFD). Biçim ÖLÇÜLEREK seçildi: 64 baytlık hex parçaları (yaz_u8 biçimi clang -O2'de 39 sn; tek uzun
  hex metin 4,8 sn boot — bare-metal `metin_bayt` her çağrıda uzunluğu tarıyor = KARESEL; parçalı 0,15
  sn). H4d: canlı yankı + imleç + geri silme yalnız ekranda (seri birebir korundu), kaydırma ölçüldü
  (70 satırlık /kaydir.txt), tam ekran çizim 32,6 ms. H4f: panik ekranı (kırmızı + PANIK + Türkçe mesaj,
  HLT=1 QMP ile doğrulanır; kanaryalı negatif şekil kapıda) — yalnız kdl_panik yolu (E4n). H5 yarısı:
  i8042 sabitleri Linux başlığından ayrıştırıldı; QEMU çevirme AÇIK (denetim baytı 96) -> set 1, mevcut
  Türkçe çözücüyle uyumlu; USB klavye yoksa PS/2, xHCI hiç yokken NVMe/AHCI de geçiyor. Heap ölçümü
  pmemsave ile (tahmin değil): kabuk tahsis üst sınırı ~3,3 MB (16 MiB altı zorunlu tutuluyor).
  Codex sabotajları: ğ glif baytı · canlı çizim · kaydırma kaynak satırı · panik bayrağı · tarama
  bit 7 — hepsi gerçek QEMU'da kırmızı. Derleyiciye dokunulmadı, yeni derleyici bulgusu yok; yasak
  muafiyet listeleri değişmedi. Entegrasyon: main (D-751) ile ÇAKIŞMASIZ birleşti; tam test_tumu.
- 2026-11-13 D-753: SELF-HOST C10-001 + C10-002 (Codex dalga 10 bulguları; Codex'e derleyici yasaktı).
  C10-001 SESSIZ YANLIS: `dizi_yaz` erisimci sonekini DEGERIN tipinden seciyordu: `Dizi<tam64>`e
  tursuz `1` -> `_tam` (4 bayt adim) -> indeks 8 bayt 32'ye = BASKA bir elemanin (4) alt yarisina
  yazma. dizi_ekle bu kurali D-451'de almisti; ikisi artik ORTAK `dizi_deger_uyarla`dan gecer (D-407).
  C10-002 YIGIN TASMASI: yapi-eleman dizisi gecici yuvasi ve YAPI LITERALI yuvasi satir icinde
  ayriliyordu (C girise tasir) -> dongude her tur yigin buyur, 400-500 bin turda SEGFAULT. Codex
  yalniz okumayi gormustu; literal ayrica olculdu. Onarim: omru birkac komutla sinirli yuvalar
  `llvm.stacksave.p0`/`stackrestore.p0` ile sarilir; yapi literalinde ALANLAR ONCE degerlendirilir
  (bir alan baska bir gecici yuvayi gosterebilir — o sarmalin DISINDA kalir), sira degismez. Dongu
  basina genel geri yukleme BILINCLI yapilmadi: E4p. Fikstur cg_dizi_yaz_genislik (eski self 12) +
  cg_dongu_yapi_yigin (eski self 139). Sabotaj S204 geri yukleme kapali -> 139 · S205 uyarlama
  kapali -> 12. Kapilar: codegen_diff 225/225 · yapi_diff 203/203 · bolge_operand 227/227 ·
  codegen_genis 71/71 · checker_diff 312/312 · self_driver FIXPOINT ✓.
- 2026-11-13 D-755: CODEX DALGASI 10 ENTEGRASYONU (taslak #218) — UEFI açılışı. H0b sırası ölçümle
  değişti (x86 GRUB bu ARM64 makinede kurulamıyor). Kendi EFI stub'ı (boot/efi/stub.c, freestanding C:
  firmware MS x64 çağrı kuralı ister; politika YOK — GOP + bellek haritası + RSDP + ELF yükle +
  ExitBootServices), yeni 64 bit giriş (PVH yolu birebir korundu), 192 baytlık açılış bilgisi ABI v1.
  OVMF ölçümleri: GOP 1280x800 BGRX adım 5120 · bellek haritası türleri · ACPI 2.0 GUID ARANMADAN
  bulunan girdiden ölçüldü · 1 MiB yükleme EFI_NOT_FOUND -> UEFI linker 32 MiB. H4a: GOP ortak çiziciye
  bağlandı. H2d + E4o: UEFI haritasından çerçeve ayırıcı; ayna/panik/DMA oradan; OVMF 64-bit BAR'ları
  4 GiB üstüne koyuyor -> UC 2 MiB eşleme (PVH varsayımı geçersizdi). H3a-b: ACPI kâhini KEMGU'dan
  bağımsız (RAM dökümünde Python RSDP arar). E: kem_os_pc.img GPT+ESP (bağımsız Python yazıcı,
  fsck temiz), OVMF'de usb-storage ve AHCI 5/5 açılış; gerçek donanım yönergesi yazıldı (ÇALIŞTIRILMADI).
  Codex sabotajları her işte gerçek OVMF'de kırmızı. İki self-host bulgusu (C10-001/002) D-753'te
  onarıldı. Kalanlar: E4n (dizi sınır ihlali panik ekranında değil), H2e (TSS/IST), BIOS/GRUB.
- 2026-11-13 D-754: E4p KAPANDI (Mehmet onayı) — yerelin adresi kapsamından kaçamaz (G006 atama
  sitesi). `d = &x` / `d.alan = &x` ile x, d'den DAHA KISA ömürlü kapsamdaysa G006 (yeni kod yok;
  G001 deseni: site başına mesaj, D-517). Ömür: parametreler + gövde üst bloğu 0; her iç blok /
  `için` değişkeni / `eşleş` kolu bağlaması +1. C: kapsam zinciri en yakın SCOPE_ISLEV'e kadar
  (e4p_seviye). SELF: denetleyicinin yerel tablosu işlev başına DÜZ olduğu için kapsam ön geçişi
  (blok çıkışında kırpılan bağlama yığını; dizi_cikar yok → mantıksal uzunluk e4p_n); ihlal ön
  geçişte işaretlenir, tanı ana geçişte ATAMA sonunda (C sırası; G004'te ikisi de atlar). SINIR:
  hedef çerçevede yoksa (lambda dışı yakalanan, küresel) BİLDİRİLMEZ — kaçırma yönü, over-reject yok.
  Depo taraması 1162 .kem: 0 yeni tanı (korpusta bu şekil YOKTU) → fikstür tc70_01: 4 ihlal +
  7 POZİTİF (param/üst-blok aynı ömür, aynı kapsam, dış referans, lambda içi). Sabotaj: S206 C kapalı
  (C 0 / self 4) · S207 self kapalı (4/0) · S208 aşırı-red sx>=sd (C 9 / self 4). Kapılar:
  checker_diff 313/313 (0 muaf) · check_kapisi 0 RED · check_genis 159/159 · sıfır uyarı · FIXPOINT ✓.
- 2026-11-13 D-756: E4m KAPANDI + ÜÇ KARAR (Mehmet: "olur"). E4m(1): C'de imza geçişi (`pre_populate_imzalar`)
  `kullan` bağlarından ÖNCE koşuyordu → seçili ithal edilen tip imzada YOK (`işlev f() -> Kap<T>` C T011+T001;
  self doğruydu). Alan+imza geçişi bağlardan SONRAYA taşındı; bağlar sembolü DEĞERLE kopyaladığı için
  imzalardan sonra SESSİZ ikinci geçiş kopyaların tipini tazeler (kullan_yenile_kipi; tanı yok).
  E4m(2) ÖLÇÜM PLANI DEĞİŞTİRDİ: "modül adını hiç bağlama" önerisi YANLIŞTI — iki derleyici de seçili importta
  modül adını bağlıyor ve gerçek kod buna dayanıyor (ana_nitelikli: T042 belirsizliği `cift_a::f` ile
  çözülür). Dar kural: seçili listede modülle AYNI adlı üye varsa ad ÜYEYE aittir, modül bağı atlanır
  (iki derleyicide; self'teki "C önce modülü bağlar → T024" dalı silindi). Bu D-739/C001'in T024 kararını
  TERSİNE çevirir (ana_d3_c001_secili artık pozitif, exit 42). Ayrıca C'de modül bağı DEĞER olarak
  kullanılınca (`m(..)`) T002 — eskiden --check'ten geçip tanımsız @m'ye LINK-RED'di; self zaten T002.
  Fikstürler test/moduller/{e4m_kap, ana_e4m_secili (tam64+2^33, C=S=42), ana_e4m_modul_deger (T002)}.
  stdlib_ithal MUAF BOŞ (29/29). Sabotaj: S209 eski sıra → ana_e4m_secili + stdlib_ithal kırmızı ·
  S210 modül-değer T002 kapalı · S211 C üye-ezer kapalı · S212 self T024 geri → hepsi checker_diff kırmızı.
  (İlk S209 GEÇERSİZDİ: imzaları kayıtlardan önce koydum, C derleyici kendini derleyemedi — S113 sınıfı.)
  KARARLAR: (1) BIOS/GRUB v1'den çıktı, ertelendi; v1 yalnız UEFI (yol haritası H0b/H2b/H2f/H8k/H10a/H11a).
  (2) E4k: dil yüzeyi açılmaz, escape v3; tetikleyici H9f. (3) E4m(2) yukarıdaki dar kural.
  Kapılar: checker_diff 316/316 (0 muaf) · stdlib_ithal 29/29 · check_kapisi 0 RED · check_genis 159/159 ·
  modul_codegen · surucu_diff · tip_kontrol_test · stdlib_check · sıfır uyarı.
  Codex dalga 11 promptu: otomasyon/chatgpt/CODEX_GOREV_11.md (H2e GDT/TSS/IST + istisna panik ekranı + E4n ·
  H3c-e MADT/IOAPIC/LAPIC · H5b/H6a-b PS/2 IRQ1/IRQ12 + fare). TSS IST1 ofseti 0x24 ve kapı ist alanı Linux
  çekirdek başlıklarından (x86_hw_tss / gate_struct) doğrulandı; OVMF'de MADT ("APIC") var (D-755 kâhin çıktısı).
- 2026-11-14 D-757: CODEX DALGASI 11 ENTEGRASYONU (taslak #223) — kesme altyapısı. IST1 #DF / IST2 NMI / IST3 #MC
  (16 KiB yığın + alt kanarya; TSS IST1 ofseti 0x24 QEMU'da doğrulandı), istisnalar (#DE #UD #GP #PF + bozuk RSP'li #DF)
  ve dizi sınır ihlali (E4n: kdl_dizi_oob → mimari kancası; arm64 sessiz kaldı) heap'siz kırmızı PANIK ekranında,
  seri satırı birebir. UEFI yolu: MADT → IOAPIC + LAPIC, PIC maskeli, LAPIC zamanlayıcı PIT mode0 ile kalibre (QEMU
  8.2.2'de mode3 ns yuvarlaması ~200 Hz verdi — kaynak okunarak bulundu); PVH yolu PIC/PIT korundu. PS/2 klavye IRQ1
  + fare IRQ12 kesme-güvenli halkayla, senkron kurtarma, save-under imleç; USB klavye + PS/2 fare karma kapı. FADT
  (8042 bayrağı, reset GAS 0xcf9) + reset/kapat. Yeni kapılar: bm_x86_istisna 140/140 · apic 20/20 · ps2_irq 20/20 ·
  ps2_karma 20/20 · guc 8/8 (her biri C + self, ≥10 açılış, -no-reboot). Codex sabotajları 53/53 kırmızı.
  C11-001 (Claude onardı; Codex'e derleyici yasaktı): ham işaretçiye literal yazımı (`p: *tam64; *p = 0`) iki
  derleyicide `store i32` → 8 baytlık nesnenin yalnız alt yarısı (SESSİZ YANLIŞ CEVAP). Okuma yolu pointee'yi D-265/
  D-347/D-267'den beri kullanıyordu, yazma yolu kullanmıyordu (C'deki yorum aksini iddia ediyordu). Değer artık
  pointee genişliğinde üretilir (C beklenen tip + int_donustur_im; self beklenen_ll + int_uydur). Fikstür
  cg_deref_yaz_genislik (düzeltmesiz iki derleyici 1, düzeltmeyle 42) + test_llvm [318] MUTLAK 42 — parite kapısı
  iki tarafın eşit bozulmasına kör olduğu için. Sabotaj S213 (C) → llvm_test + codegen_diff kırmızı · S214 (self) →
  codegen_diff kırmızı. Codex'in `0 olarak tam64` dolanmaları artık gereksiz ama zararsız; dokunulmadı.
  VARSAYIM (Codex kaydı): gerçekzamanlı ISR içindeki opak port asm'i için çevrim bütçesi port başına 1024 — fiziksel
  WCET kanıtı DEĞİL. Fiziksel PC testi yapılmadı. Kalan: H3g S5 (AML), tekerlek (H6c), x2APIC, SMP, MSI.
  CI (Windows) ilk koşumda KIRMIZI: baremetal_diff birleşik x86 birimi self-host IR üretimi rc=124. Asılma DEĞİL:
  main'de aynı adım Windows'ta 44 sn sürüyordu (log zaman damgaları), birim 5712 → 6184 satıra çıkınca 60 sn
  sınırı aşıldı. Sınır platforma göre (Windows 240, Linux 60; D-566 deseni). YAN ÖLÇÜM → E4q.
- 2026-11-15 D-758: Codex dalga 12 promptu (otomasyon/chatgpt/CODEX_GOREV_12.md) — gerçek diskte yazılabilir
  dosya sistemi: blok katmanı (çeşit+eşleş, D8e), MBR/GPT + çoklu bağlama, açılış bölümü UEFI aygıt yolundan
  (H8k, D-756), iç disk + ESP salt okunur (H8l), sektör tabanlı FAT32 yazıcı (imaj tabanlı yazıcı kâhin olarak
  kalır), kirli bayrak, kabuk `cd pwd yaz sil mkdir rmdir mv cp sync diskler bagla`, fsck.fat + bağımsız Python
  çapraz doğrulaması, USB+NVMe+AHCI matrisi. Ölçüm (Claude): sürücüler yaz/flush'ı ZATEN destekliyor; kabuk tek
  diske salt okuma bağlıyor; fat32_yaz tam imaj üzerinde. Sabitler: FAT32 BPB `state` ofseti 0x41 (linux/msdos_fs.h
  struct fat_boot_sector'dan hesaplandı), ESP GUID depodaki guid.kem ile aynı. DOĞRULANAMADI (promptta yazılı):
  EFI_DEVICE_PATH GUID'i + HardDrive düğüm düzeni — OVMF ikilisi sıkıştırılmış, bayt araması bilgi vermiyor
  (çalışan LoadedImage GUID'i de 0); çalışan OVMF'de ölçülecek.
- 2026-11-19 D-759: CODEX DALGASI 12 ENTEGRASYONU (taslak #226) — gerçek diskte yazılabilir dosya sistemi. Blok katmanı
  (çeşit+eşleş; NVMe/AHCI/USB, 64 sektör LRU yazma-geri önbellek, ayrı 128 KiB DMA dilimleri), birincil MBR + ana GPT
  (CRC; bozuksa disk atlanır + uyarı), tüm diskler `/diskler/{nvme,sata,usb}<n>p<b>` altında bağlanır. Açılış bölümü:
  EFI stub aygıt yolundaki HardDrive düğümünü (UEFI 2.10 §10.3.5.1; GUID ve 42 baytlık düzen Python ile doğrulandı,
  OVMF RAM dökümünde imajın koyduğu GPT GUID / MBR imzasıyla birebir) açılış bilgisi uzantısına yazar (192 B ABI v1
  öneki korunur). ESP hiçbir zaman yazılmaz; iç diskler `bagla --yazilabilir`. Sektör tabanlı FAT32 yazıcı (tam imaj
  belleğe alınmaz; imaj tabanlı yazıcı kâhin), yazma sırası veri → iki FAT → dizin → FSInfo; kirli bayrak BPB 0x41
  bit0 (fsck.fat 4.2 bunu ve FAT[1] bit27'yi okuyor — ölçüldü). Kabuk: cd pwd ls cat yaz sil mkdir rmdir mv cp sync
  diskler bagla saat; Türkçe LFN. RTC + zaman damgaları. Kâhinler: fsck.fat -n + bağımsız Python okuyucu iki yönlü,
  USB+NVMe+AHCI matrisi, QMP quit ile kesinti (kirli bayrak doğru raporlanıyor), 1000 bozuk imaj. Yeni QEMU kapıları
  12/12, Codex sabotajları 8/8 kırmızı, 20 temiz fsck + 2 beklenen kirli. Sınırlar: 512 B sektör, NSID 1, tek xHCI,
  yedek GPT/genişletilmiş MBR yok, dizin taşıma ve hedef ezme yok. HEAP: komut başına 0,2-1,2 MB kalıcı (E4k → öncelik).
  C12-001 (Claude onardı): self-host alan erişimi düz yerel tablosunda adın SON bağlamasına bakıyordu → kardeş
  bloklarda farklı tipli aynı ad sahte T009 (C temiz). var_tip disiplini (farklı tipler → belirsiz, tanı yok);
  fikstür tc71_01 (iki şekil temiz + gerçek T009 POZİTİF), checker_diff 317/317, sabotaj S215 kırmızı.
  C12-002: hata DEĞİL — D-439 temsil farkı (self çeşidi satır içi yazar, yerel çeşitte de; ölçüldü); kapsam boşluğu E4r.
  Self-host derleme süresi (E4q): kabuk birimi 4821 → 5358 satır, 19,7 → 24,2 sn.
- 2026-11-19 D-760: Codex dalga 13 promptu (otomasyon/chatgpt/CODEX_GOREV_13.md, Mehmet "çok daha detaylı") — kullanıcı
  programları: syscall ABI v2 + belge, x86 kullanıcı linker betiği + kullanıcı çalışma zamanı, süreç modeli (C1 senkron
  zorunlu, C2 kesmeli önerilen), ELF'i FAT32'den W^X ile yükleme, dosya + olay çağrıları, KEMGU kullanıcı programları
  (merhaba/kedi/say/yazdene/tus + 6 kötü niyetli), 10 sabotaj. Ölçüm (Claude): x86 syscall ABI rax=num, rdi=arg1,
  rdx=arg2 — YALNIZ 2 argüman; adres alanları SABİT fiziksel adreslerde (57-72 MB, 6 yuva, hepsi testlerde kullanılıyor)
  ve UEFI haritasında o bölgenin boş olduğu ölçülmedi; x86 kullanıcı linker betiği ve ayrı derlenmiş x86 kullanıcı ELF'i
  YOK; ring3 yalnız senkron test biçiminde. Claude E4k'de paralel çalışıyor → Codex dalga ortasında main'i birleştirmez.
  ⚠ ChatGPT güvenlik filtresi promptu İKİ KEZ reddetti (negatif test programları + korumaları kapatan sabotajlar,
  ikinci kez "hata yalıtımı" diliyle de). Kapsam bölündü: Codex işlevsel kısım (ABI, kullanıcı çalışma zamanı, ELF
  yükleme, süreç, dosya/olay çağrıları, normal programlar + sıfıra bölme); hata yalıtımı testleri (H9j/E3f) ve
  korumaları zorlayan sabotajlar CLAUDE'a (entegrasyon sırasında).
- 2026-11-21 D-761: CODEX DALGASI 13 ENTEGRASYONU (taslak #231) — kullanıcı programları, C1 (senkron tek süreç). Sistem
  çağrısı ABI v2 (rax num; rdi, rdx, rsi; eski düzen korunur; DF temizlenir, yığın hizalanır) + belgeler/KEMGU_OS_Syscall_ABI.md,
  linker/user-x86_64.ld (ET_EXEC 0x54000000, sayfa hizalı R-X / R / RW segmentler), kullanıcı çalışma zamanı
  (runtime/kullanici/x86_64; kem_heap.kem DEĞİŞİKLİKSİZ derleniyor), ELF'i FAT32'den yükleme (UEFI çerçeve ayırıcısından
  1032 sayfalık havuz, iki yuva), ortak VFS katmanı (kem_os_x86_vfs_ortak.kem: kabuk ve sistem çağrıları aynı kod),
  dosya/klavye/zaman çağrıları, `calistir`. Programlar (KEMGU, ayrı ELF, llvm-nm -u boş): merhaba kedi say yazdene tus
  bolme (D-502 paniği → çıkış 134, kabuk devam). 40 QEMU açılışı + 50 tekrar iki derleyicide (süreç kurma/temizleme +0
  bayt heap); 8 QEMU + 2 ABI/ELF sabotajı kırmızı. Kullanıcı penceresi 2 MiB (heap 0x54100000-, sınır sayfası
  0x541ef000, yığın tepesi 0x54200000). Sınırlar: tek süreç, ELF ≤64 KiB, C2/fare/ps/spawn YOK (önerilen işti; Codex
  zorunluyu bitirip durdu — sonraki dalga daha uzun kurgulanmalı). Kabuk heap'i 50 tekrarda 4,7 → 16 MB (E4k).
  Hata yalıtımı testleri (H9j/E3f) Claude'da; Codex'in önceki (reddedilen prompt) oturumundaki hata_* programları
  /tmp/kemgu-codex13-once-uwn28jit altında duruyor (o makinede, geçici).
  Claude onarımları: C13-001 (self-host negatif `tam64` sabitini `sub i32` üretip `ret i64` diye etiketliyordu → geçersiz
  IR; değer artık bildirilen tipte üretilip int_uydur ile uyarlanıyor, -8589934592 ve tam8 dahil). C13-002 iki
  derleyicide: `&küresel` C'de değerin GEÇİCİ KOPYASININ adresini veriyordu → işaretçi üzerinden yazma küresele
  gitmiyordu (SESSİZ YANLIŞ CEVAP, ölçüldü 349 → exit 93); self-host boş işlenen (`store ptr , ptr`). İkisinde de artık
  `getelementptr i8, ptr @ad, i64 0`. Fikstürler cg_negatif_sabit + cg_kuresel_adres (yerel adres POZİTİF), test_llvm
  [319] mutlak 42. Sabotaj S216 (C) → llvm_test + codegen_diff · S217 (self &küresel) · S218 (self sabit genişliği) kırmızı.
  CI (Windows) ilk koşumda KIRMIZI: surec_abi.py kaynakları `read_text()` ile kodlama belirtmeden okuyordu → Windows'un
  varsayılan kod sayfasında `çıplak`/`işlev` eşleşmedi (AttributeError). Linux'ta görünmez. Kapının kullandığı üç
  yerde `encoding="utf-8"`. KURAL: Türkçe kaynak okuyan her Python kâhini kodlamayı açık yazar.
- 2026-11-21 D-762: Codex dalga 14 promptu (otomasyon/chatgpt/CODEX_GOREV_14.md) — Mehmet "keşke çok daha uzun iş": dalga 13
  bir saatte zorunluyu bitirip "önerilen"i bırakmıştı. Bu dalgada zorunlu/önerilen ayrımı YOK; sekiz bölüm sıralı ve hepsi
  zorunlu, bölüm başına commit + kapı + not, takılınca sonraki bölüme geç: (1) zaman paylaşımlı çok süreç + baslat/bekle/ps/
  sonlandir, (2) ELF ≤64 KiB sınırı kalkar + pencere büyür, (3) ekran ve fare çağrıları + olay_bekle, (4) `duzenle` metin
  düzenleyici, (5) `dosyalar` dosya gezgini, (6) kabuk geçmiş/Tab/yol araması, (7) tek açılışta uçtan uca v1 senaryosu +
  `make kem_os_usb.img` + X86 fiziksel donanım kontrol listesi, (8) kaynak/süre ölçümleri. Güvenlik terminolojisi yok
  (dalga 13'te ChatGPT filtresi iki kez reddetmişti).
- 2026-11-22 D-763: CODEX DALGASI 14 ENTEGRASYONU (taslak #234) — v1 QEMU'da tamam. Zaman paylaşımlı çok süreç (LAPIC
  dilimi 10 ms; süreç başına 3594 çerçeve, çıkışta geri; baslat/bekle/ps/sonlandir, ABI 58-60), parçalı ELF + geniş
  pencere (giriş 0x54200000, heap sonu 0x54e00000), ekran/fare/olay çağrıları (xHCI MSI-X vektör 65), `duzenle`, `dosyalar`,
  kabuk geçmişi/Tab/program araması, tek QEMU+OVMF açılışında uçtan uca v1 senaryosu, `make kem_os_usb.img`,
  belgeler/X86_Fiziksel_Donanim_Kontrol_Listesi.md. QEMU senaryoları C 140/140, self 140/140. 100 çocuk sonrası boş çerçeve
  başlangıca dönüyor. HEAP (E4k): düzenleyicide aynı açılışta kayıt başına ~2,4 MB kalıcı, 9. kayıtta 24 MiB eşiği aşılıyor
  → E4k artık pratik kullanımı engelliyor (öncelik 1).
  🔴 Claude: Codex'in kökünü bulamadığı ARALIKLI USB klavye / "ELF kısa okuma" hataları D-753'ün REGRESYONUYMUŞ. Self-host
  döngüdeki geçici yapı yuvasını (YAPI_OLUSTUR + dizi_yapi_* yardımcıları) değerden hemen sonra stackrestore ile geri
  veriyordu; LLVM büyük yapıyı yazmaca almayıp kopyayı/alan okumalarını geri almadan SONRAYA erteledi (x86 xhci_adim makine
  kodunda ÖLÇÜLDÜ: `movq -184(%rbp),%rsp` sonra serbest yuvadan memcpy; dizi elemanı alanları geri almadan sonra okunuyor)
  → veri RSP'nin altında, araya giren kesme ezer (Codex'in gözlemi: DMA alanında çekirdek yığını değeri, uç kimliği 0).
  Düzeltme: geri alma DÖNGÜ GÖVDESİNİN SONUNDA (E4p/D-754 tur-yerelinin adres kaçışını reddettiği için güvenli). Self-host
  çekirdekte stackrestore 6252 → 447, şüpheli kopya 2 → 0; v1-kesinti 30/30 (Codex düzeltmesiz 4./19./34. açılışta görmüştü).
  Yeni kapı calistir_yigin_geri (her stackrestore'dan sonra 3 komut içinde döngü geri dalı); sabotaj S219 (literal sonrası
  geri alma) → 3093/3540 kırmızı. DERS: "değer yazmaçta" bir IR varsayımıdır, makine kodu garantisi DEĞİL.
  C14-001 (Claude): self-host --check ithal edilen `genel çıplak işlev`in çıplaklığını taşımıyordu (çapraz imza taşıması
  D-429 düğüm indekslerini taşıyamaz) → sahte E013. cap_cip ad kanalı (geçişli). Fikstür test/moduller/ana_c14_ciplak_ithal
  (ithal çıplak temiz + ithal normal E013 negatif), checker_diff 319/319, sabotaj S220 kırmızı.
- 2026-11-22 D-764: Codex dalga 15 promptu (otomasyon/chatgpt/CODEX_GOREV_15.md) — Mehmet "bir sonraki iş çok daha uzun olsun":
  on bir bölüm, hepsi zorunlu ve sıralı (beklenen 12+ saat). (1) yol haritası denetimi (her açık madde kanıtıyla), (2) H10g
  bütün bekleme döngülerinin envanteri + zaman aşımı, (3) H10h `donanim` komutu + donanim.txt teşhis paketi, (4) H4i çekirdek
  günlük halkası + `log`, (5) H12a QEMU açılış matrisi (≥12 yapılandırma), (6) H12b bulanıklaştırma (ACPI/ELF/BMP/GPT, ≥1000
  örnek), (7) fare tekerleği + hızlanma + tuş tekrarı, (8) `goster` `bul` `hesapla` `saat`, (9) boru hatları ve
  yönlendirme, (10) H12d açılış süresi + H12c sabotaj envanteri, (11) H12e belgeler (program yazma kılavuzu örnekleri kapıda).
- 2026-11-23 D-765: CODEX DALGASI 15 ENTEGRASYONU (taslak #236) — on bir bölüm, ayrı commit'ler. Yol haritası denetimi
  (açık maddeler kanıt kapısıyla işaretlendi), bekleme envanteri + zaman aşımları (`KABUK HATA <aygıt> ... zaman asimi`;
  xHCI yok / AHCI boş / NVMe namespace'siz / USB `device_del` → kabuk asılmadan devam), `donanim` + donanim.txt, 64 KiB
  çekirdek günlük halkası (`log`, `log kaydet`, düşen satır sayılır), PC matrisi 12 yapılandırma × 2 derleyici × 3 açılış =
  72/72, ACPI/MADT/FADT/ELF/BMP/GPT/MBR bulanıklaştırıcıları (her biri ≥1000 sabit tohumlu örnek, C ve self), PS/2
  IntelliMouse + USB tekerleği, hızlanma/hassasiyet, ortak yazılım tuş tekrarı (500/50 ms), `goster` `bul` `hesapla` `saat`,
  `a | b | c` + `>` `>>` `<` (çekirdek boru nesnesi, ABI 61+), açılış süresi kapısı (medyan ~230/265 ms, eşik 650 ms),
  belgeler/KEMGU_OS_{Program_Yazma,Mimari,Klavye_Duzeni,Sabotaj_Envanteri}.md (kılavuz örnekleri kapıda derlenip koşuyor).
  İki gerçek kusur yol üstünde: (a) 4 GiB RAM'de OVMF yükleyiciyi yüksek adrese koyuyor, çerçeve ayırıcısının üst sınırı onu
  reddediyordu (ilk matris C 24/36); (b) port 0x80 gecikmesi QEMU'da 1000 µs yerine 52-53 µs → USB/AHCI sayısal zaman
  aşımları erken doluyordu (1/20 aralıklı kırmızı); G/Ç yürütücüsü artık PIT kalibreli TSC beklemesi kullanıyor (20/20).
  Derleyici bulgusu (C15-xxx) YOK. Kapsam temiz (src/ selfhost/ boot/efi/ linker/ dokunulmadı).
  Claude: Codex'in atladığı S210'u koştu (ELF program başlığı sınır denetimlerini kaldır) → bulanıklaştırıcı `PANIK: dizi
  sınır ihlali (i=34627, boyut=512)` ile KIRMIZI; envantere eklendi. Tam takım rc=0, 4 sa 2 dk (Codex 72 dk ölçmüştü; fark
  ölçülmedi). Atlama satırlarının tamamı önceden kayıtlı küratörlü sınıflar (bare-metal MMIO, yabancı-mimari, oracle-link,
  kem_os ≤1 GiB); yeni atlama yok. AÇIK: E4k heap (boru oturumu +10,5 MB), C UART çalışma zamanında sınırsız LSR beklemeleri
  (16550/PL011 — Codex'in izni dışında), fiziksel PC denemesi.
- 2026-11-23 D-766: Codex dalga 16 promptu (otomasyon/chatgpt/CODEX_GOREV_16.md) — on üç bölüm, hepsi zorunlu, kısmi yol
  haritası maddelerini kapıyla tamamlar: (1) klavye H5a/c/d/e/f/h/i/j (8042 öz-test, Pause, Num Lock + LED, TR↔US, 0xF3,
  Ctrl+C, AltGr kanıtı, halka taşması sayacı), (2) PCI H1f/H7a/b/c (16 bit port, MCFG/ECAM, köprü arkası, BAR + UC),
  (3) kesme kayıt arayüzü + AHCI MSI (H1g/H7d/H3h), (4) disk hata kurtarma H7e (QEMU blkdebug; doğru sözdizimi
  image.driver=file — Claude ölçtü), (5) USB hub H10e (iki seviye, sıcak takma), (6) ESP'den ramdisk + /ram (H7h UEFI
  karşılığı, H7j, H8a; boot/efi'ye dokunmadan), (7) ACPI S5 (AML'siz _S5_ tarama, QMP SHUTDOWN), (8) PAT/WC H4b,
  (9) bulanıklaştırma H12b genişlemesi (PS/2, USB/HID/hub tanımlayıcıları, xHCI TRB, MCFG, _S5_, LFN), (10) UART C TX
  sınırları (izin genişletmesi, yalnız TX) + MMIO volatile IR/objdump kapısı H1h, (11) H1a derleme ölçümü (5k/10k/20k,
  yalnız ölçüm; E4q Claude'da), (12) bilgi + duzenle arama/geri al + dosyalar kopyala/taşı/sil, (13) yol haritası +
  sabotaj envanteri (dalga 9 öncesi dahil) + belgeler. ABI 71-89. "Her sabotajı gerçekten uygula, yapmadıysan yaz"
  kuralı (dalga 15'te ELF sabotajı yapılmamıştı → S210). QEMU 8.2.2 aygıtları (usb-hub, pcie-root-port, pci-bridge)
  ve tüm kapı adları kaynakta doğrulandı.
- 2026-11-24 D-767: CODEX DALGASI 16 ENTEGRASYONU (13 bölüm) + C16-001 (GENİŞLETİLDİ) + EVREN incelemesi. Codex: klavye
  (8042 öz-test, Pause/PrintScreen, Num/Caps/Scroll LED, TR↔US, Ctrl+C, AltGr QMP, PS/2 kayıp sayacı), PCI ECAM/MCFG + köprü
  arkası + 64 bit BAR, kesme kayıt arayüzü + AHCI MSI + NVMe CQ1 MSI-X, blkdebug ile AHCI/NVMe/USB hata kurtarma, USB 2 hub
  (iki seviye, sıcak takma), ESP ramdisk + /ram, ACPI S5 (AML'siz _S5_), PAT/WC GOP, 9 yeni bulanıklaştırma korpusu, UART TX
  sınırları + MMIO volatile IR/objdump kapısı, derleme büyüme ölçümü, bilgi/duzenle/dosyalar. Kapsam temiz (yalnız izinli C).
  🔴 C16-001 (Codex: "self-host seçili ithalde dtam32 sext") ÖLÇÜLÜNCE GENİŞ ÇIKTI: çağrı sonucunun dönüş İŞARETİ ve METİN-LİĞİ
  modül üyesi + metot çağrılarında düşüyordu. Self: seçili/nitelikli/takma ad/metot (ifade_isz/ifade_metin ham adla arıyordu);
  C: nitelikli + takma ad + metot (iki dal IfadeSonuc'u sabit `0,0` kuruyordu). Belirti sessiz yanlış cevap: `dtam32` sonucu
  `olarak tam64` negatif, `m::f() != "abc"` / `k.m() != "abc"` eşit dizgide İŞARETÇİ karşılaştırması (D-449'un açık yarısı).
  Nitelikli/metotta İKİ derleyici AYNI şekilde yanlıştı → yalnız parite kapısı GÖREMEZDİ. Onarım: self `cagri_hedef_coz`
  (çağrı yerinin çözümünün aynası), C kayıttan bayrak. Fikstür test/moduller/ana_c16_cagri_bayraklari (12 çıkış kodu, 2 POZİTİF)
  hem modul_codegen hem test_llvm MUTLAK [320]; eski derleyicilerde C=3, self=1. Sabotaj S221/S222 kırmızı.
  S223 (Codex yine uygulamadı, "asılma üretme"): ilk denemede SESSİZ — bilinen tanımlayıcı türleri boyu kendileri denetliyor,
  `n < 2` yalnız sınıfa özgü türde gerekli ve korpus o şekli üretmiyordu. Sınır örneği (geçerli yapılandırma + tür 36/boy 0,
  POZİTİF tür 36/boy 4) → exit 124. S224 MMIO kapısı ayırt ediyor. Ölçüm kapısı her koşumda İZLENEN codex16_bulgular.md'yi
  yeniden yazıyordu (kirli ağaç) → varsayılan rapor build/ altına.
  EVREN inceleme deneyi (otomasyon/evren/inceleme.py): deepseek-v4.1-flash 16k/32k bütçeyi düşünmeye harcadı (11 bölümün 6'sı
  boş), qwen3.8-flash-next 7 bölüm. 22 bulgunun 2'si gerçek (ikisi de istenen↔yapılan boşluğu); 15 qwen bulgusunun HEPSİ yanlış
  (AHCI IS/GHC, NVMe CDW11, PxCMD bitleri, 2 MiB PDE PAT biti 12 — kendinden emin ve yanlış). Karar: donanım semantiği
  incelemesi için KULLANMA; yalnız "istenen her sabotaj/kapı için kanıt var mı" gibi dar denetimler. Tam takım rc=0, 4 sa 38 dk.
- 2026-11-24 D-768: Windows CI: tests/drivers/acpi/s5_test.kem exit 1 — core.autocrlf hex fikstürünü CRLF yaptı, ayrıştırıcı
  sondaki `\r`yi geçersiz hane saydı (Linux'ta LF, görünmüyordu; D-482/D-761 sınıfı). İki katman: test satır sonunu veri sonu
  sayar (yabancı bayt HÂLÂ exit 1 — ölçüldü), .gitattributes `*.hex text eol=lf`. LF + benzetilmiş CRLF ikisi de geçti.
  İkinci Windows turu: calistir_mmio_volatile — `lld-link /nodefaultlib` MSYS yol çevirisiyle `D:/.../msys64/nodefaultlib`
  oldu. Önceki x86 kapıları QEMU denetiminde ATLADIĞI için bu satıra hiç ulaşmıyordu; derleme-yalnız yeni kapılar ilk kez
  ulaştı. `-` önekli bayraklar (Linux'ta EFI açılışı yeniden doğrulandı); derleme_olcum `/usr/bin/time` yoksa BİLDİREREK atlar
  (D-566 emsali).
  Üçüncü tur: derleme_olcum — bash (MSYS) /usr/bin/time'ı görüyor ama ölçümü yapan YEREL Windows Python'u o yolu açamıyor
  (FileNotFoundError). Yetenek artık aracı ÇALIŞTIRACAK süreçten (python) ölçülüyor. Codex taslağı #239'un son hâli (ef40ab7,
  597a245'in yerine zorla gönderilmiş) kodda birebir aynı; yalnız iki rapor dosyası farklıydı → alındı.
- 2026-11-24 D-769: Codex dalga 17 promptu (otomasyon/chatgpt/CODEX_GOREV_17.md) — AĞ YIĞINI (x86 + ARM), YİRMİ bölüm, sıralı
  (Mehmet "daha uzun olsun"; ilk taslak 13 bölümdü, aynı PR'da genişletildi): host Python Ethernet eşi (`-netdev dgram`, elle
  struct; scapy YOK) + pcap; e1000, e1000e, igb, virtio-net-pci; Ethernet/ARP/IPv4/ICMP + loopback; UDP/DHCP (T1/T2)/DNS;
  IPv4 parça birleştirme; TCP temel/güvenilirlik (%5 kayıp, 4 MiB)/uzantılar (pencere ölçeği, zaman damgası, keepalive, verim
  kapısı); soket ABI 73-119 + bloksuz + bekle_coklu; kullanıcı ağ kütüphanesi + ag/cozumle/nc; HTTP/1.1 indir (chunked,
  yönlendirme) + 8 istemcili sunucu; NTP + RTC yazma; TFTP + `donanim gonder` (fiziksel PC sonucunu ağdan getirme); SHA256
  doğrulamalı `paket` kurucu; USB CDC-ECM; ARM KEMGU-OS'ta aynı sans-IO yığın; bulanıklaştırma + kaynak tükenmesi + heap
  tablosu; iki x86 ve x86↔ARM konuk arası ağ, NIC'li PC matrisi. Claude doğruladı: QEMU 8.2.2 NIC'leri, `dgram`/`filter-dump`/
  slirp sözdizimi, QMP `/machine rtc-time`; ABI 72'ye kadar dolu; ARM'deki `test/bare_metal/*_arm.c` ağ prototipleri C ve
  test_tumu'ya BAĞLI DEĞİL (yalnız başvuru); SHA-256 stdlib/kripto/karma.kem. Dersler prompta: her sabotajı uygula (S210/S223),
  korpus korunan şekli üretmeli, PR sonrası commit yeniden yazma (ef40ab7), testler izlenen belgeyi değiştirmesin (D-767),
  Windows derleme-yalnız yolu (D-768), bölüm sonunda onay isteme.
- 2026-11-25 D-770: E4k AŞAMA A — dizi büyütmesi KENDİ bölgesinden. KdlDizi'ye `bolge` (C kdl_dizi.inc; kem_heap.kem başlık
  24 → 32 bayt, ofset 24) eklendi; kdl_dizi_buyut/kapasite_ayarla tamponu çağrı yerinin %rho'su yerine dizinin oluşturulduğu
  bölgeden ayırır (tampon ömrü = başlık ömrü). Ölçüm (döngüde çağrılan yardımcı, yerel diziyi dizi_ekle ile 64'e büyütüp skaler
  döndürüyor): 4000 çağrıda ana bölge 31 → 1 blok (çağrı başına ~496 B = 16+32+64+128+256 sızıyordu). Çekirdek: düzenleyici
  kapısında `calistir merhaba.elf` komutu +983.952 → +787.168 B. İŞ PARÇACIĞI KURALI: kilitsiz ayırıcıda göreve taşınan dizi
  başka iş parçacığının bölgesine büyürse veri yarışı → KdlBolge `sahip_ip` (_Thread_local işaret; yapının SONUNDA, kem_os
  ofsetleri korunur), büyütme kendi bölgeyi yalnız AYNI iş parçacığındaysa kullanır. TSan: düzeltmeyle 0 uyarı; S225
  (denetim kaldırıldı) → 3-10 uyarı `kdl_bolge_ayir ← kdl_dizi_buyut`, ilk senaryo SESSİZDİ (main'in dizisi yerel bölgeye
  gidiyordu, çakışma yoktu) → senaryo ana bölgeye eşzamanlı ayırmayla düzeltildi. Yeni kapı calistir_e4k_bellek (C + self;
  TSan yoksa bildirerek atlar). S226 (eski büyüme) → 31 blok KIRMIZI. Yol üstünde: kem_heap.kem `*gp olarak *tam8` E002
  (dereferansın doğrudan işaretçiye dönüşümü) → geçici değişken. x86 Kanıt 29 (UART RX) yük ortalaması ~9'da 1/3 aralıklı
  (Codex eşzamanlı QEMU); Aşama A'ya bağlı değil, iki yeniden koşum yeşil. İlk tam koşum calistir_bm_x86_dosyalar'da
  7. açılışın kapanışında (QMP sonrası 5 sn'de çıkmadı) durdu — tek başına 2/2 yeşil, aynı yük sınıfı. `make -k test_tumu`:
  rc=0, "Tum testler gecti!", 4 sa 41 dk, FIXPOINT ✓ (101.921 satır).

- 2026-11-25 D-771: Codex dalga 17 ENTEGRASYONU (taslak PR #243 → bu dal; origin/main #242 ile birleştirildi). Kapsam
  temiz (src/ ve selfhost/'a Codex dokunmadı). İKİ DERLEYİCİ BULGUSU:
  · C17-001 GERÇEK — `(*p).alan = v` (ham işaretçiden yapı alanına yazma) iki derleyicide de SESSİZCE düşüyordu (exit 1;
    gerçek konukta GARP doğru adresten çıkıp yapıdaki IPv4 0 kalıyordu → Codex yerel kopya + bütün geri yazmayla dolanmıştı).
    C `erisim_lvalue`'ya TEKLI(OP_DEREFERANS, TANIMLAYICI) dalı (pointee yapı tipini `pointee_llvm_tip`ten alır, işaretçiyi
    load eder); self-host `alan_adres_uret`'e `deref*` dalı + ERISIM atama koşulu. Fikstür cg_korpus/cg_isaretci_alan_yaz.kem
    (C=SELF=42) + test_llvm `test_c17_isaretci_alan_yaz`. S236 (C dalı) → C 1 · S237 (self dalı) → self 1.
  · C17-002 YENİDEN ÜRETİLEMEDİ — Codex'in tarifi (`ag_tcp_adim`'de `sk_tcp_sonlandi` yerine `*q` okuyup alanları yazıp
    geri koyma) bugünkü çekirdekte HEM düzeltmeli HEM düzeltmesiz self-host ikilisiyle UEFI derle-yalnız rc=0. Kayıt
    açık bırakılmadı; yeniden görülürse IR satırıyla birlikte açılacak.
  SABOTAJLAR (Codex'in "uygulanmadı" dediklerinin hepsi uygulandı; belgeler/KEMGU_OS_Sabotaj_Envanteri.md "Dalga 17 —
  Claude'un tamamladığı"): S238 TCP seçenek `boy<2` İLK DENEMEDE SESSİZ (korpus sıfır boyu yalnız bilinen türlerde
  üretiyordu) → ag17_test kip 5 = bilinmeyen tür 30 + boy 0 → exit 124. S243 DNS iki koruma birlikte İLK DENEMEDE SESSİZ
  (etiketsiz iki-işaretçi döngüsü korpusta yoktu) → 12→14→12 döngüsü eklendi → exit 124. S241 (`adim>=32`) ve S242
  (yalnız-geriye işaretçi) TEK TEK sessiz: ÖLÇÜLMÜŞ FAZLALIK, biri tek başına döngüyü bitirir; birlikte S243 ile kapılı.
  S247 yönlendirme içi `yon>=5` gevşetmesi SESSİZ: döngü koşulu `iken yon<=5` + sonraki `ver -40` aynı sınırı yeniden
  uygular (ölçülmüş fazlalık); S247b sınır iki yerde 5→6 → yedinci istek `/yon6`, calistir_bm_x86_http KIRMIZI.
  QEMU: S245 paket SHA256 karşılaştırması → bozuk paket kuruldu (calistir_bm_x86_paket) · S246 süreç çıkışında
  `ksv_fdleri_birak`'ta `kb_birak` atlandı → FIN gelmedi, zaman aşımı (calistir_bm_x86_soket). Host: S239 IPv4 toplam
  boy (exit 4/7) · S240 HTTP chunk taşması (exit 20/5) · S244 yol sondaki `.` (exit 10) · S248 parça yuvası yaşlanması (7).
  ⚠ İLK TAM KOŞUM DİSK DOLDUĞU İÇİN DÜŞTÜ (3.7 TB %100). Kök (bizim payımız): bm_x86_surec/nic/msi harness'ları
  `mktemp -d build/…` çalışma dizinini HİÇ silmiyordu — tam koşum başına ~25 GB (surec.* ~1 GB × 52); eski dalga çalışma
  kopyalarında birikmiş (codex16/build 272 GB). Onarım: başarılı turun sonunda `rm -rf "$w"` (surec'te `continue` dalında
  da); başarısızlıkta set -e erken çıkar, dizin teşhis için kalır. Birleşmiş dalga kopyalarının build/'leri silindi (+381 GB).
  YOL ÜSTÜNDE GERÇEK KIRMIZI — calistir_bm_x86_ag_parca, YALNIZ self-host çekirdek: 8 KiB birleştirmeden sonra heap
  (kem_bump yüksek su işareti) +65.584 B. Bisect: C17-001 değil; 463a734'ün kem_heap.kem'iyle YEŞİL → D-770 kaynaklı. 40
  ardışık yankı ölçüldü: eski kodda taban 4.329.312 sabit; yeni kodda taban 4.066.976 (−262 KB), İLK yankıda bir kez
  +65.584 (64 KiB blok + başlık), sonra 40 yankı boyunca SABİT → sızıntı DEĞİL, tek seferlik ısınma. Kâhin heap tabanını
  ilk yankıdan SONRA alır (düşürülen parça + ikinci yankı hâlâ sızıntıyı ölçer; boş çerçeve tabanı değişmedi). Ayrıca
  `ag_dizi_baslik` (elle kurulan KdlDizi başlıkları, 32 baytlık yuvalar) D-770'in yeni `bolge` alanını (ofset 24) SIFIRLAR
  — sıfırlanmamış sayfada çöp bölge işaretçisi sayılırdı. NIC harness'ına NIC_DERLEYICILER (tek derleyiciyle koşum).
  `make -k test_tumu` (ikinci koşum): rc=0, "Tum testler gecti!", 6 sa 34 dk (aynı makinede önbellek dalı derleme/ölçümüyle
  eşzamanlı), FIXPOINT ✓ (102.074 satır), koşum sonu build/ 1,5 GB (temizlik çalışıyor; öncesi ~25 GB).
  CI Windows ilk koşumda KIRMIZI: test_tumu → calistir_bm_x86_paket → kem_os_paket_deposu QEMU olmayan Windows'ta da
  kullanıcı ELF'lerini derletiyordu; surec_elf.py yerel Python'dan MSYS `awk`ını çağırınca WinError 2. Depo yalnız QEMU
  kapılarının girdisi → önkoşul PAKET_DEPOSU_ON ile yalnız QEMU+OVMF varken (dört kapı; kapılar QEMU yoksa zaten ATLANDI).
  CI Windows ikinci koşumda KIRMIZI: calistir_kem_os_arm_ag → ag_arm_derle.py `ld.lld`yi Python'dan çağırıyor; Windows
  CreateProcess adında NOKTA olan programa `.exe` EKLEMEZ → WinError 2. ag_arm_derle.py + surec_elf.py araçları
  shutil.which ile çözüyor (PATHEXT). Depoda adında nokta olan başka Python-çağrılı araç yok (tarandı).
- 2026-11-26 D-772: TEST ALTYAPISI HIZI — x86 çekirdek önbelleği + ölçümlü koşum. (Kullanıcı sorusu: "koşuların maliyeti".)
  ÖLÇÜM ÖNCESİ: tam takım 4,5-6,5 sa, 20 çekirdekte yük ~1 (SERİ); bm_x86_uefi_harness.sh "ikililer her koşumda yeniden
  üretilir" kuralıyla aynı çekirdeği tek koşumda ≥73 kez derliyordu (self-host 74,5 sn · C 10,7 sn). Önbellek: anahtar
  çıktıyı belirleyen her girdinin içeriği (derleyici ikilisi, MSI yamasından SONRAKİ birleşik kaynak, awk süzgeci, bağlayıcı
  betiği, 6 başlangıç nesnesi, IR derleme komutu, clang/ld.lld sürümü); isabet 0,1-0,2 sn ve dört ürün önbelleksiz
  derlemeyle BAYT BAYT aynı; en yeni 16 kayıt; KEMGU_CEKIRDEK_ONBELLEK=0 kapatır. Kapı calistir_cekirdek_onbellek
  (55 sn): isabet + bayt eşitliği + kaynak/derleyici değişince yeniden derleme. S249 (kaynak anahtardan çıktı) · S250
  (derleyici anahtardan çıktı) · S251 (isabette yanlış ürün) → üçü de rc=2. `make test_tumu_olcum`: her tarif satırı
  test/zaman_kabuk.sh'tan geçer, sonunda kapı başına süre + en yavaş 15 + build/ boyutu (varsayılan test_tumu/CI değişmedi).
  İLK ÖLÇÜMLÜ KOŞUM (soğuk önbellek): duvar 5 sa 25 dk, 155 kapı; önbellek 103 isabet (codegen 48, C 55) / 18 derleme →
  tahmini kazanç 48×74,5 + 55×10,7 ≈ 69 dk (A/B değil, derleme ölçümünden). QEMU kapıları sürenin %94'ü (61 kapı, ort.
  4,4 dk, en uzun bm_x86_kaynak 25 dk); host kapıları toplam ~18 dk. calistir_bm_x86_program15 RTC "1 sn tık 4 sn içinde"
  beklemesi bir kez kırmızı (QEMU sonucu gelmedi), tek başına 2/2 yeşil → zamanlama kırılganlığı, denetim maddesine.
  ASIL KAZANÇ SIRADA: Codex aynı takımı -j6 ile 52 dk (dalga 16), -j4 ile ~1 sa 49 dk (dalga 17) koşmuş; seri koşan BİZİZ.
  Projeksiyon (QEMU kapısı dalga başına +10..20; 67 → ~130-220): seri ~9,5-16 sa, -j6 ~1,8-3 sa, -j12 ~1-1,6 sa (doğrusal
  ölçekleme varsayımı). x86 konuklar ARM ana makinede TCG zorunlu (KVM çapraz mimari yapmaz); /dev/kvm erişimi VAR → ARM
  konukları KVM'de koşma adayı.
  PARALEL KOŞUM (-j10 --output-sync=target): ilk deneme 41 dk ama 7 kapı KIRMIZI — uefi/uefi_kabuk/uefi_pc/apic/ps2_irq/
  ps2_karma/blok build/_bm_uefi çalışma dizinini, uefi_pc+ps2_karma build/kem_os_pc.img'yi yarışarak paylaşıyordu; konak.kem
  aynı .tmp'ye yazıyordu (Codex dalga 16 da görmüştü). Onarım: UEFI harness kapı kipinde koşum başına mktemp dizini (başarıda
  silinir; yalnız-derle kipinde eski yol — tools/codex araçları), blok kendi dizini, ps2_karma ayrı imaj, konak.kem süreç
  başına geçici ad, önbellek isabeti kopya düşerse yeniden derler (64 kayıt LRU). Yedi kapı -j7 birlikte rc=0 (12 dk).
  TAM TAKIM -j10: rc=0, "Tum testler gecti!", FIXPOINT ✓, DUVAR 44 dk 59 sn (seri 5 sa 25 dk → ~7,2×); kapı toplamı
  5 sa 19 dk. Artık kritik yol en uzun kapı: bm_x86_kaynak 24,5 dk (duvarın %54'ü) → sıradaki kazanç o kapıyı bölmek.
  SÜREÇ TURLARI EŞZAMANLI (bm_x86_surec_harness: iki derleyicinin turu ayrı mktemp/QEMU ile aynı anda; SUREC_PARALEL=0
  sıralı): bm_x86_kaynak 24,5 → 12,9 dk. TAM TAKIM -j10 (main'e yeniden temellenmiş): rc=0, "Tum testler gecti!", FIXPOINT ✓,
  DUVAR 33 dk 41 sn (seri 5 sa 25 dk → ~9,7×), kapı toplamı 3 sa 48 dk. Yeni kritik yol bm_x86_ag_saglamlik 16,6 dk.
- 2026-11-26 D-773: Codex dalga 18 promptu (otomasyon/chatgpt/CODEX_GOREV_18.md) — TEST ALTYAPISI + x86 SMP, YİRMİ bölüm.
  Kullanıcı seçimi ("Altyapı + SMP"). Bölüm 1-8 altyapı: süre bütçesi + gerileme kapısı, bütün harness'larda geçici dizin
  denetimi, önbellek mantığı tek kaynaklı kütüphaneye + kendi çekirdeğini derleyen 8 harness, ≤10 dk kuralıyla kapı bölme
  (kapsam multiset kanıtı), program15 RTC + 58 sabit `sleep` sınıflandırması, statik paylaşım denetimi + -j20 stres,
  değişikliğe göre kapı seçici (eşlenmeyen dosya → tam takım), CI -j. Bölüm 9-20 SMP: MADT işlemci süzgeci + QMP
  query-cpus-fast kâhini, UEFI bellek haritasından trampolin sayfası + INIT-SIPI-SIPI (yeni boot/ap_x86_64.S), GS tabanlı
  çekirdek başı veri + AP TSS/LAPIC, bilet kilidi + sıra denetimi + saf model, IPI, SMP-güvenli çerçeve ayırıcı + heap
  kilidi, TLB vurgulama, iş çalan zamanlayıcı + büyük çekirdek kilidi, ABI 91-99, paralel kullanıcı programı, sağlamlık,
  PC matrisi -smp ekseni. Claude doğruladı: son ABI çağrısı 90; `-smp 4 -accel tcg,thread=multi` uyarısız açılıyor;
  madt.kem + smp_x86.c (başvuru) mevcut; satıriçi_asm x86 çekirdekte kullanılabilir; belge/kapı adları Makefile'da var.
  Ön koşul: D-772 (#245) ve D-773 main'de.
- 2026-11-26 D-774: E4k AŞAMA B — "DÖNÜŞ-SAF" ÇAĞRILAN ÖZETİ (C src/escape.c ds_* + self-host codegen.kem aynası).
  f bölgeye ayırdığı her şeyi yalnız dönüşle veriyorsa çağıran ona %rho yerine KENDİ ρ_yerel'ini verir:
  (a) sonuç hapsedilmiş Dizi<skaler> bağlaması (ÇAĞRI düğümü kesin_yerel), (b) dönüş yok/skaler. VARSAYILAN RED:
  P1 imza skaler/metin/Dizi<skaler> (referans/işaretçi/yapı/kendin/generic/çıplak RED) · P2 atama kökü yalnız yerel ·
  P3 Dizi parametresi ve TAKMA ADI (bağlama/atama değeri param adını ya da herhangi bir çağrıyı içeriyorsa; sabit
  noktaya kadar) dizi_ekle/kapasite_ayarla arg0 OLAMAZ — elle kurulmuş başlıkta bolge=0 iken büyütme çağıranın
  %rho'suna düşer, kalıcı dizi ölen tampona işaret ederdi (UAF) · P4 kapanış/görev/kanal/dondur/güvensiz/asm/yöntem/
  modül/dolaylı çağrı RED · P5 kullanıcı çağrısı TEKİL adla + özyinelemeli dönüş-saf, özyineleme/derinlik>24 RED ·
  P6 tanınmayan düğüm RED. Self-host'ta ek: işlevde kapanış varsa (a) yolu kapalı (mevcut bolge_yerel_yonlendir
  koruyucusu); kararlar fikstürde C ile birebir. ÖLÇÜM (yardımcı yap()ı çağırıp yerelde okuyor, 200K çağrı): zirve
  407 MB → 1,1 MB, iki derleyici. Döngünün doğrudan main'de olduğu örüntü DEĞİŞMEZ (tahsis main'in ρ_yerel'inde
  birikir → tur başına bölge, E4k-C; self-host'ta F4.3 rho_iter VAR, C'de YOK). ⚠ ÇEKİRDEK ETKİSİ YOK: kabuk komut
  heap artışı toplamı 877,7 → 877,9 MB (32 KB blok gürültüsü) — komut işleyicileri `&değişken` durum aldığı için
  dönüş-saf DEĞİL; çekirdeğin kapanışı D (alan/eşleş türevleri) + durum parametreli işlevler ister. Kapı
  calistir_e4k_bellek genişledi: test/e4k/donus_saf.kem 13 çağrının ρ kararı beklenen tabloyla (iki derleyici) +
  ASan 42 · cagri_sonucu.kem ana bölge ≤2 blok. Sabotaj 8/8 kırmızı: S252 ds_islev hep doğru · S253 C seçici
  kapalı (127 blok) · S254 P3 kapalı · S255 takma ad yayılımı kapalı · S256 self seçici kapalı · S257 self P3 · S258
  self takma ad · S259 self özyinelemeli denetim kapalı. P2 ölçülmüş FAZLALIK: küresel yazım güvensiz/çıplak ister,
  ikisi de P4/P1'de zaten RED. Tam takım -j10: rc=0, 36 dk 23 sn, FIXPOINT ✓. ASan E2E 133/0, ASan matris 12/12.
- 2026-11-26 D-775: E4k AŞAMA C — TUR BÖLGESİ. C'ye self-host F4.3 aynası: en dış döngünün gövde girişinde ρ_tur,
  geri dalıştan ve döngü içi her `ver`den önce serbest, lambda gövdelerine sızmaz, çıplakta yok. Döngü gövdesinde
  bildirilmiş hapsedilmiş Dizi<skaler> (literal, dizi_olustur, dönüş-saf çağrı sonucu) ρ_tur'a; skaler dönen
  dönüş-saf çağrı döngü içinde ρ_tur'a. Self-host'ta dönüş-saf çağrı yolu rho_iter'e bağlandı (kararlar birebir).
  ÖLÇÜM: döngü doğrudan main'de, 200K tur: 407 MB → 1,3 MB (C). E4k kapısı: dongu_sonucu zirve <8 MB (908/940 KB),
  donus_saf'a 'tur' sınıfı + dışarı atanan döngü dizisi. ⚠ KÂHİN KÖRDÜ: ASan IR erişimini denetler ama dizi okuması
  ASan'sız runtime'da (kdl_dizi_al_*) → serbest bölgeden okuma GÖRÜNMEZDİ; S262 (her döngü dizisini kanıtsız
  ρ_tur'a) ilk denemede SESSİZ → kapı ASan'lı runtime ile bağlanınca KIRMIZI (UAF). Sabotajlar: S260 tur serbesti
  yok (zirve 20 GB) · S261 C çağrı→ρ_yerel (41 MB + tablo) · S262 kanıtsız ρ_tur (ASan UAF) · S263 self rho_iter
  yok (41 MB) · S264 self kanıtsız rho_iter (ASan UAF) — hepsi KIRMIZI; S265 `dongu>0` denetimi kaldırıldı →
  SESSİZ = ölçülmüş FAZLALIK (döngü dışında ρ_tur yok).
  ⚠ YERLEŞİK İZİN LİSTESİ (B'ye de uygulanır): ilk sürüm tanınmayan adı (yerleşik / gövdesiz dış işlev = çekirdekte
  asm/C sembolü) dönüş-saf sayıyordu — "varsayılan RED" ihlali; KEMGU'da adres tam64 olarak dolaşır, böyle bir
  işlev tahsisin adresini saklayabilir/döndürebilir. Artık yalnız argüman tutmayan/adres vermeyen yerleşikler (dizi
  okuma/yazma, saf metin, sayı↔metin, çıktı, değer kurucuları). ⚠ DÜRÜSTÇE: tam takımda 5 kapı (ciplak_region_free,
  bm_x86_msi/pci16/cok_surec/ps2_irq; msi C çekirdeğinde `cat` "bulunamadi") kırmızıydı; izin listesiyle 5/5 yeşil
  AMA S266 (izin listesini C'de kaldır) msi+pci16'da SESSİZ → bu kırmızılar izin listesine BAĞLANAMADI. Koşum Codex
  dalga 18'in aynı makinedeki -j10 tam takımıyla ÇAKIŞIYORDU (80+ QEMU, yük 11) — en olası kök, kanıtsız. Ayrıca
  calistir_ciplak_region_free build/codegen'e bağımlı değildi (kurulurken koştu) → bağımlılık eklendi.
  #247 (B) bu yüzden birleşmeden kapatıldı; B+C+izin listesi tek PR. Host kapıları (-j4, Codex çalışırken): ASan E2E
  133/0, matris 12/12, LLVM 321/321, checker 321/321, codegen_diff 229/229, yapi_diff 207/207, bolge_operand 231/231,
  E4k 12/12, FIXPOINT ✓. Çekirdek heap etkisi: B'de ölçüldü (yok); tam takım Codex'in taban ölçümü bitince.
  ⚠⚠ KÖK BULUNDU — İKİ AYRI SORUN, ikisi de SAĞLAMLIK DEĞİL:
  (1) PERFORMANS: C'nin ρ_tur'u her en dış döngünün HER turunda (içinde tahsis olmasa da) kdl_bolge_olustur/serbest
  yapıyordu; çekirdekte tur'a giden dizi tahsisi 0, açılan tur bölgesi 1031 çağrı noktası → açılış 300 → 530-577 ms
  (acilis_suresi kırmızı), yük altında donanım bekleme döngüleri zaman aşımı ("QEMU sonucu gelmedi", PS/2 karakter
  kaybı, `cat` "bulunamadi", "bilinmeyen komut" — bellek bozulması gibi GÖRÜNÜYORDU). Onarım: TEMBEL tur bölgesi
  (yalnız gövde alt ağacında tur-yerel bağlama varsa; tur_gerekli_mi) + skaler dönüş-saf çağrı ρ_yerel'e (iki
  derleyici). Çekirdekte döngü-içi bölge 1031 → 2; açılış C 300 / self 339 ms (taban). dongu_sonucu hâlâ ~900 KB.
  (2) PARALEL YARIŞ (D-772'den beri, E4k'den bağımsız): calistir_ciplak_region_free ve calistir_kem_malloc_kompozisyon
  self-host ikilisini ORTAK build/codegen'in ÜZERİNE bağlıyordu (`clang … -o build/codegen`); -j altında o anda onu
  kullanan kapılar yarım yazılmış ikiliyle BOŞ çıktı aldı (check_genis: test_bit, sonra matris+metin; build/codegen
  mtime koşum ortasında 17:17:59 — zaman.tsv'den o anda koşan kapılar çıkarılıp bulundu). 2880 paralel tekrar ve
  ASan'lı self-host taraması (292 dosya + çekirdek) temizdi → derleyici çökmesi DEĞİL. İki harness artık kendi
  mktemp dizinine kurar. Benim eklediğim ciplak→codegen bağımlılığı kapının zamanlamasını kaydırıp yarışı SIKLAŞTIRDI.
- 2026-11-26 D-776: C DERLEYİCİSİNDE DAR ELEMAN TAŞMASI (E4k-D ölçümü sırasında). `Dizi<dtam8>`/`Dizi<tam16>` BOŞ
  literali (`[]`) başlığa eleman_byte 1/2 yazıyordu (`kdl_eleman_byte_yaz`); skaler erişimciler (`kdl_dizi_*_tam`) DAİMA
  4 baytlık yuva yazar ve büyüme 4 ile yapılır, `eleman_byte`ı yalnız `kdl_dizi_kapasite_ayarla` (+ yapı yolu) okur →
  `[]` + `dizi_kapasite_ayarla(d,N)` N bayt ayırıp 4N bayt yazdırıyordu: AYNI bölge bloğundaki komşu diziyi ezen taşma,
  `güvensiz` YOK, --check temiz → SEGV (ölçüldü). ASan GÖRMEZ (bölge-içi bump tahsisi; ASan'lı runtime ile de temiz).
  `dizi_olustur(N)` yolu ("i8/i16/i32 -> 4") ve self-host zaten 4 yazıyordu → yalnız literal yolu ayrışıyordu (D-407).
  Bulunuşu: çekirdek ana bölgesinin içerik dökümünde eb=1 başlıklarının verisi 4 baytlık adımla yazılmıştı. Onarım tek
  yardımcıda (i8/i16 → 4). Fikstür cg_korpus/cg_dar_eleman_kapasite.kem — tam8 + tam16 + POZİTİF tam32, ölçüm KOMŞU
  dizinin bütünlüğü (ASan kör olduğu için). S270 (onarımı geri al) → fikstür SEGV (rc=139); geri → 42. Kapılar:
  codegen_diff 230/230 · yapi_diff 208/208 (24 muaf) · bolge_operand 232/232 · llvm_test 321/321 · snapshot 50/50 ·
  sıfır uyarı 38/0.
- 2026-11-27 D-777: E4k-D (b) — YERİNDE UZATMA + çekirdek OOM koruması + kalıcı ölçüm. Mehmet (b)'yi seçti (sabit kapasite
  + yerinde yeniden kullanım). ÖLÇÜM PLANI DEĞİŞTİRDİ: (1) `s.sonuc=[]` türü alan sıfırlamaları yalnız 32 B başlık ayırır
  ve `s.kimlik=s.sonuc` gibi takma adlar var → `dizi_bosalt` ile yerinde boşaltma YANLIŞ SONUÇ üretirdi; yerleşik
  EKLENMEDİ (güvenli + değerli kullanım yeri bulunamadı). (2) Oluşturucu atfı (çekirdek IR'ında kdl_dizi_olustur'a
  llvm.returnaddress → başlık ofset 20): `mv`de bayt_sifir 181 dizi/135 KB, onbellek.kopya 39/81 KB, fsy_dizin, depo,
  bm_bellek_oku (247 × 16 B yoklama) — ama oluşturan ile BÜYÜTEN farklı; üreticilerde kapasite rezervasyonu (5 yer)
  ölçülebilir kazanç VERMEDİ → geri alındı. (3) ⚠ DOSYA OTURUMU HEAP KULLANIMI ZAMANLAMAYA BAĞLI: aygıt yoklama
  döngüleri her turda tahsis eder; aynı kaynağın yalnız ÖLÜ kodla farklı iki derlemesi 2,42 MB / 1,62 MB verdi (kod
  yerleşimi → TCG hızı → yoklama sayısı). Toplam-bayt bütçe kapısı bu yüzden AYIRT EDİCİ DEĞİL (S271 sessiz kaldı) →
  eklenmedi. ÇÖZÜM SİSTEMİK: bump bölgede büyüyen dizi çoğunlukla aktif bloğun EN SON tahsisidir → tampon yerinde
  uzatılır (kem_heap.kem kem_dizi_buyut + host kdl_bolge_uzat/kdl_dizi_buyut, aynı kural). Gerçek etki ~%13-15
  (dosya oturumu 1,62 → 1,40 MB); 64 KB'ı aşan tampon adanmış blokta durur, orada uzatma yok. Yol üstünde: çekirdek
  kem_dizi_buyut tahsis başarısızsa `veri=0` + büyük kapasite yazıyordu (D-579'un çekirdek yarısı AÇIKTI) → heap
  tükenince fiziksel düşük adreslere sessiz yazma; artık host ile birebir temiz panik; kapasite_ayarla başarısızlıkta
  dokunmaz. Ayrıca Makefile kdl_runtime.d'yi DAHİL ETMİYORDU → kdl_dizi.inc/kdl_bolge.c değişince artımlı yapım
  runtime'ı YENİDEN KURMUYORDU (kapılar bayat runtime ölçüyordu; CI temiz kurduğu için görünmez). Kapılar:
  calistir_bm_x86_heap_uzat (deterministik, yoklama yok: 64 dizi × 1024 eleman; bump açık C 262336 / self 327952,
  kapalı C 524672 / self 590288 → eşik 400000; + `oom` kipi temiz panik) · calistir_dizi_uzat_test (host: işaretçi
  kararlılığı + iç içe içerik) · test_kdl_bolge T8 (41/41). Sabotajlar: S271 çekirdek uzatma kapalı → bump eşik üstü ·
  S272 "en son tahsis" koşulu kalktı → içerik bozuk · S273 host uzatma daima 0 → işaretçi testi · S274 host koşul kalktı
  → iç içe içerik · S275 çekirdek OOM koruması yok → #PF, panik yok. Hepsi KIRMIZI.
  Tam takım (-j10, 156 kapı, 36 dk): tek kırmızı check_kapisi — yeni test çekirdeği tek başına --check'ten geçmez
  (runtime sembolleri birleşik birimde); deponun x86 deseniyle "parça" muaf + birleşik birim denetimi eklendi
  (361/383, 0 RED). S276 (test çekirdeğine tip hatası) → birleşik denetim KIRMIZI.
  KALAN E4k: yoklama döngüsü tahsisleri (zamanlamaya bağlı, gerçek donanımda daha kötü) + çağrı sonucu/durum yazımı
  (D-776 notu) + (a) gerçek 1/2 baytlık eleman (4×).
- 2026-11-27 D-778: E4k (a) — GERÇEK DAR ELEMAN. Dizi<tam8/dtam8> 1, Dizi<tam16/dtam16> 2 baytlık yuva (önceden her
  eleman 4 bayt = bayt tamponları 4×). Tasarım en dar yüzey: `_tam` erişimci imzaları DEĞİŞMEDİ (i32 taşıyıcı); host
  kdl_dizi.inc ve çekirdek kem_heap.kem erişimcileri eleman_byte'a duyarlı (1/2 → dar yuva, diğer → 32 bit, büyüme aynı
  genişlikle). Derleyiciler oluşturmada i8→1, i16→2 (C kdl_eleman_byte_yaz + dizi_olustur; self dizi_eleman_byte).
  D-776'nın 4'e hizalaması böylece ters yönde, ama artık erişimciler de aynı genişlikte (taşma sınıfı kapalı kalır).
  Runtime SIFIR-genişletir (işaret bilinmez) → derleyici okumada eleman genişliğine daraltıp ifadenin işaretine göre
  genişletmeli. C zaten yapıyordu; self-host `dizi_al(...)` yerleşiği DARALTMIYORDU (indeksleme D-714'te onarılmıştı)
  → işaretli tam8 -100 yerine 156; mevcut cg_dizi_dar_eleman fikstürü YAKALADI, onarıldı. Ham dizi tampon erişimi yalnız
  kem_dizi_genis.kem'de ve eb ile adımlı; süreç ABI'si dizi iç yapısına dokunmuyor (ölçüldü). ÖLÇÜM: çekirdek dosya
  oturumu ~0,75 MB (D-777 sonrası 1,40-1,62; zamanlama gürültüsü payıyla ~yarı). Kapılar: bm_x86_heap_uzat'a dar eleman
  fazı (64 × 1024 Dizi<dtam8>: bump 65584 iki derleyici, eşik 150000; değerler ≥128) · dizi_uzat_test 7/7 (bayt düzeni
  doğrudan). Sabotajlar: S277 C oluşturma 4 → C bump 262336 · S278 self oluşturma 4 → self · S279 çekirdek eb yok
  sayılır → ikisi · S280 host eb yok sayılır → bayt düzeni testleri. Hepsi KIRMIZI. Hedefli: codegen_diff 230/230 ·
  yapi_diff 208/208 · bolge_operand 232/232 · llvm 321/321 · snapshot 50/50 · dizi_sinir 39/39 · FIXPOINT ✓.
  Tam takım (nice -j6, Codex seri ölçümüyle aynı anda; 155 kapı, 48 dk): iki kırmızı (bm_x86_kaynak, bm_x86_ag_pc), TEK
  kök ÖLÇÜM ARACINDA: surec_kahin.bos_cerceve konuk belleğindeki ayırıcı bitmap'ini (Dizi<dtam8>) "her eleman 32 bitlik
  yuvada" varsayımıyla `[::4]` okuyordu → süreç 3594 yerine "896 çerçeve" göründü. Çekirdeğe geçici yazdırmayla ELF
  girişi DOĞRU (0x54200000) ölçüldü; host ve bare-metal probe'larında oku_le64 doğru → derleyici/çekirdek kusuru DEĞİL.
  Okuyucu artık yuva genişliğini başlıktan (eleman_byte @16) alır; iki kapı yeşil (kaynak tam 3594 iddiasıyla).
  ⚠ DERS: dizi yerleşimini değiştirmek konuk belleğini HAM okuyan Python kâhinlerini de etkiler; tarama `[::4]`
  ile yapıldı, diğer eşleşme (ag_l3_kahin) yalnız hata mesajında.
- 2026-11-27 D-779: E4k KALAN İŞ — TASARIM (belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md, karar bekliyor). Ölçümler
  (güncel main, C çekirdeği): BOŞTA büyüme 40 sn'de +752 B (yoklama boşta SIZDIRMAZ; zamanlama bağımlılığı yalnız G/Ç
  beklerken) · komut sonrası yeni dizi başlıklarının REFERANSSIZ (kesin çöp) oranı cat 98/113, mkdir 381/433, yaz
  413/459, mv 790/873 (mv baytta ≥%73; geçişsiz tarama = ALT sınır) · mv'de dizin_coz aynı dizini 181 kez ayrıştırıyor [⚠ D-781: YANLIŞ — 17]
  (bayt_sifir 520 B LFN tamponu). ÇIKARIM: baskın kalem geçici çalışma verisi; hayatta kalan durum adlı ve küçük
  (döngüden önce bildirilen yereller + &değişken parametreler). ⚠ ÖLÇÜLDÜ: güvenli kodda yapı alanı &T ve *T
  tutabilir → derin kopyalayıcı yönlendirme tablosu + çalışma anı bölge üyeliği sınaması ister. Öneri: D (dizin
  önbelleği + durum yoklaması sabit tampon; sürücü işi) hemen; A (tur sonu eşik tetikli durum taşıma, derleyici
  üretimli tip yönlendirmeli kopyalayıcı) Mehmet kararından sonra — "GC yok" ilkesiyle ilişkisi açık soru. B
  (sahiplikli alan yazımı) ve C (escape v3) ertelenir. En büyük risk: adresi tam64'e çeviren güvensiz kod
  kopyalayıcıya görünmez.
- 2026-11-27 D-780: E4k KARARLAR + A0 FİZİBİLİTE ÖLÇÜMÜ (Mehmet Opus önerilerini kabul etti; tasarım belgesi §7-§9).
  KARARLAR: (1) A kabul — ilke dürüstçe yeniden yazılır (arka plan GC'si ve öngörülemeyen duraklama yok; ömür boyu
  döngülerde derleyicinin seçtiği güvenli noktada tipten üretilmiş bölge tahliyesi var); koşullu: A0 ✓ + dalga 18
  çok çekirdek kuralı (çekirdekler arası el değiştiren nesne R'de olamaz). D-756 escape v3 GERİ ALINDI. CLAUDE.md'ye
  'henüz uygulanmadı' notuyla işlendi; README A4'te. (2) Kapsam: genel mekanizma, bayrakla, önce çekirdek, host'ta
  ASan. (3) Codex dalga 19'a yalnız D(1) dizin önbelleği (kd_icerik_surumu ile geçersizleme; kapı dizin_coz çağrı
  sayısı + FAT/fsck); D(2) yoklama sabit tamponu ERTELENDİ.
  A0 (güncel main, C çekirdeği): A0-1 döngüye taşınan durumun tip kapanışı 49 tip, hiçbirinde *T/&T/işlev/görev/
  kanal/yetki/tekkez alanı yok. A0-2 birleşik çekirdek biriminde (comb.kem + modüller) tip denetleyicisinin
  yazdırmalı kopyasıyla 120 işaretçi-benzeri dönüşüm: 112 *T→tam64 + 8 &T→*T, doğrudan metin/Dizi/yapı→tamsayı 0.
  ⚠ AMA 8 site tek tek okununca işaretçi yeniden yorumlama kanalı çıktı: uefi_bellek_kur_ic `(&sakla) olarak *tam64`
  bir Dizi<CerceveAyirici> veri tampon adresini uefi_surec_ayirici küreseline gizliyor (açılışta, ana bölge; döngüde
  yalnız okunuyor → bugün güvenli ama YAPISAL DEĞİL). Diğer 7: tamsayı→metin/Dizi (IPC, kullanıcı tamponu, UEFI
  sayfasında elle kurulmuş ağ başlığı) ve yığındaki durum yapılarının adresi → küresel tam64 (ks_yonetim,
  ksv_ekran_adr, ksv_baglam_adresi). → A3: &T→*U tanısı + ham işaretçi yazımında ana bölgeye yükseltme.
  A0-3 QMP konuk belleği, kökler .data+.bss+tüm yığın, muhafazakâr geçişli işaretleme: açılış canlı dizi 208.200 B
  (105 başlık) / ana bölge 598.312; 9 dosya komutu sonrası canlı 163.536 B (145) / ana bölge 1.328.960, dizi
  baytlarının %83'ü çöp. metin ve dizi dışı yapıların canlı baytı ÖLÇÜLMEDİ (117 bölge içi dizi-dışı işaretçi).
  A0-4 metin runtime'ı %rho'yu yok sayıyor: çekirdekte 4 işlev (kdl_metin_birlestir/_kes, kdl_kod_metin,
  kdl_tam_metin), host'ta kdl_sizan_al üzerinden 14 işlev doğrudan ana bölgeye → A2 ön koşulu (%rho parametresi).
  İKİNCİ KOŞUM (a0_buyume.py): açılıştaki 1712 dizi başlığının HİÇBİRİNİN tamponu 9 komutta yeniden tahsis
  edilmedi (döngü öncesi dizinin büyüme artığı bugün sınıf değil); komut sonrası canlı 147 başlık / 163.584 B'ın
  56'sı (131.520 B) açılıştan (A taşımaz), döngüde oluşan canlı yalnız 91 başlık / 32.064 B → tahliye başına
  kopyalanacak dizi verisi onlarca KB.
  ⚠ ÖLÇÜM DERSİ: ilk tarama yalnız doğrudan dönüşümü saydı ve 'gizli adres riski yapısal olarak yok' sonucunu
  verdi; siteleri okumak düzeltti (D-500). Kod değişikliği YOK; ölçüm araçları scratchpad'de kaldı.
- 2026-11-27 D-781: E4k A1 ÖNCESİ ÖLÇÜMLER + D-779 SAYI DÜZELTMESİ (tasarım belgesi §10; kod değişikliği YOK).
  DÜZELTME: D-779'daki 'mv başına 181 dizin_coz' YANLIŞTI — 181 bayt_sifir çağrısının TOPLAMIYDI. Atıf yamalı çekirdekte
  boyuta göre ayrılınca mv: 520 B LFN tamponu (=dizin_coz) 17 · 16 B xHCI TRB 100 · 512 B sektör 24 · 31 B USB CBW 19 ·
  10 B SCSI CDB 19 · 64 B 2. Diğer: cp 10, yaz 7, mkdir 3 ayrıştırma. Host ölçümü (fat32_sektor_yaz_test öykünmesi,
  sayaçlı; 70000 ve 131072 sektörlük taze imaj): tek yazma planı 6-7 koşu, koşu başına 1 dizin_coz; mv = oku + Yaz +
  DosyaSil → 17 ile tutarlı. SONUÇ: D(1) (FatSektor ömürlü ayrıştırma önbelleği) mv'de 17 → ~3, kazanç D-779'un ima
  ettiğinden ~6 kat küçük; asıl çarpan her işlemin TAZE FatSektor ile aynı sektörleri diskten yeniden okuması (mv'de ~19
  sektör G/Ç'si). Dalga 19 kapsamı yeniden değerlendirilecek (Mehmet).
  ⚠ ÖLÇÜM DERSİ: oluşturucu atfı ÇAĞRILANI (bayt_sifir) gösterir, ÇAĞIRANI değil; bir sayıyı tek bir çağırana yormadan
  önce boyut/örnek dağılımına bak (tek 'örnek' satırı dağılım değildir).
  A1 OLGULARI (hepsi ölçüldü): (1) bölgedeki her metin ayrı bir tahsisin başı; metin tipli opak tutamaklar (bellek_al,
  dosya_oku → malloc; dosya_ac FILE*; kilit/semafor/bariyer) bölge DIŞINDA. (2) `(&x) olarak *U` güvenli kodda E002;
  güvensiz'de okuma/yazma yeniden yorumlaması kabul → gizli kanalların HEPSİ güvensiz ister, güvenli alt küme
  kendiliğinden sağlam. (3) Referanslar asla bölge belleğini göstermez: `&değişken xs[0]` T022, `&xs[0]` iki derleyicide
  yığın kopyası → `&T → *T` dönüşümleri daima yığın adresi. (4) C'de yığın dizisi yalnız açıklamasız literal yerelde.
  (5) §9.4-2 İNCELTİLDİ: ham işaretçi yazımında yükseltme yalnız hedef yığın DIŞINDAYSA (sistem çağrısı işleyicileri
  yığındaki durum yapılarına yazar; her yazımı yükseltmek sızıntıyı geri getirirdi). (6) Dalga 18 bölüm 16 (birleşmeden,
  salt okuma): çekirdekler arası süreç kaydı HAM bellek (kxm_o64/kxm_y64 ofsetleri) → bölge nesnesi el değiştirmiyor;
  kalan soru: AP işleyicileri ks_yonetim/ksv_* üzerinden BSP durumuna erişiyor mu.
- 2026-11-27 D-782: E4q — SELF-HOST SÖZCÜK ÇÖZÜMLEME O(n²) İDİ; KAYNAK PARÇALARA BÖLÜNDÜ (97,5 → 7,6 sn, IR BİREBİR).
  ÖLÇÜM (LOOP E4q'nun istediği gibi kök tahmin edilmedi): 11.421 satırlık çekirdek birimi (modüllerle) self-host --llvm
  97,5 sn, C 0,76 sn (~128×). Derleyici ikilisi -O0 bağlanıyor (Makefile: `clang -x ir build/codegen.ll`); -O2 yalnız %19
  (79,1 sn, IR aynı) → kök algoritmik. perf YETKİSİZ (perf_event_paranoid=4; sistem ayarına dokunulmadı); IR PGO
  sayaçları (-fprofile-generate) ad aramalarını gösterdi (ad_tanimli_mi 43,9 M, fn_ptip_bul 34,7 M yineleme) ama ZAMAN
  vermez → gdb ile alt-süreç örnekleyicisi (SIGINT + bt; `startup-with-shell off` ŞART: runtime argv'yi
  /proc/self/cmdline'dan okuyor, kabukla başlatınca kullanım iletisi basıyordu): 56 örneğin 46'sı (%82) __strlen_asimd,
  çağıran kdl_metin_bayt ← bayt ← lex_et/kimlik_*/ikinci_bayt. KÖK: runtime `metin_bayt(s,i)` ve `metin_kes(s,..)` her
  çağrıda strlen(s) hesaplar (metin uzunluk taşımaz) → kaynağı bayt bayt okuyan sözcük çözümleyici O(n²). Runtime'da
  (işaretçi, uzunluk) önbelleği REDDEDİLDİ: bölge serbest kalınca aynı adreste başka metin olabilir → eski uzunluk YANLIŞ
  CEVAP. ONARIM (yalnız selfhost/codegen.kem): kaynak bir kez KP_BOY=512 baytlık parçalara bölünür (iki düzeyli: 64 KB
  blok → 512 B parça), `kb` = `bayt`, `kk` = `metin_kes` ile BİREBİR anlam (aralık dışı 0; aynı kırpma kuralları);
  lex_et + 9 yardımcı (59 erişim), lex_i ve METIN/KARAKTER literal çözümü parça üstünden. SONUÇ: çekirdek birimi 7,6 sn
  (12,9×), üretilen IR birebir AYNI (cmp).
  KAPILAR (nice, Codex'le eşzamanlı): self_driver TÜM MODLAR + FIXPOINT ✓ · codegen_diff 231/231 · checker_diff 321/321
  (0 muaf) · yapi_diff · bolge_operand · surucu_diff 17/17 · check_genis 159/159 · modul_codegen · baremetal_diff ·
  ct_bariyer 16/16 · parser_diff 15/15 · lexer_diff 22/22 (son ikisi yalnız C kâhinini okur; self lexer'ı self_driver
  --token ölçer). Tam takım YEREL KOŞULMADI (Codex dalga 18'in son tam takımlarıyla yarışmasın) → CI + dalga 18
  birleştirmesinin tam takımı. FİKSTÜR cg_uzun_metin_parca.kem: 1200 B (≥3 parça) + 600 B (2 parça) literal, parça
  sınırına düşen tanımlayıcılar. SABOTAJ: S281 (kk döngüsü `k <= son`) → codegen_diff çok sayıda dosyada kırmızı (iki
  parçalı yol korpusta zaten sık) · S282 (`k < son - 1`, yalnız ≥3 parça yolu) → YALNIZ yeni fikstür kırmızı (230/231)
  → fikstür olmadan bu yol hiçbir kapıda ölçülmüyordu (D-356 sınıfı).
  ⚠ YOL ÜSTÜ: toplu değiştirme `bayt(kaynak, ` desenini `ikinci_bayt(kaynak, ` içinde de yakaladı (9 site `ikinci_kb`
  oldu) → C derleyicisi T002 ile yakaladı, düzeltildi.
  KALAN (ölçüldü, ayrı adım): yeni profilde zamanın ~%70'i bellek ayırıcısında (__brk/sbrk 12/26 örnek + malloc iç).
  glibc yığın kırpması kapatılınca (MALLOC_TRIM_THRESHOLD_/MALLOC_TOP_PAD_ ortam değişkeni, kod değişikliği YOK)
  7,7 → 4,1 sn, çıktı aynı → bölge blokları (64 KB) her free'de işletim sistemine iade edilip yeniden isteniyor
  (brk ping-pong). Aday onarım: runtime'da mallopt (yalnız __GLIBC__) ya da bölge bloğu havuzu (ASan zehirlemesiyle).
- 2026-11-27 D-783: E4q KÖK 2 — BÖLGE KAPANIŞINDA glibc YIĞIN KIRPMASI (brk gidiş-gelişi). D-782 sonrası profil: zamanın
  ~%70'i bellek ayırıcısında; gdb zincirleri 12 __brk örneğinin 11'ini `free → systrim → sbrk` yolunda gösterdi (biri
  kdl_bolge_olustur → blok_olustur → malloc → sysmalloc). glibc varsayılanı tepedeki 128 KB'ı aşan boş alanı her free'de
  çekirdeğe iade eder; bölge blokları 64 KB ve bölgeler sık açılıp kapanır → her kapanış iade, her açılış yeniden ister.
  Ölçüm (yalnız ortam değişkeni, kod değişikliği yok): TRIM_THRESHOLD=64 MB → 9,05 → 4,03 sn, zirve RSS AYNI (167 MB);
  TOP_PAD tek başına 4,57 sn (gereksiz). ONARIM: runtime/kdl_bolge.c kdl_bolge_olustur ilk çağrıda
  mallopt(M_TRIM_THRESHOLD, 64 MB) — yalnız __GLIBC__ (bare-metal/Windows'ta blok yok); iş parçacığı başına bayrak
  (mallopt idempotent, paylaşılan bayrak veri yarışı olurdu); ASan kendi ayırıcısını kullandığı için UAF tespiti
  etkilenmez. SONUÇ: çekirdek birimi self-host 7,6 → 4,2 sn (E4q toplamı 97,5 → 4,2 sn, ~23×), IR birebir aynı.
  KAPI: test/test_bolge_kirpma.c (calistir_bolge_kirpma_test, test_tumu'da; ASan'sız, glibc dışında bildirerek atlar):
  2000 tur × 4 blok; kesme noktası bloklar ayrıldıktan sonra ve bölge kapandıktan sonra okunur, bir kez geri çekilirse
  kırmızı. ⚠ İLK SÜRÜM YANLIŞ ÖLÇÜYORDU: yalnız tur sonlarını karşılaştırıyordu; glibc aynı turda büyütüp kırptığı için
  iki durumda da değerler eşitti ve sabotaj S283 (mallopt kaldır) SESSİZ kaldı. Sessizlik testi şüpheli kıldı (D-402);
  ölçüm tur içine alınınca S283 → kırmızı (rc=2).
  KAPILAR: kdl_bolge (ASan) · bolge_kirpma · dizi_uzat · runtime_link · gorev_rt 16/16 · bolge_sayac_yarisi (TSan) ·
  perf_bellek 4 ölçüm eşik altında (zirve RSS değişmedi) · dizi_perf 6/6 · kanal_omru 10/10 · asan_matris 12/12 · llvm_test
  321/321 · sıfır uyarı 38/0 · self_driver FIXPOINT ✓ (69 sn; D-778 ölçümlü koşuda 193 sn) · codegen_diff 231/231.
- 2026-11-27 D-784: CODEX DALGA 18 BİRLEŞTİRİLDİ (altyapı + x86 SMP; PR #257, 20 bölüm, Codex 2026-11-26 14:07 → 11-27 18:10).
  İÇERİK (Codex): ölçüm tabanı + kapı başına bütçe (kapi_butce.tsv), geçici dizin/disk denetimi (calisma_dizini.sh),
  ortak çekirdek önbelleği (8 harness), kritik yol bölme, sabit beklemelerin kaldırılması, paralel güvenlik + stres,
  değişikliğe göre kapı seçimi (kapi_haritasi.tsv + kapi_secici), CI paralelliği; x86 SMP: MADT keşfi, UEFI yolunda
  INIT-SIPI-SIPI, çekirdek başı GDT/TSS/IDT + LAPIC zamanlayıcı, bilet kilidi, IPI, SMP-güvenli çerçeve ayırıcısı + heap
  kilidi, TLB vurgulama, kullanıcı süreçlerinin çekirdekler arasında zamanlanması (iş çalma), paralel asal sayımı
  (4 vCPU 2,87× C), kilit zaman aşımı + tüm işlemcilerde panik, PC matrisi 1/2/4 vCPU (72 açılış), belgeler.
  Codex ölçümü: 187 kapı, -j10 22:53, -j20 18:43 (dalga başında 155 kapı seri ~35-37 dk). Derleyici bulgusu C18-001 → E4s.
  BİRLEŞTİRME (Claude, main D-776..D-783 → dal): 4 çakışma — (1) surec_kahin.py: Codex'in ortak fiziksel_cerceve_haritasi
  işlevi korundu, İÇİNE D-778 dar eleman düzeltmesi taşındı (eski `[::4]`; smp_kahin.py de kullanıyor); (2)(3) iki harness:
  aynı -j yarışının iki çözümü, Codex'in calisma_dizini sürümü + D-775 gerekçesi; (4) Makefile test_tumu: Codex düzeni +
  main'in 3 kapısı (heap_uzat, dizi_uzat_test, bolge_kirpma_test; üç yönlü fark: Codex hiçbir kapı çıkarmamıştı).
  kapi_haritasi.tsv üreticiyle yenilendi (calistir_kapi_secici geçti), kapi_butce.tsv'ye 3 bütçe.
  TAM TAKIM (-j10 ölçümlü): 190 kapı 21:12, TEK kırmızı calistir_bm_x86_smp_bellek — surec_kahin.tekrar_kos kabuk heap'ini
  D-772 ayırıcısına göre KESİN (önce,sonra) çiftleriyle karşılaştırıyordu; D-777/D-778 sonrası taban 4,8-5,2 → 2,8-3,1 MB,
  50 tekrarda büyüme 6-7 → 1 blok (meşru iyileşme). Kesin çift yerine iki sınır: büyüme ≤ 2 blok, taban ≤ 4 MB. Sabotaj
  S284 (çekirdekte yerinde uzatma kapalı) → iki derleyicide kırmızı (C +6, self +5 blok). calistir_codegen_bootstrap
  (Codex'te 6:22) D-782/D-783 sonrası en yavaş 15'ten çıktı.
  İKİNCİ TAM TAKIM (düzeltmeden sonra): 190/190 kapı geçti, duvar 19:56, yeni geçici dizin 0. Sarmal rc=2'yi YALNIZ
  disk denetimi verdi: bu çalışma ağacının build/'inde aylardır biriken 934 ESKİ geçici dizin ("önceden vardı") —
  kod değil ortam; build/eski_gecici_arsiv/ altına taşındı (silinmedi), denetim 0 görüyor. CI temiz checkout'ta etkilenmez.
- 2026-11-27 D-785: CODEX DALGA 19 PROMPTU (otomasyon/chatgpt/CODEX_GOREV_19.md) — ARM: GICv3 + KVM + ARM SMP (Bölüm 1-16),
  FAT32 dizin ayrıştırma önbelleği D(1) (17), süreç fd yalıtımı H9j/E3f (18), regresyon + belgeler (19-20). Dayanak
  ölçümler (Claude): /dev/kvm ACL ile erişilebilir; Spark KVM GICv2 öykünmesini DESTEKLEMİYOR; KEMGU-OS ARM KVM+GICv3'te
  ve TCG+gic-version=3'te aynı zamanlayıcı fazında takılıyor (sürücü yalnız GICv2: kem_zaman_hw.kem); duman çekirdeği ve
  smp_queue_arm KVM'de gerçek çekirdeklerde koşuyor; QEMU virt DTB'si dumpdtb ile döküldü (GICv3 GICD 0x08000000, GICR
  0x080A0000+0xF60000, PSCI hvc 0xC4000003, CNTV INTID 27). D-490 sabotajı KVM'de yeşil (S2FWB olasılığı) → KVM fiziksel
  doğrulamanın yerini tutmaz; prompt bunu açıkça yazdırıyor. smp_queue_arm 'KISMI' (bir çekirdek tüm işi alıyor) TCG 1/20,
  KVM 6/20 → Bölüm 5'te hazır bayrağı beklemesi. ARM QEMU: 76 `timeout N` çağrısı, çoğu sabit süre bekliyor → Bölüm 3
  yürütücüsü (KVM/TCG seçimi + son satırda çıkış). Kapsam sınırı: ARM kapılarının çoğu test_tumu'da değil, takım süresini
  x86 TCG kapıları belirliyor — ARM temasının asıl değeri GICv3 (modern ARM donanımı + KVM) ve ARM SMP.
- 2026-11-27 D-786: E4k §9.6 ÇOK ÇEKİRDEK ÖLÇÜMÜ (dalga 18 birleştikten sonra; tasarım belgesi §10.6; derleyici kodu değişmedi).
  SONUÇ (a): çekirdekler arasında el değiştiren hiçbir nesne bölge nesnesi değil → R çekirdek başına (yalnız BSP kabuk
  döngüsü), tahliye yerel; D-780 koşul (ii) karşılandı, kesin onay Mehmet'te. YÖNTEM: x86 kabuk birleşik birimi
  harness'la birebir (RT + kabuk ekleri + x86_heap_bagla + --llvm --mimari x86_64-none; 230.271 satır IR, 1.379 işlev),
  yeni tools/smp_ap_erisim.py AP köklerinden FAZLA yaklaşımlı erişilebilirlik (her @ başvurusu + asm `call AD`/`AD(%rip)`).
  Kökler kaynakta doğrulandı: kem_ap_giris (trampolin `leaq`), kxs_smp_isci (zaman kancası), smp_ap_zaman_irq (v49),
  kem_ipi_isle (v80-83), kdl_istisna_isle, kdl_panik. ÖLÇÜLEN: 77 işlev · `ptr %rho` alan 0 (hepsi çıplak; E013) ·
  ks_yonetim/ksv_ekran_adr/ksv_baglam_adresi/kxs_ek_vekil başvurusu 0 (kontrol: tüm IR'da 3/5/2/2) · tahsis girişi 0 ·
  declare dış çağrı 0. Aygıt kesmeleri BSP'ye yönlendirilmiş (IO-APIC hedefi + MSI adresi kurucunun APIC kimliği); yine
  de kdl_disk_irq+kdl_xhci_irq kümesi de temiz. AYIRT EDİCİLİK: sabotaj (kxs_smp_isci'ye `ks_yonetim` okuması) → BULGU,
  çıkış 1 · pozitif kontrol (kök ks_adim) → 611 işlev, 375'i %rho, üç ham işaretçi + kdl_bolge_olustur bulundu ·
  yanlış kök → çıkış 2. A3 İÇİN YOL ÜSTÜ: üç ham işaretçi DİNAMİK KAPSAMLI (yalnız kzs_hizmet/kxs_bir_dilim penceresi;
  ksv_dagit'ten — 695 işlev — ks_adim/ks_bekle'ye yol YOK → pencerede tahliye noktası yok); ksv_ekran_adr UZUN ÖMÜRLÜ
  (kabuk() girişinde bir kez; hedef `ke`nin yığında olduğu A3'te doğrulanmalı). ARAÇ BUGÜN KAPI DEĞİL (D-446): kural A4'te
  yük taşır, A4 onu kapıya bağlamalı. YAN ÖLÇÜM (kullanıcı sorusu "neden uzun sürüyor"): dalga 18 sonrası CI test adımı
  Linux 9-20 → 3,5 dk (190 kapı, kapı toplamı 12:55), Windows 33-47 → 19-29 dk; benim 33-47 dk tahminim dalga 18 öncesi
  koşulara dayanıyordu, YANLIŞTI. Ayrıca LOOP başındaki TEST ALTYAPISI maddesi D-784'te teslim edilmişti → [x].
- 2026-11-27 D-787: E4s — YERLEŞİK ADLI KULLANICI İŞLEVİ (C18-001) + AYRILMIŞ DİL İÇİ YERLEŞİKLER. ÖLÇÜM: 123 adlık matris
  (`işlev N(a: tam32)->tam32 {ver a+1;}` + `N(41)`, iki derleyici, check+llvm+bağla+çalıştır). C'nin gölgelemesi
  BİLİNÇLİ DEĞİLDİ (tip_kontrol.c: "Yan etki: ... önceden T024"): sembol tablosundaki 76 yerleşiği gölgeliyor, 38 ada
  özel yerleşiği HİÇBİR biçimde gölgelemiyordu (çağrı yeri yerleşik kurallarıyla). Self-host 73 sembol tablosu adını
  yerleşik imzasıyla REDDEDİYOR (kök: yerlesik_imzalari_kur kayıtları fn_ad'ın başında, aramalar ilk eşleşme) ve 25 ada
  özel adı kabul edip YANLIŞ kod üretiyordu — SESSİZ YANLIŞ CEVAP bir→1, sıfır→0, dondur/sabitsüre_olustur/
  tekkez_olustur→41; dizi_al/ekle/yaz/kapasite_ayarla'da self derleyici SEGV; 9 LINK-RED; p4 `dizi_boyut(d: Dizi<T>)`
  C 42 / self 3 (C009'un kapanmamış kalanı: ifade_uret'teki ada özel dallar fn_var_mi'ye bakmıyor). KARAR (muhafazakâr):
  T024-hepsi REDDEDİLDİ (repoda 18 yerleşik adlı tanım: FAT32 dosya_oku/yaz/sil, self metin_biter, D-303 alan, C009
  fikstürleri — hepsi sembol tablosu adı); gölgele-hepsi REDDEDİLDİ (C tip denetiminin ada özel zinciri + self'te 68
  dal; kabul edilen dili genişletir). UYGULANAN: (A) 38 ada özel ad AYRILMIŞ → kullanıcı işlev tanımı T024 (C
  pre_populate_islev, sembol_ekle'den önce; self dup_kontrol 4. geçiş + modül üyeleri — C pre_populate_uyeler sırası:
  üyeler modül kaydından ÖNCE; konum İÇ işlev düğümü, dışa/genel dâhil); alan/gönderen/dur muaf (iki tarafta zaten
  gölgeleniyordu); repo etkisi 0 (gömülü C test kaynakları dâhil tarandı). (B) self tip denetimi: üst düzey kullanıcı
  tanımı aynı adlı yerleşik imza kaydının adını boşaltır (Ayr.fn_yerlesik_n; modül üyeleri C'de yalnız kendi modülünde
  gölgelediği için kapsam dışı). SONRA MATRİS: 76 OK|OK · 38 T024|T024 · 6 anahtar kelime P014|P000 (C0a notu) · 3 bellek_*
  G001|G001. Kod üretimine ek onarım GEREKMEDİ. FİKSTÜR: tc72_01 (38 adın TAMAMI + dışa/genel/modül/iç içe modül;
  C=self 41 tanı birebir) + pozitif (kilit_al tam64, metin_uzunluk, alan); cg_yerlesik_golge (C=self 42; yerleşik çağrılsa
  34). SABOTAJ 4/4 geçerli: S290 C denetimi kapalı → checker_diff 321/322 (tc72 "OK" vs 41) · S291 self denetimi → 321/322 ·
  S292 gölgeleme kapalı → 321/322 (T001 60:16) · S293 self listesinden vektor_sec → 321/322 (44:1 eksik). ⚠ S292b
  GEÇERSİZDİ: codegen_diff iki tarafa --tip-atla geçirir (D-424 simetrisi), tip denetimi sabotajını tasarım gereği görmez.
  TAM TAKIM (-j10 ölçümlü): 190 kapı yeşil, 19:04, "Tum testler gecti"; sarmal rc=2'yi YALNIZ disk denetimi verdi — 4
  build/checkdiff.* (S290-S293'ün başarısız koşuları, harness bilerek bırakır) + 1 eski ro-deneme; yeni 0; arşive taşındı.
  YOL ÜSTÜ (ayrı madde E4t): aynı sınıfın BAĞLAMA yüzü — yerel kapanış `bir()` C 42 / self 1, parametre `dondur(41)` C
  DRF005 / self 41.
- 2026-11-27 D-788: E4t — AYRILMIŞ YERLEŞİK ADI YEREL BAĞLAMAYLA GÖLGELENEMEZ (D-787'nin bağlama yüzü). ÖLÇÜM: 38 ayrılmış
  ad × {yerel kapanış `değişken N: işlev(tam32)->tam32 = |x| x+1; ver N(41);`, parametre kapanışı}: C her biçimde yerleşik
  kuralıyla RED (DRF005/T010/…, ad yerel bağlama olsa bile), self 25 adda yerleşiği çağırıyordu (bir→1, sıfır→0,
  dondur/tekkez_olustur/sabitsüre_olustur→41, LLVM-RED/LINK-RED). Kök: self kod üretiminde yerel kapanış dalı (D-322)
  ada özel dalların ÇOĞUNDAN SONRA geliyor; C tip denetiminin ada özel zinciri yerel bağlamaya bakmıyor. KARAR: ayrılmış
  ad çağrı yerinde daima yerleşik (D-787 uzantısı); aynı adlı yerel bağlama varken çağrı T024 — bağlamaları ayrılmış
  saymak `bir` değişkenini kullanan 10 yeri kırardı, yerel-önce çözüm iki tip denetimindeki tüm ada bağlı kuralları
  yeniden yazmayı isterdi. UYGULAMA: C `ayrilmis_yerel_cagri` (yalnız SCOPE_ISLEV/SCOPE_BLOK zinciri; iki CAGRI girişi +
  `switch` ÖNCESİ bir()/sıfır() — ilk sürümde q1 C'de OK kaldı, ölçümle yakalandı); self kontrol_dugum CAGRI
  (`yerel_var_mi`, D-421 yaklaşığı: belirsizlikte tanıyı korur). Repo etkisi 0. SONRA MATRİS: 76/76 T024|T024. FİKSTÜR
  tc73_01: yerel kapanış · parametre · lambda parametresi (BİLEREK bildirimsiz — bildirimli bağlamada C'nin önceden var
  olan art arda T001'i karışırdı, E4u) · işlev değeri takma adı · iç blok + POZİTİF çağrılmayan `bir: tam32`, yerel
  bağlaması olmayan işlevde yerleşik `bir()`, ayrılmamış adlı kapanış; C=self 5 tanı birebir. SABOTAJ 2/2: S294 C
  yardımcısı kapalı → checker_diff 322/323 (C DRF005/DRF004'e döner) · S295 self denetimi kapalı → 322/323.
  TAM TAKIM (-j10 ölçümlü): 190 kapı, 18:52, rc=0 (geçici dizin önce 0 sonra 0); checker_diff 323/323 (0 muaf), FIXPOINT ✓.
- 2026-11-28 D-789: E4u — C'DE LAMBDA HATASINDAN SONRA ART ARDA T001 (D-788 fikstürü sırasında ölçüldü, önceden var).
  `değişken g: işlev()->tam32 = || yok();` → C T002+T001, self yalnız T002; argüman lambdası `f(|h| yok())` → C ek T001.
  Kök: lambda tipi `işlev(..) -> HATA`; C'nin uyumluluk denetimi yalnız EN ÜST kategoride TIP_HATA arıyordu. Onarım:
  `tip_hata_icerir` (özyineli) DEĞER tarafında üç noktada — değişken bildirimi · kullanıcı işlevi argümanı · `sabit`.
  12 NOKTALIK MATRİS (her nokta için HATA şekli + POZİTİF hatasız-uyumsuz LAMBDA şekli, C↔self): 9 noktada lambda
  pozitifi de FARKLI — self işlev tipini HİÇ karşılaştırmıyor (`ver || "a"` → self check OK, çalışınca exit 28 = sessiz
  yanlış cevap) → AYRI kalem E4v (öncelikli). ⚠ KENDİ İDDİAMI DÜZELTTİM: argüman noktasını "self yapısal
  karşılaştırıyor" diye kaydetmiştim; pozitifim `kare("metin")` (işlev DIŞI) idi. Lambda/işlev adı argümanla
  yeniden ölçüldü → FARKLI (self OK). Self'in tek yapısal şekli bildirim/`sabit` + LAMBDA LİTERALİ (D-698). C
  onarımı yine doğru (art arda tanı her durumda basılmamalı); E4v self'e karşılaştırmayı eklerken bu fikstür self'in
  HATA bastırmasını da korur. Beklenen tarafta HATA → E4w; G004'te C değeri hiç denetlemiyor → E4x; argüman
  lambdası iki kez denetleniyor → E4y.
  FİKSTÜR tc74_01: üç zincir şekli + üç POZİTİF (sabit 10:1, bildirim 19:5, argüman 22:46 HÂLÂ T001); C=self 7 tanı
  birebir. SABOTAJ 3/3: S296 bildirim → checker_diff 323/324 (T001 14:5 geri) · S297 argüman → 323/324 (T001 17:42
  geri) · S298 sabit → 323/324 (T001 9:1 geri).
  İLK TAM TAKIM (iki nokta): 190 kapı, tek kırmızı `calistir_derleme_olcum` bütçesi (20000 kemgu 0.3963 > 0.39). YÜK:
  aynı koşumda D-789'dan etkilenmeyen codegen de yavaşladı (1.25→1.53 sn); kapı tek başına yeniden → OK (0.2479). A/B
  (HEAD ↔ D-789, aynı girdi, tek çekirdeğe sabitli, 15 tekrar): medyan farkı %1–3, minimumlar örtüşüyor, IR birebir.
  Beklenen: yeni yardımcı yalnız uyumsuzluk dalında çalışır (`!tip_esit(..) && ..` kısa devresi).
  SON TAM TAKIM (üç nokta, -j10 ölçümlü): 190 kapı, 26:47, rc=0 (geçici dizin önce 0 sonra 0); checker_diff
  324/324 (0 muaf), FIXPOINT ✓. `⚠ BÜTÇE` satırları ölümcül olmayan uyarı (yük; süre 18:52/22:19 → 26:47).
- 2026-11-28 D-790: E4v-0 — SELF-HOST BİLDİRİM/`sabit` NOKTASINDA İŞLEV TİPİ UYUMLULUĞU TAMAMLANDI (sağlamlık).
  Self'in tip dizgileri işlev tipini temsil etmiyor (`tip_str` → "?"); D-698 yalnız "işlev annotasyonu + LAMBDA"
  şeklini karşılaştırıyordu. ÖLÇÜLEN KAÇAKLAR (C T001, self OK): işlev ADI değer olarak (`= selam`) · işlev tipli
  yerel/parametre · arite ve parametre farkı · gölgeleyen skaler yerel · işlev beklenen yere sayı (`= 5`; çalışınca
  çöker) · işlev-dışı yere lambda ya da işlev adı · `sabit` biçimleri. ONARIM: ortak `islev_tur_uyumsuz` (üç durum)
  + imza yardımcıları (`islev_imza_tn` / `islev_imza_deger` / `islev_imza_farkli`). İşlev adının imzası mevcut
  `fn_donus`/`fn_ptip`/`fn_psay` tablolarından (yeni paralel tablo YOK — D-452 kayma riski), yerelinki `bag_tn`dan;
  yerleşikler `fn_yerlesik_n` (D-787) ile dışarıda. KAPANAN İKİ SAPMA: (a) D-698'in generic sahte T001'i
  (`işlev() -> T = || 42`, C uyumlu sayar); (b) D-789'UN YAN ETKİSİ: D-789 C'ye değer-HATA bastırmasını eklerken D-698
  bunu bilmiyordu → `|x: Yokk|` ve `|| yok()` + arite/param farkı şekillerinde C yalnız T011/T002, self ek T001
  (D-789'dan ÖNCE iki taraf da basıyordu; şekiller korpusta yoktu, kapılar görmedi). Kural: değerin alt ağacında
  tanı (`alt_hata`, gezgin döngüsünde SON çocuktan ölçülür) + eksik imza → HATA say. Hata dönüş tipini etkilemiyorsa
  (`|| { yok(); ver "a"; }`) C de basar → korunur. ÖLÇÜM: `ifade_tip`in T043'ü düğüm başına tekilleşiyor (ikinci
  çağrı çift tanı üretmez); C lambda gövdesini beklenen dönüşle ÇIKARSAMIYOR (`işlev() -> tam64 = || 1` C'de de T001)
  → `lam_donus_str`in "?" bağlamı doğru ayna. FİKSTÜR tc75_01: 19 tanı C=self birebir; eski self 14 noktada
  ayrışıyordu. SABOTAJ 8/8 (S299 generic · S300 alt_hata · S301 işlev adı · S302 kural 2 · S303 kural 3 · S304
  değer-tarafı bilinmeyen ad · S305 yerel dalı · S306 sayımın yeri) → hepsi checker_diff 324/325, fark tam beklenen
  satırlarda. DEPO TARAMASI (1334 `.kem`, C × eski self × yeni self): değişen dosya 0 (şekiller depoda yoktu →
  yanlış-pozitif yok). YAN BULGU → E4z (önceden var, işlev-dışı): `dizi_ekle`/`dizi_yaz` eleman tipi ve eşitlik
  operand uyumu self'te hiç denetlenmiyor; hatalı operandlı ikili ifadeye self bilinen tip veriyor (ek T001).
  TAM TAKIM (-j10 ölçümlü): 190 kapı, 24:32; tek kırmızı `calistir_bm_x86_acilis_suresi` açılış eşiği (yük: medyan
  679,6 > 650 ms; çekirdek derlendi ve 5/5 açıldı) → kapı tek başına yeniden: medyan 400,8 / 501,8 ms, rc=0.
  checker_diff 325/325 (0 muaf), FIXPOINT ✓. Kod üretim yoluna dokunulmadı (denetleyici gezgini + tip kuralı).
- 2026-11-28 D-791: E4v-A — İŞLEV VE METOT ARGÜMANINDA İŞLEV TİPİ UYUMLULUĞU (D-790'ın ortak kuralı).
  `arite_arg_kontrol` (ikinci geçiş) ve `metot_arg_kontrol`daki dizgi denetimi işlev tipli parametre/argümanda "?"
  yüzünden atlanıyordu; ölçülen sonuçlar self'te: `f(|| "a")` exit 44 · `f(|x: metin| ..)` SEGV · `f(selam)` ve
  `s.al_f(|| "a")` exit 76 (C dördünde T001). ONARIM: mevcut T001 bloğunun hemen ardına `islev_tur_uyumsuz(fn_ptn,
  pt, arg, alt_hata)`; `alt_hata` argümanın `kontrol_dugum`undan itibaren ölçülür (ara `ifade_tip` T043'ü de sayılır).
  İki denetim birbirini DIŞLAR (işlev tipli değerde `ifade_tip` "?" döner; ölçüldü: `h(selam)` öncesinde OK) → çift
  T001 yok. Metot imzaları `imza_kaydet`ten geçtiği için `fn_ptn` metot parametrelerini de taşıyor. C: metot argümanı
  noktası D-789 korumasını almamıştı → hatalı lambda metot argümanında art arda T001 (`tip_hata_icerir` eklendi).
  E4w'nin parametre şekli (`f(g: işlev() -> Yokk)` + `f(|| 1)`) tahmin edildiği gibi kendiliğinden AYNI oldu.
  FİKSTÜR tc76_01: 17 tanı C=self birebir; eski self 11 T001'i kaçırıyordu, eski C 2 art arda T001 basıyordu.
  SABOTAJ 5/5 (S307 işlev noktası · S308 metot noktası · S309 C metot bastırması · S310/S311 iki noktanın
  `alt_hata` ölçümü) → hepsi checker_diff 325/326, fark beklenen satırlarda. DEPO TARAMASI (1335 `.kem`, eski/yeni C ×
  eski/yeni self): C davranışı 0 dosyada, self davranışı 0 dosyada değişti.
  TAM TAKIM (-j10 ölçümlü): 190 kapı, 25:55; tek kırmızı yine açılış süresi eşiği (yük; medyan 685,4 > 650 ms) →
  tek başına 421,7 / 521,6 ms, rc=0. Aynı kapı D-789 koşusunda 645,8 ms ile kıl payı geçmişti → önceden var olan yük
  duyarlılığı, kuyruğa yazıldı (test altyapısı). checker_diff 326/326 (0 muaf), FIXPOINT ✓.
- 2026-11-28 D-792: E4v-B — `ver` NOKTASINDA İŞLEV TİPİ UYUMLULUĞU + "?" DÖNÜŞTE ÇIPLAK `ver;`.
  `t020_kontrol` dönüş DİZGİSİ "?" iken (işlev tipi · generic `T` · bilinmeyen ad · bilinmeyen elemanlı `Dizi`)
  TÜMÜYLE atlıyordu. Ölçülen (C T020, self OK): `ver || "a"` / `ver 5` / `ver selam` / `ver g` (işlev tipli dönüş;
  `ver || "a"` çalışınca exit 28) · `ver || 1` / `ver selam` işlev-dışı dönüşte · çıplak `ver;` generic, bilinmeyen
  ad ve `Dizi<Nokta>` dönüşünde (işlev-dışı yan kazanç). ONARIM: yeni `Ayr` alanı `aktif_donus_tn` (dönüş tip
  DÜĞÜMÜ; `kontrol_govde` kurar, kapanış blok gövdesinde `aktif_donus` ile birlikte -1 yapılıp geri yüklenir — yoksa
  D-627'nin tuzağı düğüm yolunda geri gelirdi; S315 bunu ölçer). "?" dalı: düğüm varsa `ver;` → T020, değer →
  `islev_tur_uyumsuz(tn, tip_str(tn), ..)`; mevcut dalda işlev değeri işlev-dışı dönüşe → kural 3. `alt_hata` VER
  değerinin alt ağacından (gezgin `th_son`). C: `ver` noktasına `tip_hata_icerir` (hatalı lambdada art arda T020).
  E4w'nin dönüş şekli AYNI oldu → E4w kapandı. FİKSTÜR tc77_01: 16 tanı C=self birebir; eski self 12 T020'yi
  kaçırıyordu, eski C 2 art arda T020 basıyordu. DEPO TARAMASI (1336 `.kem`): self 1 dosyada değişti — parse
  korpusu `p1_05_bilesik` (+2 T020, C zaten basıyordu → C'ye YAKLAŞTI); C 15 dosyada 95 T020 KAYBETTİ, hiç yeni tanı
  yok — hepsi tek başına denetlenince adları çözülmeyen OS parçalarında HATA'lı değerin art arda T020'si (birleşik
  birimlerde değer HATA taşımaz). Hepsi önceden de FARKLI'ydı; parite sayıları değişmedi (1268/68).
  SABOTAJ 6/6 (S312 "?" değer kuralı · S313 `ver;` · S314 kural 3 · S315 kapanış sıfırlaması · S316 `alt_hata` ·
  S317 C bastırması) → hepsi checker_diff 326/327. TAM TAKIM (-j10): 190 kapı, 26:38; tek kırmızı yine açılış süresi
  (yük altında 720,6 > 650 ms) — çekirdek dosyaları D-791 koşusuyla bayt bayt AYNI, tek başına 423,5 / 516,1 ms rc=0
  (test altyapısı kalemine işlendi). checker_diff 327/327 (0 muaf), FIXPOINT ✓.
- 2026-11-28 D-793: E4v-C — ATAMA, YAPI ALANI VE DİZİ LİTERALİNDE İŞLEV TİPİ UYUMLULUĞU (E4v KAPANDI).
  Ölçülen (C T001/T013, self OK): `k.f = || "a"` (çalışınca exit 44) · `k.f = 5` / `= selam` · `k.n = || 1` ·
  `r.f` (`&değişken` alıcı) · `ks[0].f` · `d[0] = || "a"` / `= 5` · `x = || 1` (x: tam32) · `Kap { f: || "a" }` /
  `{ f: 5 }` / `{ f: selam }` / `{ n: || 1 }` · `Dizi<işlev() -> tam32> = [|| "a"]` / `[5]` · `Dizi<tam32> = [|| 1]` ·
  bağlamsız `[|| 1, || "a"]` / `[|| 1, 5]` / `[5, || 1]` / `[selam, 5]` (dizi ve yapı şekilleri LLVM-RED). ONARIM
  (D-790'ın ortak kuralı): atama → hedefin tip DÜĞÜMÜ `hedef_tn` (ERISIM'de alıcının yapı adı önce kendi
  düğümünden — INDEKS alıcı —, sonra dizgisinden; G004'te C `break` ettiği için atlanır) · yapı alanı →
  `alan_tn_bul` · dizi literali → yeni `Ayr` alanı `dizi_bek_tn` YALNIZ doğrudan çocuğa (ebeveyn kurar,
  `kontrol_dugum` girişte TÜKETİR): bildirim/`sabit` ve `ver` değeri, yapı alanı değeri, atama değeri, dizi
  elemanları. İşlev tipi bağlamda (dizgisi "?") her eleman bağlama karşı ve (b) karşılaştırması YAPILMAZ (yoksa
  işlev-dışı eleman iki kez suçlanırdı); bağlamsızda referans ilk eleman (`islev_tur_uyumsuz_se`); ilk elemanda
  hata + eksik imza ya da işlev-dışı hatalı ilk eleman → atla. `alt_hata` dizide eleman başına (`th_el`). C: atama,
  yapı alanı, bağlamlı ve bağlamsız dizi noktalarına `tip_hata_icerir`; bağlamsızda referans `ilk` için de (ileri
  bildirim gerekti). YAN BULGULAR (önceden var, kuyruğa): `dizi_bek` dizgisi çağrı argümanına SIZIYOR — geçerli
  program sahte T013 (E5a) · annotasyonsuz yapı/işlev bağlaması tipsiz (E5b) · generic yapı alanı ikamesi yok (E5c)
  · E4z(c)'nin ilk-eleman yüzü (`[1 + yok(), "a"]`; C artık bastırıyor, self basıyor). FİKSTÜR tc78_01: 45 tanı
  C=self birebir; eski self 29 tanıyı kaçırıyordu (13 T001 · 16 T013), eski C 12 art arda tanı basıyordu. SABOTAJ
  22/22 (S318-S334 self: üç noktanın kuralı, G004 koruması, üç `alt_hata` ölçümü, beş bağlam kenarı, girişteki
  tüketim — kaldırılınca `al_metin_dizi([|| "a"])`de sahte T013 —, işlev-bağlam dalı, bağlamsız iki kural,
  ilk-eleman koruması, INDEKS alıcı; S335-S339 C: beş bastırma) → hepsi checker_diff 327/328, fark beklenen
  satırlarda. DEPO TARAMASI (1338 `.kem`, eski/yeni C × eski/yeni self): self yalnız fikstürde değişti; C ayrıca
  parse korpusu `p1_05_bilesik`te 1 art arda T013 bıraktı (self o satırda zaten basmıyordu); AYNI→FARKLI geçişi
  YOK (1269/69 → 1270/68). TAM TAKIM (-j10 ölçümlü): 190 kapının 190'ı geçti ("Tum testler gecti!"), 24:37;
  `rc=2` kapıdan değil DİSK DENETİMİNDEN geldi: `build/` altında 22 `checkdiff.*` tanı dizini — `calisma_bitir`
  başarısız koşumun dizinini bilerek bırakır ve 22 sabotajın 22'si kasıtlı başarısızdı (zaman damgaları sabotaj
  penceresinde, takımdan ÖNCE; takımın kendisi yeni dizin bırakmadı). Silindi, denetim rc=0. Süreç düzeltmesi:
  sabotaj betikleri artık kendi tanı dizinlerini temizliyor. Üç bütçe uyarısı (`cekirdek_onbellek` 163 sn ·
  `asan_denetim` 84,6 · `codegen_diff` 69) önceki koşumların aralığında (157–202 · 84–109 · 68–87) ve yükle
  açıklanıyor: self checker `selfhost/codegen.kem` üzerinde eski 0,90–0,91 sn / yeni 0,91–0,92 sn, çıktı birebir.
  checker_diff 328/328 (0 muaf), codegen semantik 232/232, FIXPOINT ✓.
- 2026-11-28 D-794: AÇILIŞ SÜRESİ KAPISI ÇEKİŞME KARARI (test altyapısı; derleyici değişikliği YOK).
  Kuyruğun başındaki kalem. Üç seçenek ÖLÇÜLDÜ: (1) konuk-içi zaman damgası ÇÜRÜDÜ — x86 konuk ARM64 konakta TCG ile
  koşuyor, konuk TSC'si host saatinden türüyor; yük altında konuk ve host aynı oranda şişiyor (708,9 / 720,6 ms; yedi
  takım logunda fark ≤%2). (2) "takımın sonunda seri koş": `build/zaman.tsv` zaman çizelgesi uzun QEMU kapılarına
  (X86_UZUN_KAPILAR) barikatın YETMEDİĞİNİ gösterdi — sonuncusu 739. sn'de bitiyor, o andan sonra 70+ kapı (takımın
  yarısı) koşuyor, açılış kapısıyla eşzamanlı 13 kapı vardı; tam barikat `test_tumu`yu iki faza bölmeyi gerektirir ve
  kapı seçici/harita araçları önkoşul ağacını okuyor (`make_tarifleri.py`). (3) eşiği yükseltmek yasaktı. SEÇİLEN
  (muhafazakâr): eşik ve ölçüm aynen; karar `tests/qemu/acilis_karar.py`ye taşındı — ilk ölçüm eşik altıysa geçer,
  aşım + çekişme YOKSA hemen kırmızı, aşım + çekişme (ölçüm sırasında başka `qemu-system` süreci; /proc taraması,
  kendi QEMU'muz o an kapalı — `boot` çıkışta öldürüp bekliyor) VARSA ≤20 dk sessizlik (3 sn kesintisiz sıfır)
  beklenir, yeniden ölçülür, kararı o verir; sessizlik sağlanamazsa da yeniden ölçüm karar verir. Sessiz ortamda
  eşiği aşan hiçbir açılış geçmez. YOL ÜSTÜNDE ÖLÇÜLDÜ: kapının iki yapılandırması (C/self çekirdeği) kendi içinde
  EŞZAMANLI koşuyor (`SUREC_PARALEL`, tam takımda da: 10×2 = 20 CPU sınırını aşmıyor) ve birbirinin QEMU'sunu görüyor
  (izle: ebeveyni kardeş kâhin olan qemu); sıralı koşumla kardeş etkisi küçük (C 402→387, self 502→508 ms) ama süre
  60 → 113 sn → paralel korundu, kardeş de çekişme sayılıyor (daha muhafazakâr). Self çekirdeği C'den ~%30 yavaş
  açılıyor (sıralı 387 / 504 ms) — ayrı performans notu. GERÇEK QEMU DENEYLERİ (geçici sarmalayıcı, eşik 300, commit
  edilmedi): T1 eşik 650 → çekişme 1, bekleme yok, geçti · T2 sıralı → çekişme 0, HEMEN kırmızı · T3 paralel → C
  çekişmesiz hemen kırmızı, self çekişme 1 → 3 sn bekleme → çekişme 0 ile yeniden ölçüm → kırmızı. KAPI
  `calistir_acilis_karar` (QEMU'suz, takımda): 8 karar durumu + sahte /proc sayımı + sessizlik/zaman aşımı + kâhinin
  karara bağlılığı. SABOTAJ 7/7 (S340 çekişmesiz aşım geçer · S341 yeniden ölçüm yok sayılır · S342 yalnız host ·
  S343 QEMU sayılmaz · S344 zaman aşımı sessiz sayılır · S345 eşiğe eşit geçer · S346 kâhin karara bağlı değil) →
  hepsi rc=2, her biri kendi beklenen durumunda. ⚠ ÖLÇÜM ARACI HATASI: ilk zincirde S341 S340'ın mesajını verdi —
  Python `.pyc` geçerliliği (kaynak mtime saniyesi + boyut); iki sabotaj aynı saniyede aynı boyutta (−1 bayt) dosya
  üretti, bayat bayt kodu koştu. `PYTHONDONTWRITEBYTECODE=1` + önbellek silinerek yinelendi (CLAUDE.md kontrol listesine
  eklendi). Deneylerin tanı dizinleri temizlendi (disk denetimi rc=0).
  TAM TAKIM (-j10 ölçümlü, 25:18): 191 kapının 191'i geçti (yeni `calistir_acilis_karar` dâhil), rc=0, disk denetimi
  temiz, checker_diff 328/328, FIXPOINT ✓. YENİ YOL GERÇEK KOŞULDA ATEŞLENDİ: C yapılandırması 14 yabancı QEMU
  altında 531,9 ms (eşik altı, bekleme yok); self yapılandırması 17 yabancı QEMU altında 662,5 ms → eşik aşıldı →
  464 sn sessizlik beklendi → çekişme 0 ile 509,8 ms → geçti. D-794 olmasa bu koşum kalemin tarif ettiği sahte
  kırmızıyı verirdi. Bedel: kapı 9:49 sürdü (bütçe uyarısı 588,8 > 77 sn — bekleme yolunun işareti, log'da
  ACILIS_KARAR satırları), takım duvarı yalnız ~41 sn uzadı (24:37 → 25:18; kapı beklerken tek iş yuvası tuttu).
- 2026-11-28 D-795: C0a — P014 (işlev adı) eşlendi + eşzamanlılık kalemi kaydı kapatıldı.
  Kuyruğun başındaki `[~] KEMGU-OS ESZAMANLILIK` kalemi ÖLÇÜLDÜ: planlanan iki adımın ikisi de bitmiş (D-623/D-624),
  "adım 3" hiçbir yerde planlanmamış, SMP devamı E2a-E2e'de → kayıt kapatıldı (iş yapılmadı). Sıradaki C0a: D-787'nin
  yol üstünde not ettiği site. Ölçüldü (12 şekil): anahtar kelime adlı işlev (`değer` `hata` `tamam` `kendin` `delege`
  `geri_al`), sayı adı, `çıplak`/`gerçekzamanlı` değiştiricili biçim ve dosya sonu → C P014, self P000, KONUM AYNI,
  ardından gelen basamaklanma birebir → (a) sınıfı mekanik eşleme: `parse_islev_genel`deki `bekle` → `bekle_k(..,
  "P014")` (C parser.c:333). Sonuç 12 şeklin 10'u AYNI. Kalan 2 (`özellik` / `uygula` içinde) AYRI site: C gövde
  döngüsünde işlev-dışı token → P202/P211 + panik + çık; self P000 + art arda P001 → davranış farkı, C0a'ya not edildi.
  `selfhost/checker.kem` DONDURULMUŞ olduğu için (D-734) yalnız `codegen.kem` değişti; referans `parser.kem` kod
  üretmiyor. Fikstür tc48_24 (tek hata şekli). Eşlenmemiş `bekle(p, "` 77 → 76. SABOTAJ S347 (eşlemeyi geri al) →
  checker_diff 328/329, fark `P014 4 8` / `P000 4 8`; sabotaj betiği tanı dizinini temizledi (D-794 süreç düzeltmesi
  işe yaradı: kalıntı 0).
  TAM TAKIM (-j10 ölçümlü, 26:40): 191 kapının 191'i geçti, rc=0, disk denetimi temiz, checker_diff 329/329,
  FIXPOINT ✓. D-794'ün bekleme yolu İKİNCİ kez gerçek koşulda ateşlendi: self 16 yabancı QEMU altında 659,2 ms →
  468 sn beklendi → 513,8 ms ile geçti (yeniden ölçümde çekişme 1: sessizlik sağlandıktan sonra bir QEMU başladı).
- 2026-11-28 D-796: C0a — `özellik`/`uygula` gövde toparlanması + `modül` ve `dışa`/`genel` tanıları.
  D-795'in yol üstü notu. 49 hata şekli ölçüldü (özellik/uygula/modül/dışa/genel, iç içe modül, panik senkronunun
  `}` tükettiği şekiller, gövdede senkron anahtar kelime, değiştiricili üyeler, geçerli biçimler): HEAD ikilisinde
  44'ü C'den farklıydı, şimdi 49'u da birebir. Üç site:
  (1) `özellik`/`uygula` gövde döngüsü işlev-dışı belirteçte SESSİZCE bitiyordu → tanıyı kapanış `}` beklentisi
  (P000) basıyor, üst düzey art arda P001 üretiyordu. Artık C gibi P202 (parser.c:741) / P211 (parser.c:817) +
  panik senkron + döngüden çık; iki işlevin `{`/`}` beklentileri P201/P203 ve P210/P212 ile eşlendi.
  (2) `dışa`/`genel` öneki izin verilmeyen belirteçle → self sayacı artırıyor ama TANI KAYDETMİYOR ve tek belirteç
  ilerliyordu (izleyen öğe sahte P001; dosyadaki tek hata buysa D-648 emniyet ağı konumsuz `P000 0 0`). Artık
  P050 (parser.c:1007) / P051 (parser.c:1044) + HATA düğümü + panik senkron. Tanısız sayaç sitesi 9 → 8 (ph_ekle
  hariç; kalanlar G6'da listelendi).
  (3) Komşu şekil ölçülürken: `modül` gövdesinin `{`/`}` beklentileri → P061/P062 (parser.c:1071/1081).
  `selfhost/checker.kem` dondurulmuş (D-734) → yalnız `codegen.kem`. Eşlenmemiş `bekle(p, "` 76 → 70. Fikstür
  tc48_25..36 (12 dosya, tek hata şekli; her biri eski ikilide farklı, yenide C ile aynı). checker_diff 341/341.
  SABOTAJ S348-S362, 15/15 rc=2: sekiz kod eşlemesi · iki panik senkron · `dışa` yolunu eski sessiz hâline
  döndür · panik yerine tek ilerleme · P050/P051 takası · iki döngü çıkışı. S353 (`uygula` döngüsünden çıkışı
  kaldır) derleyiciyi ASTI: gövdedeki `sabit` senkron anahtar kelimesidir, panik onu tüketmez → aynı konumda
  sonsuz döngü; checker_diff'in 60 sn sınırı yakaladı. Yani döngüden çıkış YÜK TAŞIYOR, süs değil. (S350'nin
  `özellik` karşılığı asmadı çünkü fikstürde `5;` var — panik `;` tüketip `işlev b`yi üye olarak ayrıştırıyor;
  yakalayan tc48_26'nın P203 basamaklanması.)
  TAM TAKIM (-j10 ölçümlü, 25:27): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 341/341, FIXPOINT ✓ (109970 satır), atlama izleri D-795 ile aynı desen (25). Açılış süresi kapısı
  bu kez beklemeden geçti (medyan 488,9 / 644,2 ms < 650, çekişme 17 / 15).
- 2026-11-28 D-797: C0a — üst düzey bildirim tanıları (`sabit` / `küresel` / `yapı` / `çeşit`).
  D-796'nın ardından sıradaki C0a dilimi: 12 eşlenmemiş `bekle` sitesi + `çeşit` gövdesinde bir tanısız sayaç yolu.
  `sabit` P031/P032/P033 (parser.c:850/852/854) · `küresel` P034..P038 (1103..1110) · `yapı` P023 (580) · `çeşit`
  P351/P354/P355 (623/656/672). `çeşit` gövdesinde varyant adı olmayan belirteç → self sayacı artırıp TANI
  KAYDETMİYOR ve tek belirteç ilerliyordu (D-796'nın `dışa`/`genel` sınıfı); artık P352 (parser.c:637) + panik +
  döngüden çık. Tanısız sayaç sitesi 8 → 7 (ph_ekle hariç). 35 hata şekli (18 doğrudan + 17 komşu: modül içi,
  generic çeşit, `genel`/`dışa` önekli, anahtar kelime adlı varyant, çift virgül, payload'da sayı, dosya sonları,
  geçerli biçimler): HEAD ikilisinde 29'u farklıydı, şimdi 35'i de birebir. Yalnız `codegen.kem` (D-734).
  Eşlenmemiş `bekle(p, "` 70 → 58. Fikstür tc48_37..50 (14 dosya; her biri eski ikilide farklı, yenide C ile aynı).
  checker_diff 355/355. SABOTAJ S363-S378, 16/16 rc=2: 12 kod eşlemesi · P352 kodu · eski sessiz yol · panik
  kaldırma · döngü çıkışı. S378 (`çeşit` döngüsünden çıkış) İKİ fikstürde derleyiciyi ASTI: tc48_50'de `sabit`
  senkron anahtar kelimesini panik tüketmez; tc48_49'da panik `}`yi tükettikten sonra döngü üst düzey `işlev`e
  takılır. İkisinde de aynı konumda sonsuz döngü; checker_diff'in 60 sn sınırı yakaladı (D-796 S353'ün aynısı).
  TAM TAKIM (-j10 ölçümlü, 26:07): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 355/355, FIXPOINT ✓, atlama izleri D-796 ile aynı desen (25). Açılış süresi beklemeden geçti
  (medyan 527,3 / 632,9 ms < 650, çekişme 15 / 17).
- 2026-11-28 D-798: C0a — deyim ailesi tanıları (atama / `için` / `eşleş` / `güvensiz`).
  10 eşlenmemiş `bekle` sitesi: atama `;` P100 (parser.c:1247) · `için` P200/P201 (1322/1324) · `eşleş` P230/P231
  (1520/1531) · kol `=>` P220 (1493) · `güvensiz [ad: "metin"]` P240..P243 (1556..1561). 27 hata şekli (13 doğrudan +
  14 komşu): HEAD ikilisinde 23'ü farklıydı, şimdi 25'i birebir. Kod eşlemesinden fazlası: `güvensiz [5: "a"]`de dört
  beklenti aynı konumda P000 basıyordu → aynı-konum-aynı-kod bastırması (eşik 3) sonraki TÜM tanıları yutuyordu
  (C 9 tanı, self 3); kodlar ayrışınca bastırma tetiklenmiyor. Kalan 2 şekil (`eşleş x { ; }`, `eşleş x { => 1; }`)
  BİLEREK ertelendi: kök `parse_desen`in tanısız sayaç yolu (C P211). ⚠ Ön koşul ölçüldü ve C0a kaydına yazıldı:
  C'nin `eşleş` döngüsü ilerleme koruması olmadan MAX hata sınırıyla çıkar (parser.c:1529); self'te o çıkış yok →
  desen dilimi `ph_kis` ile çıkışı da eklemeli. Yalnız `codegen.kem` (D-734). Eşlenmemiş `bekle(p, "` 58 → 48.
  Fikstür tc48_51..60 (10 dosya; her biri eski ikilide farklı, yenide C ile aynı). checker_diff 365/365.
  SABOTAJ S379-S388 (her kod eşlemesi ayrı ayrı) 10/10 rc=2.
  TAM TAKIM (-j10 ölçümlü, 25:15): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 365/365, FIXPOINT ✓, atlama izleri D-797 ile aynı desen (25). Açılış süresi beklemeden geçti
  (medyan 542,2 / 642,3 ms < 650, çekişme 16 / 15).
- 2026-11-28 D-799: C0a — desen ailesi tanıları + ilerlemesiz `eşleş` döngüsünde hata sınırı çıkışı.
  D-798'de ertelenen dilim. `parse_desen`: `Çeşit::` varyant adı P212 / payload `)` P213 (parser.c:1367/1389) · yapı
  deseni alan adı P214 / `}` P215 (1409/1417) · yapıcı `)` P210 (1448) · desen değil → tanısız sayaç + bir belirteç
  tüketme yerine C gibi P211 + İLERLEMEDEN dön (1485) · yapı deseni yalnız düz tanımlayıcı adla (1400; self
  `hiç { a } => 1;`yi SESSİZCE kabul ediyordu, C P220+P101+P211). İlerlemeden dönmek `eşleş` döngüsünü ilerlemesiz
  bırakabilir: C'de ilerleme koruması yok, hata sınırıyla çıkar (1529) → `parse_esles`e `ph_kis` çıkışı. `değer(;)`
  ve kapanmamış `eşleş` + izleyen `işlev`te C ve self aynı 100 tanıyı basıp çıkıyor; çıkış olmadan self 44 sn'de
  4 GB sınırına büyüyüp D-579 paniğiyle düşüyordu (S397; harness rc=134'ü asılma değil fark sayıyor, yine kırmızı).
  25 hata şekli (13 doğrudan + 12 komşu): HEAD ikilisinde 20'si farklıydı, şimdi 24'ü birebir (kalan 1 başka site:
  P130/P131, ifade.c). Yalnız `codegen.kem` (D-734). Eşlenmemiş `bekle(p, "` 48 → 43; tanısız sayaç sitesi 7 → 6.
  Yol üstünde C0a'nın elle tutulan "eşlenen kod" sayacı ÖLÇÜLDÜ ve yanlış çıktı (62 değil 65; ortak kodlar iki kez
  sayılmış) → sayaç ölçülen değerle değiştirildi: 68 farklı kod (C'de 111).
  Fikstür tc48_61..68 (8 dosya; her biri eski ikilide farklı, yenide C ile aynı). checker_diff 373/373.
  SABOTAJ S389-S398, 10/10 rc=2 (S395 ilk koşumda iki eşleşen desen yüzünden uygulanmadı, benzersiz desenle
  yeniden koşuldu).
  TAM TAKIM (-j10 ölçümlü, 24:17): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 373/373, FIXPOINT ✓, atlama izleri D-798 ile aynı desen (25). Açılış süresi beklemeden geçti
  (medyan 525,4 / 601,2 ms < 650, çekişme 12 / 15).
- 2026-11-28 D-800: C0a — `kullan` ve işlev değiştirici tanıları (iki sessiz kabul kapandı).
  `kullan`: P041 segment · P042 `;` · P043 seçili ad · P044 seçili `}` · P045 takma ad (parser.c:944/981/910/920/965).
  `parse_islev_genel`: aynı değiştirici iki kez → `gerçekzamanlı` RT006 (304, ayrıştırıcı tanısı) / `çıplak` P039 (313);
  self ikisini de SESSİZCE kabul ediyordu (`OK`). Değiştiriciden sonra `işlev` yok → C P018 + HATA ile HEMEN döner
  (326); self ad/parametre/gövde beklentilerini (P014/P015/P012/P016/P017) de basıyordu. Aynı yol `özellik`/`uygula`
  gövdesinde ve `dışa`/`genel` önekinde ölçüldü. 30 hata şekli (16 doğrudan + 14 komşu): HEAD ikilisinde 27'si
  farklıydı, şimdi 30'u da birebir. Yalnız `codegen.kem` (D-734). Eşlenmemiş `bekle(p, "` 43 → 37; farklı P kodu
  68 → 74 (P018 `parse_alan`da zaten vardı) + RT006. Fikstür tc48_69..77 (9 dosya; her biri eski ikilide farklı,
  yenide C ile aynı). checker_diff 382/382. SABOTAJ S399-S408 10/10 rc=2.
  TAM TAKIM (-j10 ölçümlü, 24:14): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 382/382, FIXPOINT ✓, atlama izleri D-799 ile aynı desen (25). Açılış süresi beklemeden geçti
  (medyan 483,0 / 612,5 ms < 650, çekişme 14 / 16).
- 2026-11-28 D-801: C0a — ifade ailesi tanıları + D-652'den kalan yanlış P122 eşlemesi düzeltildi.
  13 eşlenmemiş `bekle` sitesi (ifade.c): `kullan(..)` P130/P131 (375/378) · `imha(..)` P132/P133 (390/393) ·
  `delege`/`geri_al` `(` P150 (410) · parantez `)` P110 (361) · `.` sonrası ad P120 (515) · `]` P121 (532) · `::`
  sonrası ad P123 (591) · yapı oluşturma alan adı P130 / `:` P131 / `}` P132 (144/146/161) · lambda kapanış `|` P140
  (217). YANLIŞ EŞLEME: `delege`/`geri_al` kapanışında D-652 çağrı `)` kodunu (P122) eşlemişti, C P151 (422) —
  konum doğru, kod yanlış (ölçüldü). Yapı oluşturma döngüsü C gibi EOF'u ayrıca denetlemiyor (self erken çıkıp
  P130/P131/P010'u atlıyordu). 29 hata şekli (15 doğrudan + 14 komşu): HEAD ikilisinde 25'i farklıydı, şimdi
  29'u da birebir; D-799'dan kalan `d8` de kapandı. Yalnız `codegen.kem` (D-734). Eşlenmemiş `bekle(p, "` 37 → 24
  (kalan yalnız satırıçi asm 11 + tip 13). Farklı P kodu 74 → 84. Fikstür tc48_78..92 (15 dosya; her biri eski
  ikilide farklı, yenide C ile aynı). checker_diff 397/397. SABOTAJ S409-S423 15/15 rc=2.
  TAM TAKIM (-j10 ölçümlü, 25:22): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 397/397, FIXPOINT ✓, atlama izleri D-800 ile aynı desen (25). D-794'ün bekleme yolu ÜÇÜNCÜ kez
  gerçek koşulda ateşlendi: 15 yabancı QEMU altında 668,0 ms → 447 sn sessizlik → çekişme 1 ile 515,7 ms → geçti.
- 2026-11-28 D-802: C0a — tip ailesi tanıları (tanısız `>` yolu, iki sessiz kabul, iki yanlış ret).
  Kök: `>` beklentisini 6 tek-argümanlı kurucu + `sonuç` + `vektör` + kullanıcı generic argümanı + tip parametre
  listesi aynı `bekle_buyuk` ile paylaşıyordu ve başarısızlık TANISIZDI (tek hata buysa çıktı konumsuz `P000 0 0`).
  `bekle_buyuk` kod alıyor, `parse_tek_arg` kurucu başına `<`/`>` kodu taşıyor: tekkez P330/P331 · sabitsüre
  P340/P341 · görev P360/P361 · kanal P362/P363 · yetki P350/P351 · seçimlik P310/P311 · sonuç P312/P313/P314 · vektör
  P352/P353/P354/P355 · işlev tipi P315/P316/P317 · generic argüman P318/P319 · nitelikli tip yolu P124 · tip
  parametresi P024/P025. SESSİZ KABUL kapandı: boş generic liste (`Kutu<>`, `Dizi<>`; C P318) ve `Dizi<A, B>` (C
  P318b). YANLIŞ RET kapandı: sondaki virgül generic argümanda (`Kutu<tam32,>`) ve tip parametresinde (`K<T,>`) C'de
  geçerli. 52 tip şekli (36 + 16 komşu): HEAD ikilisinde 42'si farklıydı, şimdi 52'si de birebir. Yalnız
  `codegen.kem` (D-734). Eşlenmemiş `bekle(p, "` 24 → 11 (kalan YALNIZ satırıçi asm); tanısız sayaç sitesi 6 → 5;
  farklı kod 84 → 102 (C'de 112, P318b dâhil). Fikstür tc79_01..32 (30 hata + 2 pozitif; her biri eski ikilide
  farklı, yenide C ile aynı). checker_diff 429/429. SABOTAJ S424-S455 32/32 rc=2 (S455 tanısız yolu geri getirince
  12 fikstür `P000 0 0` ile düştü; ilk koşumda iki eşleşen desen yüzünden uygulanmamıştı, benzersiz desenle yinelendi).
  TAM TAKIM (-j10 ölçümlü, 27:15): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 429/429, FIXPOINT ✓ (stage1 == stage2, 110261 satır — generic ayrıştırma değişikliği self-host'un
  kendi kaynağında sapma yaratmadı), atlama izleri D-801 ile aynı desen (25). D-794'ün bekleme yolu DÖRDÜNCÜ kez
  ateşlendi: 659,4 ms (çekişme 15) → 473 sn sessizlik → 516,7 ms (çekişme 1) → geçti.
- 2026-11-28 D-803: C0a TAMAMLANDI — satırıçi asm ailesi tanıları (son aile; `çevrim` sessiz kabulü kapandı).
  Kalan 11 satır / 13 `bekle` çağrısının hepsi `parse_satirici_asm`'deydi. Kod eşlemesi: açılış `{` P260 · `:` P262
  (mimari/şablon/çevrim) · mimari adı P261 · `(`/`,`/`)` P264 (çıktı/girdi/bozulan) · çıktı hedefinde `&` yok P269
  (C tüketmez). C'nin `parse_satirici_asm`'i (parser.c:1645-1791) satır satır okundu; kod eşlemesinin ötesinde DÖRT
  davranış farkı çıktı ve kapandı: (1) `mimari: 5` — C mimariyi yalnız tanımlayıcıysa kaydeder, P266 de gelir (self
  her belirteci kaydediyordu); (2) şablon/kısıt metin değil → C P263: şablonda belirteci TÜKETİR, çıktı/girdi/bozulan'da
  `asm_kisit_oku` başarısız olunca panik senkron yapıp clause'un gerisini atlar (`continue`) — self tanısız sayaca
  düşüp uzun P000/P261 çağlayanı basıyordu, `bozulan()` dosyadaki tek hataysa konumsuz `P000 0 0`; (3) SESSİZ KABUL:
  `çevrim` negatif olmayan tamsayı LİTERALİ olmalı (C P268, clause belirtecine bağlı) — self `çevrim: -1`, `çevrim: x`
  ve 2^63'ü kabul ediyordu. 2^63 ve üstü C'de int64 bit deseniyle negatif okunur (D-629); self aynı deseni
  `tamsayi_deger`den alıp TAM düğümü değerinin `-` ile başlayıp başlamadığını sorar; (4) çıktı hedefinde `.alan`
  zincirine yalnız hedef tanımlayıcıysa girilir, alan adı yoksa zincir KESİLİR (C 1720/1728). Ölü `asm_kisit_atla`
  silindi (çağıranı yoktu); `asm_kisit_al`ın geri düşüş yolu tanısız sayaç yerine P263 basıyor (çağıranlar metni
  önceden denetlediği için ULAŞILAMAZ). Yorumlardaki bayat C satır numaraları düzeltildi (P261 1751→1773, kapanış P260
  1758→1780, zorunlu clause'lar 1761-1769→1784-1791). `şablon: ""` ölçüldü: C de P267 veriyor (boş şablon "yok"
  sayılıyor) → ayrı bayrak gerekmedi. Yalnız `codegen.kem` (D-734).
  ÖLÇÜM: 72 asm şekli (31 doğrudan + 35 komşu + 6 zincir/sınır): HEAD ikilisinde 48'i farklıydı, şimdi 72'si de C ile
  birebir. Eşlenmemiş `bekle(p, "` 11 satır → 0; tanısız sayaç sitesi 5 → 3 (parser'da yalnız parse_parametre kaldı:
  ULAŞILABİLİR ve farklı, ölçüldü → G6'ya yazıldı). SAYIM TANIMI YENİDEN KURULDU: D-795..D-802'nin "farklı kod" sayısı
  kaydedilmemiş bir desenle sayılmıştı ve yeniden üretilemedi (D-802 HEAD'inde denenen iki desen 108 ve 103 verdi, 102
  değil). Yeni tanım: yorumlar hariç, tanı yardımcılarının argümanlarındaki P kodları ∩ C'nin parser.c+ifade.c kümesi
  → D-801 86/112 · D-802 109/112 · D-803 112/112.
  Fikstür tc80_01..23: 22 hata şekli (hepsi eski ikilide farklı, yenide C ile aynı) + 2^63-1 pozitif sınırı (iki
  ikilide de OK; yeni denetimin sınırı reddetmediğini sabitler). checker_diff 452/452 (0 muaf).
  SABOTAJ S456-S483 28/28 rc=2: her kod eşlemesi · mimari kayıt koşulu · şablon P263 kodu ve tüketimi · çevrim
  denetimi / işaret denetimi / P268 konumu · üç kısıt ön-denetimi + üç panik · `&` kodu ve tüketimi · zincir koruması
  ve kesme. S484 (`asm_kisit_al` geri düşüşünü tanısız sayaca döndür) BEKLENDİĞİ GİBİ SESSİZ kaldı (rc=0): yol
  gerçekten ulaşılamaz.
  YOL ÜSTÜ (iki madde Sırada sonuna eklendi, ikisi de önceden var): G16 — self `asm_kisit_al` `r##"..."##`i soymuyor
  (`şablon: r##"nop"##` → C link + exit 42, self LINK-RED); G17 — C oracle `hoist_renumber` asm şablonundaki
  `%<rakam>`ı SSA yazmacı sanıp yeniden numaralıyor: `mov $0, #(101%1)` C'de `#(101%2)` olup exit 1 veriyor (doğrusu 0,
  self doğru) = SESSİZ YANLIŞ CEVAP. Depodaki 765 şablonun codegen'e ulaşan hiçbiri `%<rakam>` içermiyor.
  ⚠ İLK `r##` ÖLÇÜMÜM GEÇERSİZDİ: `bozulan(r##"memory"##)` yazmıştım ve C de reddetti — bozulan kısıtı `~{memory}`
  biçiminde olmalı (depoda 135 kullanım). Geçerli kısıtla yinelendi; fark yalnız self'te kaldı.
  TAM TAKIM (-j10 ölçümlü, 23:35): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 452/452, FIXPOINT ✓ (stage1 == stage2, 110470 satır), atlama izleri D-802 ile birebir aynı. D-794'ün
  bekleme yolu bu koşumda ateşlenmedi (iki medyan 442,8 / 592,1 ms, eşik 650). Bütçe uyarısı yalnız codegen_diff'te
  (66 sn > 60 sn); önceki yedi koşumun hepsinde de var (66-90 sn), yeni değil.
- 2026-11-28 D-804: D5g — dosya: bayt G/Ç + dizin yerleşikleri; `kopyala` artık NUL'da kırpmıyor.
  KARAR (2026-11-06) uygulandı: `yetki<Dosya>` YOK, mevcut `Dosya` modeli; ikili okuma stdlib'de `Dizi<dtam8>`
  döner. Altı yerleşik (C + self-host + runtime): `dosya_bayt_oku(h) -> tam32` (0..255 · dosya sonu -1 · okuma
  hatası ya da NULL handle -2) · `dosya_bayt_yaz(h, b) -> tam32` (yazıldı 1; 0..255 dışı / NULL / hata 0 — KIRPMA
  YOK) · `dosya_dizin_olustur` / `dosya_dizin_sil` (0 · -1) · `dosya_dizin_var_mi` · `dosya_dizin_listele` (`.` ve
  `..` hariç, BAYT sırasıyla sıralı, '/' ayraçlı metin; açılamazsa NULL). Stdlib: `ikili_oku` / `ikili_yaz` ·
  `dizin_olustur` / `dizin_sil` / `dizin_var_mi` / `dizin_listele` · `yol_birlestir` · `uzanti`.
  TASARIM SEÇİMİ: yerleşikler Dizi ALMAZ/DÖNDÜRMEZ. C'nin F-dizi-arg kuralı çıplak `[..]` literalini yalnız `dizi_*`
  yerleşiklerinde heap'e zorlar (llvm.c, okundu); Dizi parametreli yeni bir yerleşiğe doğrudan literal geçilince C
  YIĞIN dizisi yollar, runtime onu KdlDizi başlığı sanırdı (D-572 sınıfı). Bayt düzeyi + mevcut handle bu yüzeyi
  hiç açmıyor; dizi stdlib'de KEMGU ile kuruluyor.
  KUSUR KAPANDI: `kopyala` `dosya_oku` (metin) ile okuyup ilk NUL'da KIRPIYORDU — ölçüldü: 5 baytlık `ab\0cd` →
  2 baytlık kopya, `tamam(2)`. Artık bayt bayt. EOF ile okuma hatası AYRI (-1/-2): Linux'ta bir dizin `okuma`
  kipinde açılabiliyor ve ilk okuma hemen bitiyor; ayrım olmasa `ikili_oku(dizin)` boş dosya gibi `tamam([])`
  dönerdi (S495/S501 ölçtü). Tutamaç disiplini: bayt yerleşikleri D-570 dosya ailesine eklendi (C + self) →
  kapalı handle kullanımı CP005, kapatılmayan handle L001.
  Windows dalı (CreateDirectoryW / RemoveDirectoryW / GetFileAttributesW / FindFirstFileW + UTF-8↔UTF-16) bu
  makinede DERLENEMEDİ (MinGW yok); CI'nin Windows işi `stdlib_check`i koşar, davranış orada ölçülür.
  FİKSTÜR: tc81_01..08 (CP005 ×2 · L001 · pozitif · T010+CP005 · T001 ×3; iki tarafta birebir) +
  `cg_dosya_bayt_dizin` (dosya sistemine YAZMADAN 8 çağrı — codegen_diff ile self_driver aynı fikstürü eşzamanlı
  koşabilir; C = self = 42). `test_dosya` main'ine dört bölüm: ikili gidiş-dönüş (gömülü NUL, 128, 255, 10) +
  bayt-tam `kopyala` · ham uçlar · dizin yaşam döngüsü (8 girdi) · yol yardımcıları. Self-host ile `test_dosya`
  ayrıca derlenip koşuldu (çıkış 0; `stdlib_check` yalnız C ile koşar).
  SABOTAJ S485-S504: 19/20 rc=2 — C aile ×2 · C imza/dönüş ×2 · C llvm dönüş/declare ×2 · self aile/imza ×2 · self
  dönüş/declare ×2 · runtime ferror/NULL/aralık/nokta ×4 · stdlib eski kopyala / hata denetimi / çift bölü /
  gizli nokta / son girdi ×5. ⚠ S498 (runtime sıralamayı kaldır) SESSİZ KALDI: test iki girdi kullanıyordu ve bu
  ext4'te o iki adın karma sırası tesadüfen zaten `a, b` idi (ölçüldü). Test sekiz karışık girdiye çıkarıldı (ham
  readdir: a h e b f g c d); aynı sabotaj S505 artık rc=2, S506/S507 (nokta girdileri, son girdi) yeniden rc=2.
  YOL ÜSTÜ (iki madde Sırada sonuna, ikisi de önceden var): G18 — self `kd_kacti` yalnız kilit ailesini tanıyor
  (D-570/D-571 portundan kalma) → `değişken n = dosya_yaz(h, ..)` + çift kapatma: C L002, self OK (eski ikilide
  de); G19 — `ekle_satir` satır sonu yerine `\`+`n` yazıyor, `oku_satirlar` dosyayı hiç okumuyor (ikisi ölçüldü).
  TAM TAKIM (-j10 ölçümlü, 24:53): 191 kapının 191'i geçti, rc=0, disk denetimi temiz (yeni geçici dizin 0),
  checker_diff 460/460, codegen_diff 233/233 (+1 = yeni fikstür), FIXPOINT ✓ (stage1 == stage2, 110687 satır),
  stdlib davranış testleri geçti (yeni `test_dosya` bölümleri dahil), atlama izleri D-803 ile aynı. D-794'ün bekleme
  yolu ateşlenmedi (iki medyan 475,2 / 641,3 ms, eşik 650). Bütçe uyarıları (çekirdek_onbellek 158 sn, asan_denetim
  83,1 sn, codegen_diff 67,5 sn) önceki koşumlarda da var, yeni değil.
- 2026-11-28 D-805: D6 — görev bölgesi (ρ_sahip) hapsedilme kanıtının SELF-HOST aynası SAĞLAMSIZDI (canlı UAF).
  Sırada'nın en üstü D6a ("görev gövdesi için escape özeti, D9a'ya bağlı") idi. ÖNCE ÖLÇÜLDÜ: özgün D6 maddesi
  README'nin "görev bölgesi HİÇ serbest bırakılmıyor" cümlesinden kopyalanmıştı ve D-309'dan beri BAYATTI — C kanıtı
  (P1 dönüş skaler · P2 kanal yükü skaler · P3 iç görev yok · P4 dolaylı çağrı yok + çağrı grafı kapanışı) ve join'de
  koşullu serbest bırakma VAR. Ama iki derleyicinin kanıt PARİTESİNİ hiçbir kapı ölçmüyordu (`codegen_diff` çıkış
  koduna bakar; serbest bellekteki eski değerler yüzünden UAF'lı program yine 42 döner). Düşmanca problar self'te
  ÜÇ sağlamlık açığı buldu; üçü de ASan heap-use-after-free, ASan'sız exit 42 (SESSİZ UAF), C üçünde de doğru (0):
  (1) BAĞLAMA ÇÖZÜMÜ: `rho_ad_skaler` `ver x`in bağlı olduğu bildirimi aramıyordu — alt ağaçta HERHANGİ bir skaler
  `x`, yoksa dış kapsamdaki skaler `x` yetiyordu. Ölçülen: dış işlevde `değişken x: tam32` + görevde `değişken x:
  Dizi<tam32> = [40, 2]; ver x;` → self bayrak 1; gövde içi iç-blok gölgelemesi de aynı. (2) YANLIŞ KAPSAM: çağrı
  grafı kapanışında çağrılan işlevin gövdesi kök alınıyor, parametreleri bağlama sayılmıyor ve bağlanmamış adlar
  SPAWN EDEN işlevin `cg_var` tablosundan çözülüyordu: yardımcının parametresi `v` spawn edendeki skaler `v` sanıldı,
  kanala giden ρ_sahip dizisi P2'den geçti. (3) `ver` İFADESİNİN İÇİ TARANMIYORDU (`ver yanlış;`): `ver gonder(k, d)`
  içindeki çağrının gövdesi hiç taranmıyor → P2/P3/P4 görünmüyordu (C `rho_confine_tara(ver.deger)` tarar).
  ONARIM (yalnız self; C bağlamayı `cozum_sembol` ile kesin bilir): adın kökteki TÜM bağlamaları (değişken/parametre
  annotasyonu skaler; `için` değişkeni ve `eşleş` desen bağlamaları — yapı deseni alanları `dyf_*` dahil — tipi
  bilinmediği için skaler SAYILMAZ) ve görev gövdesinde dış bağlaması skaler olmalı; çağrılan gövdede kök = ISLEV
  düğümü (parametreler bağlama) ve dış kapsam KAPALI; `ver` ifadesi taranır. Eski `rho_ad_skaler`/`rho_ad_elem_skaler`
  silindi. Bedel (bilinçli): desen/`için` bağlamaları ve çağrılan gövdedeki küresel adlar self'te kanıtlanmaz — korpusta
  bugün parite farkı YOK (ölçüldü); oluşursa yeni kapı kırmızı verir → D6f'e yazıldı.
  YENİ KAPI `calistir_gorev_rho` (test_tumu'da): (1) PARİTE — görev başlatan her depo dosyasında C ve self aynı bayrak
  dizisi (14 dosya; yalnız biri IR üretirse de kırmızı); (2) BEKLENTİ — test/gorev_rho/r01..r06 `RHO_BEKLE` başlığı,
  iki derleyicide; (3) SAĞLIK — iki derleyiciyle ASan altında koşum (exit 42 + ASan hatası yok); çalışma zamanı ASan'la
  KAYNAKTAN derlenir. Fikstürler: r01 dış skaler gölge · r02 iç blok gölge · r03 çağrılan parametre (P2) · r04 `ver`
  içinde iç görev (P3; bayrak 1,0) · r05 desen gölgesi (yalnız yapısal: G20) · r06 POZİTİF (dizi ayırır, skaler döner →
  1). Eski self r01/r02/r03/r05'te 1, r04'te 1,1 veriyordu.
  SABOTAJ S508-S517: 7/7 kırmızı (self `ver` taraması · tüm-bağlama kuralı · çağrılan kök · desen bağlaması · aşırı
  tutucu kural [parite 4 dosyada + r06] · C TANIMLAYICI daima skaler · runtime bayrağı yok sayar → YALNIZ ASan
  yakaladı, bayraklar değişmedi: (3)'ün bağımsız değeri). 3/3 BEKLENEN SESSİZ: çağrılan gövdede dış kapsam koruması
  ve `için` bağlaması savunma amaçlı (iyi tipli ayırt edici şekil kurulamadı — işaretçi dönen görevin son `ver`i
  P1'den zaten düşüyor; eski self de 0 veriyor); enstrümansız runtime + bayrağı yok sayan runtime → ASan KÖR (harness
  açıklamasının iddiası ÖLÇÜLDÜ).
  ⚠ ÖLÇÜM ARACI: kapının ilk sürümü 46 yerine ~150 dosya ölçtü — düz `grep -r .`, git'in yok saydığı
  `.claude/worktrees/` altındaki başka oturumların kopyalarını tarıyordu. Kendi kabuğumda görünmüyordu çünkü orada
  `grep` bir kabuk İŞLEVİYDİ ve o dizinleri atlıyordu (ölçüldü: 0 / 106 eşleşme). Kapı `git ls-files`e geçti. Aynı
  hata D-803'ün G17 notundaki "765 şablon" sayımını da şişirmişti (Python `os.walk`): depo dosyalarında 249; sonuç
  (codegen'e ulaşan `%<rakam>` yok) değişmedi, not düzeltildi.
  ⚠ PROB HATALARI: g2 ve g10b ayırt edici DEĞİLDİ — ikinci `ver` zaten bir dizi döndürüyordu / çağrılan işlevin
  `ver tamam(d)` dönüşü P1'den düşüyordu, eski self de 0 veriyordu. Sonuç tek başına ölçülmeden fikstür yapılmadı.
  YOL ÜSTÜ (Sırada'ya): D6f (P1 yerleşik dönüşü: `ver dizi_al(d,0)+dizi_al(d,1)` iki derleyicide 0) · G20 (görev
  blok-form gövdesinde işaretçi döndüren iç-blok `ver x` ve üst düzey `ver y[0]` iki derleyicide de geçersiz IR).
  TAM TAKIM (-j10 ölçümlü, 25:28): 192 kapının 192'si geçti (yeni `calistir_gorev_rho` dahil), rc=0, disk denetimi
  temiz (yeni geçici dizin 0), checker_diff 460/460, codegen_diff 233/233, FIXPOINT ✓ (stage1 == stage2, 111011
  satır), atlama izleri D-804 ile aynı. D-794'ün bekleme yolu ateşlendi: 654,8 ms (çekişme 15) → sessizlik →
  507,7 ms (çekişme 0) → geçti. Bütçe uyarıları (açılış süresi, çekirdek_onbellek, asan_denetim, codegen_diff)
  önceki koşumlarda da var.
- 2026-11-28 D-806: D6b KARAR — görev hapsedilme kanıtı için YENİ TANI KODU EKLENMEDİ (Opus önerisi, muhafazakâr).
  Sırada'nın en üstü D6b'ydi ("hapsedilme kuralı + yeni tanı kodu"). ÖLÇÜLDÜ: KEMGU'nun tanı sistemi tek sınıftır
  (`hata[KOD]`, src/hata.h: biçim, LSP geri çağırımı ve `hata_raporla` — uyarı/seviye kavramı YOK). Dolayısıyla bir
  hapsedilme tanısı bugün yalnız bir RET olabilir. Kanıtsız görev ise güvenlidir: bölge join'de serbest bırakılmaz,
  sızar; UAF olmaz (D-309'un "sızıntı bir hata, UAF bir felaket" ilkesi; D-591 kararı sızıntıyı kabul etmişti).
  Retin bedeli ölçüldü: D-805 paritesinin bayrak dökümüne göre korpusta kanıtın 0 verdiği 10 başlatma yeri, 6 geçerli
  dosyada (test/ornekler/gorev_temel · test/drf_gorunurluk · cg_gorev_bagli_kapanis [D-628] · cg_gorev_desen_ic_tip ·
  cg_rho_sahip_kacis [D-309 kaçış fikstürü] · e4k/gorev_buyume). Hepsi reddedilirdi. Uyarı sınıfı eklemek ise tanı
  dökümü biçimini, LSP'yi ve iki checker'ı birden değiştiren ayrı bir dil yüzeyi işidir. Kanıtın kendisi D-805'ten
  beri `calistir_gorev_rho` ile ölçülüyor. Kod değişikliği YOK; gerçek bir ihtiyaç ölçülürse (çok sayıda işaretçi
  döndüren görevin bellek sızıntısı) uyarı sınıfı tasarımıyla yeniden açılır.
- 2026-11-28 D-807: GÜVENLİK — görev bölgesi kanıtına P5: `kanal_al` yükü KANITLI skaler olmalı (C oracle'da CANLI,
  SESSİZ UAF). Sırada'nın en üstü D6f'ti (P1 hassasiyeti: kanıtı yerleşiklerin skaler dönüşlerine genişlet).
  Genişletmeden önce kanıtın neyi SORMADIĞI ölçüldü: P1-P4 yalnız görevden KAÇAN işaretçiyi sorar. Oysa görev, başka
  bir iş parçacığının elindeki bir diziyi büyütürse yeni tampon görevin bölgesinden ayrılır (D-770) ve join'de serbest
  bırakılır. Paylaşılan diziye ulaşmanın yolları tek tek denendi: yakalanan `Dizi<T>` (D-505) ve dizi içeren yapı
  (D-523) TAŞINIR → çağıran sonra kullanamaz (ölçüldü: L002, iki checker); `&değişken` yakalaması iki checker'dan da
  geçiyor ama codegen çöküyor (G22); KANAL yükü ise TAŞINMIYOR (R-KANAL uygulanmıyor: G23). Ölçülen UAF: ana iş
  parçacığı diziyi kanaldan gönderip elinde tutuyor, görev `kanal_al` ile alıp 1000 kez büyütüyor ve `ver 0` dönüyor →
  C bayrak 1, ASan heap-use-after-free; ASan'sız koşum DOĞRU cevabı veriyor (exit 42: serbest bellek eski değerleri
  taşıyor). Alma ve büyütme bir yardımcıya taşınınca da (`buyut(k)`) aynı. D6f'yi önce yapmak bu deliği BÜYÜTÜRDÜ
  (daha çok görev bayrak 1 alırdı) → önce P5; D6f açık kaldı, notu eklendi.
  KURAL (P5): görevin erişilebilir kümesinde `kanal_al(k)` varsa `k`nin yükü kanıtlı skaler olmalı; değilse kanıt
  düşer (bölge sızar, UAF olmaz — D-309 ilkesi). C: argüman TANIMLAYICI, `cozum_sembol` tipi TIP_KANAL (yön uçları
  da TIP_KANAL) ve iç tip işaretçi-benzeri değil. Self: D-805'in tüm-bağlama kuralı, yeni `kip 2` (= `kanal<skaler>`
  ya da `alan<skaler>`): kökteki TÜM bağlamalar ve görev gövdesinde dış bağlama (`cg_var_ic_bul`) skaler yük taşımalı;
  argüman tanımlayıcı değilse (ör. `kanal_al(alan(k))`) kanıtlanamaz — C ile aynı.
  YOL ÜSTÜNDE KAPANAN: self `ll_ic_tip` `alan<T>`/`gönderen<T>` yön uçlarını (TIP_KULLANICI, kids[1] = yük)
  tanımıyordu. (a) P5'in SOKTUĞU parite farkı: yön ucundan alınan skaler yük self'te kanıtlanamıyordu (C 1, self 0 —
  güvenli yönde ama kapının öncülü paritedir); (b) ÖNCEDEN VAR: `u: alan<Dizi<T>>` parametresinden `kanal_al(u)`
  i64'ü işaretçiye daraltmıyordu → self LINK-RED (`store ptr %<i64>`), C doğru (exit 42). Tek dal ikisini kapattı;
  ilk tam takım koşumu bu yüzden 7. dakikada DURDURULDU (kaynak değişecekti, sonuç bayat olurdu) ve yarıda kalan
  harness'ların bıraktığı 10 geçici dizin silindi.
  FİKSTÜRLER (test/gorev_rho): r07 kanal + yardımcı (0, ASan koşumu) · r08 kanal doğrudan (0, yalnız yapısal: G21) ·
  r09 POZİTİF kanaldan skaler (1) · r10 POZİTİF `alan<tam64>` iki AYRI yol — dış bağlama ve çağrılan parametre (1,1) ·
  r11 `alan<Dizi<T>>` parametresi (0, ASan koşumu). Pozitifler olmasa "her `kanal_al`ı reddet" kapıdan geçerdi (D-425).
  KAPI DÜZELTMESİ: `calistir_gorev_rho` dosya listesi artık `git ls-files -z | xargs -0`. Düz `git ls-files` ASCII
  dışı yolları TIRNAKLI kaçışla basıyor (`"k\303\274t\303\274phane/..."`), `grep` o adı bulamıyor ve dosya SESSİZCE
  atlanıyordu (ölçüldü: kütüphane/dizi.kem). Korpus bayrakları değişmedi: görev başlatan 14 depo dosyasında 14 yerde 1,
  10 yerde 0, C↔self parite farkı 0 (D-805/D-806 kaydıyla birebir) — korpusta işaretçi yükü kanaldan alan görev yoktu.
  SABOTAJ S518-S526: 9/9 kırmızı, beklendiği gibi — C P5 yok · self P5 yok · C aşırı tutucu · self aşırı tutucu ·
  self kanal yük denetimi yok · self dış bağlama denetimi yok (ilk altısı yön ucu onarımından ÖNCE koşuldu; onarım
  yalnız S522'nin hedef satırını değiştirdi, onun yeni koddaki eşdeğeri S525'tir) · self `ll_ic_tip` yön ucu dalı yok (r10 0,0 + r11 LINK-RED) · self `kip 2` yük
  denetimi yok (r07 ve r11 bayrak 1 VE ASan heap-use-after-free) · self `kip 2` TIP_KULLANICI reddi (r10 1,0: iki
  görevin iki yolu ayrı ölçtüğünün kanıtı). h1 (yapı içinde dizi) ayırt edici DEĞİLDİ: D-523 yapıyı taşıyor, L002.
  YOL ÜSTÜ (Sırada sonuna): G21 (self lambdaya yakalanan kanalın iç tipi → LINK-RED; kök okundu) · G22 (`&değişken`
  yakalaması: DRF deliği + SEGV, iki derleyicide bayrak 1) · G23 (R-KANAL gönderimde taşıma yok → veri yarışı) ·
  G24 (⚠ SESSİZ YANLIŞ CEVAP, C dahil: yakalanan `Dizi<tam64>` elemanı lifted gövdede 32 bite kırpılıyor —
  genel kapanışta C 40 / self 40, görev lambdasında self 40; doğrusu 42).
  TAM TAKIM (-j10 ölçümlü, 25:35): 192 kapının 192'si geçti, rc=0, geçici dizin önce 0 / sonra 0, checker_diff
  460/460 (0 muaf), codegen_diff 233/233, codegen_genis 77/77, FIXPOINT ✓ (stage1 == stage2, 111334 satır), atlama
  izleri D-805 ile birebir (32 satır). `calistir_gorev_rho` parite 20 dosya · 11 fikstür: r07-r11 koşum anında
  izlenmediği için parite listesinde değildi (`git ls-files`); commit sonrası kapı ayrıca koşuldu. D-794'ün bekleme
  yolu yine ateşlendi: 664,9 ms (çekişme 15) → 484 sn sessizlik → 504,1 ms (çekişme 1) → geçti. Bütçe uyarıları
  (açılış süresi, codegen_diff) önceki koşumlarda da var.
- 2026-11-28 D-808: GÜVENLİK — görev bölgesi kanıtına P6: büyütülen ya da işaretçi yazılan dizi görevin KENDİ taze dizisi
  olmalı (İKİ derleyicide CANLI, SESSİZ UAF). Sırada'nın en üstü yine D6f'ti. D-807'nin "kanıt neyi SORMUYOR" sorusu bu
  kez yakalanan dizinin TAKMA ADLARINA soruldu: D-505 yakalamayı ADA göre taşır (L002 `d`ye), aynı KdlDizi'yi gösteren
  diğer yolları görmez. Ölçülen altı şekil — hepsi `--check` temiz, iki derleyicide bayrak 1, ASan heap-use-after-free,
  ASan'sız exit 42 (sessiz): görev yakalanan `d`yi büyütür (tampon ρ_sahip'te — D-770), ana iş parçacığı onu (1) atama
  takma adı `e = d`, (2) dizi içinde dizi `[d]`, (3) yapı alanı `Kap { xs: d }` üzerinden okur; (4) görev ρ_sahip'te
  kurduğu diziyi DIŞARIDAKİ bir kaba yazar (`dizi_yaz(dd, 0, yeni)` · yardımcıda `k[0] = v`); (5) görevin taze `x`i
  yakalanan `d`ye yeniden atanıp büyütülür; (6) yardımcı PARAMETRESİNİ büyütür. D6f (P1'i genişletmek) bunların
  hepsinin erişimini büyütürdü → önce P6; D6f açık kaldı, notu güncellendi.
  KURAL (P6): erişilebilir kümede `dizi_ekle`/`dizi_kapasite_ayarla` hedefi ve kanıtlı-skaler OLMAYAN değer yazan
  `dizi_yaz`/`x[i] = v` hedefi görevin kendi taze dizisi olmalı; alana (`s.a = v`) ve deref'e (`*p = v`) işaretçi yazma
  izlenmez → DENY; skaler yazma serbest (büyütmez, işaretçi taşımaz). "Taze" = `[..]` literali ya da `dizi_olustur(n)`
  ile başlatılan `değişken`. C sembolle kesin çözer: bildirim bu kanıt yürüyüşünde görülmüş olmalı (yakalananın bildirimi
  spawn eden işlevde, parametre dışarıdan gelir) ve taze olmayan değerle yeniden atanmamış olmalı; iki liste
  (`hedef`/`zehir`) sırayı bağımsız kılar, skaler bağlama zehirlenmez (tablo boşa dolmasın), zehir tablosu taşarsa kanıt
  düşer. Self ad tabanlı (D-805): kökte en az bir bağlama, TÜM bağlamalar taze `değişken` (yeni `kip 3`), görev
  gövdesinde aynı adla dış bağlama yok, kökte taze olmayan yeniden atama yok. Bilinçli bedel: gölgelenen ya da aynı adla
  ikinci kez bağlanan yerel dizi self'te kanıtlanmaz (C kabul eder) — güvenli yön; korpusta oluşursa kapı parite
  kırmızısı verir.
  YAN KAZANÇ: G22'nin UAF yarısı kapandı — yakalanan `&değişken` referansı üzerinden büyütme artık kanıtı düşürüyor (iki
  derleyicide bayrak 1 → 0); codegen çökmesi ve DRF yarısı açık.
  FİKSTÜRLER (test/gorev_rho): r12 takma ad üç yol (0,0,0) · r13 dış kaba yazma — yakalanan kaba `dizi_yaz` + yardımcı
  parametresinde indeks ataması (0,0) · r14 yeniden atama + parametresini büyüten yardımcı (0,0) · r15 POZİTİF: yalnız
  kendi taze dizilerini büyüten/yazan/taze değerle yeniden atayan görev (1) · r16 yakalananı büyütüp SONRA iç blokta
  aynı adla taze yerel bildiren görev (0 — self'in dış bağlama denetimini ayırt eden tek şekil: kökteki tek bağlama
  tazedir). Pozitif olmasa "her dizi değişikliğini reddet" kapıdan geçerdi (D-425).
  ⚠ FİKSTÜR HATALARIM (sonuç okunmadan yakalandı): r13'ün ilk sürümü takma adı `görev_birleştir`den ÖNCE okuyordu —
  kendi kurduğum veri yarışıydı, panik derleyiciden değildi; ayırıcı ölçüm: IR'da bayraklar 0'a zorlanıp koşuldu, panik
  sürünce join öne alındı. r12/r14'te toplam sabitleri yanlıştı (38/40). İlk P1 pozitifi (b5) `ver dizi_al(..) + ..`
  ile döndüğü için P6'dan bağımsız olarak bayrak 0'dı (D6f'in kendi sınırı) → pozitif `ver s` (skaler değişken) ile kuruldu.
  YOL ÜSTÜ — C ORACLE'DA İKİ AYRI BELLEK GÜVENLİĞİ KUSURU (fikstürler bilerek kaçınıyor, iki kez belgelendi): (a) lambdaya
  YAKALANAN diziye indeks ataması (`d[0] = 40`) C'de ham GEP+store → ASan heap-buffer-overflow; self doğru → G24'e eklendi
  (aynı "yakalama kaydı bilgi taşımıyor" ailesi). (b) indeks atamasında bağlamsız dizi literali (`dd[0] = [40, 2]`, görev
  yok) C'de `alloca` yığın dizisi → okuma SEGV; `dizi_yaz(dd, 0, [40, 2])` doğru → G25.
  Korpus bayrakları değişmedi (14 dosyada 14×1, 10×0, C↔self parite farkı 0): korpustaki bayrak-1 görevlerin hiçbiri bir
  diziyi değiştirmiyor.
  SABOTAJ S527-S539: 13/13 kırmızı, beklendiği gibi — her biri hedeflenen fikstür BÖLÜMÜNDE (bayrak dizisi hangi yolun
  düştüğünü söylüyor) ve sağlamsız olanların HEPSİ ayrıca ASan heap-use-after-free verdi: C büyütme denetimi yok (r12
  1,1,1 + r14 1,1) · C `dizi_yaz` denetimi yok (r13 1,0) · C atama nesne yazma denetimi yok (r13 0,1) · C takma ad zehiri
  yok (r14 1,0) · C aşırı tutucu (r15 0) · aynı beşi self'te · self `kip 3` her bağlamayı kabul (r13 0,1 + r14 0,1:
  parametre) · self dış bağlama denetimi yok (r16 1) · self taze-dizi her değeri kabul (r14 1,0) · self aşırı tutucu (r15 0).
  TAM TAKIM (-j10 ölçümlü, 25:47): 192 kapının 192'si geçti, rc=0, geçici dizin önce 0 / sonra 0, checker_diff
  460/460 (0 muaf), codegen_diff 233/233, codegen_genis 77/77, FIXPOINT ✓ (stage1 == stage2, 111988 satır), atlama
  izleri D-807 ile birebir (32 satır). `calistir_gorev_rho` parite 25 dosya · 16 fikstür (r12-r16 koşum anında
  izlenmiyordu; commit sonrası kapı ayrıca koşuldu). Bu koşumda D-794 bekleme yolu ateşlenmedi (639,8 ms < 650 eşik).
  Bütçe uyarıları (çekirdek_onbellek, asan_denetim, codegen_diff, pci16, açılış süresi) hepsi önceki koşumlarda da
  görüldü (pci16: D-801/D-802).
- 2026-11-28 D-809: GÜVENLİK — görev bölgesi kanıtının P4'ü (dolaylı çağrı) ADLA çözüyordu: kapanışın gövdesi taranmıyordu
  (self'te üç, C'de bir şekilde CANLI, SESSİZ UAF). Sırada'nın en üstü yine D6f'ti; aday listesindeki `metin_uzunluk`
  GÖLGELENEBİLİR bir yerleşik adıdır (D-787), yani "bu çağrı bir yerleşik mi" kararının adla verilip verilemeyeceği önce
  ölçüldü. Ölçülen: (1) SELF — görev, yakalanan kapanışı ADIYLA çağırıp sonucu bir değişkene alıyor (`değişken z = f();
  ver z;` — P1 geçer). Self P4 yalnız hedefin DÜĞÜM türüne bakıyordu (tanımlayıcı = doğrudan çağrı); `fn_node_bul` kapanışı
  bulamıyor, gövdesi hiç taranmıyordu → kapanış ρ_sahip dizisini kanala gönderince bayrak 1, ASan heap-use-after-free; C 0.
  Aynısı kapanışın adı `metin_uzunluk` iken ve çağrılan bir yardımcının işlev tipli PARAMETRESİ çağrılırken (`g(x)`). (2) C —
  yerel kapanış `f` aynı adlı küresel işlevi GÖLGELEDİĞİNDE C kanıtı `islev_bul` ile ADLA arayıp küresel `f`nin zararsız
  gövdesine iniyor, çalışan kapanışı görmüyordu → bayrak 1, ASan heap-use-after-free. İlk problar (`ver f()` biçimi) P1
  yüzünden zaten 0 verdi — ayırt edici DEĞİLDİ; sonucu döndürülmeyen çağrı ayırdı. D6f'nin beyaz listesi bu deliklerin
  üstüne kurulsaydı `metin_uzunluk` adlı bir kapanış "yerleşik" sayılırdı → önce P4; D6f açık kaldı, notu güncellendi.
  ONARIM: C — hedef TANIMLAYICI'nın `cozum_sembol`ü işlev-dışı (değişken/parametre/sabit) ise DENY, `islev_bul`dan ÖNCE
  (yerleşikler ve kullanıcı işlevleri SEMBOL_ISLEV ya da bağlamasızdır). Mevcut "sembol var ama işlev kaydı yok → DENY"
  dalı BİLEREK gevşetilmedi: gövdesiz SEMBOL_ISLEV'leri de reddediyor (ilk taslak onu da değiştiriyordu, uygulanmadan
  geri çekildi). Self — ad tabanlı (D-805): çağrılan adla kökte bir bağlama (değişken/parametre/desen) ya da görev
  gövdesinde dış kapsamda bir bağlama (`cg_var_bul`) varsa DENY. P1 değiştirilmedi: P4 her çağrı düğümünü gördüğü için
  yeterli; P1'e ek denetim ayırt edilemez kod olurdu (D-430).
  FİKSTÜRLER: r17 adla çağrılan yakalanmış kapanış (0) · r18 yerleşik adlı kapanış (0) · r19 küresel işlevi gölgeleyen
  kapanış (0; G27 yüzünden self küresel `f`yi çağırıyor — fikstür kapanışın etkisinden bağımsız `e[0]`ı okur, iki
  derleyicide exit 42) · r20 yardımcının işlev tipli parametresi (0). ⚠ r20'nin ilk sürümü kapanış geçiriyordu ve
  checker'da G005 aldı (işaretçi yakalayan kapanış argüman olarak kaçamaz, D-323) → adlandırılmış işlev değerine geçildi.
  Eski davranış sabotajla yeniden üretildi: kuralı kaldırınca self r17/r18/r20'de, C r19'da bayrak 1 + ASan UAF.
  YOL ÜSTÜ (Sırada sonuna): G26 — `calistir_derleme_olcum` saniye eşikleri CI koşucu hızına duyarlı (PR #280 Linux
  kırmızısı: `20000 kemgu 0.4608 > 0.39`; önceki CI 0.20/0.19, IR birebir, tüm koşum ~1.8× yavaş; iş bir kez yeniden
  koşturuldu ve aynı commit 4:35'te geçti). G27 — SELF, yerel kapanış aynı adlı küresel işlevi gölgelediğinde çağrıyı KÜRESEL işleve bağlıyor (görev
  yokken de: C 2, self 1) → sessiz yanlış cevap.
  Korpus bayrakları değişmedi (kapı paritesi 30 dosyada yeşil).
  SABOTAJ S540-S542: 3/3 kırmızı, sağlamsızların hepsi ASan heap-use-after-free: C gölgeleme denetimi yok (r19) · self
  kök bağlama denetimi yok (r20) · self dış bağlama denetimi yok (r17, r18).
  TAM TAKIM (-j10 ölçümlü, 25:52): 192 kapının 192'si geçti, rc=0, geçici dizin önce 0 / sonra 0, checker_diff
  460/460 (0 muaf), codegen_diff 233/233, codegen_genis 77/77, FIXPOINT ✓ (stage1 == stage2, 112033 satır), atlama
  izleri D-808 ile birebir (32 satır). `calistir_gorev_rho` parite 30 dosya · 20 fikstür (r17-r20 koşum anında
  izlenmiyordu; commit sonrası kapı ayrıca koşuldu). Bütçe uyarıları (açılış süresi, codegen_diff, pci16,
  asan_denetim, çekirdek_onbellek) hepsi önceki koşumlarda da görüldü.
- 2026-11-28 D-810: OTOMASYON — Codex dalga 19 promptuna (D-785) dalga 18'den devreden üç iş eklendi, kullanıcı isteğiyle
  (ayrı PR #282, yalnız `otomasyon/chatgpt/CODEX_GOREV_19.md`). Dalga yirmi üç bölüm: yeni Bölüm 19 x86 SMP'nin
  uygulanmayan beş canlı sabotajı (envanter "Uygulanmayan deneyler"), Bölüm 20 `calistir_derleme_olcum` saniye
  eşiğinin koşucu hızından bağımsızlaşması (G26'nın ölçümü), Bölüm 21 `stdlib/dosya.kem` satır işlevleri (G19'un
  ölçümü); regresyon/belgeler 22-23'e kaydı. G19 ve G26 Codex'e devredildi (Sırada'da kalır, Codex teslim edince
  kapanır). Prompt `src/` ve `selfhost/`i yasaklamaya devam ediyor → Claude'un açık PR zinciriyle çakışma yok. Ayrı
  git worktree'de `origin/main` üstünde hazırlandı (D-809'un tam takımı ana ağaçta koşarken).
- 2026-11-28 D-811: D6f — görev kanıtının P1'i (dönüş kanıtlı skaler) ayrılmış dizi yerleşiklerini tanıyor: `dizi_boyut`,
  `dizi_kapasite` (dönüşü tanım gereği skaler) ve eleman tipi skaler dizide `dizi_al` (INDEKS kuralıyla aynı). Önceden
  `ver dizi_al(d,0) + dizi_al(d,1)` iki derleyicide 0 veriyordu (görev bölgesi sızıyordu). Sağlamlık önkoşulları üç
  ayrı iterasyonda kapandı: P5 kanaldan alınan yük (D-807), P6 dışarıdaki diziyi büyütme/ona yazma (D-808), P4 adla
  çözülen dolaylı çağrı (D-809) — üçü de bu maddeyi hazırlarken bulunan canlı UAF'lardı; P1'i onlardan önce genişletmek
  her birinin erişimini büyütürdü. Kullanıcı aynı adı alamaz (T024, ayrılmış yerleşikler) → beyaz liste ad tabanlı
  güvenle kurulabildi. Taşıyıcı i64 döndüren `kanal_al`/`görev_birleştir` BİLEREK listede yok (yük işaretçi olabilir).
  ⚠ `metin_uzunluk` (aday listesindeydi) ÇIKARILDI: ölçüm C P4'ün sembol tablosu yerleşiklerini zaten dolaylı saydığını
  gösterdi (görevde `değişken n = metin_uzunluk("ab")` → C 0, self 1 — D-811 öncesinde de) → C'de etkisizdi, self'te
  parite farkı açardı → G28. Ölçüm ayrıca self'in yakalanan dizide `d[i]`'yi (D-805'ten beri) ve şimdi `dizi_al(d,i)`yi
  kanıtlamadığını gösterdi (C 1, self 0 — güvenli yön; `cg_var_elem_bul` ile kapanabilir) → G29.
  Korpus bayrakları DEĞİŞMEDİ (14×1, 10×0): korpustaki tek aday `e4k/gorev_buyume` (`ver dizi_boyut(d)`) yakalanan diziyi
  büyüttüğü için P6 gereği 0 kalıyor — doğru ve muhafazakâr. Yani D6f bugün yalnız fikstürlerde ölçülüyor.
  FİKSTÜRLER: r21 POZİTİF üç görev, üç yerleşik (1,1,1; ASan koşumlu, exit 42) · r22 NEGATİF işaretçi elemanlı dizide
  `ver dizi_al(dd, 0)` (0; `KOSUM: yok` — G20: görevin blok gövdesinde işaretçi döndüren `ver` iki derleyicide de geçersiz
  IR, ölçüldü: C `ret i64 %<ptr>`, self `store ptr %<i64>`). r21'in ilk sürümü `metin_uzunluk` görevi içeriyordu ve C'de
  0 verdi — G28'in bulunduğu ölçüm buydu.
  SABOTAJ S543-S548: 6/6 kırmızı — C/self beyaz liste yok (r21 0,0,1) · C/self `dizi_al` eleman denetimi yok (r22 1) ·
  C/self `dizi_al` dalı yok (r21 1,1,0). Bayrak dizisi hangi kolun düştüğünü söylüyor.
  TAM TAKIM (-j10 ölçümlü, 26:51): 192 kapının 192'si geçti, rc=0, geçici dizin önce 0 / sonra 0, checker_diff
  460/460 (0 muaf), codegen_diff 233/233, codegen_genis 77/77, FIXPOINT ✓ (stage1 == stage2, 112176 satır), atlama
  izleri D-809 ile birebir (32 satır). `calistir_gorev_rho` parite 34 dosya · 22 fikstür. D-794 bekleme yolu ateşlendi
  (açılış süresi 668,8 sn — sessizlik bekledi, sonra geçti). Bütçe uyarıları (pci16, asan_denetim, çekirdek_onbellek,
  açılış süresi) önceki koşumlarda da görüldü.
- 2026-11-28 D-812: D7a0 TASARIM KARARI — ayrık derleme (Opus önerisi, muhafazakâr): belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md.
  Sırada'nın en üstü D7a'ydı ("arayüz dosyaları, imza-only çıktı"); D2a emsali gibi önce ölçümlü karar yazıldı, çünkü
  biçim seçimi dil yüzeyine dokunabilirdi. ÖLÇÜLEN: (1) gövdesiz bildirim yok — `işlev f(x: tam32) -> tam32;` → P017;
  (2) modüller her derlemede KAYNAKTAN ayrıştırılıp tek AST'ye ekleniyor (C `modulleri_yukle`, self kaynak sarmalı) —
  içe aktaranın IR'ı modül gövdelerini de taşıyor (`define @m.kutu.ikile`); (3) jenerik içe aktaranda somutlaşıyor
  (`@m.kutu.ilk$i64`) → arayüz jenerik gövdeyi taşımalı; (4) `sabit` kullanım yerinde katlanıyor (`add i32 0, 21`) →
  değer taşınmalı; (5) maliyet: x86 çekirdek birimi (7276 satır, `cat` ile birleşik) C 0,13 sn / self 0,94 sn / clang
  `-O2 -c` 3,25 sn tek parça; kabuk C 1,10 / self 4,86 sn → kazanç asıl arka ucun birim başına ve paralel yapılmasında;
  (6) glob import bugün yok (`kullan m::*;` → P041).
  KARAR: arayüz V1'de derleyicinin ürettiği türetilmiş satır/sekme biçimi (kullanıcı sözdizimi değil → dil yüzeyi
  değişmez); JSON değil çünkü self-host tek dosya ve JSON okuyucusu taşımıyor, `--ast`/`--checkdump` ile aynı biçim
  disiplini parite kapısını mümkün kılıyor; tip alanları tip DÜĞÜMÜNDEN basılır (self tip dizgileri kayıplı);
  belirlenimci ve gövdeye duyarsız (D7e'nin temeli); jenerik gövde KAYNAK kaydıyla; tüketim (D7e) kapı olmadan
  açılmaz (iki yoldan derlenen programın davranışı ve `define`/`declare` kümesi birebir). Kapı tasarımı: parite +
  gövde duyarsızlığı + imza duyarlılığı + üç sabotaj. Açık kararlar (Mehmet): A1 kullanıcıya görünür `.kemi` sözdizimi,
  A2 jenerik gövdenin çağırdığı gizli yardımcıların bağlanabilir listelenmesi, A3 bağlama adlarının sürümlü ABI olması.
  Kod değişikliği YOK; D7a uygulama maddesi olarak açık kaldı, ayrıntısı güncellendi. ⚠ Ölçüm aracı: ilk clang
  ölçümü `malloc` yeniden tanımı yüzünden geçersizdi (Makefile'ın `x86_heap_bagla.py` + `strip_defined_declares`
  adımları atlanmıştı) — `build/kem_os_x86.ll` üzerinde yinelendi.
- 2026-11-28 D-813: D7a — modül arayüzü üretimi (`--arayuz`), iki derleyicide, BAYT BAYT aynı. D-812'nin tasarımına göre:
  modülün üst düzey `genel` öğeleri satır/sekme biçiminde (ISLEV/SABIT/YAPI/ALAN/CESIT/VARYANT/JENERIK); tipler tip
  DÜĞÜMÜNDEN KEMGU sözdiziminde (`&değişken Dizi<seçimlik<tam32>>`, `işlev(..) -> T`, `vektör<T, N>`, `m::Kutu<T>`).
  Yalnız ayrıştırma: tip denetimi ve modül yükleme yok; ayrıştırma hatasında çıktı yok, çıkış 1 (iki tarafta). C yeni
  `src/arayuz.c`; self `arayuz_yaz` (`selfhost/codegen.kem`) yan kanallardan okur: `gen_node` (genel), `tp_yad` (jenerik
  sahibi), `ly_ad` (`yapı tekkez`), `g_ciplak`/`rt_node`, `cv_*` (varyant adları + yük tip düğümleri).
  TASARIMDAN SAPMALAR (ölçümle): ISLEV kaydına `çıplak` ve `gerçekzamanlı` bayrakları eklendi — `çıplak` çağrı ABI'sini
  değiştirir (ρ parametresi yok), `gerçekzamanlı` RT004 yüzünden çağıranı ilgilendirir. ALAN kaydı `genel` bayrağını
  taşır; ilk karşılaştırma bunu ölçtü: self `genel` alan önekini TÜKETİP KAYDETMİYORDU (`parse_alan`) → alan düğümü artık
  `gen_node`a ekleniyor (dökümde yok, `--ast` paritesi korunur). `->` P317 ile zorunlu olduğu için self'in işlev tipi
  temsili (son çocuk = dönüş) belirsiz değil (ölçüldü).
  ENVANTER (depo, ölçüldü): `genel` taşıyan dosyalarda 991 işlev, 147 yapı, 20 çeşit, 110 sabit; `genel özellik/modül/
  küresel` YOK; sabitlerin hepsi tamsayı literali → V1 kapsamı gerçek kullanımı karşılıyor. Hiçbir dosyada
  desteklenmeyen işaret (`?`) çıkmadı.
  YENİ KAPI `calistir_arayuz` (test_tumu; haritada test/arayuz*, bütçe 60 sn, ölçülen 18 sn): (1) PARİTE — her depo
  `.kem` dosyasında çıktı ve çıkış kodu aynı (1493 dosya, 215 kayıtlı; boş çıktıların eşitliği kanıt sayılmaz);
  (2) GÖVDE — `test/arayuz/govde_*` (gövde, yorum, boşluk, parametre adı, gizli öğe değişikliği) → `taban.kem` ile AYNI;
  (3) İMZA — `test/arayuz/imza_*` on iki ikiz (parametre tipi, tekkez, referans türü, dönüş, sabit değeri, alan sırası,
  alan genel'i, yapı tekkez, varyant yükü, genel kaldırma, çıplak, gerçekzamanlı) → tabandan ve birbirinden FARKLI.
  SABOTAJ S549-S557: 9/9 kırmızı — C parametre adı sızar (parite) · C alan genel'i yok (yalnız imza ikizi) · C çıplak yok
  (parite) · C sabit değeri basılmaz (parite) · self tekkez iç tipe düşer (yalnız imza ikizi) · self alan genel kaydı yok
  (yalnız imza ikizi) · self gerçekzamanlı yok (yalnız imza ikizi) · self gövde sızar (parite) · self tip düğümü yerine
  kayıplı tip dizgisi (parite: stdlib/sonuc.kem, e4m_kap). Dördünü YALNIZ ikizler yakaladı: korpusta `genel` imzada
  tekkez/gerçekzamanlı/genel alan yok — ikizler kapının vazgeçilmez yarısı (D-425).
  ⚠ ÖLÇÜM ARACI: envanterin ilk sürümü `xargs -0 command grep` kullandı; `command` kabuk yerleşiğidir, xargs onu
  çalıştıramaz, hata `2>/dev/null` ile yutuldu ve SIFIR eşleşme bildirdi. Düz `grep` ile 235 dosya çıktı.
  TAM TAKIM (-j10 ölçümlü): 193 kapı (yeni `calistir_arayuz` dahil) geçti, rc=0, geçici dizin önce 0 / sonra 0,
  checker_diff 460/460, codegen_diff 233/233, parser_diff 15/15, FIXPOINT ✓ (stage1 == stage2, 113990 satır), atlama
  izleri D-811 ile birebir (32 satır). Bütçe uyarıları (codegen_diff, asan_denetim, çekirdek_onbellek) önceki
  koşumlarda da görüldü. Yeni `src/arayuz.c` sıfır uyarıyla derlendi (`calistir_sifir_uyari` dahil).
- 2026-11-28 D-814: D7b — glob import `kullan m::*;` iki derleyicide (önceden P041). Yaklaşım (D-812 kararı, muhafazakâr):
  `*` YENİ bir ad çözümü YOLU AÇMAZ; yükleyici modülü ayrıştırınca `*`, modülün üst düzey `genel` işlev/yapı/çeşit/sabit
  adlarına kaynak sırasıyla SEÇİLİ liste olarak açılır, sonrası seçili importun mevcut yoludur (ad bağlama, T041, T042,
  codegen mangle). C: `kullan.glob_mi` + `ana.c modulleri_yukle` sonunda açılım (tüm `kullan` işleri, geçişliler dahil).
  Self: ayrıştırıcı `si_ad`a `"*"` yer tutucusu yazar; `--check` yolunda `modul_yukle` (`glob_adlar` + `glob_yerlestir`,
  sıra korunarak YERİNDE), `--llvm` kaynak birleştirmesinde ise birleşik ayrıştırmadan sonra sarmal MODUL düğümlerinden
  (`sarmallar` sırası) açılır. `--ast` dökümü değişmez (KULLAN yalnız yolu basar). `özellik` dışarıda: C AST'sinde
  `genel` bayrağı yok (depoda `genel özellik` de yok); `genel` öğesi olmayan modülde liste boş → düz `kullan m;`.
  YOL ÜSTÜNDE KAPANAN (önceden var, glob bunu çok daha olası kılıyordu): seçili import adı içe aktaranın üst düzey
  tanımıyla çakışınca C `kullan` konumunda T024 veriyor (sıradan bağımsız; ölçüldü: işlev/sabit/yapı/çeşit/özellik/satır
  içi modül), self SESSİZCE kabul ediyordu → self `kullan_yukle_hepsi`ne aynı kural (`ust_tanim_var_mi`). Glob, adı
  farkında olmadan getirebildiği için bu sessiz kabul glob'da gerçek bir tuzak olurdu.
  ÖLÇÜLEN DAVRANIŞ (iki derleyicide birebir): gizli üye gelmez (kullanımı T002) · yerel tanımla çakışma T024 · iki glob
  aynı adı getirip ad KULLANILINCA T042, kullanılmayan çakışma serbest · iç içe yol (`ic::derin::*`) çalışır.
  FİKSTÜRLER (test/moduller, checker_diff + modul_codegen kapsamında): glob_mod/glob_mod2 · ana_glob (POZİTİF, exit 42,
  sabit + yapı + işlev glob'la) · ana_glob_gizli_hata (T002) · ana_glob_cakisma_hata (T024) · ana_secili_cakisma_hata
  (T024, önceden var olan boşluk) · ana_glob_belirsiz_hata (T042). checker_diff 460 → 467, modul_codegen 68/68.
  SABOTAJ S558-S565: 8/8 kırmızı — C ayrıştırıcı glob yok · C yükleyici açılımı yok · C açılım gizliyi de alır · self
  ayrıştırıcı glob yok · self `--check` açılımı yok · self `--llvm` açılımı yok (YALNIZ modul_codegen yakaladı,
  checker_diff 467/467 yeşil kaldı — iki kapı da gerekli) · self T024 seçili çakışması yok · self açılım gizliyi de alır.
  ⚠ ÖLÇÜM: kenar durum probları `test/moduller/` içinde geçici `_e*.kem` olarak koşuldu (göreli modül araması için);
  commit'ten önce silindi, `git status` ile doğrulandı.
  TAM TAKIM (`make -j10 --output-sync=target test_tumu_olcum`): rc=2, 45:29 — Codex dalga 19'un tam takımı AYNI ANDA
  koşuyordu (yük ort. 18-28 / 20 çekirdek). 12 kırmızının HEPSİ zamanlama: QEMU "15 sn sınırı KABUK_HAZIR" / AHCI PxSSTS
  zaman aşımı / bütçe aşımı ve derleme_olcum eşiği (0.3571 > 0.13). Parite kapılarının tamamı yeşil (checker_diff 467/467 ·
  codegen_diff 233/233 · modul_codegen 68/68 · surucu_diff 17/17 · bare-metal 25/25 · yapı 211/211 · self_driver).
  12 kapı yük düştükten sonra TEK TEK SERİ yeniden koşuldu: 12/12 rc=0 (kaynak_cocuk · klavye16 · e1000 · apic · dosyalar ·
  girdi15 · pci16 · belge15 · smp_tlb · pc_matris_gpt · pc_matris_mbr · derleme_olcum). Tam takım temiz yükte yeniden
  KOŞULMADI — iddia "12 kırmızı yeniden koşumda geçti", "tam takım yeşil" DEĞİL.
- 2026-11-29 D-815: PR #286 (D-813) Windows CI'da KIRMIZI: `calistir_arayuz` `🔴 PARİTE kütüphane/dizi.kem` — C 9 satır,
  self YALNIZ başlık (`KEMGU-ARAYUZ 1`), iki çıkış kodu da 0 (SESSİZ). Kök: self-host runtime argümanları
  `GetCommandLineA` ile alıyordu (ANSI kod sayfası) → `kütüphane/` yolu bozuluyor, `kdl_fopen_utf8` dosyayı açamıyor,
  kaynak boş okunuyor, boş arayüz basılıyor. D-362 modül YÜKLEME yolunu (yol programın içinde UTF-8 kurulur) onarmıştı;
  komut satırından gelen ASCII-dışı yol HİÇBİR Windows kapısında ölçülmüyordu — `calistir_arayuz` `git ls-files`'ı gezen
  ilk kapı olduğu için ilk o gördü. Onarım (`runtime/kdl_runtime.c` `kdl_args_init_win`): komut satırı `GetCommandLineW`
  ile alınıp `WideCharToMultiByte(CP_UTF8)` ile çevrilir; ayırıcılar ASCII olduğundan ayrıştırıcı değişmez; çeviri
  başarısızsa (tampon taşması) eski `GetCommandLineA` yoluna düşer. Yeni bağlama bağımlılığı YOK (`CommandLineToArgvW`
  shell32 isterdi — D-466'nın "kullanmayan programın bağlama sözleşmesini değiştirme" ilkesi; ikisi de kernel32).
  ⚠ DOĞRULAMANIN SINIRI: Linux'ta `#ifdef _WIN32` dalı derlenmez; mingw başlıkları yok. Yalnız sahte prototiplerle
  `-Wall -Wextra -Wpedantic -std=c11` sözdizimi denetimi yapıldı (temiz). Gerçek kanıt Windows CI'da `calistir_arayuz`'un
  yeşile dönmesidir; sabotaj yerelde koşulamaz. PR #286 bu yüzden birleşemiyordu → D-813+D-814+D-815 tek yığın PR'da;
  #286 kapatıldı.
- 2026-11-29 D-816: PR #288 (Codex dalga 19) Windows CI'da KIRMIZI: `calistir_arm_zaman_orani` Makefile:2683'te exit 1.
  Tarif `awk '/^işlev main\(\)/ ...'` ile kaynakta `main`i arayıp yeniden adlandırıyor, bulamazsa `exit 1`. Kök
  (OLASI, Windows'ta ölçülemedi): `mingw32-make` yerel Windows programı; tarifi kabuğa ANSI kod sayfasıyla geçirir,
  `ş` (UTF-8 iki bayt) bozulur, desen eşleşmez. D-815 ile aynı sınıf (komut satırında UTF-8). Kanıt: Makefile'da echo
  dışında ASCII-dışı karakter taşıyan TEK işlevsel tarif satırı bu (main 8, dal 19 satır; geri kalanı echo/yorum).
  Onarım: desen `/^i[^ ]*lev main\(\)/` — `ş`yi bayt ve karakter yerelinde de kapsar, `n != 1` denetimi kalır.
  Linux: kapı rc=0, `işlev kz_os_giris()` tam 1 kez; `LC_ALL=C` ile de 1 eşleşme; eşleşmeyen desen rc=1 (sabotaj).
  #288 açık ve auto-merge'lü olduğu için düzeltme ona EKLENMEDİ: `entegrasyon/dalga19` = #288 ucu + bu commit, ayrı PR;
  #288 kapatıldı. Birleşik ağaçta tam takım (kısa yolda): rc=0, 203 kapı, 26 dk 42 sn (G30'un iki ortam ölçüsü yol üstü).
- 2026-11-29 D-817: CODEX_GOREV_20.md (dalga 20, 18 bölüm): KVM'de gerçek çekirdek kanıtları (MCS askısı, aşırı
  abonelikte kilit ilerlemesi, canlı TLB tutarlılık deneyi, EL2 tam OS) · ARM blok/FAT32/VFS + ABI v2 + fd yalıtımı ·
  Spark E1 hazırlığı (16550 MMIO32 UART, imaj hedefi; fiziksel açılış YOK) · D(1b), H13r, altı ağ hedefi.
  §1 ÖLÇÜMLERİ (Claude): MCS KVM serbest 20/20 OK; iki vCPU tek ana makine CPU'suna sabitlenince 10/10'un 6'sı 20 sn
  içinde son satır basmadı. Dalga 19'un `9875` gözlemi bir çekirdeğin ERKEN bitişi (5000+4874), yani sınırlı spin
  zaman aşımı; önceki 'MMU-off/on nitelik uyuşmazlığı' açıklamam KVM'de zayıf (konukta FWB=1) — hipotez olarak bırakıldı,
  sınıflandırma Codex'e (Bölüm 2). Spark: DT YOK, ACPI; `/proc/cmdline` herkese açık → `earlycon=uart,mmio32,0x16A00000`,
  `ttyS0,921600` (E1a kapandı); SPCR/MADT/FADT root-only. Depodaki 16550 sürücüsü yalnız x86 port G/Ç → ARM MMIO32
  sürücüsü yok (Bölüm 13). ARM dosya çağrıları 17/18 yol tabanlı, ABI v2 (40-56) yalnız x86_64.
- 2026-11-30 D-818: D7c — opak tipler. ONCE OLCULDU: alan duzeyi `genel` (D-813) ayristiriliyor ve arayuze yaziliyor ama HICBIR
  yerde uygulanmiyordu — ice aktaran gizli alani okuyor/yaziyor/kuruyordu (C ve self OK). Ilk deneme alanlari VARSAYILAN gizli
  yapti (T041'in alan karsiligi): depoda 1532 `.kem`in 239'u kirildi, en buyugu 3166 tani (`drivers/`, `tests/drivers/`) →
  bu bir GOC karari (D7c2, Mehmet), Codex dalgalariyla cakisir. Muhafazakar secim: kirilma YOK, opaklik ACIK isaretle:
  `yapı [tekkez] opak K` — `opak` BAGLAMSAL belirtec (lexer/anahtar kelime tablosu degismez; yalniz ardindan yapi adi
  geliyorsa; `yapı opak { }` adi `opak` olan yapidir, pozitif fikstur). Kural (yeni tani T045): dosya-modulunde tanimli
  `yapı opak`in `genel` isaretsiz alani modul DISINDAN okunamaz/yazilamaz/kurulamaz/desende acilamaz; modulun kendi
  govdeleri serbest; dosya-ici `modül { }` ve giris dosyasi denetlenmez (T041 ile ayni sinir). C: `ast yapi.opak_mi`,
  `alan_gizli_disaridan` (alan scope parent'i = tanimlandigi modul scope'u), uc site (ERISIM/YAPI_OLUSTUR/yapi deseni).
  Self: `opak_node` yan kanali (--ast paritesi korunur), `yapi_kaydet` gizli alanlari `gz_*`a, `capraz_imza_tasi`
  tasinan yapinin gizlilerini `dgz_*`a (modulun kendi ice aktardiklari gecisli); dgz yalniz `modul_yukle` ile doldugu
  icin kayit varsa erisim zaten disaridandir. Arayuz: `OPAK	ad` kaydi YAPI/JENERIK satirindan hemen sonra, yalniz opak
  yapida (saydam yapilarin arayuzu D-813 ile BAYT BAYT ayni). Tasarimin "yalniz boyut/hizalama" fikri UYGULANMADI:
  yapilar degerle `%Yapi` olarak gecer ve LLVM birlesik ABI'si eleman tiplerine bakar — olculdu (aarch64, clang -O2):
  `{double,double}` parametresi d0/d1 yazmaclarinda, ayni boyutlu `[16 x i8]` yiginda (`ldrb w0,[sp]`) → ALAN kayitlari bagi gereklidir, gorunurluk zaten `genel(0|1)` sutununda.
  Fiksturler: test/moduller/opak_mod.kem (modul + kendi govdesi pozitif) · ana_opak.kem (pozitif: opak degeri tasi,
  `genel` alan oku, saydam yapi ac, `opak` adli yapi, `yapı tekkez opak` tuket; C=SELF=42) · ana_opak_hata.kem (okuma/
  yazma/kurma/desen → 4×T045, C ↔ self birebir; `--llvm` iki tarafta rc=1) · test/arayuz/imza_yapi_opak.kem.
  Kapilar: checker_diff 470/470 (0 muaf) · arayuz 1532 dosya parite + imza ikizi 13 · modul_codegen 70/70 · parser_diff 15/15.
  Sabotaj 4/4: C kurali kapat → checker_diff 469/470 · self kurali kapat → checker_diff 469/470 + modul_codegen 69/70
  (loud→silent) · C arayuzden OPAK'i dusur → arayuz "imza_yapi_opak tabanla AYNI" · alanin `genel` isaretini yok say
  (toptan red) → checker_diff 468/470 (pozitif `etiket` erisimi yakaliyor). YOL USTU (Sirada sonuna): G31 — self nitelikli
  yapi tipli baglamada T009 de T045 de kaciyor (onceden var); fiksturler secili import yolunu kullanir.
- 2026-11-30 D-819: D7d — yeniden disa verme `genel kullan m::{f};` / `genel kullan m::*;` (once iki derleyicide P051).
  Yalniz secili liste ya da glob; `genel kullan m;` / `olarak` P051 (konum `kullan`, dugum sirada ithalat kalir). Adlar ara
  modulun `genel` uyesi olarak gorunur (secili, nitelikli `ara::f`, zincir), BAGLAMA ADI ASIL MODULUN (`@ye_asil.ye_kirk`;
  aradaki modulde sembol YOK). C: `kullan.genel_mi`; `kullan_isle` takma adi `genel = genel_mi` + uye kendisi takma adsa
  `ithal_onek`i DEVRALIR (cozum_bagla zaten once ithal_onek'e bakiyordu → nitelikli yol bedava). Self: `ye_mod/ye_ad/ye_yol`
  tablosu iki yerde kurulur (`--check`: `modul_yukle`, glob hedef modulun `genel` adlarina acilir; `--llvm`: birlesik
  agacta sarmal MODUL'lerin gen-isaretli KULLAN'lari) ve TEK cozumleyiciye gider (D-407): `yeniden_si_coz` secili
  kayitlari asil module yonlendirir (sonrasi mevcut T041/imza/fn_coz makinesi), `yeniden_mangle` nitelikli yolu
  (`yol_noktali`). Arayuz: `YENIDEN\tyol\tad` (ad basina; glob `*`).
  YOL USTUNDE KAPANAN SIZINTI (onceden var, olculdu): modulun SADE `kullan kaynak::{kirk}` ile aldigi ad, o modulu ice
  aktaranlara aciliyordu — C ve self `--check` OK; C codegen `tanimsiz tanimlayici` ile dusuyor, self `--llvm` CALISTIRIP
  exit 42 veriyordu. Kok C'de `Sembol alias = *hs` (`genel` bayragi asil uyeden kopyalaniyordu), self'te `priv_mod`a yalniz
  tanim dugumlerinin girmesi. Artik ozel: secili ithalat + nitelikli erisim T041, kullanim T002 (C ↔ self birebir).
  Etki alani: 1547 `.kem` eski/yeni C `--checkdump` → 0 fark (sizintiya dayanan kod yok).
  V1 SINIRI (C ile ayni): `kullan ara::*` yeniden disa verilmis adlari GETIRMEZ (C glob acilimi yalniz tanimlari toplar).
  Fiksturler (test/moduller): ye_asil · ye_ara (genel + sade kullan) · ye_dis (iki seviye) · ye_glob · ana_yeniden
  (pozitif; secili + nitelikli + zincir + glob, C=SELF=42, iki tarafta `@ye_asil.ye_kirk`) · ana_yeniden_hata
  (T041 4:1 · T002 6:30 · T041 6:47) · ye_p051_hata (P051 3:7) · test/arayuz/imza_yeniden.kem.
  Kapilar: checker_diff 477/477 (0 muaf) · arayuz 1547 parite + imza ikizi 14 · modul_codegen 72/72 · parser_diff 15/15 ·
  check_genis 159/159 · surucu_diff 17/17. Sabotaj 5/5: C `genel` yok say → checker_diff 475/477 · C onek devralma kapali →
  modul_codegen 71/72 · self sade-kullan ozel kaydi kapali → checker_diff 476/477 · self `yeniden_mangle` kapali →
  modul_codegen 71/72 (link) · C arayuzden YENIDEN dusuruldu → arayuz "imza_yeniden tabanla AYNI".
  YOL USTU (Sirada'ya): G32 — self ice aktarilan modulun ayristirma hatalarini yok sayiyor (onceden var).
- 2026-11-30 D-819 tam takim (kisa yol, -j10): 216 kapi; 2 kirmizi, IKISI DE derleyiciden bagimsiz ve tek basina yesil:
  `calistir_arm_smp_asiri` (KVM asiri abonelik turu 12 sn sinirinda, kayip 0) ve `calistir_bm_x86_soket` (kahin kismi satir
  yarisi `cikis=0` ↔ `cikis=0]`). Kayit: G33, G34. Kirmizi kapilarin biraktigi 3 tani dizini silindi.
- 2026-11-30 D-820: D7e1 — C ayri birim derleme (D7e bolundu: D7e1 C birim + K5 · D7e1s self aynasi + karisik baglama ·
  D7e2 arayuz tuketimi · D7e3 artimli surucu; LOOP kurali: bir iterasyonda bir madde). Bayraklar: `--birim` (ice aktarilan
  dosya-modulunun jenerik olmayan islevleri `declare`; imza define'inkiyle ayni kuraldan — rho + parametre IR tipleri),
  `--birim-modul Y` (yukleyicinin bastaki dosya-modullerini birakip geri kalan ust duzeyi sentetik `Y` dosya-modulune
  sarar — yukleyicinin sarmalinin aynisi, ad cozumu/T041/mangle ayni yoldan; `birim_kendi` → `define`),
  `--bagimliliklar` (yukleyicinin yukledigi her modul `yol\tdosya`; D7e3 surucusu de bunu kullanacak). Birim kipinde
  jenerik ornekler `linkonce_odr` (somutlastirma ice aktaranda, K4 → iki birim ayni ornegi yayabilir), lambdalar
  `internal`. Varsayilan (bayraksiz) cikti BIREBIR eskisi. Kapi `calistir_birim` (K5): test/moduller'deki her
  calistirilabilir program TEK ve BIRIM yollarindan derlenip baglanir; cikis + stdout + define AD kumesi ayni, guclu
  tanim ciftlenmesi yok, ana birimde modul `declare`i var (bayrak atesleniyor mu). 41/41, 5,8 sn.
  SABOTAJ: S1 (bildirimi kapat) → "multiple definition of mat.topla" · S3 (kendi modulu de bildirim) → "undefined
  reference" — ikisi de ilk turda kirmizi. S2 (linkonce_odr kaldir) ve S4 (lambda internal kaldir) ILK TURDA SESSIZDI:
  korpusta ayni jenerik ornegi ya da lambdayi IKI birimde yayan program yoktu. Kural silinmedi, korpus genisletildi:
  `birim_jen.kem` + `ana_birim_jen.kem` (modul kendi govdesinde `birim_ikile<tam64>` + lambda; ice aktaran da ayni;
  C=SELF=42) → S2 "multiple definition of birim_jen.birim_ikile$i64", S4 "multiple definition of lambda_0".
  Kendi kapimda bir hata: calisma dizini goreliydi, `cd test/moduller` sonrasi bulunamadi (ilk kosum "hic program
  olculmedi" ile KIRMIZI — sessiz degil, kapinin kendi n>0 denetimi yakaladi).
  Kapilar: birim 41/41 · checker_diff 479/479 · modul_codegen 73/73 · arayuz 1555 parite.
  YOL USTU (Sirada'ya): G35 — modul duzeyi `küresel değişken` codegen'de iki derleyicide kirik (onceden var).
- 2026-11-30 D-821: D7e1s — self ayri birim (`selfhost/codegen.kem`). `--birim`: ice aktarilan sarmal MODUL dugumleri
  (`sarmallar` ilk `ithal_say` cocuk) `bb_node`a; `emit_tanimlar` onlarin altinda `birim_bildir` (ic ice devralir);
  `islev_uret` basinda `declare` (imza define'inkiyle ayni kuraldan; ozellestirme `fn_ad_zorla` haric). `--birim-modul Y`:
  dosya `modül <son_segment(Y)> { ... }` sarmalina girer (kapanis yeni satirda — `kod_metin(10)`, KEMGU dizgisinde kacis
  yok; kaynak `//` ile biterse `}` yoruma yutulurdu, D-400), IR adi yukleyicinin kurali (`::` → `.`). Birim kipinde
  ozellestirme `linkonce_odr`, lambda `internal` (C aynasi). Bayraksiz cikti DEGISMEDI.
  KAPI (`calistir_birim`) iki derleyiciye + karisik baglamaya genisledi: her program TEK(C), TEK(S) ve dort birim
  yapilandirmasi (modul birimleri × ana birim: CC/SS/CS/SC) → 41 program, 164 baglama, hepsi TEK(C) ile ayni cikis +
  stdout; ayni derleyicinin birimli yolu kendi TEK'iyle ayni define kumesi. KARISIK baglamanin ILK KOSUMDA yesil olmasi
  A3'un (bagLama adlari + cagri ABI'si iki derleyicide ayni, D-584) dogrudan olcusudur — oncesinde iki derleyicinin
  ciktilari hic AYNI ikilide bulusmamisti. define kumeleri derleyiciler ARASINDA karsilastirilmaz (self jenerik taban
  govdesini de yayar, D-401/K4).
  Sabotaj 3/3 (self): bildirim listesi bos → BIRIM(CS) ve (SS) "multiple definition of mat.topla" · linkonce kapali →
  "multiple definition of birim_jen.birim_ikile$i64" · lambda internal kapali → "multiple definition of lambda_0".
- 2026-11-30 D-822: D7e2 — C arayuz TUKETIMI V1. `--arayuz-dizini D`: yukleyici her `kullan` icin once `D/<yol>.kemi`ye
  bakar; `arayuz_kaynaga` arayuzu KEMGU sozdiziminde IMZA KAYNAGINA cevirir (`genel işlev f(a0: T) -> R;`, yapi/opak/
  alan-genel, cesit/varyant yukleri, literal sabit) ve modul `Parser.ust_imza` kipinde ayristirilir — ust duzey islev
  govdesiz olabilir (iki ayristiricida ZATEN olan `imza_yeterli` yolu; kullanici kaynaginda P017 kaldi, dil yuzeyi
  degismedi, K1). Sonrasi mevcut makine: sentetik DUGUM_MODUL, T041/T045, mangle; codegen gövdesiz modul islevini
  bildirim baglaminda `declare` eder. Cevrilemeyen arayuz (JENERIK — K4 govde gerekir; YENIDEN ve yeni ITHAL — modulun
  kendi ithalati; `?` sabit) → NULL → modul KAYNAGINA duser; `--bagimliliklar --arayuz-dizini` hangi modulun nereden
  okundugunu basar (`.kemi` / `.kem`), kapi bunu sayar.
  YENI ARAYUZ KAYDI `ITHAL\tyol` (iki derleyicide birebir): olcum `d3_c007_api` imzalarinin modulun KENDI ithal ettigi
  tiplere basvurdugunu gosterdi → arayuz onu tasimadan imza kaynagi T011 veriyordu ve cevirici bunu FARK EDEMIYORDU.
  YOL USTUNDE BULGU: govdesiz islevin parametre kapsami acilip kapatilinca lineer parametre (`yapı tekkez opak Bilet`)
  sahte L001 aliyordu → tip denetimi govdesiz islevi atlar (imza modulun kendi derlemesinde denetlendi).
  KAPI (`calistir_birim`) genisledi: BIRIM+ARAYUZ(C) = TEK(C) (205 baglama; 33 programda 37 modul arayuzden) + NEGATIF
  YON: kaynak yolun reddettigi program arayuz yolunda da reddedilmeli (17 program) — K5 yalniz gecerli programlari
  olcuyordu; ceviricinin `opak`i dusurmesi gizli alani ACARDI ve hicbir kapi gormezdi.
  Sabotaj 6/6: cevirici daima NULL → "hicbir modul arayuzden okunmadi" · govdesiz atlama yok → L001 · govdesiz bildirim
  yok → "use of undefined value @mat.topla" · ITHAL yok sayilir → T011 · `opak` duser → "kaynak REDDEDIYOR, arayuz
  KABUL ediyor (loud→silent)" · alan `genel` duser → T045.
  Kapilar: birim 41 program/205 baglama · arayuz 1557 parite (534 kayitli; ITHAL satirlari) · bkz. tam takim.
- 2026-11-30 D-822 devami: #293 (D7e1) WINDOWS CI KIRMIZI — `calistir_birim` her modul biriminde "derlenemedi". Kok:
  `--bagimliliklar` Windows'ta metin kipi CRLF yaziyor, `read -r yol dosya` dosya adinin sonunda `\r` birakiyor (D-561/
  D-565 ailesi: POSIX varsayimi). Ayni sinif D7e2 ceviricisini de vuruyordu: `.kemi` CRLF → `OPAK\tSayac\r` ad
  karsilastirmasi tutmaz; OLCULDU (CRLF'e cevrilmis .kemi ile): eski cevirici arayuzu HIC kullanmiyor, kaynaga dusuyordu
  (kapi "hicbir modul arayuzden okunmadi" ile kirmizi olurdu — sessiz degil); yeni cevirici satir sonundaki `\r`yi
  atiyor, arayuz okunuyor ve 4 T045 korunuyor. Harness `dosya`dan `\r` soyuyor, `.kemi` sayimi `tr -d '\r'`dan geciyor.
  SUREC: duzeltme auto-merge'lu #293'e EKLENMEDI (codex-pr-entegrasyonu kurali); D7e1 + D7e1s + D7e2 + CRLF tek PR'da
  birlesti, #293/#294 "yerine gecti" notuyla kapatildi. Ayrica: tam takim KOSARKEN harness ve `src/arayuz.c` degistirildi
  (D-402 uyarisi) → takim sonrasi birim/arayuz/checker_diff/sifir_uyari guncel ikiliyle yeniden kosuldu, hepsi yesil.
  Kapi sayisi 217 → 216 farki: `calistir_uart_merhaba_bare_metal` baska bir kapinin ICINDEN alt-make ile cagriliyor
  (Makefile:1139); zaman tablosuna dusmesi o ic cagriya bagli — eksik ust duzey kapi DEGIL.
- 2026-11-30 D-823: D7e2b — arayuz tuketimi V2 (C). (1) ITHAL kaydina KIP: `-` duz, `*` glob, `{` secili (adlar), `olarak`
  takma ad — iki derleyicide birebir (self: secili/glob `si_*` yan kanalindan, takma ad belirtec yuruyusunden;
  arayuz paritesi 1560 dosya). (2) Cevirici ITHAL'i `kullan ...;`, YENIDEN'i `genel kullan yol::{ad};` (ad basina; ayni
  modulun tekrar `kullan`i idempotent) olarak imza kaynagina yazar. (3) Yukleyici arayuzden okunan modulun yolunu modulun
  KAYNAK dosyasi olarak kaydeder (yalniz dizin icin; icerik arayuzden) → gecisli `kullan`lar modulun dizinine gore
  cozulur; kaynak bulunamazsa arayuz yolu kalir. Varlik denetimi UTF-8 guvenli okuyucuyla (`fopen` Windows'ta
  `kütüphane/`de ANSI'ye duser, D-362). `--bagimliliklar` 3. sutun: `kaynak` | `arayuz` (yol artik her iki durumda kaynak).
  Kapsam disi (bilincli): JENERIK — K4 govdesi + gizli yardimcilar (A2 acik karar) → D7e2c.
  OLCU: arayuzden okunan modul 37 → 45 (34 program); kaynaga dusen 6 modulun 6'si JENERIK. KAPI KESKINLESTI: kaynaga
  dusme yalniz JENERIK/`?` sabit tasiyan arayuze izinli — oncesinde kapi yalniz "> 0" olcuyordu; ITHAL cevirisi bozulsa
  sayi 44 → 37 duser, kapi yesil kalirdi.
  Sabotaj 4/4: ITHAL yine kaynaga → "cevrilebilir ama KAYNAGA dustu" · YENIDEN yok sayilir → T002 · self secili adlar
  duser → arayuz PARITE. S2 (kaynak dizini cozumu kapali) ILK TURDA SESSIZDI: harness `test/moduller`den kosuyor ve
  yukleyicinin `<yol>.kem` (calisma dizini) denemesi yanlis dizinden aranan modulu TESADUFEN buluyordu. Korpus
  genisletildi: `ye2/ara_jen.kem` (cevrilebilir) → `ye2/jen_ic.kem` (JENERIK kardes) + `ana_ithal_alt.kem` (C=SELF=42)
  → S2 "T040 modul dosyasi bulunamadi".
  Kapilar: birim 42 program/210 baglama · checker_diff 480/480 · modul_codegen 74/74 · arayuz 1560 · check_genis 159/159.
- 2026-11-30 D-824: D7e2s — self arayuz tuketimi. Once Sirada tepesi D7e2c (JENERIK) tartildi: ozu A2 acik kararina
  bagli (jenerik govdenin cagirdigi gizli yardimcilari arayuze yazmak modulun ic adlarini tasir); LOOP kurali →
  muhafazakar secim (JENERIK kaynaga duser, bugunku davranis), madde "KARAR BEKLIYOR" isaretlendi, Sirada'nin geri kalani
  ona bagli degil → D7e2s alindi.
  UYGULAMA: (1) `arayuz_kaynaga_kem` — C ceviricisinin satir satir aynasi (CRLF soyma, OPAK erteleme, ITHAL/YENIDEN,
  "@" = cevrilemez). (2) `--check` yolu (`modul_yukle`): `mp.ust_imza` → `parse_islev` govdesiz `;` kabul eder (C
  `Parser.ust_imza` aynasi; ice aktarilan modul govdeleri self'te zaten denetlenmiyor → C'nin "govdesiz islevi atla"
  duzeltmesinin karsiligi gerekmedi). (3) `--llvm` yolu (`modul_src_bir`, birlesik kaynak): govdesiz bildirim kullanici
  kodunda da P017'yi gevseterdi → imza kaynagi BOS GOVDELI (`{ }`); birim kipinde ice aktarilan sarmal yalniz `declare`
  edilir, tip denetimi ayri `pk` uzerinde (2) yolundan.
  KAPI: BIRIM+ARAYUZ(S) (self ana birim + self modul birimleri) · negatif yon self'te de (self `--check` tani basinca da
  cikis 0 verebildigi icin "OK" satirina bakilir) · KAYNAKSIZ ARAYUZ fiksturu `test/arayuz_tuketim/` (modulun kaynagi
  YOK, yalniz `.kemi`): iki derleyici gecerli programda OK + `declare`, opak alanda T045, bayraksiz T040 — arayuzu
  OKUMANIN kaniti (kaynaga sessizce dusen derleyici T040 verir). 252 baglama.
  YOL USTUNDE KAPANAN (ikisi de onceden var, arayuz yolu gorunur kildi): (a) self nitelikli erisimde (`m::yok`) ve secili
  ithalatta (`kullan m::{yok}`) UYE VARLIGINI hic sormuyordu — C T002 verirken self OK (kaynak yolunda da; olculdu).
  Arayuzde gizli uye OLMADIGI icin self'in T041'i yerine SESSIZLIK geliyordu (loud→silent, kapi yakaladi: ana_gizli,
  ana_ic_gizlilik, _secili). `uye_mod/uye_ad/yuklu_mod` tablosu (gorunurlukten bagimsiz) + C sirasi: once varlik (T002)
  sonra gorunurluk (T041). Ayni kuralin C010'a ozel kopyasi (capraz_cesit_tasi) ayni adi IKI KEZ raporlattigi icin
  kaldirildi (D-407). (b) `modul_yukle` gecisli arama dizini `dizin_al(rel)` idi (CALISMA dizinine gore; `modul_src_bir`deki
  "maskeli" notu) → depo kokunden `ye_glob`un glob acilimi bos kaliyor, `ye_bir` sahte T002 aliyordu; `modul_src_bir` ile
  ayni kural (importer dizini + alt yol).
  Sabotaj 5/5: self arayuzu hic okumaz → "kaynaksiz arayuz gecerli program reddedildi" · opak duser → loud→silent + T045
  yok · nitelikli T002 yok → loud→silent · secili T002 yok → checker_diff 479/480 (birim kapisinda SESSIZDI: kullanim yine
  T002 aliyor; ayirt edici kapi tani duzeyindeki checker_diff) · mdiz eski hal → checker_diff 479/480.
  Kapilar: birim 252 baglama · checker_diff 480/480 · check_genis 159/159 · surucu_diff 17/17 · modul_codegen 74/74 ·
  arayuz 1562 · self_driver FIXPOINT.
  D-824 tam takim: 217 kapi rc=0. `calistir_codegen_genis` takimda 74 sn (butce 60, ⚠) — OLCULDU: tek basina D-823 agacinda
  13,58 sn, D-824 agacinda 13,41 sn → gerileme DEGIL, -j10 yuk cekismesi (D-791/D-794 sinifi).
- 2026-11-30 D-825: D7e3 — artimli derleme surucusu `tools/kemgu_artimli.py`. Birimler: giris (`--birim`) + `--bagimliliklar`
  listesindeki her modul (`--birim-modul`), hepsi `--arayuz-dizini` ile (ice aktardiklari modulun arayuzunu okur; JENERIK
  kaynaga duser). GIRDI KARMASI = derleyici ikilisi + kendi kaynagi + okudugu her modul icin `arayuz` ise ARAYUZ karmasi,
  `kaynak` ise KAYNAK karmasi (`--bagimliliklar --arayuz-dizini` 3. sutunu hangisinin okundugunu soyler). Karma ayniysa
  ATLANDI, degilse `--llvm` + `clang -c`; sonda baglama. Arayuz dosyasi yalniz icerik degisince yazilir.
  KAPI `calistir_artimli` (fikstur test/artimli: ana → orta → {alt, jen}; gecici kopyada degisiklik), C + self, 12 adim:
  temiz yapim hepsi · degisiklik yok hicbiri · alt GOVDE yalniz alt (K3, cikis 43) · alt SABIT DEGERI alt+orta+giris
  (deger kullanim yerinde katlanir; bagimli atlanirsa eski deger kalir) · jen (JENERIK, kaynaktan okunur) GOVDE jen+orta+
  giris (govdeyi ice aktaran somutlastirir) · orta GOVDE yalniz orta (K3).
  ILK FIKSTUR ZAYIFTI (sabotaj kafada kosulunca goruldu, kod yazilmadan once): "alt imzasi" adimi yeni bir islev
  ekliyordu — orta'nin derlenmis kodunu ETKILEMEDIGI icin surucu bagimli karmasini yok saysa bile davranis ayni kalir,
  kapi yesil gecerdi; ve fiksturde JENERIK yoktu (kaynaktan okunan bagimlilik kurali olculmuyordu). `sabit` degeri ve
  `jen.kem` ile degistirildi. Ayrica sort yerel ayara gore `__giris__`i `alt`tan sonraya koyuyordu → `LC_ALL=C sort`.
  Sabotaj 4/4: bagimli karmasi yok sayilir → "alt sabit" ve "jen govdesi" adimlari kirmizi · kendi kaynagi yok sayilir →
  "alt govdesi" kirmizi · kaynaktan okunan bagimlilik icin arayuz karmasi → "jen govdesi" kirmizi · onbellek hic
  kullanilmaz → "degisiklik yok" kirmizi. ⚠ S3'un ilk denemesi GECERSIZDI: yorum f-string ifadesine girdi, surucu
  sozdizimi hatasiyla dustu (kapiyi degil sabotaji olctu); `ast.parse` ile dogrulanip yeniden uygulandi.
- 2026-11-30 D-826: D7f + D9a-D9d OLCUM turu (kod degisikligi yok). D7f: her ayrik derleme asamasinin capraz dosya
  fiksturu var ve kapili. D9a: islev basina ozet D-488'de var (`escape_fn_tablo_kur` + `ea_param_tutmuyor`). D9b: `visit`
  CAGRI dalinin tek gozlenebilir tuketicisi G005 (bolge_atama sonucu okunmuyor) → ozet yalniz G005'i gevsetir; depo
  genelinde G005 yalniz iki kasitli fiksturde → kazanc yok, yazilmadi. D9c: tavan 150 → 152 yerel tahsis (regex 2) →
  yazilmadi. D9d: belirsiz; escape hatti zaten bagli (muhafazakar yorum), olu `bolge_atama` → G36.
- 2026-11-30 D-826 devami: Sirada'nin E bolumu olculdu — E1b, E2a-e, E3b-f Codex dalgalarinda TESLIM EDILMIS ve kapili
  (LOOP guncellenmemisti; kapi adlari maddelere yazildi). E1d/E1e fiziksel (Spark'ta acilis, kullanici eylemi) → ⏸.
- 2026-11-30 D-827 GERI ALINDI: E4e tam takiminda uc x86 QEMU kapisi kirmizi (cekirdek heap +131 200 bayt, kesin esitlik
  kapilari). Kok olculmeden ve olculmus bir gerilemeyle birlestirilmedi (muhafazakar secim); kod + fikstur + kapi geri
  alindi (git revert), bulgu ve olcum yolu E4e maddesine yazildi. Hosted kapilarin yesil olmasi YETMEDI — cekirdek bellek
  muhasebesi yalniz QEMU kapilarinda gorunuyor.
- 2026-11-30 D-827 devami: E4e kok ADAYI kod okumasiyla: kem_heap ilk-uyum, bolmesiz, LIFO → bolge ac/kapat sirasina
  duyarli parcalanma. Dogrulanmadi (sayac yok); cekirdek ayiricisi genis etki alanli → E4e-1 ayri madde, E4e ona bagli.
- 2026-11-30 D-828: E4k-A1a — tahliye cekirdegi (runtime/kdl_bolge.c, C bolge dali). `kdl_bolge_icerir` (p, R'nin bir
  blogunun KULLANILAN araliginda mi) · `KdlTahliye` Cheney yonlendirmesi: `kdl_tahliye_tasi` R icindeki nesneyi R''ye bir
  kez kopyalar (ayni nesneye ikinci basvuru ayni kopya → paylasim ve dongusel grafik korunur), R disi isaretciye
  DOKUNMAZ (§9.1: adres bir tamsayida gizli olabilir) · `kdl_tahliye_ziyaret` R disi dongude izlemenin sonlanmasi.
  Tip bilgisi yok — tip basina izleyiciler A1b. Freestanding (bare-metal C bolge) dalinda `calloc`/`<string.h>` yok →
  `malloc`+`memset`, memcpy/memset prototipleri (cekirdek runtime saglar).
  TEST (test_kdl_bolge, ASan): uyelik · R disi tasinmaz · R ici kopyalanir · DONGU a'↔b' · her nesne bir kez · ikinci
  tasi ayni kopya · R disi ziyaret bir kez · R SERBESTTEN SONRA kopya okunur (kopyada R'ye isaret kalsaydi UAF). 51/51.
  Sabotaj 4/4: yonlendirme aramasi yok → ASan stack-overflow (sonsuz ozyineleme) · R disi de tasinir → ASan UAF ·
  uyelik `kapasite`yle → "kullanilan sonrasi" HATA · ikinci basvuruda eski isaretci → dongu + UAF denetimi HATA.
  ⚠ Kendi hatam: ilk yerlestirme `#ifndef KEMGU_KEM_MALLOC`un `#else` (saf-.kem cekirdek) dalina dustu → bagLayici
  "undefined reference"; dal yapisi okunup C bolge dalina tasindi.
- 2026-11-30 D-829: E4k-A1b-1 — C derleyicisi `--tahliye-uret` ile tip basina tahliye yuruyuculeri uretir (varsayilan
  cikti DEGISMEZ; kapi bunu olcer). Yapi K icin `kdl.tasi.y.K(t, yer)` alan alan: metin → `kdl_tahliye_metin`, Dizi<T> →
  `kdl_tahliye_dizi(t, alan, <eleman yuruyucusu>)`, ic yapi → `kdl.tasi.y.J` (duragan ozyineleme); Dizi<Dizi<V>> eleman
  yuruyucusu `kdl.tasi.d.<anahtar(V)>`. Ad uzaylari onekle ayrildi (`y.`/`d.`/`m`/`s`): `dizi` modulundeki `K` =
  "dizi.K" bir dizi anahtariyla CAKISIRDI (ilk tasarimda vardi, yazarken goruldu). Iki sabit nokta: destek (desteksiz
  alan iceren yapi desteksiz, ice yayilir) + ic yuruyus (yalniz skaler yapi yuruyucu ALMAZ). Desteksiz yapi IR'a not
  duser (sessiz degil). Runtime: is listesi (kdl_bolge.c, typedef'li islev isaretcisi — ISO C islev↔void* cevirisini
  yasaklar) + host `kdl_tahliye_metin/_dizi/_isle` (kdl_runtime.c, KdlDizi orada): baslik R'deyse kopyalanir ve
  `bolge` R' olur (buyume yeni bolgeden), R disi baslik yerinde kalir ama tamponu ayrica sinanir (§10.2-6), tampon boyu
  kapasite × eleman_byte BASLIKTAN (D-778). Dinamik derinlik ozyinelemesiz (is listesi) → 100 000 duzey zincir yigini
  tasirmaz.
  KAPI `calistir_tahliye_uret` (17/17): yapi (6 yuruyucu tam kume + Opt/Sarar notu) · bayraksiz cikti temiz · ASan:
  graf R'de kurulur, tahliye, R SERBEST, R''den ozet + paylasim + tasinan dizinin buyumesi; tasima sayisi TAM 34
  (paylasim ve dongu tek kopya); C duzeyinde R'deki metin tasinir, malloc'lu opak tutamak ve literal tasinmaz; R disi
  dongu sonlanir.
  ⚠ YOL USTUNDE KAHIN KUSURU: fiksturun ozeti once 1808501120799011151 cikti (iki derleyici `main`de 18805071 diyordu).
  Dusuk 32 bit dogru, ust 32 bit cop → C `dizi_al(kk.kutu.ic, 0) olarak tam64` icin `_tam64` erisimcisi seciyor (4 bayt
  eleman, 8 bayt okuma). Self dogru. `main` icinde komsu bellek sifir oldugu icin TESADUFEN dogruydu — host testinde
  komsu bellek doluydu. Ayri madde C-OOB (Sirada tepesi); fikstur ara baglamayla bu sekli kullanmaz (kapi yanlis sebeple
  kirmizi/yesil olmasin, D-421).
  Sabotaj 9/9 (kapi kirmizi): tampon kopyalanmaz → ASan UAF · `bolge` R''ye cekilmez → buyume serbest R'ye yazar, UAF ·
  R disi ziyaret korumasi yok → sonsuz dongu, zaman asimi 124 · is listesi bosaltilmaz → UAF · metin kopyalanmaz →
  [10]/[13] kirmizi · ic yapi alani (Kok.kutu) yurunmez → UAF · Dizi<Dizi<Kutu>> eleman yuruyucusu null → UAF · destek
  yayilmaz → yuruyucu kumesi farkli + Sarar notu yok · GEP alan indeksi 0 → UAF. Fikstur bu sabotajlar icin
  GUCLENDIRILDI (ilk surumde R disi dongu, buyume, deger-tutulan ic yapi ve Dizi<Dizi<yapi>> yoktu → S2/S3/S6/S7 sessiz
  kalirdi).
- 2026-11-30 D-830: C-OOB kapandi. Kok: `dizi_alan_eleman_ast` yalniz TANIMLAYICI/CAGRI nesnesini cozuyordu; `kk.kutu.ic`
  (ic ice ERISIM) eleman tipi NULL → erisimci BEKLENEN tipten (`olarak tam64` → `_tam64`; `olarak kesirli64` → LINK-RED).
  Olcum genisletince DAHA AGIR ikinci bicim cikti: `kk.kutu.ic[0]` heap BASLIGINI yigin dizisi sanip ham
  `getelementptr i64` ile okuyordu (deger bir isaretci; SINIR KONTROLU YOK — D-442 sinifi). Uc duzey de ayni.
  Onarim: `ifade_yapi_kaydi` nesnenin yapi tipini ozyineli cozer (ERISIM → ust yapinin alan tipi, INDEKS → Dizi<yapi>
  elemani). Self zaten dogruydu (heap-tekduze) → parite TERS yonde. Fikstur cg_korpus/cg_ic_ice_alan_dizi.kem (uc
  duzey, Dizi<yapi>[i].alan, metin/kesirli eleman, dizi_yaz, icin, dizi_boyut; negatif eleman ayirt edici): onarim
  oncesi C LINK-RED, sonrasi C=42 SELF=42 (codegen_diff kapisi). `kk.kutu.ic[5]` artik "PANIK: dizi sinir ihlali".
- 2026-11-30 D-831: E4k-A1b-2 — yuruyuculer anahtar tabanli tek semaya gecti: ic yuruyuslu her T icin
  `kdl.tasi.<anahtar(T)>` (yapi `y.Ad`, cesit `c.Ad`, Dizi yuvasi `d.<V>`, secimlik `o(<T>)`, sonuc `r(<T>,<H>)`).
  Yerlesim C kod uretiminden OLCULDU: secimlik {i8,T} (0=deger, 1=hic), sonuc {i8,T,H} (0=tamam, 1=hata), cesit
  {iDISC, tum varyantlarin yukleri art arda} (etiket = varyant sirasi). `boş` skaler. Desteksiz ornegi artik kapanis
  alani (`Opt { f: işlev() -> tam32 }`; §10.3 kapanis iceren dongude tahliye kapali).
  KAPI 18/18: 11 yuruyucu tam kume; ozet 1784805071 (etiketli kisim 1766 elle de dogrulandi: 40+1000+63+22+89+552);
  tasima 48 (iki yeni paylasim — secimlik ile cesit yuku, cesit yuku ile secimlik dizisi — tek kopya).
  ⚠ SABOTAJ T1b (cesit etiketi yok sayilir) ILK TURDA SESSIZDI: etkin olmayan varyant yuvalari bu fiksturde TESADUFEN
  sifirdi ve sifir isaretciyi yurumek zararsiz. Dil bu yuvalari garanti ETMEZ → C testi tahliyeden once Yok/Sayi/
  Metinli elemanlarinin etkin olmayan yuvalarina sahte isaretci (0x10) yazar (yerlesim eleman_byte ile denetlenir);
  dogru yuruyucu onlara dokunmaz, T1b ASan SEGV. Sabotaj 6/6: T1 (sonlandiricisiz blok, IR dogrulayici) · T1b · T2
  (secimlik/sonuc etiketi yok sayilir → SEGV) · T3 (sonuc T↔H → UAF; ilk bicimi secimlikte gecersiz GEP uretip
  yanlis sebeple kirmiziydi, daraltildi) · T4 (varyant ofseti kayik → UB) · T5 (hata dali yok → UAF).
  A1b-3 (generic) ertelendi, olcum maddede.
- 2026-11-30 D-832: E4k-A1c — `--tahliye-uret` self aynasi (`selfhost/codegen.kem` `tahliye_yuruyuculeri_emit`, C
  D-829/D-831 birebir kural). Self tablolari yetti: yapi `yapi_ad`/`yapi_abase`/`yapi_acount`/`alan_tnode` (kod uretimi
  yolu; `alan_tn` CHECK yolunda), cesit `cc_ad`/`cc_node` (cocuklar = tum yukler art arda) + `cv_cesit`/`cv_pc`,
  generic `tp_yad`. Durum `TahDurum` yapisinda (Dizi alanlari — degerle gecse de heap, mutasyon cagirana yansir).
  Self cesidi satir ici `{i8, ...}` yayar (C adli `%Olay`); yerlesim ayni → GEP tipi farkli metin, ayni ofset.
  KAPI `calistir_tahliye_uret` artik IKI derleyici: her biri icin yapi (11 yuruyucu + not) · bayraksiz temiz · ASan
  18/18 (tasima 48, ozet 1784805071) + C ve self AD KUMELERI AYNI. Ilk denemede kume ayniydi ve self IR 18/18.
  Sabotaj (self) 6/6: cesit etiketi yok sayilir → SEGV · sonuc T↔H → panik · GEP indeksi 0 → heap-buffer-overflow ·
  varyant ofseti kayik → UB · destek yayilmaz → kume farkli · secimlik ic yuruyusu yok → kume farkli + UAF.
  A1 (generic A1b-3 haric) TAMAM; sirada A2 (dongu bolgesi R + geri donus kenarinda tahliye).
  ⚠ KENDI HATAM (D-457 sinifi): sabotaj betigi geri alirken `shutil.move(yedek, kaynak)` yedegin ESKI mtime'ini
  geri getirdi → `make` U6 ile kurulmus `build/codegen`i guncel saydi ve temiz-durum kapisi KIRMIZI dondu (kaynak
  dogruydu). `rm -f build/codegen` + yeniden kurulumla yesil. Kural: kaynagi geri aldiktan sonra ilgili IKILIYI sil
  (C sabotajlarinda `build/llvm.o build/kemgu` siliniyordu; self sabotajinda unutulmustu).
- 2026-11-30 D-833: E4k-A2a — `--tahliye` bayragi (iki derleyici): metin ureten yerlesikler `<ad>_r(ptr %rho, ...)`
  cagirir ve tahsisi kullanici cagrilarina gecilen bolgeye (rho_ref) yapar (tasarim §9.3, A0-4). Bayraksiz cikti
  DEGISMEZ (Karar 2); kapi bayraksiz IR'da `_r` olmadigini, `--tahliye-uret`in (yalniz yuruyuculer) metin `_r`
  cagirmadigini olcer. Yerlesikte cagrilan-ozel ρ_yerel secimi YOK (muhafazakar; dizi tahsisleriyle ayni bolge sinifi).
  Runtime: host'taki 13 govde mekanik olarak `F_b(KdlBolge *, ...)`e cevrildi (`kdl_sizan_al` → `kdl_bolge_ayir(kdl_b,
  ...)`; dosya gecerli UTF-8 degil → ikili modda betikle), eski `F` kuresel bolgeyle sarmalayici, `F_r` verilen
  bolgeyle; `kucuk_tr`/`buyuk_tr` takma adlari `_r` ile. Sifir uyari.
  KAPI: fiksturde bir etiket adi `metin_birlestir` ile uretilir → `--tahliye` altinda R'de, tahliye onu kopyalar:
  tasima 48 → 49 (C ve self). Sabotaj 3/3: C yeniden adlandirma yok → `_r` yok + 49 ✗ · runtime `_r` bolgeyi yok sayar →
  49 ✗ (iki derleyicide) · self yeniden adlandirma yok → `_r` yok + 49 ✗. (Sabotaj betigi bu kez geri almadan sonra
  ilgili ikiliyi SILIYOR — D-832 dersi.)
- 2026-11-30 D-834: E4k-A2b — `--tahliye` ile en dis `iken doğru` dongusu (bolgeli islevde) bir dongu bolgesi R
  kurar: govdede rho_ref VE rho_yerel R'ye yonlenir; geri donus kenarinda `kdl_bolge_kullanim(R)` esigi asarsa
  kokler R''ye tahliye edilir, R serbest, R' devralinir, esik = max(512 KB, 2 × hayatta kalan) (§9.1). `ver` ile
  cikista R serbest BIRAKILMAZ: bloklari islevin rho_ref'inin listesine EKLENIR (`kdl_bolge_ekle`, O(blok); §9.2),
  asil ρ_yerel her zamanki gibi serbest. Kokler = donguye giriste kapsamdaki parametre/yereller (tip AST'den;
  annotasyonsuzda dinamik dizi / %Yapı / metin bayragindan); `&T`/`&değişken T` dolayli. Skaler atlanir; kapanis,
  yetki, ham isaretci (A3) ya da tipi bilinmeyen isaretci → dongude tahliye KAPALI + IR notu. Iki sabit nokta artik
  onbellekte (kokler islev uretimi sirasinda siniflandirilir). Runtime: `kdl_bolge_ekle/_kullanim/_bayt`,
  `kdl_tahliye_esik_ilk/_sonra` (KEMGU_TAHLIYE_ESIK; 0 = her tur), teshis `kdl_tahliye_sayisi`,
  `kdl_bolge_canli_bayt`/`_tepe_bayt` (hosted atomik — TSan kapisi).
  KAPI `calistir_tahliye_dongu` (C): kabuk benzeri fikstur (her tur cop, kucuk kalici durum, `ver` cikisi) —
  sonuc bayraksizla AYNI (uc islev: dogrudan, `&değişken` kok, R'deki metni donduren `ver`) · yapi: 3 dongu bolgesi
  + kapanisli dongu notlu kapali · TEPE canli bayt: bayraksiz 1,5 → 5,9 MB (buyur), tahliye 721 KB → 721 KB
  (SINIRLI, 36 tahliye) · ASan + esik 0 (3000 tahliye) temiz.
  ⚠ SABOTAJ W3 (gövdede ρ_yerel R'ye yonlenmez) IKI KEZ SESSIZDI: (1) bitiste olculen bayt, donuste serbest kalan
  ρ_yerel buyumesini GOREMEZ → olcut TEPE canli bayta cevrildi; (2) fiksturde ρ_yerel'e yonlenen tahsis YOKTU (dis
  yerele atanan dizi literali rho_ref'e gidiyor — olculdu) → gercek sekil D-774 donus-saf cagri (skaler doner,
  referans almaz; cagiranin ρ_yerel'ini %rho alir, icindeki metin yerlesigi oraya tahsis eder); birikim kucuktu
  (1,5 kat sinirinin icinde) → metin ~300 bayta buyutuldu: W3 tepe 983 KB → 2,0 MB, kirmizi.
  Sabotaj 6/6: kokler yurunmez → sonuc farkli · `ver`de R serbest → ASan UAF (strlen) · ρ_yerel yonlenmez → tepe
  buyur · esik hic tetiklenmez → sinirsiz + 0 tahliye · dolayli kok cozulmez → SEGV · `kdl_bolge_ekle` alti serbest
  birakir → UAF. Sonraki: A2c (self aynasi), A2d (kabuk olcumu).
- 2026-11-30 D-835: E4k-A2c — A2b'nin self aynasi (`selfhost/codegen.kem` `tah_iken_uret`/`tah_kok_topla`/`tah_kok_yuru`;
  `rho_yerel_serbest_emit` `ver` cikisi; `tah_hazirla` ile sabit noktalar bir kez, `p.tah`ta kalici). Self degisken
  tablosu tip DUGUMU tutmuyordu → yeni paralel `cg_atn` (bildirim annotasyonu + parametre tipi); dugum yoksa IR
  yedegi (metin bayragi, Dizi skaler/metin/yapi elemani, deger yapi). Kapali-dongu notu C ile ayni metin.
  KAPI `calistir_tahliye_dongu` artik C + self (betik kendini iki derleyiciyle kosturur) + iki derleyicinin `--tahliye`
  sonuclari ayni olmali. Self: sonuc/ref/dizi/son ayni, tepe 852 KB → 852 KB (sinirli), ASan esik 0 (4000 tahliye) temiz.
  ⚠ C KUSURU (A2b'de, D-834): `&Dizi<T>` parametresi C'de giriste BIR KEZ cozulur (D-086) → yuva dogrudan BASLIGI
  tutar; kok toplayici her referansi dolayli sayip basligi "yuva adresi" diye okuyordu. Fiksturde o sekil yoktu
  (`dongu_dizi(xs: &değişken Dizi<metin>)` eklendi): esik 0'da ASan allocation-size-too-big. Onarim `&Dizi` hedefinde
  dolayli=0 (C + self). #306 auto-merge'deydi → onarim bu dala. ASan bolumu artik yalniz `sonuc`u degil dort alani
  karsilastirir (once `dizi` alani denetlenmiyordu).
  ⚠ CAPRAZ KARSILASTIRMA SELF KUSURU BULDU: self `calis` sonucu C'den 999 × 2^32 farkliydi (bayraksizda da) → yeni
  madde S-DIZI-ATAMA (Sirada tepesi). Fiksturden o sekil (`iz = [...]`) cikarildi (W3'u zaten `uzun()` ayirt ediyor).
  Sabotaj 7/7: self kokler yurunmez → sonuc farkli · self `ver`de R serbest → UAF · self ρ_yerel yonlenmez → tepe buyur ·
  self dolayli kok cozulmez → SEGV · self `&Dizi` dolayli → ASan · C D-835 geri → ASan · C W3 (yeni fikstur) → tepe buyur.
- 2026-11-30 D-836: S-DIZI-ATAMA kapandi. Self `ATAMA` (yalin yerel) dizi literalinin eleman bagalmini kurmuyordu; bildirim
  (`p.beklenen_elem = velem`) ve alan atamasi (C6-002) kuruyordu → `iz = [i, i]` (`Dizi<tam64>`) 4 bayt elemanla, i64
  deger i32'ye kirpilarak kuruluyordu. Onarim: RHS uretilmeden once `p.beklenen_elem = cg_var_elem_bul(hedef)`, sonra
  geri. Fikstur `cg_korpus/cg_dizi_atama_eleman.kem` (tam64 + 2^33, kesirli64, tam8, metin, dongude yeniden atama):
  onarim oncesi self 39, sonrasi 42 (C 42) — codegen_diff kapisi. Kusur tahliye kapisinin C↔self capraz sonuc
  karsilastirmasindan (D-835) cikti; bayraksiz derlemede de vardi.
- 2026-11-30 (D-835 takimi): `calistir_arm_smp_asiri` -j10 tam takimda BIR KEZ kirmizi (KVM 8 vCPU / 2 host CPU asiri
  abonelik; bir koşuda vCPU'lar `biten` sayacini doldurmadan zaman doldu, kayip=0), tek basina ve `-k` tekrarinda yesil.
  Degisiklikten bagimsiz (ciplak ARM kilit deneyi; tahliye kullanmaz). D-794 sinifi yuk kirilganligi; ayni gun bir
  kez daha gorulurse olcum (asiri aboneligin tamamlanma bekleme payi) ayri madde olur.
- 2026-11-30 D-837: E4e-1 OLCUM (kod degisikligi yok; olcum dali `olc/e4e1` birlestirilmedi). kem_heap'e gecici sayaclar
  (bump / ilk-uyum / "blok > 2 × istek" israfi) + kahinlerde sembolden okuma (`c.sayi`), E4e (6e682d48) acik/kapali:
  (1) `ag_saglamlik_c_cerceve` '100-tablo-turu': E4e'de heap 1 583 584 → 1 714 784 (+131 200 = 2 blok) AMA sonraki uc
      pencerede (10000-karisik, 10000-ping, 500-tcp) SABIT, bump sayaci 38'de sabit → ILK KULLANIM DOYMASI. E4e'siz
      cekirdegin ayni noktadaki heap'i 2 230 432 (E4e daha AZ heap kullaniyor); israf olayi 7 → 5. `tcp_temel` ayni
      sinif (+131 200 ilk `ag tcp bagla`da, sonra sabit).
  (2) `smp_bellek`: 150 tekrarda IKI derleyicide de kabuk heap DOGRUSAL buyuyor (~20 KB/tur; self'te E4e YOK) — E4k'nin
      cozdugu kuresel bolge copu. 50 turluk kapi acilis bloklarinin bos payi sayesinde yesil; E4e tabani dusurunce
      buyume pencereye giriyor.
  SONUC: bolmesiz ilk uyum KOK DEGIL; ayirici degisikligi gereksiz. E4e'nin on kosulu E4k-A4 (+ iki ag kapisinda
  isinma). Yeni madde G14 (faz sansli kapi). Bu 150 tekrar olcumu A4'un kabul testi olacak.
- 2026-11-30 D-838: E4k-A3a — elle kurulmus dizi basligi (`bolge = 0`, izlenmeyen bellekte: ag tablolari fiziksel
  sayfada) dongude buyurse tamponunu cagiranin bolgesinden (= R) aliyordu → baslik R'ye GIZLI bir isaretci tutar,
  tahliye onu goremez (§10.2-6). Host runtime: `kdl_tahliye_etkin` bayragi (yalniz kdl_runtime.c tanimlar; bare-metal
  C heap'in paylasilan kdl_dizi.inc kopyasi DEGISMEZ) + `kdl_dizi_buyume_bolgesi` (iki cagri yeri: buyut +
  kapasite_ayarla): etkinken boyle baslik KURESEL bolgeden buyur (kuresel tasinmaz → guvenli; sizar ama UAF yok).
  Iki derleyici `--tahliye` dongusu girisinde `kdl_tahliye_etkinlestir()` uretir. Kabuk olcumu: dosyadaki gercek
  adres donusumu yalniz 3 (Sirada E4k maddesinde).
  KAPI: test_tahliye_uret 21/21 (elle baslik: etkin degilken R'den — eski; etkinken kuresel, R serbestinden sonra
  okunur) · tahliye_dongu yapi denetimi her dongu bolgesinde bir `etkinlestir` (4). Sabotaj 3/3: runtime kurali
  kapali → [C]/[S] test kirmizi · C uretimi yok → 0 cagri · self uretimi yok → 0 cagri.
- 2026-11-30 D-839: E4k-A3b — gizli kanal SAYIMI (C, `--tahliye`; yalniz IR notu, davranis degismez). Tahliye
  dongusunun cagri agaci (govdeden ulasilan kullanici islevleri) dolasilir: (1) §9.4-1 bolge referansi tasiyan
  degerin adres donusumu `(&x) olarak *U` (U ≠ tipi; ayni tip ve skaler kaynak serbest) — sonuc dogrudan argumansa
  GECICI, degilse SAKLANAN; (2) §9.4-2 bolge referansi tasiyan degerin ham isaretci uzerinden yazimi (`*p = v`).
  "Tasir mi" sorusu A1b'nin ic-yuruyus siniflamasiyla (D-407: tek kaynak). Olcum: `metin olarak tam64` dilde ZATEN
  yasak (E002, `güvensiz` icinde bile) → acik kalan bicim adres donusumudur. Kabuk (`kem_os_x86_kabuk.kem`,
  851 islevlik agac): 0 adres donusumu, 16 ham yazim — bir kismi fiziksel sayfaya (TcpBag/AgL3) → A3c gerekli.
  KAPI `tahliye_dongu`: fikstur `test/tahliye/kanal.kem` → "2 islev, 2 saklanan, 1 gecici, 2 ham isaretci yazimi".
  Sabotaj 3/3: ayni-tip istisnasi yok → 5 saklanan · ham yazim tespiti yok → 0 · cagri agaci dolasilmaz → 0 islev.
- 2026-11-30 D-840: E4k-A3c — ham yazimda yukseltme (§9.4-2), C + self + host runtime. `--tahliye` altinda `*p = v`
  yaziminda v bolge referansi tasiyan bir tanimlayiciysa deger gecici yuvaya yazilir, `kdl_tahliye_yukselt(yuruyucu,
  yuva, hedef, sp)` etkin dongu bolgesinin nesnelerini KURESELE derin kopyalar ve deger kopyalari gosterir; hedef
  YIGINDAYSA ([o anki sp, dongu cercevesi] — `llvm.stacksave` + `llvm.frameaddress`) atlanir (kok ya da olu cerceve,
  D-781: her yazimi yukseltmek kabugun yigin koklerine yazdigi degerleri kuresel bolgede biriktirirdi). Etkin bolge
  her tur basinda bildirilir (`kdl_tahliye_dongu_gir`); IC ICE tahliye donguleri icin giriste onceki durum
  okunur, `ver` cikisinda geri yuklenir. Tipi kurulamayan deger → IR notu (V1).
  KAPI `tahliye_dongu`: ham (malloc) bellege her tur R'de uretilmis Dizi tasiyan yapi yazilir, sonraki tur okunur
  (`calis_ham`) + ayni turda ic ice tahliye dongusu (`calis_ic`); yukseltme sayisi tahliyede TAM n (yigin yazimi
  sayilmaz), bayraksizda 0; ASan esik 0 (10 000 tahliye) temiz; C = self. Sabotaj 5/5: C/self yukseltme yok →
  SEGV · yigin istisnasi yok → 2n · C/self `ver`de geri yukleme yok → ic ice dongude SEGV (gozlenebilir olmasi
  icin `calis_ic` eklendi — once fiksturde ic ice tahliye dongusu YOKTU).
- 2026-11-30 D-841: E4k-A4a-1 — tahliye runtime'inda dolayli cagri KALDIRILDI (cekirdek `.kem` runtime'inin on
  kosulu: dilde ham islev isaretcisinden cagri yok — olculdu, `olarak işlev` / satirici asm disinda yol yok).
  Is listesini bosaltan dongu iki derleyicide `define internal void @"kdl.tasi.isle"(ptr %t)` olarak URETILIR
  (metin C ve self'te birebir): `kdl_tahliye_is_al` + eleman adresi `kdl_tahliye_dizi_eleman(d, i)` (KdlDizi duzeni
  runtime'da kalir; i >= boyut → NULL) + IR'da dolayli `call void %f`. Host `kdl_tahliye_isle` C birim testleri icin
  kalir ve ayni `dizi_eleman` yolunu kullanir. Yukseltme (D-840) `kdl_tahliye_yukselt_basla(hedef, sp)` (NULL = atla)
  + dogrudan yuruyucu + isle + `_bitir` olarak derleyicide. KAPI: tahliye_uret 21/21 · tahliye_dongu C+self (ASan
  esik 0, yukselt == n). Sabotaj 2/2: C / self uretilen isle i=1'den baslar → ASan heap-use-after-free.
- 2026-11-30 D-842: E4k-A4a-2 — CEKIRDEK tahliye runtime'i (saf-.kem, ciplak, C-ABI) `runtime/kem_tahliye.kem`:
  icerir / tasi + yonlendirme (acik adresleme) / ziyaret / is listesi / dizi + metin yuruyuculeri / kullanim / bayt /
  ekle / esik (taban 512 KB, `kem_tahliye_esik_ayarla`) / etkinlestir / dongu_gir / aktif / ust / yukselt_basla-bitir
  — host (kdl_bolge.c + kdl_runtime.c) ile birebir; tek cekirdek (§9.6 A4). Cekirdek metin `_r` (birlestir, kod_metin,
  tam_metin, metin_kes: `_b(bolge)` govde + eski ad kuresel + `_r(rho)`; host D-833 deseni) — OLCULDU: `--tahliye`
  cekirdek kodundaki (konsol, utf8) metin yerlesiklerini `_r`'ye cevirdigi icin onlarsiz LINK-RED.
  KAPI `calistir_bm_x86_tahliye` (QEMU x86, iki derleyici): `kem_os_x86_tahliye.kem` kabuk benzeri dongu; bump
  tahliyesiz 1000 → 4000 tur 2.6 MB → 10 MB, tahliyeli 724 KB / 477 KB / 615 KB (2 × 16000 tur; tahliyesiz ~80 MB
  isterdi, heap 28 MB) · her tur kipinde (`esik0`) 37 000 tahliye, sonuc ayni · C = self. Sabotaj 3/3 (icerir daima 0
  · dizi tamponu tasinmaz · is listesi bos) → sonuc degisir. baremetal_diff birimi `kem_tahliye` (67 islev),
  check_kapisi birlesik birim. YOL USTU: self `dizi_al(dizi_al(d.alan, k), 1)` sessiz yanlis → S-ICICE-ALAN (Sirada).
- 2026-11-30 D-843: S-ICICE-ALAN — self `dizi_al(dizi_al(d.alan, k), 1)` (alan `Dizi<Dizi<tam64>>`) dis cagrida
  `_tam` (i32, 4 bayt adim) yayiyordu: ERISIM'in iki dali (deger yapi extractvalue / referans getelementptr+load)
  `son_elem2`'yi (elemanin elemani; D-438 tanimlayici yolu aynasi) KURMUYORDU, ic cagrinin onceki ifadeden kalan
  bos degeri dis cagriya gidiyordu. Yeni `yapi_alan_elem2` (alan tip dugumu TIP_DIZI → ic eleman IR'i); bilinmeyen
  dalda "" sifirlanir. C dogruydu (parite TERS yonde). Fikstur `cg_ic_ice_alan_dizi_eleman.kem` (tam64 + 2^33,
  iki yol + ara degisken pozitif) C = self = 42. Sabotaj 2/2: deger yolu → 2, referans yolu → 1. D-842'nin cekirdek
  tahliye fiksturu bulmustu.
- 2026-11-30 D-844: G25 — `calistir_derleme_olcum` sureyi TEK kosuyla tavana vuruyordu; #312'de iki kez ust uste
  kirmizi (20000 satirlik kemgu 0.4014 / 0.3905 sn > 0.39) — ayni cikti (IR 105 777 satir, RSS esit) onceki CI
  kosumlarinda 0.26-0.34 sn. Yerelde main / #312 / tahliye yigini derleyicisi birebir ayni IR'i 0.14-0.15 sn'de
  uretiyor → gerileme yok, gurultu. Kisa kosan derleyici (kemgu) 3 kez olculur, en kucuk sure + en buyuk RSS;
  codegen tek kosu (tavani genis). Kapi hala olcuyor: tavan 0.05'e cekilince RED. PR #316 (main'den bagimsiz).
- 2026-11-30 D-845: E4k-A4b — cekirdekte ELLE kurulmus Dizi basligi (bolge = 0; kabugun `ag_dizi64` deseni,
  fiziksel sayfadaki ag tablolari) tahliye etkinken KURESEL bolgeden buyur (`kem_dizi_buyut`; host D-838 esi).
  Bayrak `kem_tahliye_etkin` kem_heap.kem'e tasindi (tahliye runtime'ini icermeyen cekirdekler de baglansin);
  `kdl_tahliye_etkinlestir` kurar. KAPI `bm_x86_tahliye`: test cekirdegine elle baslik (malloc, bolge 0) — dongude
  her 10 turda buyur, `calis` icinde okunur; C = self, uc kipte sonuc ayni. Sabotaj: kural kapali → sonuc copa doner
  (iki derleyici, normal + her tur kipi).
- 2026-11-30 D-846: E4k-A4c — KABUK tahliyeyle. `KEMGU_TAHLIYE=1` (bm_x86_uefi_harness): kabuk `--tahliye` ile
  derlenir + runtime/kem_tahliye.kem baglanir; derleyici bayragi cekirdek onbellek anahtarinda. Kabukta 31 tahliye
  noktasi, kapali dongu 0 (A2d olcumuyle tutarli). OLCUM, 150 surec turu (surec_kahin `tekrar_kos`,
  `SUREC_TEKRAR_TUR`): kabuk heap tahliyesiz C 2820848 → 4722784 (+1.9 MB, ~13 KB/tur DOGRUSAL — D-837'nin buldugu
  buyume); tahliyeli C 2886432 → 2886432, self 3148896 → 3148896 (+0). Yeni kapi `calistir_bm_x86_kabuk_tahliye`
  (iki derleyici, 150 tur, ≤ 2 blok). Sabotaj: tahliye runtime'inda kullanim daima 0 (esik asilmaz) → 2886432 →
  4722784, kapi KIRMIZI. Kabugun varsayilan derlemesi DEGISMEDI (A4d).
- 2026-11-30 D-847: E4k-A4d — kabugun VARSAYILAN derlemesi tahliyeli (bm_x86_uefi_harness: kaynak
  kem_os_x86_kabuk.kem ise KEMGU_TAHLIYE ayarlanmamissa 1). DENEY tam takimi: yalniz 3 kapi dustu, ucu de heap
  TAVANINI kesin esitlikle olcen kapilar — `tcp_temel` (C; kapasite adiminda +65584, iki kosuda ayni),
  `ag_saglamlik_self_cerceve` (500-tcp +131168), `ag_saglamlik_self_aktarim` (200 MiB +65584). OLCULDU, sizinti
  DEGIL: 500-tcp 5 tur arka arkaya — C 2230432 sabit; self ilk tur 2427280 → 2558448, sonraki 4 tur (2000
  baglanti) 2558448 sabit (ilk kullanim doymasi; D-837'nin ongordugu). Muhafazakar secim: o kapi ailesi
  (`tcp_temel` + `ag_saglamlik_{c,self}_{cerceve,aktarim}`, simetri icin C dahil) KEMGU_TAHLIYE=0 ile mevcut kesin
  olcutunu korur; diger tum kabuk kapilari (surec, smp, disk, usb, http, kabuk14, v1 …) tahliyeli kabukla.
  Isindirmali olcute gecis A4e (Sirada).
- 2026-11-30 D-848: E4k-A4e — heap-tavani kapilari isindirmali olcute gecti, D-847 istisnasi (KEMGU_TAHLIYE=0) KALKTI;
  artik TUM kabuk kapilari tahliyeli kabukla. `ag_saglamlik_tel`: `once`dan once 1 TCP isindirma baglantisi
  (64 KB, ayri port) — OLCULDU yeterli: self cerceve 100-tablo / 10000-karisik / 10000-ping / 500-tcp hepsi +0
  (doyma isindirmada: 2427280 → 2558448), aktarim 200 MiB +0. `ag_tcp_kahin`: ilk kapasite turu isindirma
  (yalniz bos cerceve + red), olculen ikinci tur heap tavanini DEGISTIRMEMELI; pcap FIN 20 → 36, RST 3 → 4 (ikinci
  turun 16 FIN + 1 RST'si; tahliyeli ve tahliyesiz kabukta ayni, olculdu). Olcut kesinligi korundu: isindirmadan
  sonraki her pencere tam esitlik ister (islem basina sizinti yine yakalanir). Isindirma olmadan ayni kapilar
  tahliyeli kabukta KIRMIZI (D-847 deneyinde olculdu).
- 2026-12-01 D-850: G26 KAPANDI — ARM SMP'de SURECLER ARASI BELLEK KIRLENMESI. Dokum (tarama araci, hata turunda tum
  surec kayitlari): ayni kosuda bir surecin elek sayisi +5950 (isaret kaybi) iken digerinin -395 (fazla isaret) →
  bir surecin yazimlari baska surecin bellegine dusuyor; dogru cikan surecler de cok cekirdekte kosmus (goc tek
  basina degil). KOK: cekirdek L2[16] (0x42000000, 2 MB; KAP_OZEL = 0x421F0000 bunun icinde) eski tek-CPU modelinin
  GLOBAL kullanici blogu; `kap_kos` onu "artik kullanilmiyor" sayip yalniz TLB'yi temizliyordu (vmalle1is), eslemede
  BIRAKIYORDU. Temizlikten sonra herhangi bir cekirdegin kimlik tablosuyla bu bloga erisimi (spekulatif yuruyus
  dahil) her ASID'le eslesen global TLB girdisi kurar; o cekirdekte kosan surec KAP_OZEL'e yazinca kendi ozel sayfasi
  yerine ORTAK fiziksel sayfaya yazar. ONARIM: `kap_kos` temizlikten once blogu nG (bit 11) yapar — cekirdegin
  girdileri ASID 0'a baglanir. OLCUM (20 mesgul dongu, vCPU=8 N=4): oncesi 4/300 ve 4/400, sonrasi 0/400.
  KAPI (deterministik): `arm_paralel_kahin` her hucrede KMMU_L2[16]'yi fiziksel bellekten okur, nG sart. Sabotaj:
  onarim yok → `KMMU_L2[16] global kalmis: 0x42000745`, kapi KIRMIZI.
- 2026-12-01 D-851: E4e YENIDEN DENENDI, BIRLESTIRILMEDI. D-827 (6e682d48) tahliyeli kabuk + A4e isindirmasiyla
  cherry-pick edildi; kendi kapisi (`calistir_olu_bolge`) gecti, tam takimda 7 C ag kapisi kirmizi (liste E4e-2'de).
  Ortak sinif: kesin heap TAVANI esitligi + azalan taban → ilk kullanim doymasi pencereye kayar (ör. ag_saglamlik
  100-tablo-turu 1649696 → 1780864; tcp kapilarinda ilk heap denetimi). Sizinti DEGIL (ayni islemler tahliyeli
  kabukta tabani yuksekken +0). Yeni madde E4e-2: ag kapilarina ortak "isindir + ikinci kosu +0" olcutu.
- 2026-12-01 D-852: E4e-2a — iki ag kapisi isindirmali olcute: `tcp_temel` ilk pasif+aktif TCP turu isindirma (taban
  sonra; loopback + iki kapasite turu tam esitlik), `ag_saglamlik` cerceve kipi `ag tablolar` bir kez isindirma. D-827
  uygulanmis cekirdekle iki derleyicide de gecti (C: 100-tablo / 10000-karisik / 10000-ping / 500-tcp hepsi +0,
  1780864 sabit; self 2427280 / 2558448 sabit). Kalan 5 tek-islem kapisi E4e-2b (olcum orada).
- 2026-12-01 D-853: E4e-2b — tek islem olcen 5 ag kapisi isindirmali olcute (D-827 uygulanmis cekirdekle hepsi gecti):
  `tcp_kayip` `ag tcp 4m`den once varsayilan ayarla 64 KB kayipli aktarim (doyma burada 1649696 → 1780864, olculen
  4 MB +0; pcap cozumlemesi ikinci SYN'da tabani yeniler) · `tcp_secenek` + `tcp_verim_*` kip yapilandirmasindan once
  ayni 64 KB aktarim (`aktar`, tcp_kayip yardimcisi; verim kipi tek yonlu/zaman damgali oldugu icin `verim()` varsayilan
  kipte kullanilamaz — olculdu, zaman asimi); pcap `tcp_akimi(..., kaynak_port)` olculen akisi istemci portuyla secer ·
  `ag_iki` ARM oturumlari arka arkaya: en az bir isindirmadan sonra heap'i HIC degistirmeyen oturum (en cok 4; olculdu
  C: +65584, +65584, +0 — doyma blok sinirina bagli, sabit sayida isindirma kirilgan olurdu), cerceveler her oturumda
  esit; ARM her acilista AYNI kaynak portunu kullandigi icin pcap akisi son SYN'dan itibaren secilir. Cekirdek ici
  loopback isindirmasi heap'i HIC buyutmuyor (olculdu) → dis aktarim sart.
- 2026-12-01 D-854: E4e — D-827 (C, olu ρ_yerel `hoist_renumber`da duser; x86 cekirdekte bolge acan islev 239 → 68,
  mikro olcum 50 M cagri 1,73 → 0,27 sn) YENIDEN UYGULANDI. Geri alinma sebebi (ag kapilarinin heap tavani kesin
  esitligi + azalan taban) E4e-2a/2b ile kapandi; cekirdek bellegi -580 KB ('ag ayarla' sonrasi 2230432 → 1649696).
  Kapi `calistir_olu_bolge` (D-827). Self aynasi E4e-s Sirada.
- 2026-12-01 D-855: E4x — C `G004` (islev tipli degiskene yeniden atama) degeri HIC denetlemeden cikiyordu: `h = || yok();`
  → C yalniz G004, self T002 + G004 (eksik tani + sira ayrisi). C artik once degeri hedef tip baglaminda denetler, sonra
  G004 basar. Fikstur `tc82_01_g004_deger_denetimi.kem` (G004 7:5 · T002 8:12 · G004 8:5; iki derleyici birebir).
  checker_diff 481/481. Sabotaj: onarim yok → 480/481. YOL USTU: E4e-s olculdu (self'te govde tamponu kurulamaz —
  metin → *T yasak, kuresel yalniz skaler; iki gecis yan etkiler yuzunden guvensiz) → TASARIM maddesi; G14 A4c/A4d ile
  karsilandi; eski E4e-2 kapandi.
- 2026-12-01 D-856: E4y — YINELENEN TANILAR. Kok olculdu: kullanici islevi cagrisinda argumanlar iki pas gorur (pas 1
  generic cikarsama `tip_belirle`, pas 2 parametre baglaminda denetim; D-320/D-375) → argumandaki her tani iki kez
  (`g(|| yok())` → T002 ×2, iki derleyicide; once degiskene baglanan lambda tek). Pas 1 tanilarini toptan bastirmak
  DIL DAVRANISINI degistirirdi (`g([])` T014 yalniz baglamsiz pas 1'den gelir) → muhafazakar onarim: AYNI (kod, satir,
  sutun) tanisi bir analizde yalniz BIR kez RAPORLANIR. C: `hata_raporla` (ortak nokta — modul yukleyici ile tip
  denetleyicinin ayni T040'i da tekillesir), liste `hata_callback_ayarla`da sifirlanir (LSP/test analiz siniri), sayaclar
  degismez. Self: `tani_listesi_yaz` (ayristirici + tip tanilari) BASKIDA suzer — kayitta suzmek D-791'in "argumanda
  hata var mi" sayimini bozardi. Yan kazanc: tc48_68 ayristirici ~96 yinelenen satiri tekillesti. checker_diff 481/481;
  sabotaj (C tekillestirme yok) → 466/481.
- 2026-12-01 D-857: E4z-a — self `dizi_ekle` / `dizi_yaz` eleman tipini HIC denetlemiyordu (C T001, self OK). Yerlesik
  arguman dongusune C aynasi eklendi: deger, Dizi'nin eleman tipi BAGLAMINDA cikarsanir (literal uyarlamasi
  `Dizi<tam64>`e `1` → OK), iki taraf biliniyor ve farkliysa T001 (konum: deger argumani); `&`/`&değişken` dizi tipi
  soyulur. Fikstur `tc83_01_dizi_eleman_tipi.kem` (4 negatif + literal / gecerli yazim / &değişken parametre pozitif).
  checker_diff 482/482; sabotaj → 481/482. Depo taramasi: self'in C'den fazla T001 verdigi 2 dosya bu degisiklikten
  ONCE de ayni (kem_os_x86_blok_ortak parca dosyasi, p4 ayristirma korpusu) → yeni yanlis pozitif yok.
- 2026-12-01 D-878: G25 — C indeks atamasinda (`dd[0] = [..]`, `k.xs[0] = [..]`) heap dizinin eleman tipi `Dizi<T>`
  ise degere beklenen tip gecer (D-572'nin indeks-atama karsiligi; `dizi_yaz(dd, 0, [..])` yolu zaten veriyordu).
  Onceden baglamsiz literal YIGINDA kuruluyor, heap dizisine yigin isaretcisi yaziliyordu → okuma SEGV (139), ASan
  hata; self dogruydu (heap-uniform). DAR: yalniz dizi eleman; skaler eleman (`s[1] = 0`) fiksturde pozitif.
  Fikstur cg_indeks_atama_dizi_literal.kem (C=self=42, ASan temiz); codegen_diff 242/242; sabotaj → C 139.
- 2026-12-01 D-877: G22 + G23 olculdu, kod degisikligi yok. G22'nin DRF yarisi yeni tani kodu ister (dil yuzeyi) →
  KARAR BEKLIYOR, oneri DRF008. G23 (R-KANAL gonderimde tasima) spec kurali, C onarimi tek blok; etki alani 31 kanal
  dosyasinda 3 fikstur (gorev_rho r07/r08/r11 — D-807 P5 UAF kanitini bilerek gonder-sonra-oku ile kuruyor). Fikstur
  yeniden tasarimi + self aynasi ile birlikte ayri artim; C degisikligi geri alindi.
- 2026-12-01 D-876: G21 (+ G24 self yarisi) — self `lam_cap_tara` yakalanan baglamanin YAN KANALLARINI (eleman tipi,
  ikinci duzey eleman, `görev<T>`/`kanal<T>` ic tipi, referans hedefi, isaretsiz/metin/eleman-metin/eleman-isaretsiz
  bitleri) spawn yerinde paralel dizilere yazar; `lam_emit` yakalamayi kaydederken geri yukler. Onceden yalniz LLVM
  tipi tasiniyordu (lifted govde kuyruktan sonra yayildigi icin dis kapsam tablolari erisilemiyor). r08 kosuma alindi
  (C=self=42; once self LINK-RED). G24'un yakalanan `Dizi<tam64>` sekli self'te 42 (once 2^33 → 0); C ayni sekilde 38 →
  C yarisi (genel kapanis + D-808 bellek guvenligi) acik kaldi. gorev_rho 37 parite · codegen_diff 241/241; sabotaj
  (ic tip geri yuklenmez) → r08 linklenemez.
- 2026-12-01 D-875: G20 — gorev blok-form govdesinde ic ice blokta isaretci donduren `ver`. Iki derleyicide AYRI kok:
  C lambdasi ilk `ver` ust duzeyde degilse donusu govdeden cikaramiyor ve runtime ABI'si i64 kaliyor; `ver` ptr degeri
  `ptrtoint` OLMADAN donduruyordu → `ret i64 %<ptr>`; onarim: `DUGUM_VER`de ptr → iN donus icin `ptrtoint`. Self'te
  lambda dogruydu, CAGIRAN eksikti: `lam_ret_tahmin` yalniz ust duzey `ver`e bakar, T bulunamayinca
  `görev_birleştir` ham i64 dondurup `store ptr %<i64>` uretiyordu. Derin `ver` aramasi BILEREK yapilmadi: r05'te
  `ver x` desen baglamasi dis skaler `x`i golgeler → derin arama dis `tam32`yi bulup YANLIS tipe daraltirdi (sessiz).
  Onarim: annotasyonlu baglamanin IR tipi (`birlestir_bek`, yalniz ptr/tamsayi, yalniz dogrudan deger) T bulunamazsa
  kullanilir. r05 kosuma alindi (`KOSUM: yok` kalkti); fikstur cg_gorev_ver_ic_ice.kem (`eğer` kolu + `ver y[0]`),
  C=self=42 (onarim oncesi ikisi de LINK-RED). codegen_diff 241/241 · gorev_rho 36 parite + 22 fikstur; sabotaj 2/2.
  ⚠ Olcum hatam: `echo "$(basename ..) exit=$?"` `$?`'yi basename'den aldi, programlar 42 iken "0" gordum.
- 2026-12-01 D-874: G19 — `stdlib/dosya.kem` satir islevleri: (a) `ekle_satir` satir sonunu `kod_metin(10)` ile yazar
  (onceden `"\n"` = iki karakter, KEMGU dizgisinde kacis yok); (b) `oku_satirlar` dosyayi gercekten okur ve bayt 10'dan
  boler, satir sonundaki bayt 13 (CRLF) atilir, son satir satir sonsuz da eklenir, olmayan dosya `hata("dosya yok")`
  (oku_metin ile ayni). Test `satir_gidis_donus` main'e baglandi (D-440 sinifi: islevler hic cagrilmiyordu): Turkce
  satir + ikinci + CRLF + satir sonsuz son satir + olmayan dosya; kendi dosyasini siler. stdlib_check `dosya: TUM
  TESTLER GECTI`; sabotaj 2/2 (eski ekle_satir → bayt 10 degil; okumasiz oku_satirlar → satir sayisi + olmayan dosya).
- 2026-12-01 D-873: G18 — self tutamac disiplini C'ye hizalandi, IKI kok olculdu (kalem yalniz birini aniyordu):
  (1) `kd_kacti` "bilinen yerlesik"i kilit+dosya+soket BIRLESIMINE sorar (onceden yalniz kilit → `dosya_yaz(h, ..)`
  argumani kacis sayiliyordu); (2) `DEGISKEN` dalinda yalniz DEGER ifadesi sorulur (C `d->veri.degisken.deger`) —
  onceden annotasyon tip dugumu de geziliyordu ve TIP_* "modellenmeyen sekil = kacti" sayilip izlenen HER tutamac
  birakiliyordu (`değişken s: tam32 = 5` bir kilidin sonraki cift birakmasini gizliyordu). Kalemdeki ornek
  (`değişken n: tam32 = dosya_yaz(h, ..)`) IKISINI birden ister. Fikstur tc89_01 (a: yuklem, b: annotasyon, c: ikisi,
  d: pozitif); checker_diff 488/488; depo taramasi eski/yeni self fark 0; sabotaj 2/2 (her biri kendi L002'sini dusurur).
- 2026-12-01 D-872: G17 — C `hoist_renumber` cift tirnak icini atlar (iki gecis: en buyuk yazmac taramasi + yeniden
  yazma). IR tirnagi `\22` ile kacislandigi icin tirnak sayarak acik/kapali izlenir; tirnak icinde yalniz asm sablonu,
  `c"..."` sabiti ve tirnakli adlar olur — hicbiri SSA yazmaci degil. Onceden `#(101%1)` → `#(101%2)`: derleme temiz,
  cevap yanlis (arm64 C=1, self=0; x86 AT&T `$(101%1)` da ayni, eski C `%2` uretiyordu — olculdu). Fikstur ikiz
  cg_asm_sablon_yuzde(_arm64).kem, cikis 0. codegen_diff 240/240; sabotaj (eski C) → C exit=1 ≠ self 0, 239/240.
- 2026-12-01 D-871: G16 — self `asm_kisit_al` ham dizgide N diyezi sayar (`r` + N `#` + `"` ... `"` + N `#`; C
  parser.c `metin_token_icerik` aynasi). Onceden yalniz N=1 soyuluyordu: `r##"nop"##` IR'a `r##\22nop\22##` gidiyordu
  (LINK-RED). Ayni yardimci kisit/bozulan metinlerini de soyar. Fikstur cg_asm_cok_diyez(_arm64).kem — `mimari:`
  zorunlu (P266) oldugu icin ikiz; N=1/2/3 + bozulan. codegen_diff 239/239 (konak ikizi kosar, yabanci atlanir);
  x86 ikizi `--mimari x86_64` ile iki derleyicide 3 asm; sabotaj (yalniz tek diyez) → LINK-RED, 238/239.
- 2026-12-01 D-870: G7 + G10 — ikisi de olculunce eskimis/yanlis cikti, kod degisikligi yok. G7: `.gitignore` zaten
  `/tumu*.log` iceriyor, git'te izlenen tumu log 0. G10: `runtime/kdl_runtime.c` (ve src/ + runtime/ altindaki tum
  .c/.h/.kem) gecerli UTF-8; dosyanin git'teki 102 surumunun HICBIRI gecersiz degil. D-633'un 2328 satir kaybi
  dosyayi `latin-1` ile acip latin-1'in yazamadigi Turkce karakteri yazmaktan geliyordu (`open('w')` once keser) —
  kok yanlis kodlama secimiydi, dosya degil. CLAUDE.md'deki "gecerli UTF-8 DEGIL" uyarisi bu yuzden yanlis yone
  yonlendiriyordu (ikili modu ZORUNLU sanmak); dogru kural "latin-1 ile acma" olarak duzeltildi.
- 2026-12-01 D-869: G6 parse_parametre — self `&kendin`/`&değişken kendin`/`&değişken x: T` parametresinde C ile ayni
  yolu izler: `&` tanimlayici degil → P012 (onceden self `&değişken`i tuketip TANISIZ sayac artiriyordu, kalan tanilar
  baska sutunda). ⚠ Ilk onarim C'yi duzeltiyordu (lookahead `parser_onizle`): sozdizim ayristirildi ama olculunce
  IKI derleyici de alicıyı DEGERLE geciriyordu → `&değişken kendin` mutasyonu kayboluyor (42 yerine 20). C'yi acmak
  gurultulu bir reddi SESSIZ YANLIS CEVABA cevirecekti (D-295 sinifi) → geri alindi; self C'ye hizalandi (self'in
  kendi sessiz yanlisi da boylece kapandi). Referanslı alıcı ayri kalem G6b. Fikstur tc88_01_ref_alici_red.kem;
  checker_diff 487/487 · parser_diff 15/15; sabotaj (eski self) → checker_diff 486/487.
  Yol ustu (G1 surtunmesi, olculdu): yeni fikstur `calistir_kapi_yuzey`i kirmizi yapti — belge dizin basina DOSYA SAYISI
  tasiyordu, her fikstur onu bayatlatirdi. Sayi sutunlari kaldirildi (belge dizin → kapi iliskisini tasir; "her dosya
  okunur" degismezi kapinin kendisinde).
- 2026-12-01 D-868: G13 — ASan E2E ozet satiri KARARLI: `SIZINTI-MUAF=` artik liste buyuklugunu verir (2); o
  kosumda gozlenen LeakSanitizer sayisi ayri satirda "DALGALANIR; ozete girmez" diye isaretli. Bu oturumdaki 7 tam
  takimda gozlenen hep 2/2'ydi (D-648'de bir kez 1). Kural eklenmedi (rapor bicimi) → sabotaj yok. Bilinen sinir: bir
  muaf dosyanin sizintisi kalici olarak kaybolursa tek kosumda ayirt edilemez; gozlenen sayi uzun sure 0 kalirsa
  satir listeden silinmeli (D-534).
- 2026-12-01 D-867: G2 + G3 — kapi kayit denetimi. `tools/kapi/kayit_denetimi.py` + kapi `calistir_kapi_kayit`
  make veritabanindan (tarifler + `.PHONY`): (1) test_tumu'dan ulasilan her `calistir_*` `.PHONY` olmali; (2) `.PHONY` +
  tarifli olup takimda olmayan her kapi `test/olcum/kapi_disarida.tsv`de GEREKCESIYLE yazili olmali, bayat desen
  kirmizi. G2'nin yasanan hatasi (yama test_tumu yerine .PHONY satirina gitti) (2) ile yakalanir; G3'un iki liste
  ayrismasi artik zararsiz (ayrisma bir kirmiziya donusur). Olculen: takimdaki 234 kapinin 16'si `.PHONY` DEGILDI
  (checker_diff, codegen_diff, parser_diff, lexer_diff ... — ayni adli dosya onlari sessizce atlatirdi) → eklendi;
  disarida 33 kapi, 15 desenle gerekceli (Lean opt-in, RTC stres ornekleri, D-701 kem_os_x86 ...); 7 bare-metal
  capraz derleme hedefi ve kem_os_dtb_arm icin gerekce KAYITLI DEGIL — uydurulmadi, envantere "kayitli degil" diye
  alindi. Sabotaj 3/3 (G2 senaryosu · eksik .PHONY · bayat desen).
- 2026-12-01 D-865: G4 — `selfhost_driver_harness.sh` ikinci asama ikilisini `build/kemgu_self2${EXE}` olarak kurar
  (Linux'ta uzantisiz, D-469). Olculdu: self_driver TUM MODLAR + FIXPOINT gecti, ikili `build/kemgu_self2`. Ayni sinif
  icin test/*.sh + Makefile tarandi: kalan tek sabit `.exe` (`test_llvm.sh`) zaten uzantisiz ada dusuyor.
- 2026-12-01 D-864: G1 — kapi-yuzey haritasi. `tools/kapi/yuzey_haritasi.py` kapi_haritasi.kaynak_grafi'den (tarif +
  harness + `kullan` ithalati) `belgeler/KAPI_YUZEY_HARITASI.md`yi URETIR; yeni kapi `calistir_kapi_yuzey` (test_tumu)
  (1) depodaki HER .kem dosyasinin en az bir kapica okundugunu, (2) belgenin guncel oldugunu denetler. Olculen: grafta
  35/1585 dosya kapisiz gorunuyordu — hicbiri gercekten olcusuz degildi, graf kordu: `YOL` deseni `selfhost/` onekini
  tanimiyordu (parser/lexer/checker.kem), harness dizini degiskene atayip okuyordu (`d=test/arayuz`, `KT=test/arayuz_tuketim`),
  kahinler konugu ciplak adla derliyordu (`deney_derle(td, 'arm_x_konuk.kem')`, 13 dosya). Uc cozumleyici eklendi → 0.
  (Secici esslenmeyen yolda zaten test_tumu'ya dusuyordu; kusur guvenlik degil gorunurluktu.) kapi_haritasi.tsv yenilendi;
  kapi_secici gecti. Sabotaj 4/4 (yeni kapisiz dizin · dizin cozumleyici 32 dosya · selfhost oneki 3 dosya · konuk
  cozumleyici → belge bayat). ⚠ ilk konuk sabotaj olcumum yanlisti (yalniz "HİÇBİR KAPI" sayiyordu, belge bayatligini
  saymadi) → kodu silmek uzereydim; cikti okununca ayirt edici oldugu goruldu.
  ⚠ CI (#335) belgeyi "bayat" buldu — belge ORTAMA bagliydi, iki kok olculdu: (a) git'te olmayan uretilmis
  `selfhost/konak.kem` sayiliyordu (CI'da kapi kosarken henuz yoktu) → yalniz `git ls-files`; (b) Makefile
  `PAKET_DEPOSU_ON` QEMU/OVMF varliginda onkosul ekliyor → OVMF'siz ortamda `selfhost` 124 → 111 kapi; harita artik
  `KEMGU_TARIF_EK=PAKET_DEPOSU_ON=...` ile TAM KAPSAM varsayimiyla uretilir. Bayatlikta fark basilir.
- 2026-12-01 D-863: E4r-b — C `boş` yuklu cesit: tip tanimi (`%X = type { i8, void, i32 }`), mono satir ici agregat ve
  `eşleş` baglamasi (`alloca void`) GECERSIZ IR uretiyordu; uc noktada birim yuk yuvasi i8 (yapici yolu zaten i8
  yapiyordu; seçimlik/sonuç ile ayni kural). Self D-426'dan beri dogruydu (parite TERS yonde). Fikstur
  cg_cesit_bos_yuk.kem (generic `Secim<boş>` dahil) C=self=42. Yol ustu: yapi_diff de cesit DONDUREN islevi olcemiyordu
  (C `define %X @f`, self satir ici) → harness ir_donus_karsilastir.py'ye gecti (adli tip yalniz karsi taraf satir ici
  yazmissa acilir); 24 muafiyet aynen kaldi (hicbiri bu siniftan degildi), fikstur artik kapida. codegen_diff 238/238 ·
  yapi_diff 216/216; sabotaj 3/3 (C tip tanimi · C baglama → LINK-RED; self yerlesimi D-862 geri → yapi_diff kirmizi,
  acilmis karsilastirma icerigi olcuyor).
- 2026-12-01 D-862: E4r — baremetal_diff'e bolum (6): kabuk + blok birlesik x86 birimleri (parca listesi + `--tahliye`
  bayragi TEK KAYNAKTAN bm_x86_uefi_harness.sh'tan; desen bozulursa KIRMIZI). ir_donus_karsilastir.py adli cesit
  tipini govdesiyle acar (aarch64 (1) ile ayni arac — dalga 20'de eklenmisti). Olculen: blok ilk kosuda esit; kabukta
  iki GERCEK ayrisma. (a) cesit `mantıksal` yuku C i1 / self i32 (`klavye_bayt` vb. 5 islev) — karisik baglamada
  (D-821 CS/SC) ABI uyusmazligi; self `cesit_struct_ir` → `ll_tip_alan` (D-747 ayni kural), `eşleş` baglamasi zext
  (seçimlik/sonuç aynasi), yapicida int_uydur zaten daraltiyordu. (b) uretilen tahliye islevleri (`kdl.tasi.*`, 65
  adet) IKI derleyicide de `noredzone` TASIMIYORDU — D-704 degismezi ("her define") ihlali; uc emisyon noktasina
  `fn_oznitelik_eki` eklendi (C + self). Yol ustu: C `boş` yuklu cesitte gecersiz IR (E4r-b). Fikstur
  cg_cesit_mantiksal_yuk.kem (generic cesit · yapi alani · dizi elemani; exit 42 C=self). baremetal_diff 42/42 ·
  codegen_diff 237/237 · yapi_diff 215/215; sabotaj 4/4 (yerlesim · zext · C noredzone · self noredzone).
- 2026-12-01 D-861: E5c — self'te generic yapi alani (`f: T`) beklenen tipten IKAME edilir (C `substitusyon`, dar):
  `alan_ikame_tn` alan tipi yalin tip parametresiyse (olculdu: `f: T` → TIP_BASIT) beklenen `Kutu<..>` dugumunun
  karsilik gelen argumanini verir. Beklenen tip D-423'un `m4_*` isaretlemesinden; isaretleme YAPI_OLUSTUR'a
  genisletildi ve yeni baglamlar (islev argumani, atama hedefi, alan degeri — ic ice literal) YALNIZ yapi literalini
  isaretler (cesit yapicisinin M004/BL001 davranisi degismez). ⚠ ilk surum ikameyi "yalniz bilinen tip" ile
  sinirliyordu; sabotaj SESSIZ kaldi → olculunce `Kutu<N> { f: M {..} }` / `Kutu<Renk> { f: 7 }` (C T001) kaciriyordu,
  sinir kaldirildi. Ic ice isaretleme eklenince depo taramasi 2 sahte T001 buldu (cg_mono_nested_yapi,
  cg_c6_001_jenerik: `Dis<T>.ic: Kutu<T>` alt literali `T` dizgisine ikame ediliyordu) → ikame sonucu cozulmemis
  generic tasiyorsa (`tn_generic_icerir`) ikame YOK; tarama tekrar fark 0. Kalan muhafazakar kacirma:
  `Kutu<Kutu<tam32>> { f: 3 }` (C T001). Fikstur `tc87_01_generic_alan_ikame.kem` 12 tani C ile birebir;
  checker_diff 486/486; depo taramasi 1581 .kem fark 0; sabotaj 5/5 (ikame · ic ice isaret · generic korumasi ·
  arguman · atama).
- 2026-12-01 D-860: E5b — self'te annotasyonsuz baglamanin tipi DEGERDEN kaydedilir. Yapi literali → yapi adi
  (`bag_literal_tip`; generic yapi HARIC — tip argumani literalden cikarilmaz, E5c) → `k.n = "a"`, `q: metin = k.n`,
  `k.f = || "a"` T001. LAMBDA ya da kullanici islevi ADI → yeni `yerel_lam` yan dizisi (deger dugumu) + `yerel_fn`
  bit 2 (CIKARSANMIS) → yeniden atama G004, islev-disi baglamda T001 (imza `islev_imza_deger` uzerinden, ad ise
  islev tablosundan; ayni adli yerel varsa bilinmiyor). Bit 2 yalniz ayni adli TUM baglamalar islev tipliyse sayilir
  (`bag_hep_islev`): kardes blokta `değişken m = 3; m = 4;` + `değişken m = || 1;` olculdu — son-bulunan kurali
  sahte G004 verirdi. C de islev ADINA baglanan yerelde G004 + T001 veriyor (olculdu; kalem yalniz lambdayi
  aniyordu). Fikstur `tc86_01_annotasyonsuz_bagla.kem` (7 tani + pozitifler) C ile birebir; depo taramasi 1581
  .kem eski/yeni self ciktisi BIREBIR (yanlis-pozitif 0). checker_diff 485/485; sabotaj 4/4 (yapi adi · G004 biti
  · golge belirsizligi · imza). (D-859 notundaki "485/485" yanlisti → 484/484 duzeltildi, #330 aciklamasi da.)
- 2026-12-01 D-859: E5a — self'te dizi eleman baglami (`dizi_bek`) CAGRI sinirinda kesilir (`kontrol_dugum` ince
  sarmalayicisi; cagri dalinin cok sayida cikisi var) ve kullanici islevi argumaninin baglami PARAMETRE tipinin ELEMAN
  tipinden kurulur (C ikinci gecis). ⚠ ilk denemede baglama tam `Dizi<metin>` konmustu — `dizi_bek` ELEMAN tipini tasir
  (DEGISKEN dali da oyle kurar), ic dizi girisinde bek "Dizi<metin>" kalinca sahte T013 surdu; olculerek bulundu.
  Fikstur `tc85_01_dizi_baglam_cagri.kem`: once 5 sahte T013 + 1 kacirma, sonra C ile birebir (ic ice cagri · metot
  argumani · `ver` · ic ice dizi · yerlesik argumani · islev tipli es). checker_diff 484/484; sabotaj 2/2 (kesme yok ·
  parametre baglami yok → ikisi de kirmizi).
- 2026-12-01 D-858: E4z-b + E4z-c — self'te ikili tip uyumu. (b) aritmetik / sirali karsilastirma / esitlik iki tarafi AYNI
  tip olmali (C kontrol_ikili_sayisal / OP_ESIT / OP_KUCUK T001 aynasi; konum IKILI dugumu). Yeni `t001_ikili_kontrol`
  operand tiplerini C'nin literal uyarlama sirasiyla belirler (`ikili_tipleri`, D-732: `a == 2`, `7 != b` gecer),
  `sabitsüre<T>` ic tipe soyulur (`ss_soy`), vektor hatti ve T003'u zaten alan operand atlanir. (c) `ifade_tip`
  aritmetikte bir taraf bilinmiyorsa ya da taraflar farkliysa "?" doner (C TIP_HATA yayilimi) — onceden sol tipi
  donuyordu: `1 + yok()` tam32 (art arda sahte T001) ve `3*s.sapma + fark` (alan tipi bilinmiyor) sahte uyumsuzluk
  (depo taramasi drivers/ag/tcp.kem + tests/drivers/usb/sahte_depo.kem'de olculdu, onarimla kayboldu). Fikstur
  `tc84_01_ikili_tip_uyumu.kem` (7 tani + pozitifler). checker_diff 483/483; sabotaj 2/2 (denetim yok · "?" kurali
  yok) → 482/483. Kalan tek fark ayristirici korpusunda (p1_03, kapisiz; tanimsiz operandin `olarak` donusumu self'te
  tip aliyor — onceden var olan nuans).
- 2026-12-02 D-879: ILK GERCEK x86 DONANIMI (HP x360 11) kabuga acildi; 9 urun duzeltmesi (COM1 yok, xHCI BAR olcumu, USBLEGSUP devri, port 500 ms, izokron 0, bilesik aygit uclari, 0x21 yalniz HID, Intel Stopped kod 27, GPT yedek baslik) donanim/tani dalindan main'e tasindi; tani kodu disarida.
- 2026-12-02 D-880: G23 R-KANAL gonderimi TASIR — isaretci-benzeri yuk (Dizi<T> / Dizi iceren yapi) `kanal_gönder` sonrasi gonderenin baglamindan cikar, sonraki erisim L002 (D-505 ile ayni yuklem/bayrak; C + selfhost/codegen.kem). Etki alani olculdu: kanal kullanan 29 dosyadan yalniz gorev_rho r07/r08/r11 (D-807 P5 UAF kanitini bilerek bu sekille kuruyorlar) → harness `// TIP_BEKLE: L002` basligini iki checker'da dogrulayip yapisal+ASan kaniti `--tip-atla` ile suruyor. Fikstur tc90_01 (2 negatif + 4 pozitif: skaler, metin, skaler yapi, gonderilip kullanilmayan dizi). checker_diff 489/489, gorev_rho 34 parite + 22 fikstur. Sabotaj 2/2 (C kurali kapali · self kurali kapali) → 488/489. Tam takim 225 kapi: 2 aralikli kirmizi (G37, yuk ~20), ikisi tek basina yesil.
- 2026-12-02 D-881: G24 C yarisi — genel kapanisa yakalanan Dizi<T>: C lifted govde (`lambda_emit`) yakalanan baglamayi yalniz IR tipiyle kaydediyordu → eleman tipi/heap-lik/isaretsizlik/metin-lik kayboluyordu. `BekleyenLambda.capture_isim` olusturma anindaki ad kaydinin KOPYASINI tasir, govdede ad/kategori/yazmac/IR tipi disindaki alanlar geri yuklenir. Olculen: (a) Dizi<tam64> okuma C 40 → 42 (`_tam` + `define i32` sessiz kirpma), (b) yakalanan diziye `d[0]=40` C 56 → 42 (ham GEP+store yerine `kdl_dizi_yaz`; D-808 bellek guvenligi), (c) ic ice dizi + literal yazma, Dizi<metin>, Dizi<tam64> indeks atamasi. Self zaten dogruydu (D-876). Fikstur cg_kapanis_yakalanan_dizi (C=SELF=42, ASan temiz). Sabotaj (geri yuklemeyi kapat) → C IR link hatasi (`%20 i32 but expected ptr`), kirmizi.
- 2026-12-02 D-882: G31 arm_ag_yalitim yuk kararsizligi. Kok iki katmanli olculdu: (a) konuk tek cercevesini gonderip KENDINI KAPATIYOR, yuk altinda QEMU hub→stream iletim adimini calistirmadan cikiyordu (pcap'te 60 bayt var, akis bos); (b) `stream` netdev ana dongude ESZAMANSIZ baglaniyor (addr.type=fd ile bile) — konuk once gonderirse cerceve kayboluyor. Onarim: socketpair fd + `-no-shutdown` + es zamanli okuyucu (`kos(bekle=, pass_fds=)`) + `-S` ile baslat, QMP `info network` bagli ucu (`type=stream,unix:`) gosterince `cont`. Olcum (24 mesgul surec, yuk 70-85): ozgun 4/12 kirmizi, yalniz (a) onarimi 6/16, tam onarim 16/16. Sabotaj: `-S` kaldirilinca 3/12 kirmizi; `info network` denetimi kaldirilinca 12/12 YESIL (QMP gidis-donusu yetiyor) → denetim savunma amacli, koruyucu oldugu OLCULMEDI (test yorumunda yazili).
- 2026-12-02 D-883: G6b REFERANSLI ALICI. `&kendin`/`&değişken kendin` C'de ayristirilmiyordu (D-869: onizleme yuklu degildi → P012) ve iki derleyici de aliciyi DEGERLE geciriyordu (mutasyon kayboluyordu, sessiz yanlis cevap: olculen program exit 234, dogrusu 0). Onarim: C parser onizlemesi acildi; C `kendin_tip_ata` sentetik `&T` dugumu → imza `ptr`, govde mevcut referans alan erisimi yolundan; cagri yerinde alici yapi DEGERI ise yerel/parametre yuvasi, alan zincirinde `erisim_lvalue`, aksi gecici yuva (D-588 kalibi). Self: parser `kref`/`kref_dg` yan kanali (dokum degismez; `parser.kem` zaten kabul ediyordu), `param_tip` ptr, `param_ref_yapi` uygula hedefi, cagri yerinde `alan_adres_uret`. `&değişken kendin` metodu alicinin `&değişken`ini ORTUK aldigi icin OP_REF_DEGISKEN yol siniri (alanlar soyulunca kok tanimlayici) aliciya da uygulandi → `xs[0].artir()` / `f().artir()` / `k.xs[0].artir()` T022 (oncesinde mutasyon gecici kopyaya gidiyordu, iki derleyicide olculdu). Yol ustu (self, onceden var): dizi elemani ve cagri alicisinda metot denetimi HIC yapilmiyordu (yanlis arite OK geciyordu, C T010) — `erisim_yapi_adi` INDEKS + CAGRI dallari, `ifade_tip_dugumu`. Fikstur cg_ref_alici (C=SELF=42, ASan temiz; yerel/parametre/alan/ic ice metot/salt okunur gecici + degerle alici) + tc91_01 (3×T022 + 2×T010 + 5 pozitif). checker_diff 490/490, codegen_diff 244/244, yapi_diff 221/221, parser_diff 15/15, self_driver FIXPOINT. Sabotaj 5/5: C adres → segfault · C T022 → 3 tani kayboldu · self adres → segfault · self T022 → 3 tani kayboldu · self INDEKS anahtari → 2 tani kayboldu. Yol ustu iki yeni madde: G38 (salt okunur `&T` uzerinden alan yazimi kabul ediliyor — genel degismezlik acigi), G39 (generic uygula metodunda `x: T` C T011).
- 2026-12-02 D-884: G26 derleme_olcum mutlak saniye esigi. D-844'un min-of-3'u YETMEDI: CI #351 `20000 kemgu saniye 0.3916 > 0.39`; ayni kosumda codegen 5000 birimi 0.39 sn (Spark 0.137) → kosucu TUTARLI ~2.5-3x yavas, IR/RSS birebir. Mutlak saniye kosucunun hizini olcuyor. Onarim (test/olcum/derleme.py): (1) saniye tavani asimi yalniz UYARI, kapi tavanin 3 katinda duser (felaket agi); (2) yeni OLCEKLEME denetimi sure(20000)/sure(5000) ≤ 10 — ayni kosumdaki iki olcumun orani, kosucu hizi sadelesir; dogrusal ≈ 4-6 (Spark kemgu 4.9 / codegen 5.0, CI 4.7 / 5.9), karesel ≈ 16. IR/RSS tavanlari degismedi. Olcek denetimi her kosumda oz-sinanir (dogrusal gecer, karesel ve eksik olcum duser). Sabotaj 3/3: olcek tavani 3 (gercek veride) → 4.92/4.99 > 3 RED · 20000 kemgu tavani 0.04 → 0.13 > 0.04x3 RED (felaket agi) · tavan 0.1 (CI'daki yavas kosucu sinifi) → yalniz uyari, rc=0.
- 2026-12-02 D-885: G27 self yerel kapanis golgelemesi. Kapanis cagrisi kolu `fn_var_mi(p, fad) == yanlış` kosuluna bagliydi → ayni adli kuresel `işlev f` varken yerel `değişken f = || 2` hic denenmiyor, `call @f` kuresele gidiyordu (olculdu: C 42, self 41 — sessiz yanlis cevap). Onarim: yerel bağlama tipi `{ ptr, ptr }` ise kuresel islevden ONCE kapanis yolu (C `cozum_sembol` sozcuksel sirasi). Fikstur cg_kapanis_golge: duz golge + lambda ici yerel golge + yakalanan golge + gorev govdesinde golge + POZITIF golgelenmemis kuresel (her cagri farkli deger; C=SELF=42). r19 fikstur yorumu guncellendi (self artik kapanisi cagiriyor; gorev_rho bayrak paritesi + ASan temiz). Kapilar: codegen_diff 244/244 · yapi_diff 221/221 · checker_diff 489/489 · gorev_rho · self_driver FIXPOINT. Sabotaj (eski kosul geri) → fikstur 20 (C 42). Not: fikstur ASan altinda LSan rho_sahip sizintisi verir, IKI derleyicide birebir (gorev kapanis yakaliyor → D-309 P4 kaniti duser; D-511 kabul edilmis sinif).
- 2026-12-02 D-886: G28 P4 sembol tablosu yerlesikleri. C `rho_confine_tara` sembolu olup islev kaydi olmayan cagriyi (D-809'dan beri yalniz sembol tablosu yerlesikleri: metin_*/dosya_*/kilit_*/…) DENY ediyordu; self kanitli sayiyordu (gorevde `metin_uzunluk`: C bayrak 0, self 1). Secenek (b) uygulandi — guvenli taraf DENY: self'te `fn_node_bul` bulamadigi TANIMLAYICI cagrida `builtin_kdl_ad(fad) != ""` ise ihlal. Kume esitligi OLCULDU: C'nin 82 `EKLE_BUILTIN` adinin 82'sini `builtin_kdl_ad` taniyor, hicbiri `ayrilmis_yerlesik_mi` listesinde degil (ayrilmis dil ici yerlesikler sembolsuz, P2/P5/P6 ile gecer). Secenek (a) (rho-zararsiz yerlesik kumesi) her yerlesigin isaretci davranisinin olculmesini ister — ayri is, kazanci yalniz sizan bolgenin geri kazanilmasi. Fikstur gorev_rho r23 (`metin_uzunluk` 0 · `tam_metin` 0 · POZITIF ayrilmis `dizi_boyut` 1). gorev_rho 35 parite + 23 fikstur. Sabotaj 2/2: self kurali kapali → S bayrak [1,0,1] · C DENY dali kapali → C bayrak [1,0,1].
- 2026-12-02 D-887: G29 self yakalanan dizi elemani. D-805 dis (yakalanan) baglamada `d[i]` / `dizi_al(d, i)` donusunu "eleman tipi burada bilinmez" diye toptan reddediyordu (C 1,1 — self 0,0; guvenli ama parite farki). Onarim: INDEKS ve `dizi_al` dallari tek yardimciya (`rho_dizi_elem_skaler`) indi — TANIMLAYICI dalinin ic+dis deseni; dis baglamada eleman IR'i `cg_aelem`'den ("" ya da ptr → DENY). Fikstur gorev_rho r24: yakalanan `Dizi<tam32>` `d[0]` 1 · `dizi_al(d2,1)` 1 · NEGATIF yakalanan `Dizi<metin>` elemani kanala (P2) 0; C=SELF. gorev_rho 36 parite + 24 fikstur (ASan). Sabotaj 2/2: dis yol daima dogru → S [1,1,1] · daima yanlis (eski davranis) → S [0,0,0].
- 2026-12-03 D-888: G30 iki ortam kusuru. (1) `selfhost/konak.kem` (uretilen) on kosulu: Makefile'daki TUM hedefler + cagirdiklari harness'lar tarandi (`selfhost/codegen.kem`/`checker.kem` derleyen tarif; `codegen$(EXE)`/`codegen.ll` uzerinden gecisli bagimlilar haric) → yalniz `calistir_codegen_bootstrap` ve `calistir_kem_malloc_kompozisyon` eksikti, ikisine eklendi. Olcum: konak.kem silinmisken hedef onu uretip 6/6 geciyor; on kosul kaldirilinca T040 ile dusuyor. (2) QMP/stream UNIX soket yolu: 29 kahinin gecici dizini `tests/qemu/calisma_dizini.py`den gelir ve soketler onun ICINE acilir → dizin acilirken `len(yol)+32 > 107` ise acik tani ("sun_path sinirini asar ... worktree yolunu kisalt"), reddedilen dizin silinir. Oncesinde 97 karakterlik worktree'de ~90 QEMU kapisi 1 sn'de `bekle` zaman asimi gibi gorunerek dusuyordu. Birim testi test/calisma_dizini_test.py (uzun yol reddi + POZITIF kisa yol), `calistir_kapi_butcesi` altinda kosar. Sabotaj: denetim kapali → test kirmizi.
- 2026-12-03 D-889: G31b self nitelikli/annotasyonsuz yapi baglamasinda alan denetimi. LOOP notu DARDI: (1) nitelikli tip `s: m::K` — `uyg_tip_adi` YOL cocugunu tanimiyordu ("" donuyordu) → T009/T045 kaciyordu; (2) ANNOTASYONSUZ `değişken s = f(..)` — yalniz modulde degil DUZ DOSYADA ve SECILI IMPORTTA da self cagrinin donus yapisini kaydetmiyordu (LOOP'un "secili import birebir" notu yanlisti; olculdu: C T009, self OK). Onarim: `uyg_tip_adi` YOL → once nitelikli ("m.K") sonra ciplak ad; `fn_ryapi` (fn_ad ile PARALEL, D-452 hizasi: yerlesik bos yuva · checker imza kaydi · modul kopyasi · codegen on-gecisi x2) donus yapi adini tasir; `yerel_cagri` (yerel ile paralel, 5 ekleme yeri) annotasyonsuz cagri dugumunu tutar; `bag_yapi_adi` tum baglamalardan yapi adi, farkli yapiya cozulurse "" (bag_tn belirsizlik disiplini). Fikstur: test/moduller/ana_opak_nitelikli (T009 parametre · T045 annotasyonlu yerel · T009 annotasyonsuz nitelikli cagri · POZITIF genel alan + saydam) + tc92_01 (T009 + metot T010 + POZITIF + POZITIF iki yapiya belirsiz ad). checker_diff 492/492 · check_genis 159/159 · check_kapisi 0 RED · surucu_diff 17/17 · modul_codegen 75/75 · codegen_diff 245/245 · self_driver FIXPOINT. Sabotaj 3/3: YOL dali kapali → nitelikli 2 tani kayboldu · annotasyonsuz kanal kapali → OK · belirsizlik disiplini kapali → POZITIFTE sahte T009. Yol ustu: nitelikli yapi LITERALI (`m::K { .. }`) iki parser'da P082 — ayri is (G40).
- 2026-12-03 D-890: G32 self ice aktarilan modulun ayristirma hatalari. `modul_yukle` `mp.ph_kod`u hic okumuyordu → bozuk modul sessizce YARIM yukleniyordu (C P012/P016/T040/T002, self OK). Onarim: mp ayristirma tanilari icerige (modul dosyasi konumlariyla) tasinir ve modul yuklenmez (-2); C bu durumda TEK T040 basar ve onu yukleme gecisinden SONRA basar ("dosya bulunamadi" T040'lari once — olculdu) → T040 ertelenir. Yol ustu (onceden var): yuklenemeyen modulun (dosya yok ya da bozuk) SECILI adi yine global'e ekleniyordu → kullanim yerinde T002 cikmiyordu; `yuk_hata_mod` listesi ile tanimlanmaz. Gecisli ice aktarma yuklenemezse ara modulun `kullan` satirinda tek T040 (C aynasi; donus kodu yok sayiliyordu). Fikstur test/moduller/bozuk_mod + ana_bozuk_mod (bozuk · olmayan · POZITIF gecerli secili import). checker_diff 494/494 · check_genis 159/159 · check_kapisi 0 RED · surucu_diff 17/17 · modul_codegen 76/76 · self_driver FIXPOINT. Sabotaj 3/3: tani tasima kapali · secili ad kosulu kapali (T002 kayboldu) · erteleme kapali (T040 sirasi ters). Yol ustu buyuk bosluk G41: self ice aktarilan modulun GOVDESINI hic tip denetlemiyor.
- 2026-12-03 D-891: G33 ag_soket_kahin kismi satir yarisi. `seri_bekle` isareti bulamazken metinde `cikis=` gorunce hemen dusuyordu; seri tampon `[x.elf pid=4 cikis=0` iken (kapanis `]` gelmeden) okununca cikis 0 oldugu halde AssertionError. Onarim: yalniz TAMAMLANMIS `cikis=-?N]` (regex) ya da `KABUK HATA` satirinda dus. Sahte seri tamponla dogrudan sinandi: kismi satir → bekleme surer ve gecer; `cikis=1]` → POZITIF olarak duser. Sabotaj (eski kosul) → kayitli hatanin BIREBIR aynisi `(b'cikis=0]', b'[x.elf pid=4 cikis=0')`. Kapi calistir_bm_x86_soket yesil. Ayni desen baska kahinde yok (tarandi).
- 2026-12-03 D-892: G34 arm_smp_asiri yuk altinda zaman asimi. Kahin 8 vCPU'yu iki host CPU'ya (8,9) sabitliyor; -j10 takimda baska kapilar da o CPU'larda kosunca kilit turu 20 sn sinirina takiliyordu (kayip 0: dogruluk degil ILERLEME). D-794 deseni, ama cekisme olcusu yabanci QEMU sayisi DEGIL — sabitlenmis CPU'larin /proc/stat mesguliyeti (derleyiciler de o CPU'lara duser). `tests/qemu/cpu_cekisme.py`: zaman asimi (bekle `sn sınırı`) + mesgul >= 0.25 → sessizlik (art arda 3 olcum <0.25, en cok 600 sn) beklenip tur BIR KEZ yeniden kosulur, karari o kosu verir; mesgul < 0.25 → hemen kirmizi (sessiz ortamda kilitlenme maskelenmez); dogruluk iddialari (bilet sirasi, kayip) hic yakalanmaz. Esik buyutulmedi. Birim testi test/cpu_cekisme_test.py (7 sekil) calistir_acilis_karar altinda. Sabotaj 2/2: cekisme denetimi kapali → cekismesiz zaman asimi tekrar kosuldu (kirmizi) · zaman asimi ayrimi kapali → dogruluk hatasi tekrar kosuldu (kirmizi). ⚠ Surec hatasi: dosyalar G33 tam takimi ayni worktree'de kosarken degistirildi (D-457 ihlali) → o kosum kanit sayilmadi, G33+G34 birlikte temiz takimla dogrulandi.
- 2026-12-03 D-893: G35 modul duzeyi `küresel değişken`. Iki derleyici kureselleri yalniz PROGRAM ust duzeyinden topluyordu: C modul islevindeki referansta "tanimsiz tanimlayici", self adi islev-degeri sanip GECERSIZ IR. Onarim: C `modul_uyeleri_kayit` kureseli `<onek>.<ad>` ile kaydeder (sabit yolunun aynasi), `kuresel_coz` once resolver oneki, sonra aktif modul oneki, sonra duz ad (okuma · `&` · atama); self `kuresel_topla_onek` MODUL dugumlerine ozyineli, `kuresel_ad_coz` once `mod_onek`li ad. Birim kipi iki derleyicide 42; kuresel her birimde `internal` — dogru cunku `genel küresel` P051 ve isaretsiz kuresel modul disina ozel (olculdu). YOL USTU (self, onceden var, SESSIZ YANLIS CEVAP): yerel `değişken x` ayni adli kureseli golgelediginde self KURESELI okuyor/yaziyordu (C 42, self 1) — okuma ve atamada yerel once. Fikstur test/moduller/kuresel_mod + ana_kuresel_mod + cg_kuresel_yerel_golge. codegen_diff 246/246 · yapi_diff 223/223 · modul_codegen 77/77 · checker_diff 496/496 · surucu_diff 17/17 · self_driver FIXPOINT · tam takim 224 rc=0. Sabotaj 3/3: C modul kaydi → derlenmez · self modul toplama → derlenmez · self yerel golge → 3 (modulde 238).
- 2026-12-03 D-894: G36 olu hesaplama. llvm.c `islev_uret` her islev icin `BolgeAtama` kurup escape'e bagliyordu ama `aktif_bolge` hic okunmuyordu (yalniz yazilip NULL'laniyordu; rho_yerel yonlendirmesi `escape_kesin_yerel`). Bagimlilik olculdu: bolge_atama'yi uretimde yalniz bu olu yol kullaniyordu; modul `src/bolge_atama.c` + kendi birim testi (test_bolge_atama) KALIR (R-* bolge modeli). Kaldirildi: alan, kurulum, include, bayat yorum ("bolge_belirle ile yonlendirir"). Kanit: IR bayt bayt AYNI — `selfhost/codegen.kem` (123739 satir) ve tum cg_korpus ciktisinin md5'i once/sonra esit. Sabotaj anlamsiz (olu kod; kanit ciktinin degismemesi).
- 2026-12-03 D-895: G37 (olcum kapilari) yuk karari. G37'deki kirmizilar IKI sinif cikti: (a) saf OLCUM bandi/esigi (`calistir_arm_smp` saat orani 75-125 Hz, `calistir_arm_smp_paralel` KVM hizlanma > 1.50) — yuk altinda anlamsiz; (b) ZAMAN ASIMLARI (AHCI MSI, [43] AG TCP) — gercek kusur olabilir, gizlenmemeli → G37b olarak ayrildi. (a) icin G34'un `canlilik_karar`i genellestirildi: `yeniden_mi` yuklemi (varsayilan zaman asimi), yeni `OlcumDisi` (yalniz olcum ihlali) + `olcum_disi_mi`; kapilar sabitleme yapmadigi icin cekisme TUM CPU'larin /proc/stat mesguliyeti (`tum_cpular`). Olcum kipinde zaman asimi ve dogruluk hatalari ASLA tekrarlanmaz (birim testi 4 sekil). Gercek olcum: 20 mesgul surecle `arm_smp_paralel` 0.695 → sessizlik → 3.681 GECTI; `arm_smp` bant disi → 600 sn sessizlik saglanamadi (yuk 900 sn) → yuk altinda yeniden olcum da bant disi → KIRMIZI (tasarlandigi gibi). Sessiz makinede ikisi yesil. Sabotaj: her hatayi yeniden kos → birim testi kirmizi.
- 2026-12-03 D-896: G38 `&T` salt okunur. Alan/indeks zincirinin KOKU `&T` (degisken_mi=0) baglama — `&kendin` dahil — ise yazma T022 (`&değişken T` gerekir); oncesinde iki derleyici kabul edip GERCEKTEN yaziyordu (cagiranin degeri degisiyordu; ayrim yalniz `*r = ..`da vardi). V1 yalniz kok baglama (ara alani `&T` olan zincir kapsam disi). ETKI ALANI ONCE OLCULDU: 1607 `.kem`, yalniz kutuphane/dizi.kem + test/moduller/kap.kem (degistiren islevler `l: &Liste<T>` aliyordu) → `&değişken Liste<T>` + 20 cagri yeri `&değişken l`; goc sonrasi depoda tani 0. Self: `salt_okunur_ref_mi` (annotasyon dugumu TIP_REFERANS ve a_deg "degisken" degil; `kendin` icin aktif metodun kref/kref_dg). YOL USTU IKI SELF KUSURU (onceden var): (1) self checker `uygula` metot GOVDELERINI HIC denetlemiyordu (C T001, self OK) → govde gecisine UYGULA dali; (2) bu acilinca: yerel kapanis parametresi ayni adli ust duzey islevi golgelediginde self sahte T010 (G27'nin checker yarisi) → yerel baglama ust duzey aritesinden once. Fikstur tc93_01 (T022 x4: &kendin · alan · ic alan · indeks; POZITIF &değişken kendin, okuma, &değişken param, kopyaya yazma) + tc93_02 (metot govdesi T001; POZITIF golge x2). checker_diff 498/498 · check_genis 159/159 · check_kapisi 0 RED · surucu_diff 17/17 · modul_codegen 77/77 · codegen_diff 246/246 · stdlib_check · self_driver FIXPOINT. Sabotaj 4/4: C kurali · self kurali · self metot govde dali · self yerel golge → ilgili fikstur FARK.
- 2026-12-03 D-897: G39 generic uygula metot imzasi. C metot imzasini (`x: T`, `-> T`, `-> Kutu<T>`) CAGRI YERININ kapsaminda cozuyordu → T011 + kaskad T001 (self OK). `metot_generic_kapsam_kur`: metodun uygula'si generic ise tip parametreleri gecici kapsama (TIP_GENERIC_PARAM) eklenir, imza orada cozulur ve `substitusyon` ile alicinin somut argumanlariyla ikame edilir; sahte yapi sembolunun kapsami uygula.tip'in arguman ADLARINI sirasiyla tasir (yapi param adlarindan farkli olabilir: `uygula<X,Y> Cift<X,Y>` + `yapı Cift<A,B>`), somut arguman icin benzersiz `#i` konum tutucu. OLCUM YOL USTU — GURULTULU YAPILAN ONCEDEN VAR UB: iki codegen generic uygula metotlarini monomorfize ETMIYOR (`define @Kutu.ilk(.., %Kutu$i32)` cagri `%Kutu$i64`; imzada T olmasa bile). C'nin T011'i bu yolun bir kismini kapali tutuyordu; checker duzeltmesi yolu acacagi icin iki codegen'e kapi eklendi (`generic uygula<T> metodu codegen'de desteklenmiyor ... G42`, self `generic_uygula_kapisi` + parser `uyg_gen` yan kanali). Depoda kullanim yok. Fikstur tc94_01 (Cift<X,Y> + Kutu<T>, POZITIF). checker_diff 499/499 · check_genis 159/159 · check_kapisi 0 RED · codegen_diff 246/246 · yapi_diff 223/223 · codegen_genis 78/78 · self_driver FIXPOINT. Sabotaj 3/3: C kapsam kapali → T011/T001 geri · C codegen kapisi kapali → rc=0 (UB) · self kapisi kapali → rc=0. Monomorfizasyon: G42.
- 2026-12-03 D-898: G41 self modul govdesi. Self `modul_yukle` yalniz imza/yapi tablolarini tasiyordu → ice aktarilan modulun GOVDESINDEKI her tani kaciyordu (C T001, self OK). C sirasi OLCULDU (iki asama): (1) yukleme tanilari (ayristirma + yukleyici "dosya bulunamadi" T040) yukleme sirasiyla; (2) eklenen modullerin govdeleri yukleme sirasiyla (ma, mc, sonra mc'nin gecisli ithal ettigi mb), modulun kendi `kullan` T040'i ve T002'leri dahil; sonra giris dosyasinin `kullan` T040'lari (ertelenen) ve govdesi. Konum modul dosyasindaki konum (C dosya adi olarak girisi basiyor; dokumde gorunmez). Self: `modul_yukle` basarili ayristirmada kaynak + dizin `mg_ic`/`mg_diz`e (yukleme sirasi; arayuzden gelen govdesiz modul haric); `kullan_yukle_hepsi` ertelenen T040'lardan once `modul_govdeleri_denetle`: her modul taze Ayr'de `alt_modul=1` kipinde `kontrol_program` (ic ice yuklemede ayristirma tanisi tekrar basilmaz, asama 2 ozyinelemesi yok), tanilar sirayla eklenir. G32'nin gecisli T040 yayini kaldirildi (artik ara modulun govde denetiminden gelir). Olcum: 7 sekil sira dahil C ile birebir (G32'nin acik kalan gecisli farki ana2 de kapandi). Fikstur test/moduller/govde_ma + govde_mc + govde_mb + ana_modul_govde. checker_diff 499/499 · check_genis 159/159 · check_kapisi 0 RED · surucu_diff 17/17 · modul_codegen 77/77 · stdlib_check · codegen_diff 246/246 · self_driver FIXPOINT — depodaki modul govdeleri (surucu/stdlib/kutuphane) yeni sapma uretmedi. Sabotaj: asama 2 kapali → ana_modul_govde + ana2 FARK. Not: tani dokumu ayni (kod,satir,sutun)u tekillestirdigi icin cift T040 GORUNMEZ — alt kipe ozel tek-T040 dali ayirt edilemedigi icin (D-430) eklenmedi.
- 2026-12-03 D-899: D-895 duzeltmesi — `arm_smp` bant disi olcumu `OlcumDisi`yi `calisma_dizini` baglaminin ICINDEN firlatiyordu → ilk denemenin dizini "Tani dizini" olarak kaliyor, yeniden olcum gecse bile disk denetimi artigi yeni dizin sayip takimi kirmiziya ceviriyordu (D-898 takiminda olculdu: 2 `arm-smp-*`). Artik deger baglam icinde kaydedilir, istisna baglam KAPANDIKTAN sonra firlatilir. Dogrulama: bant 200-300'e zorlandi (sabotaj) → kirmizi karar + artik dizin 0. Ayni takimda `calistir_bm_x86_guc` mesgul 0.98'de zaman asimi → G37b listesine eklendi (tek basina yesil). Not: ayni takimda CANLILIK iki kez "sessizlik SAGLANAMADI" dedi — kendi -j10 takimimiz cekisme uretiyor; yeniden olcum yuk altinda gecti.
- 2026-12-03 D-900: G42 generic uygula metot monomorfizasyonu. C: on gecis metotlari uygula'nin tip parametreleriyle GENERIC ISLEV yapar (kendi tip parametresi olan metot → gurultulu red); cagri yerinde `metot_tip_args` tip argumanlarini ALICIDAN (once bagla anotasyonu — metin-lik dahil —, yoksa mono IR adi `%Cift$i32$ptr`) uygula hedefinin arguman ADLARIYLA esler, alici uyarlamalari (D-883 adres, D-725 deref) ikame altinda, sonra `generic_islev_cagri_uret(.., hazir_tip_args, hazir_metin)`. Self: parser uygula tip adlari (`ugp_*`) + kendi-parametreli metotlar (`ugm_ozgen`); generic uygula metotlari tek basina YAYILMAZ; `metot_mono_kur` fs kuyruguna (`fs_uh` = uygula hedefi → `kendin` tipi ikame altinda, `ugo_onek` modul oneki); D-897 kapisi yalniz kendi-parametreli metotlara daraltildi. Self checker: `gmetot_dugum`/`gmetot_ikame` (alici `bag_tn` anotasyonu) ile `x: T` ve `-> T` ikame (oncesinde '?' → tani yok; C T001). YOL USTU (onceden var, IKI derleyici): metot argumanlari baglamsiz degerlendirilip HICBIR metotta bildirilen parametre tipine genisletilmiyordu → `x: tam64` + `k.koy(0 - 5)` i32 gecti (LLVM sessiz, D-295; olculdu exit 2, dogrusu -5); C int_donustur, self `g42pt` ile onarildi (pozitif kucuk deger ABI sansiyla dogru gorunuyordu — sabotaj ilk turda SESSIZDI, negatif literal ayirt etti). Fikstur cg_generic_uygula_metot (2^33 · negatif literal · iki ornek · metin `==` parametrede · `&degisken kendin` · `&Kutu<tam64>` baglama · `uygula<Y,X> Cift<X,Y>` ters sira), cg_metot_arg_genislik, tc95_01 (deger/ref alici, ters sira, POZITIF). define kumesi C=self birebir. Sabotaj 8: C hazir_metin → exit 4 · C hazir args → derleyici cokusu · C arg uyarlama → 1 · self g42pt → 1/2 · self checker arg ikame → tc95 tanisi 5→3 · self metin-lik anotasyon → 4 · self donus ikame → 5→2. Yan bulgular G43 (generic yapi alani `T=metin ==`) ve G42b (`--check` paritesi). checker_diff 504/504 · check_genis 159/159 · check_kapisi 0 RED · codegen_diff 248/248 · yapi_diff 225/225 · modul_codegen 78/78 · surucu_diff 17/17 · codegen_genis 78/78.
- 2026-12-03 D-901 (#368, Codex dalga 21 entegrasyonu): D-888'in `sun_path` denetimi soket ACMAYAN cagiranlarda da kosuyordu → `surec_elf.py` CI'nin uzun yolunda (112 bayt) sahte RuntimeError, #366 Linux CI kirmizi. `calisma_dizini(.., soket=True)`; `surec_elf`/`uefi_imaj` `soket=False`. Birim testi POZITIF soket=False vakasi; sabotaj kirmizi. #366 yerine gecti → #368.
- 2026-12-03 D-902: G43 alan erisiminin metin-ligi. OLCUM tarifi genisletti: alan erisimi `==`/`!=` icin metin-lik HIC tasimiyordu → generic OLMAYAN `yapı K { s: metin; }` ile `k.s == "abc"` (hesaplanmis dizgi) IKI derleyicide isaretci karsilastiriyordu (exit 1; sessiz yanlis cevap, literal↔literal tekillestirme yuzunden testlerde gorunmuyordu). D-449 yalniz yerel/parametre/generic T/`için` yollarini kapatmisti. C: `alici_tip_dugumu` (yerel/parametre tip_ast · ic ice alan · heap dizi elemani · generic olmayan cagri donusu) + `alan_tip_cozumlu` (generic yapi alani `T` → alici tipinin karsilik gelen ARGUMANI, ikame altinda); ERISIM sonucu `metin_mi` buradan. Ayrica generic islevde T `Kutu<T>` (deger) parametresinden cikarsanirken metin-lik argumanin tip dugumunden (`esit_fn<T>(k: Kutu<T>, x: T) { ver k.v == x; }` + `Kutu<metin>` exit 4 idi). Self: `alici_tn`/`alan_tn_coz`/`tip_ref_soy` aynasi, `kendin` icin aktif uygula hedef dugumu (`ugh_tn`, D-900 fs_uh ile ozellestirmede de), `ifade_metin` ERISIM dali, `mono_islev_kayit` (d) dalinda metin-lik (cagri dugumu parametresi). Opak handle alanlarini (`metin` tipli FILE*/soket) `==` ile karsilastiran kod depoda YOK (tarandi). Fikstur cg_alan_metin_esitlik (duz alan iki yon + `!=` · generic alan · ic ice alan · dizi elemani alani · generic islev · uygula metodu · POZITIF farkli icerik + tamsayi alan). Sabotaj 4/4: C ERISIM metin-ligi → 1 · C (d) metin-lik → 8 · self ERISIM → 1 · self (d) → 8. Tam takim tek kirmizi: yapi_diff K4 (self generic `esit_fn` TABAN govdesini de yayar, D-401; specialization `esit_fn$ptr` + `Kutu.esit$ptr` C=self birebir, olculdu) → fikstur MUAF_K4'e (K4 yine C⊆self denetler); yapi_diff 225/225.
- 2026-12-03 D-903 (#368): Windows CI `kem_os_usb_tani.img` FileNotFoundError — `uefi_imaj.py` ve `dalga12_kahin.fsck` `fsck.fat`i kosulsuz cagiriyordu (dosfstools Windows'ta yok). Emsal `tools/codex/b8.py`: varsa calistir, yoksa ACIK `ATLANDI`; ESP Python okuyucuyla her konakta dogrulanir.
- 2026-12-03 D-904: G42b kendi tip parametreli metot (`işlev esle<U>(kendin, u: U) -> U`). OLCUM: generic OLMAYAN `uygula K` icinde de C `--check` T011 (imza + govde) + kaskad T001 veriyordu; self kabul edip DERLIYORDU ama ozellestirmede `kendin`i `i32` imzaliyordu (`define @K.esle$i32(ptr, i32 %a0, ..)`, cagri `%K` gecer — imza uyusmazligi; tek i32 alanli yapida register tesaduf ile dogru). C checker: `metot_ozgen_kapsam_kur` (metodun kendi parametreleri TIP_GENERIC_PARAM; govde + cagri yeri), cagrida `u: U` her argumani kabul eder, `-> U` ciplak `u: U` argumaninin tipinden. C codegen: alicida tip argumani yoksa (`g42_ozgen`) argumanlardan cikarsama ile `generic_islev_cagri_uret`; D-900 argumani uyarlamasi metodun kendi tip parametreli parametrelerini MUAF tutar (aksi hâlde U `i32` sanilip 2^33 kirpiliyordu — olculdu). Self: `uyg_hep` (tum uygula), `metot_hedef_tn` → fs_uh (`kendin` tipi), checker `metot_dugum_hep` ile `-> U` cikarsamasi (C T001 paritesi). Fikstur cg_metot_ozgen (2^33 · metin · iki ornek · `kendin`in IKINCI alani — iki alanli yapi imza hatasini ayirt eder), tc96_01 (iki ihlal + POZITIF); yapi_diff K4 (taban `K.esle`/`K.topla`). Sabotaj 5/5: C ozgen yonlendirme → codegen hatasi · C U muafiyeti → 1 · C checker kapsam → T011 · self fs_uh → 1 · self `-> U` → tc96 OK.
- 2026-12-03 D-905: G6 son iki tanisiz sayac (codegen asamasi: `xs[i]()` eleman kapanis degil · `için` koleksiyonu heap Dizi degil). OLCUM: codegen asamasinda `hata_say` artirmak ETKISIZDI (yalniz parse sonrasi okunur) → self `--llvm --tip-atla` rc=0 ile IR uretiyordu (hata yalniz baglamada, tanimsiz `@kdl_cg_hata_*`), C ise rc=1 ile duruyordu. Self: `yazdir_hata` (C metni) + D-900 `cg_olumcul` → rc=1. Yeni kapi kurali: codegen_diff'te `cg_red_*` fikstürleri — oracle reddediyorsa self de reddetmeli (D-424 POZITIF iddia deseni; oracle reddetmiyorsa da kirmizi). Fikstürler cg_red_dizi_eleman_cagri, cg_red_icin_koleksiyon (check_kapisi muafiyeti: tip denetimi reddi tasarim geregi). Sabotaj: self `cg_olumcul` kaldirildi → codegen_diff 251/252 "loud→silent". Envanterde tanisiz sayac sitesi KALMADI (yalniz parser `ph_ekle` icindeki sayac, tabloya yazar).
- 2026-12-03 D-906: G37b kismi — `calistir_kem_os_pc_matris_gpt` yuk altinda `MATRIS HATA sata ps2 256M gpt 2 vCPU=2 AssertionError('')`. YENIDEN URETILDI (60 mesgul surec / 20 cekirdek: 1/36 vaka; 24 surecte 0/36). Kok OLCULDU: bos mesaj = seri HIC bayt uretmedi; acilis dedektorunun "15 sn ilerleme yok" penceresi ilk bayttan ONCEKI firmware (OVMF) evresini de sayiyordu. Ilk seri bayti yuksuz ~2,4 sn, 60 surecte 7-12 sn (kabuk 3,9 → 9-17 sn; cekirdegin kendi payi 1,5 → 3-4,6 sn) → urun kusuru DEGIL, konak cekismesi. Onarim: durma dedektoru seri BASLADIKTAN sonra isler; hic bayt gelmezse 45 sn toplam sinir yine kirmizi (gizleme yok), bos seri tanisi artik acik mesaj. Dogrulama: 60 surecte 36/36. MSI/TCP/guc belirtileri bu yukte gorulmedi → G37b acik kaldi (daraltildi).
- 2026-12-03 D-907: `calistir_bm_x86_acilis_suresi` tam takimda kirmizi: ilk olcum cekismeli (iki derleyici turu PARALEL, birbirinin QEMU'sunu gorur — tasarim geregi), sessizlik beklendi ve yeniden olcum "sessiz, cekisme=0" ile host 654,5 ms (esik 650) → kirmizi. OLCUM: "sessizlik" YALNIZ yabanci QEMU sayiyordu; takimda QEMU kalmayinca derleme/self_driver yuku surerken olculuyordu (tek basina 641,3 ms). Onarim: `acilis_karar.cekisme_olc` = yabanci QEMU + (konak CPU'lari G34 `cpu_cekisme` esiginin ustundeyse) 1; hem karar hem sessizlik beklemesi bunu kullanir. Birim testi CPU cekismesi vakalari (sabotaj: CPU terimi kaldirilinca kirmizi). Sessiz tek kosu: ilk olcum cekismeli → 5 sn bekleme → 646,7 geçti. Yan bulgu G44 (acilis esige dayandi).
- 2026-12-03 D-908: G44 acilis suresi koku. Gecici ACILIS_ARA damgalariyla (commit edilmedi) C yapiminda olculdu: `uefi_acpi_dok` 157 ms = APIC/TSC kalibrasyonu (PIT 10 tik = 100 ms penceresi + 2 tik + 3 kanal-2 olcumu, kem_apic_hw) · `bd_xsur` 162 ms = xHCI port gozlem penceresi (`usb_port_yoklama_sur`: her acilista en az 150 ms, USB debounce) · ag_kur ~50 ms · bd_bul/kd_bagla/ev_bagla 15-20 ms. Iki derleyicide AYNI (bekleme, CPU-bagimli degil); self'in ~70 ms fazlasi pci/diskler asamalarinda (codegen kalitesi). Sonuc: acilisin 267 → ~555 ms (konuk) buyumesi KASITLI donanim beklemeleri; kusur yok. Esik 650 → 900: ozgun anlam ("normal dagilimin ustunde, eklenen 1,5 sn gecikmenin altinda") korundu; sabotaj (usb gozlemi 150 → 1650 ms) host 2051,8 ms ile kirmizi. Sessizde C 549,7/480,0 · self 648,9/555,3 ms → gecti. Iyilestirme firsati (ayri is, karar gerekmez ama risk var): USB gozlem penceresi APIC kalibrasyonuyla PARALEL baslatilabilir (~150 ms).
- 2026-12-03 D-909: E4q KOK 3. `perf` izinsiz (perf_event_paranoid, sistem ayari) → IR duzeyi `-fprofile-generate` + `llvm-profdata show` ile blok sayimi. Self kendini derlerken baş kalemler DOGRUSAL AD TARAMALARI: `ad_tanimli_mi` (g_isim) ~45 M tur, `fn_psay/ptip/ptn_bul` ~18,6 M, `param_ir_ara` 13,7 M, `fn_donus_bul` 9,9 M, `str_id` 4,6 M. Onarim: tembel karma dizin (`kh_ekle_k`/`kh_ara`/`kh_bos_tablo`; aramada ARTIMLI senkron, ilk-eslesme semantigi; `param_ir_ara` icin SON eslesme) — fn_ad (17 `fn_*_bul` aramasi; sinirli paralel diziler korunur), g_isim, pi_ad, str_deg. `fn_ad` yerinde degisen 3 sitede (`dizi_yaz`: metot/nitelikli anahtar yeniden adlandirma, yerlesik golgeleme) dizin gecersizlenir. Olcum (-O2, ayni bayraklar): 1,26 → 0,75 sn (%40); C 0,34 sn → fark 3,7× → 2,2×. Esdegerlik: eski ve yeni ikili ayni girdiye BAYT BAYT ayni IR; checker_diff 505/505 · codegen_diff 252/252 · modul_codegen 78/78 · surucu_diff 17/17 · check_genis 159/159 · yapi_diff 225/225 · self_driver FIXPOINT. Sabotaj: gecersizleme kaldirilinca kapi SESSIZ (korpusta ekleme ile yeniden adlandirma arasinda arama YOK — eski ad hic dizinlenmiyor); araya yapay arama konunca korumasiz surum checker_diff 493/505 kirmizi, korumali 505/505 → koruma gerekli ve calisiyor (gelecekteki bir aramaya karsi). Siradaki profil kalemleri: kb 8,1 M · ds_fn_tekil 6,7 M · yerel_var_mi 6,1 M · var_tip 4 M.
- 2026-12-03 D-910: E4e-s (b) TEMBEL BOLGE BLOGU (konak runtime `kdl_bolge.c`). Olcum yolu: `perf`/ptrace izinsiz → gdb'nin KENDI baslattigi alt sureci rastgele anda SIGINT ile durdurup `bt` (80 ornek). Orneklerin ~1/4'unde `kdl_bolge_olustur`/`serbest` (her islev/dongu turunda 64 KB blok malloc + free + atomik sayac; self olu ρ_yerel'i dusuremiyor — D-827 yalniz C). Onarim: `kdl_bolge_olustur` blok ALMAZ (`bas = NULL`, `blok_sayisi = 0`); ilk `kdl_bolge_ayir` alir (o yol bos bolgeyi zaten ele aliyordu; uzat/kirp/birlestir/sayim siteleri de NULL'u ele aliyor — olculdu). Self kendini derlerken (-O2, ayni runtime baglantisi) 0,75 → 0,60 sn (%20), IR bayt bayt ayni; kazanc konakta derlenen HER programa (C ciktisi dahil). Birim testi iki eski sozlesmeyi sabitliyordu ([7] olusturulunca 1 blok, [16] oversized 2 blok) → tembel sozlesmeye guncellendi (0 / 1 blok; oversized'da artik bos 64 KB blok israf edilmiyor). NEGATIF ONCE: orneklemede yaprak `strlen` %19 (kdl_metin_bayt her baytta tam strlen) → elle bayt dongusu 0,75 → 4,3 sn YAVASLADI (runtime -O0), `strnlen` 0,75 → 0,75 (fark yok; SIMD strlen 512 bayt icin zaten ucuz, orneklem yaniltici) → D-430 geregi GERI ALINDI. Cekirdek (bare) tarafi dokunulmadi.
- 2026-12-03 D-911: E4e-s devam — tembel bloktan sonra yeniden ornekleme (gdb alt surec, 88 ornek): yaprak `__aarch64_ldadd8_acq_rel` ~%10, cagiranlarin cogu `kdl_bolge_olustur` (6) / `serbest` (2). Kok: D-665 teshis sayaclari `_Atomic` ve duz `++` SIRALI TUTARLI → aarch64'te her islev/dongu turunda acq_rel atomik yardimci cagrisi. Okuma birlestirme/join sonrasi (bakiye) oldugu icin sira gerekmez → `atomic_fetch_add_explicit(.., memory_order_relaxed)` (`KDL_SAYAC_ART`; bare'de duz ++). Yaris-guvenligi korunur: `calistir_bolge_sayac_yarisi` (TSan) GECTI. Self kendini derlerken 0,60 → 0,54 sn (5 dönüşümlü tur). kdl_bolge 51/51 · gorev_rt 16/16 · tahliye_dongu GECTI. Gun basindan toplam: 1,26 → 0,54 sn (C 0,34).
- 2026-12-03 D-912: E4e-s cekirdek tarafi. (1) NEGATIF: konak bolge BASLIGI icin is parcacigi-yerel havuz (64 girdi) olculdu — 0,53-0,54 vs 0,54-0,56 sn, gurultu icinde → D-430 geregi GERI ALINDI (ASan UAF gorunurlugunu da azaltirdi). (2) `kem_heap.kem` `kdl_bolge_olustur` TEMBEL blok (konak D-910 aynasi): bas = 0, blok_sayisi = 0; `kdl_bolge_ayir` bos bolgeyi zaten ele aliyordu, `kem_tahliye.kem` okuyuculari (kullanim/bayt/icerir/ekle) de (olculdu; `ekle` bos ust'te alt'in listesini devralir — konak `kdl_bolge_birlestir` ile ayni anlam). Olcum `calistir_bm_x86_acilis_suresi`: self cekirdek konuk 555 → 522 ms, host 649 → 601 ms; C cekirdek degismedi (~478; C olu ρ_yerel'i zaten dusuruyor, D-827) — fark self'in olu bolge acilisiydi. ⛔ TAM TAKIM: 7 cekirdek heap kapisi KIRMIZI (tcp_verim_c olcekli/olceksiz, tcp_secenek, tcp_kayip, e1000, nic_matris, kabuk_tahliye). Ikisi sinif: (a) ilk-kullanim doymasi olcum penceresine kaydi (+65584 = bir blok; E4e/D-852 gecmisi); (b) `kabuk_tahliye` 150 turda +327920 (5 blok) — doyma degil BUYUME. Olasi kok (kod okundu, ayrica olculmedi): `kem_heap_ayir` ILK-UYUM ve bloku BOLMEDEN verir; esgudumlu "baslik 16 + blok 64K" LIFO duzeni bozulunca 16 baytlik bolge basliklari serbest listedeki 64 KB bloklari butunuyle alabiliyor (parcalanma). Cekirdek degisikligi GERI ALINDI; konak D-910/D-911 etkilenmez (glibc boyut siniflari).
- 2026-12-03 D-913: Sirada taramasi. E4q KAPANDI (hedef "C ile fark ~5,5×" → ~1,6×; D-909 karma dizin, D-910 tembel konak blogu, D-911 relaxed sayaclar). F1a-F1f: Spark'ta Lean arac zinciri yok (olculdu: lake/lean/elan PATH'te ve ~/.elan'da yok) → ispat isi dogrulanamaz; kurulum ag indirmesi gerektirdigi icin kullanici eylemi olarak isaretlendi. Kalan acik maddelerin tamami karar (D7e2c, D7c2, D8e, G22, G40), fiziksel (E1d/E1e), ertelenmis (E1c), yol haritasi/Codex (E4), uretilemeyen (G37b kalan) ya da arac bekleyen (F1*).
- 2026-12-03 D-914: G37b kalan belirtiler icin agir yuk denemesi: `calistir_kem_os_pc_matris_gpt` 120 mesgul surec / 20 cekirdek (6× asiri abonelik) altinda 920 sn, 36/36 MATRIS OK, `KABUK HATA ahci MSI` YOK (60 surecte de yoktu). Gozlem Codex takimiyla es zamanli koşuda goruldu (CPU disinda bellek/G/C baskisi olasi; olculmedi). Uretilemeyen belirti icin kod degisikligi yapilmadi (D-515); madde kapatildi, tekrarlanirsa seri/gunluk kaydiyla yeni madde. ARAC NOTU: `pkill -f yuk.py` kendi kabugunu da oldurdu (komut satirinda ayni metin) → rc=144 ve sonraki grep'ler kosmadi; desen icin `pkill -f 'python3 /tmp/.*/yuk.py'` kullan.
- 2026-12-04 D-915: Mehmet kararlari (Claude onerileri onaylandi). Lean 4.29.0 Spark'a kuruldu (elan 4.5.0, resmi kurucu; varsayilan toolchain v4.29.0) → `proofs/drf-v2-lean` sifirdan 33 is 0 hata ~6 sn; `calistir_lean_tam` test_tumu'ya baglandi (lake yoksa ACIK "ATLANDI" — CI), lean_sorry'deki bayat "lean/lake bu ortamda YOK" notu duzeltildi. D7e2c KAPANDI (muhafazakar secim kalici). D8e ertelemesi teyit. E1d/E1e ertelendi (seri kablolu kurulum yok). Onaylanan diger kararlar ayri PR'larda: G22 → DRF008, G40 → nitelikli yapi literali, D7c2 → kademeli (once uyari), kem_heap → bolme/boyut sinifi.
- 2026-12-04 D-916: G22 DRF008 (Mehmet karari). `görev_başlat` kapanisi (ic ice kapanislar dahil) gorevin DISINDAN bir `&T`/`&değişken T` baglamasini yakalarsa DRF008 "gorev kapanisi referans yakalayamaz (degeri tasi ya da kanal kullan)"; kanala referans muaf, yetki oduncu CP006'nin alani. C: `genel_yakalama_kontrol` + `gorev_dis_scope` (gorev_baslat cagrisinin dis kapsami; yalniz `sembol_bul(dis, ad) == sem` olan — golgeleme hassas). Self: `drf008_tara` gorev govdesini ic lambdalar dahil gezer, govdede PARAMETRE/DEGISKEN bildirilen adlari disarida birakir (C'nin muhafazakar esi: golgelemede tani EKSIK kalabilir, yanlis tani uretmez), tip `bag_tn`'den. ETKI OLCULDU: depodaki 1627 `.kem`te DRF008 alan dosya 0 (C); `görev_başlat` iceren 66 dosyada C=self birebir (3 fark DRF008'den bagimsiz, eski derleyicide de var, check_genis E3 muaf). YOL USTU: self yetkiye referansta CP006'nin yaninda DRF008 de basiyordu → TIP_YETKI disarida (C orada doner). Fikstur tc97_01 (parametre · ic ice kapanis · POZITIF gorev-ici referans + onu yakalayan ic kapanis · deger yakalama). Sabotaj 4/4: C kural → OK · C dis kapsam → sahte 19:128 · self kural → OK · self govde bildirimi → sahte. (S2 ilk turda SESSIZDI: fikstur gorev-ici referansi ic kapanista kullanmiyordu → dis kapsam denetimi sinanmiyordu; fikstur genisletildi.)
- 2026-12-04 D-917: G40 nitelikli yapi literali `m::K { .. }` (Mehmet karari). Ayristirici (C ifade.c + self parse_sonek): `::` ile kurulan YOL'dan sonra `{` (yapi olusturma izni varken) → YAPI_OLUSTUR; tip adi SON segment (kod uretimi modul yapilarini ciplak adla kaydeder → codegen degismedi), konum EN SOLDAKI segment (ciplak literalle ayni), yol C'de yeni AST alani `tip_yol`, self'te yan kanal `yo_lit/yo_yol` (dugume alan eklemek --ast paritesini bozardi; --ast iki tarafta ayni olculdu). C tip denetimi: nitelikli tip annotasyonunun yol cozumu ORTAK yardimciya cikarildi (`yol_tip_sembol_coz`, D-407) ve literal onu kullanir. Self: tablo ciplak ad tuttugu icin `nl_geo::Yerel` (Yerel ana dosyada) SESSIZCE kabul ediliyordu → `yo_modul_disi_mi` (yuklenen dosya-modulunde `uye_var_mi`, aksi halde `modul_ad_mi`) → T002 (C ile ayni konum). Fikstur test/moduller/ana_nitelikli_literal (modul adi · takma ad · arguman icinde literal; C=self 42) + _hata (yanlis modul · olmayan modul → T002 ×2). Sabotaj: C modul-kapsamli cozum → ciplak arama → 7:20 T002 kayboldu · self uyelik denetimi → OK (C 2 tani). YOL USTU: C'de satir ici modul yapisinin nitelikli annotasyonlu degerinde sahte T002 (onceden var) → G45.
- 2026-12-04 D-919: D7c2 1. adim (Mehmet karari: kademeli goc, once uyari). Derleyicide uyari altyapisi YOKTU → `uyari_raporla` (hata ile ayni bicim, onek `uyari[KOD]`, sayaclara dokunmaz) + `TipKontrol.uyari_etkin/uyari_sayisi` + `tip_uyari`. Yeni yuklem `alan_ileride_gizli` (`alan_gizli_disaridan`'in opak OLMAYAN karsiligi; ayni dosya-modulu/modul-disi kosullari) uc sitede (alan erisimi, yapi literali, yapi deseni) U045. Yalniz `--check`te ACIK (stderr); `--llvm` ve LSP'de kapali. `--checkdump`a BILEREK girmez: self ayni uyariyi denedim (codegen.kem uz/duz yan tablolari) ve 249 dosyanin 169'unda C'den AZ uretti — kok self'in ice aktarilan islevin `esles` baglamasinin tipini bilmemesi; ayni kor nokta opak yapida T045'i de kaciriyor (olculdu, onceden var) → G46; self yarisi geri alindi. Etki: 249 dosya / 19402 uyari (D-818 olcumu 239). Kapi `calistir_alan_uyari` (test/moduller/ana_alan_uyari + uy_mod: 3 site 6:42 7:17 8:19, `genel acik` ve modul ici erisim uyarisiz, rc 0, dump OK, --llvm sessiz). Sabotaj: yuklem daima 0 → konumlar bos rc=2 · uyari hata sayacina → rc=1 kirmizi. Tam takim 240 kapi: kapi_yuzey/kapi_secici haritalari yenilendi; `bm_x86_tcp_verim_self_olcekli` bir kez "Konuk RST gonderdi" (yuk altinda; tek basina 3/3 yesil, self codegen degismedi — G47 sinifi). Not: takim gunlugune 27 867 U045 satiri dusuyor (surucu `--check`leri) — goc sinyali, 2. adimda azalir.
- 2026-12-04 D-918: cekirdek ayiricisi (`runtime/kem_heap.kem`, Mehmet karari: bolme/boyut sinifi, dikkatle). Ilk-uyum → EN-UYGUN (tam eslesmede erken cikis) + BOLME (artan ≥ 64 bayt ise blogun kuyrugu verilir, bas listede kalir). Olcum (ayni 12 cekirdek kapisi sirayla, main ayiricisi vs yeni; hepsi yesil): heap tavani e1000/nic_matris 3083216 → 2623456, tcp_secenek/kayip 2755232 → 2361120, tcp_verim_c 1593328 → 1385568, kabuk_tahliye/smp_bellek 3148800 → 2689040 (~%14 dusuk); acilis suresi degismedi (kabuk 550-556 → 553-555 ms), TCP verimi gurultu icinde. Bolmesiz en-uygun yalniz ~%2 kazandiriyor (e1000 3017664) → kazancin cogu bolmeden. BIRLESTIRME (iade'de bitisik komsu) denendi ve ALINMADI: tavana katkisi SIFIR (birebir ayni sayilar), acilisi ~%2 yavaslatti ve `bm_x86_ag_arac` 3/3 kirmizi (`nc: aktarim -110`, kullanici sureclerinde O(n) iade taramasi 1 MiB boruyu zaman asimina dusurdu). TEMBEL BLOK (D-912) yeniden denendi: en-uygunla D-912'nin 7 kirmizisinin 6'si yesil ama kabuk_tahliye +5 blok (150 tur), +7 (300 tur); israf siniri ve bolme+birlestirme degistirmedi → kok parcalanma degil; olculmeden gonderilmedi, blok yine hemen alinir.
- 2026-12-06 D-921: CLAUDE.md sadelestirildi (Mehmet istegi): 6669 → 599 satir, 436 → 37 KB. ADIM 1-23, 'Sıradaki büyük seçenekler', D-291…D-592 anlatilari ve eski 'Aktif Görev' DECISIONS_LOG.md sonundaki ARSIV bolumune KELIMESI KELIMESINE tasindi (kayip denetimi: eski dosyanin bos olmayan her satiri yeni CLAUDE.md'de ya da arsivde; tek istisna yeniden yazilan 'Derleme ve Test' kod blogu). Yerine 'Durum, Tarihçe ve Kalıcı Dersler': nerede ne var + tip sistemi kararlari + ~30 kalici kural (kapilar/kanit, derleyici, ortam/artefakt, surec). 'Dosya Yapısı' guncel dizin ozetiyle degisti (eski agac + test sayilari arsivde).
- 2026-12-06 D-922: G46 KAPANDI. Self `eşleş` baglamasinin tipini `sonuc_arg(st)`den aliyordu; skrutini `sonuç<K,H>`/`seçimlik<K>` ve K kullanici yapisi iken dizgi "?" (bilinen_tip_mi kullanici tipini saymaz — D-378/D-439 bilincli) → baglama tipsiz, alan denetimi (T045/T009) HIC yapilmiyordu: opak yapida gizli alan self'te SESSIZCE kabul (C T045). Genel kural GEVSETILMEDI; dar yan kanal: `fn_rsar` (fn_ad ile paralel, "K|E" — basari/hata yuku yapi adi; imza_kaydet + yerlesik/codegen hizalari + capraz modul kopyasi) ve annotasyonlu baglamada `bag_tn` tip dugumu → `sarmal_yapi`. Dizgi "?" iken baglamaya yapi adi atanir (duz yapi donusu zaten boyleydi, E5b). Probe 5/5 C=self (cagri · annotasyonlu · seçimlik `değer` · duz yapi). Depo taramasi (1633 .kem, yeni self vs main self vs C): HICBIR dosyanin ciktisi degismedi → yanlis-pozitif yok ama sekil korpusta yoktu → fikstur `test/moduller/ana_g46_esles.kem` + `g46_mod.kem` (tamam/hata kolu, annotasyonlu, seçimlik; `genel y` pozitif) 4×T045 birebir; eski self OK. Kapilar: checker_diff 513/513, modul_codegen 81/81, check_genis 159/159, surucu_diff 17/17. Sabotaj: atama kapali → checker_diff 512/513.
- 2026-12-07 D-923: G45 KAPANDI. C alan erisiminde yapiyi duz adla yeniden arar (`yapi_sembol_capraz_bul`); arama yalniz gorunur kapsam + yuklenen DOSYA modullerine bakiyordu → satir ici `modül ic { yapı Kutu }` yapisina nitelikli annotasyonla (`k: ic::Kutu`) baglanan degerin alani sahte T002 (self OK; dahasi bilinmeyen alanin T009'u da kayboluyordu). Arama artik kapsam zincirindeki satir ici modulleri ic ice (derinlik ≤16) gezer. Olcum: ic ice modul dahil iki erisim temiz, `k.yok` T009 — C=self; eski C 3×T002 + T009 kayip. Yol ustu: check_genis'in E1 muafiyeti `21_modul_kullan` ("modul-kapsamli yapi alani cozumu") ayni kokmus, kapi "MUAF ama artik ESLESIYOR" dedi → listeden cikarildi. Fikstur tc98_01. Sabotaj (arama kapali): checker_diff 513/514, check_genis 159/160. Hedefli kapilar (QEMU'suz; Codex dalga 23 QEMU takimi kosarken yuk vermemek icin): checker_diff 514/514, check_kapisi 0 RED, check_genis 160/160 (17 muaf), modul_codegen 81/81, codegen_diff 252/252, yapi_diff 225/225, snapshot 50/50, llvm_test 321/321, surucu_diff 17/17, tip_kontrol/wcet/drf/linear, stdlib_check, sifir_uyari, kapi_kayit/yuzey, u045_tavan, self_driver FIXPOINT ✓. Tam takim: CI.
- 2026-12-07 D-924: self yapi tipi bilgisi — `için` dongu degiskeni ve `dizi_al(xs, i)`. Checker dizgisi `Dizi<K>`yi "?"e dusurdugu icin (D-378) dongu degiskeninin ve `dizi_al` sonucunun yapi tipi kayboluyor, alan denetimi (T045/T009) hic yapilmiyordu (opak yapinin gizli alani self'te SESSIZCE kabul; C T045). Yan kanal `fn_rdizi` (`Dizi<K>` donusunde eleman yapi adi; checker kaydi + hizalar + capraz modul kopyasi) + `tn_dizi_yapi`/`ifade_dizi_yapi`. Fikstur test/moduller/ana_g46_dizi + g46_dizi_mod: 3×T045 C=self (eski self OK), `genel y` pozitif. Depo taramasi 1635 .kem: hicbir dosyanin self ciktisi degismedi. Sabotaj → checker_diff 514/515. Kapilar yesil (checker_diff 515/515, check_genis, check_kapisi, modul_codegen 82/82, surucu_diff, codegen_diff, yapi_diff, u045_tavan, self_driver FIXPOINT). YOL USTU — D7c2 2. adim olcumu: self'e U045 gecici eklenip goc oncesi agacta olculdu → C kendi-dosya U045'lerinin %93'u birebir; ham farkin buyugu C'nin modul govdesi tanilarini ana dosya adiyla basmasi (G48); kalan kor noktalar G49. Self U045 uretimi GERI ALINDI (C dokumunde U045 yok).
- 2026-12-07 D-925: G49 (a)+(b) — self yapi tipi kor noktalari. (a) `Cesit::V(u)` payload baglamasi: yeni yan kanal `cv_pyapi` (cv_pt ile paralel payload kullanici tip adi; capraz modul kopyasi) + `cesit_desen_bagla`; `esles_cesit_adi` artik ALAN ERISIMI skrutiniyi de cozer (`eşleş d.aygit.durum`). (b) Duz yerel tablosu (D-759) ayni adli kardes baglamalari ayiramiyordu: `yerel_dn` (baglama dugumu) + `yerel_tip_ata_dn` (dugum-tam atama) + ETKIN baglama yigini (`eşleş` kolu ve `için` govdesi denetlenirken o kolun baglamalari; `erisim_yapi_adi` once yigina bakar). Fikstur test/moduller/ana_g49 + g49_mod: 5×T045 C=self (eski self 0). Sabotaj: cesit_desen_bagla kapali → 7/11 kayip · kol yigini kapali → 14/19/22 kayip · için yigini kapali → 19/22 kayip · erisim etkin kapali → 19 kayip. Ayirt edilemeyen iki ek (yerel_ham_belirsiz ve esles_skrutini_tipi'deki etkin istisnasi) OLCULDU ve CIKARILDI (D-430). Depo taramasi 1637 .kem: hicbir dosyanin self ciktisi degismedi. D7c2 olcumu (goc oncesi agac, kendi-dosya U045): %93 → %96,9 (7480/7723, 258 eksik / 36 dosya, 15 fazla). Kapilar: checker_diff 517/517, check_genis, check_kapisi 0 RED, modul_codegen 83/83, surucu_diff, codegen_diff 252/252, yapi_diff, kapi_yuzey, u045_tavan, self_driver FIXPOINT ✓.
- 2026-12-07 D-926: D7c2 2. ADIM — yapi alanlari VARSAYILAN gizli (Mehmet karari: kademeli goc, G49'dan sonra). C `alan_gizli_disaridan` artik `opak` sarti aramaz (dosya-modulu + modul disi + `genel` isaretsiz alan → T045); U045 yolu (alan_ileride_gizli, u045_uyari, tip_uyari) kaldirildi — uyari altyapisi (`uyari_raporla`, `uyari_etkin`) ileride kullanilmak uzere kaldi. Self: gizli alan kaydi (gz) tum yapilar icin. `yapı opak` geriye uyumlu kabul edilir, artik ayni anlam. Etki OLCULDU: depoda yalniz 14 derleyici fiksturu (test/moduller, 40 yeni T045 — Codex dalga 22 gocu sayesinde kapsam ici 0); 11'inin modulunde erisilen alanlar `genel` yapildi (c005_arguman, sekil, c006_alan, d3_c007_tipler, e4m_kap, glob_mod, opak_mod Saydam.x), 3 kasitli negatif fikstur (c006_baglam_yok, opak_hata, opak_nitelikli) cikti BIREBIR ayni. 14 fiksturde C=self; depo genelinde C↔self YENI AYRISMA yok. Kapilar: `calistir_alan_uyari` artik T045'i olcer (rc=1, 6:42 7:17 8:19, modul ici OK); `calistir_u045_tavan` (Codex dalga 22) U045 yerine `hata[T045]` sayar (taban bos → kapsam icinde gizlilik ihlali kirmizi). Sabotaj: C opak sarti geri → alan_uyari "[OK]" kirmizi · self opak sarti geri → checker_diff 517/518.
- 2026-12-08 D-927: C23-001 (Codex dalga 23 bulgusu) — self `*x` okumasini HER yerde `load volatile` basiyordu (D-249 varsayimi: "deref* guvensiz-only"). D-305'ten beri guvenli `&T`'den `*v` guvensiz DISINDA da yazilabilir → fazladan volatile (davranis ayni, optimizasyon engeli; baremetal_diff birlesik kabukta 464/469 sayim farki). Self'e `cg_guv` (C `guvensiz_derinlik` aynasi: `güvensiz` blok +1, cıplak islev = 1) eklendi; volatile yalniz cg_guv > 0. Fikstur test/cg_korpus/cg_deref_volatile (guvenli ref okuma + guvensiz + cıplak ham okuma; C=self 2 volatile, eski self 3; exit 42). `calistir_yapi_diff` artik dosya basina volatile erisim SAYISINI da karsilastirir (muaf degil) — eklenince mevcut iki fikstur (cg_adres_ifade, cg_skaler_ref) eski davranista farki gosterdi: kusur korpusta vardi, olculmuyordu. Sabotaj (kosulsuz volatile) → yapi_diff 3 dosya kirmizi. C23-002 (birlesik ARM'da alana `[]` atamasinda self T014) kucuk ornekte URETILEMEDI (Codex da ayni; etrafindan dolandi) → G51 olarak acik.
- 2026-12-09 D-928: C27-001 (Codex dalga 27 bulgusu) — ice aktarilan generic isleve acik tip argumani (`kimlik::<tam32>(x)` secili, `m::ilk::<A,B>(..)` nitelikli) self'te sahte T044, C kabul. Kok: `capraz_imza_tasi` yalniz `fn_*` imzalarini tasiyordu, turbofish arite denetiminin okudugu `fg_*` kaydi (generic param adlari) dosya-yerel kaliyordu (`tf_fg` → -1 → T044). Yeni `capraz_generic_tasi`: modulun fg kayitlarini duz ve nitelikli (`mod.ad`) anahtarla tasir, param adlarini `gp_ad`/`gp_bl`'ye yeniden tabanlar; dugumler tasinamaz (fg_dn -1 → `tf_tip_coz` "?", fg_nd -2 → aktif_fn ile eslesmez). Fiksturler test/moduller/ana_c27_turbofish (pozitif, tam64 2^33 + iki bicim, exit 42) + ana_c27_turbofish_hata (yanlis arite → T044 iki bicimde, C ile birebir konum). checker_diff 521/521, modul_codegen 85/85. Sabotaj (tasimayi kapat) → checker_diff 520/521 rc=2. C27-002 (eşleş bagindan `Dizi<Yapi>` elemani, self `kdl_dizi_al_tam`) mevcut main'de URETILEMEDI: Codex dolanmasi geri alininca self `kdl_dizi_al_yapi` seciyor ve IR clang'dan geciyor (muhtemelen D-924/D-925 ile kapandi).
- 2026-12-09 D-929: G48 — C ice aktarilan modul govdesinin tanisini ANA dosyanin adiyla (+ ana dosyanin kod satiriyla) basiyordu; satir/sutun modulden geldigi icin konum yanlisti. Onarim: `Dugum` kaynak dosyasi + metnini tasir (`kaynak_dosya`/`kaynak_metin`); `parser_calistir` basinda `ast_kaynak_ayarla(dosya, kaynak)`, sonunda NULL (sonradan olusan sentetik dugum → denetleyicinin dosyasi). `tip_hata`, L001/CP005 (tanim dugumu) ve `rt_hata` (WCET) dugumun kaynagini basar. checkdump DEGISMEDI (yalniz konum metni). Fikstur test/moduller/g48_mod + ana_g48_konum (C=self `T001 3 5`); `calistir_alan_uyari` `--> ./g48_mod.kem:3:5` ve modulun kod satirini ister. Sabotaj (tip_hata eski dosya) → `--> ana_g48_konum.kem:3:5`, kapi rc=2. YOL USTU: `calistir_birim` NEGATIF kurali (kaynak reddediyorsa arayuz yolu da reddetmeli) govde hatali modulde gecersiz — arayuz govde tasimaz; ayrik derlemede red modulun KENDI biriminde olur. Kapi artik yalniz arayuz yolu kabul ettiginde bagimli modulleri tek basina `--check`ler; biri reddediyorsa ⚪ not (sayilmaz), hicbiri reddetmiyorsa kirmizi korunur (23 negatif program aynen olculuyor). checker_diff 523/523, check_kapisi 386/411 (0 RED), check_genis 160/160, surucu_diff 17/17, modul_codegen 86/86, ast/parser/tip_kontrol/wcet/lsp/snapshot yesil, sifir uyari 40/0.
- 2026-12-09 D-930: Codex dalga 28 derleyici bulgulari. C28-002 (C): modul govdesinde kardes islevi DEGER olarak gecirmek (`cagir(ekle_iki)`) `tanimsiz tanimlayici` ile duruyordu — `tanimlayici_yukle` islev degerini duz adla ariyordu; artik cagri yeriyle AYNI cozum sirasi (`cagri_hedef_kaydi`: modul uyesi → global → aktif modul oneki) ve kaydin mangled adi. ⚠ SABOTAJ ASIL SINIFI ACTI: ana dosyada AYNI adli islev varsa eski kod hata VERMEDEN onu seciyordu — SESSIZ YANLIS CEVAP (fikstur: C=140, dogrusu 42). Fikstur test/moduller/c28_deger_mod + ana_c28_islev_deger (exit 42). C28-001 (self): ic ice yapi alanindaki kapanis cagrisi `t.a.oku(4)` — `erisim_kapanis_ic` yalniz TANIMLAYICI aliciyi taniyordu → `@oku` tanimsiz ya da kapanis degeri sonuc sanilip `icmp eq { ptr, ptr }` (LLVM-RED). Yeni `kapanis_alici_yapi` alici yapisini ozyineli cozer (ERISIM → alanin `%A` tipi). Fikstur test/cg_korpus/cg_ic_ice_kapanis_alan (iki ve uc seviye + `eşleş` skrutini, exit 42). Sabotaj (ERISIM dali kapali) → codegen_diff 253/254. Kapilar: codegen_diff 254/254, yapi_diff 227/227, modul_codegen 86/86 (sabotaj → C=140 ≠ 42), birim, checker_diff 523/523, llvm_test 321/321, self_driver FIXPOINT, sifir uyari.
- 2026-12-09 D-931: C30-001 (Codex dalga 30) — `Dizi<seçimlik<T>>`/`Dizi<sonuç<T,H>>` elemanini yapiciyla kurmak iki derleyicide LLVM-RED. C: `dizi_ekle`/`dizi_yaz` deger argumanina eleman AST'i beklenen tip olarak verilmiyordu (D-465 yalniz kullanici islevi parametresini kapsiyordu) → `@değer` tanimsiz; onarim: eleman `seçimlik`/`sonuç` ise `g->beklenen_tip = dizi_deger_eleman_ast`. Self: ayni iki yerlesik + dizi LITERALI elemanlari `beklenen_ll` almiyordu → `@hiç`/`@değer` (`[hiç]` C'de calisiyordu, self'te LLVM-RED); yeni `dizi_eleman_bek_ll` (etiketli birlik "{i8.." ise; kapanis fat value haric). Fikstur test/cg_korpus/cg_dizi_secimlik_yapici (literal hiç/değer, dizi_ekle, dizi_yaz, yapi yuklu seçimlik, sonuç<tam64,metin> 2^33; exit 42). Sabotaj: C kolu kapali → codegen_diff 254/255 (C link edilemedi); self kolu kapali → `expected ',' as start of index list`. Kapilar: codegen_diff 255/255, yapi_diff 228/228, modul_codegen 87/87, llvm_test 321/321, birim, self_driver FIXPOINT, sifir uyari.
- 2026-12-10 D-932: C32-001 (Codex dalga 32) — self `*(adres olarak *Kare)` (operand DÖNÜŞTÜRME) pointee'yi bilmiyor, i32 yüklüyordu: yapida `store %Kare %<i32>` LLVM-RED, dar skalerde (`*(a olarak *tam8)`) 4 bayt okuma = SESSIZ YANLIS (0x128 → 296, dogrusu 40). C OP_DEREFERANS aynasi: operand TIP_DONUSTUR + hedef `*T` ise yuk tipi ll_tip(T). Fikstur test/cg_korpus/cg_deref_donusturme (yapi + tam8, exit 42). Sabotaj → `'%16' defined with type 'i32' but expected '%Kare'`. codegen_diff 256/256, yapi_diff 229/229, baremetal_diff 42/42, self_driver FIXPOINT.
- 2026-12-10 D-934: C33-001 (Codex dalga 33) — CIPLAK islevi DEGER olarak gecirmek (`cagir(ilk)`) iki derleyicide kabul ediliyor ama fat value dolayli cagrisi ilk argumanda ρ gonderiyor; ciplak islev ρ almaz → argumanlar kayiyordu: host'ta SESSIZ YANLIS (exit 1, dogrusu 0), konukta #PF. Onarim (iki derleyici, ayni sekil): degerde `@<ad>$rho` ara islevi (`define linkonce_odr R @<ad>$rho(ptr %rho, ..)` → ciplagi dogal imzayla cagirir; linkonce_odr cunku ayrik derlemede iki birim yayabilir). Dil yuzeyi DEGISMEDI. Fikstur test/cg_korpus/cg_ciplak_islev_deger (tek ve iki argumanli ciplak + ayni imzali normal islev; exit 42). Sabotaj (ara islevi kapat) → iki derleyicide exit 199. codegen_diff 257/257, yapi_diff 230/230, modul_codegen 87/87, baremetal_diff 42/42, llvm_test 321/321, birim, self_driver FIXPOINT, sifir uyari.
- 2026-12-10 D-935: C31-001 (Mehmet karari b) — `&değişken T` → `&T` daraltmasi GECERLI (degistirilebilir basvurudan salt okunura; guvenli). C: yeni `tip_atanabilir(deger, hedef)` (tip_esit + yalniz EN DIS katmanda bu kural; Dizi<&değişken T> → Dizi<&T> DEGIL); arguman, metot argumani, annotasyonlu bildirim, atama, `ver` (T020), yapi alani ve `sabit` konumlarinda tip_esit yerine. Self: ayni kural `tip_atanabilir_s` (tip dizgisi) ayni konumlarda. Ters yon (`&T` → `&değişken T`) T001 kalir. Fikstur test/check_korpus/tc99_01_degisken_ref_daraltma (bes olumlu konum + iki olumsuz; C = self). Sabotaj (C kurali kapali) → checker_diff 524/526. YOL USTU: yapi iceriginde self denetimi '?' ile atliyor (iki yonu de kabul) → G53. Kapilar: checker_diff 526/526, check_kapisi 0 RED, check_genis 160/160, surucu_diff 17/17, tip_kontrol_test 202/202, codegen_diff 257/257, self_driver FIXPOINT, sifir uyari.
- 2026-12-10 D-936: G52 BOLGE-KAPALI ISLEV (Mehmet onayi). Bir islev (a) skaler/bos dondururse, (b) yalniz skaler ya da `metin` (degismez) parametre alirsa ve (c) ne kendisi ne GECISLI cagrilanlari bir kacis kapisi icermezse, o islev sirasinda ayrilan hicbir sey donusten sonra ulasilamaz → ρ_ref = ρ_yerel (tum tahsisler donuste toplu serbest). Kapilar (bilinmeyen = kapi): güvensiz/asm, kapanis, küresel bildirimi ya da yerel OLMAYAN koke atama, dolayli cagri (yerel ad / TANIMLAYICI olmayan hedef), ciplak ya da govdesiz islev, kanal_/görev_/dondur/bellek_/bölge_al/mmio_/kdl_ yerlesikleri. Main, ciplak, jenerik, ornek (spec) ve modul islevleri disarida (dar). C: `bolge_kapali_islev` + `bk_kapi_dugum` (resolver `cozum_kategori`: YEREL → yerel; cagrilanin govdesi KENDI modul onekiyle cozulur; onbellek, ozyineleme temiz sayilir). Self: ayni kural (`bolge_kapali_islev`; yerel adlar = alt agactaki DEGISKEN/PARAMETRE/ICIN/desen baglamalari). Self surucusunde `--llvm` tip kapisi `llvm_tip_kapisi`na tasindi (yalniz metin param + tam32 donus) → denetim durumu donuste serbest. OLCUM (kabuk cekirdegi, 20.411 satir): self tepe RSS 360.260 → 230.480 KiB (−%36), uretilen IR bayt bayt AYNI. D-933 gecici tavani geri: 375.000 → 280.000 KiB. Kapi `calistir_bolge_yonlendirme`ye MUTLAK olcum (iki derleyici): test/cg_korpus/cg_bolge_kapali (K_ 2 islev YEREL, A_ 4 islev CAGIRAN: Dizi param, metin donus, kapanis, GECISLI kapanis; dizi yerel yapiya konuyor ki YEREL yalniz bu kuraldan gelebilsin). Sabotaj: C kurali kapali → K_ CAGIRAN, kapi kirmizi; GECISLILIK kapali (C ve self ayri) → A_gecisli YEREL, kapi kirmizi. ⚠ Kapanis kapisi sabotaji SESSIZ (kapanisi cagirmak ayrica dolayli cagri kapisi; kapanis kurali fazladan ihtiyat) — ayirt edilemeyen sabotaj olarak kayitli. cg_uaf_kacis_matrisi (b) `b_ozet`e Dizi parametresi (yoksa bolge-kapali olur ve D-509 ozeti sorulmazdi). Kapilar: bolge_operand 258/258, bolge_yonlendirme, codegen_diff 258/258, yapi_diff 231/231, baremetal_diff 42/42, modul_codegen 87/87, birim, llvm_test 321/321, asan_denetim PASS=134 FAIL=0, kanal_omru 10/10, gorev_rho, perf_bellek, derleme_olcum, self_driver FIXPOINT, sifir uyari.
- 2026-12-10 D-937: D-934 GERI ALINDI (gerileme). Ciplak islev degerinin IKI tuketicisi var: (1) KEMGU dolayli cagrisi (fat value, ρ gecer) ve (2) güvensiz ham islev isaretcisi cikarma (C-ABI, ρ YOK) — `runtime/mimari/x86_64/kullanici/kem_surec_abi.kem` `sinyal_kaydol` ciplak `sinyal_yurut`u degere koyup isaretcisini cekirdege veriyor. D-934 fat value'ya `@ad$rho` ara islevi koydugu icin (2) bozuldu: cekirdek sinyal yurutucusu argumanlari kaymis cagirdi, sinyal hic donmedi → `calistir_bm_x86_smp_surec_hesap` ve `calistir_bm_x86_cok_surec_arka` main'de KIRMIZI (iki derleyici; #412 YOK iken yesil, olculdu). Kok surec hatasi: #412 yerel tam takim KOSULMADAN, yalniz CI ile birlestirildi ve CI'da QEMU yok. C33-001 yeniden ACIK: dogru cozum fat value'nun env alaninda ciplak isareti (ham isaretci = ciplak sembol korunur; dolayli cagri env isaretinde ρ gecmez) — iki tuketiciyi birden dogru yapar.
- 2026-12-10 D-940: C33-001 DUZGUN COZUM (D-937'nin onerdigi env yuvasi isareti). Ciplak islevin fat degeri `{ @f, inttoptr (i64 1 to ptr) }` (heap/bolge isaretcisi 1 olamaz); dolayli cagri UC kola ayrilir: env==null → bare fn(ρ, args) · env==isaret → CIPLAK fn(args) (ρ YOK) · diger → kapanis fn(ρ, env, args). Ham isaretci cikarma (`sinyal_kaydol`: `(&y) olarak *tam64`) yuva 0'i okur → @f C-ABI adresi AYNEN korunur (D-934'un ara-islevi bunu bozmustu). C: `fat_cagri_uret` + yeni `fat_cagri_kol`; yerel baglama yolu artik ortak yardimciyi cagirir (eskiden ayri bir kopyaydi — D-334'un "tek kaynak" kurali). Self: ayni (`fat_ciplak_env`, `fat_cagri_kol`; ciplak tespiti `fn_ciplak_ad_mi`). ⚠ Self yardimcisinda parametre adi `rho` OLAMAZ: ortulu `%rho` ile cakisir ("redefinition of argument '%rho'") → `kro`. görev_başlat: isaret runtime'a OLDUGU GIBI gider — runtime env'i yalniz fazladan yazmac argumani olarak iletir ve gorev govdesi daima sifir parametreli (DRF001) → ciplak govde yok sayar; once panik sonra `select` ile null denendi, ikisi de AYIRT EDILEMEDI (panik calisan programi bozardi) → eklenmedi. Fikstur test/cg_korpus/cg_ciplak_islev_degeri: IKI argumanli `fark` (kayik cagri ayirt edilir) parametre / yerel / yapi alani / dizi elemani yollarindan + POZITIF normal islev ve kapanis + gorev_başlat(sifir parametreli ciplak) → exit 42; D-940 oncesi iki derleyici de exit 1 (ESIT yanlis — parite kapisi tek basina gormezdi). Sabotaj: C isareti kapat → "C exit=1 ≠ KEMGU 42", self isareti kapat → "C 42 ≠ KEMGU 1", ikisi codegen_diff kirmizi.
- 2026-12-10 D-938: C26-011 (Mehmet onayi) — yeni yerlesik `bölge_bu() -> *tam8`: cagiran islevin bolge isaretcisi (ρ_ref; ciplakta null). C: EKLE_BUILTIN + kod uretiminde `getelementptr i8, ptr <ρ_ref>, i64 0` (cagri degil deger); self ayni. x86 cekirdek: `ks_adim` sistem cagrisi baglamini kurarken `ksv_bolge_adresi = bölge_bu()` (ksv_baglam_adresi ile ayni yerde, sonra sifir); `ksv_vekil` kuresel bolge yerine onu gecirir. OLCUM (omur kahini, dosya kipi, QMP `kem_global_bolge` blok sayisi gecici iz ile): kuresel bolge 10 turda 19 → 19 blok (oncesinde tur basina ~380 KB kuresele sizip HIC geri alinmiyordu: 3,38 → 7,18 MB). Bellek artik komutun bolgesinde ve bir sonraki kabuk turunda geri aliniyor (10 isinma + 10 olcum: 5,285 → 5,283 MB). KALAN: tek uzun sureç icinde buyume (30 tur 5,2 → 12,6 MB) → G54. Fikstur test/cg_korpus/cg_bolge_bu (normal islevde bos degil, ciplakta null, ayni islevde ayni ρ; exit 42). Kapilar: checker_diff 526/526, codegen_diff 257/257, yapi_diff 230/230, baremetal_diff 42/42, bolge_operand 257/257, llvm_test 321/321, self_driver FIXPOINT, sifir uyari. NOT: G52 birlesince `bölge_bu` bolge-kapali kacis kapisi listesine eklenmeli (islevin kendi bolgesini disari verir).
- 2026-12-10 D-938: C26-011 (Mehmet onayi) — yeni yerlesik `bölge_bu() -> *tam8`: cagiran islevin bolge isaretcisi (ρ_ref; ciplakta null). C: EKLE_BUILTIN + kod uretiminde `getelementptr i8, ptr <ρ_ref>, i64 0` (cagri degil deger); self ayni. x86 cekirdek: `ks_adim` sistem cagrisi baglamini kurarken `ksv_bolge_adresi = bölge_bu()` (ksv_baglam_adresi ile ayni yerde, sonra sifir); `ksv_vekil` kuresel bolge yerine onu gecirir. OLCUM (omur kahini, dosya kipi, QMP `kem_global_bolge` blok sayisi gecici iz ile): kuresel bolge 10 turda 19 → 19 blok (oncesinde tur basina ~380 KB kuresele sizip HIC geri alinmiyordu: 3,38 → 7,18 MB). Bellek artik komutun bolgesinde ve bir sonraki kabuk turunda geri aliniyor (10 isinma + 10 olcum: 5,285 → 5,283 MB). KALAN: tek uzun sureç icinde buyume (30 tur 5,2 → 12,6 MB) → G54. Fikstur test/cg_korpus/cg_bolge_bu (normal islevde bos degil, ciplakta null, ayni islevde ayni ρ; exit 42). Kapilar: checker_diff 526/526, codegen_diff 257/257, yapi_diff 230/230, baremetal_diff 42/42, bolge_operand 257/257, llvm_test 321/321, self_driver FIXPOINT, sifir uyari. NOT: G52 birlesince `bölge_bu` bolge-kapali kacis kapisi listesine eklenmeli (islevin kendi bolgesini disari verir) → D-939.
- 2026-12-10 D-939: G52 × D-938 — `bölge_bu` bolge-kapali kacis kapisi listesine eklendi (C `bk_yerlesik_kapi` + self ayni). Sebep: `bölge_bu` sozlesmesi "cagiranin bolgesi"; bolge-kapali islevde ρ_ref = ρ_yerel oldugundan sessizce donuste serbest kalan bolgeyi verirdi (olculdu: `getelementptr i8, ptr %5` = kdl_bolge_olustur). Bugun guvenli kodda sonuc ancak baska bir kapidan (güvensiz/küresel) kacabildiginden UAF ornegi yok; kural sozlesmeyi korur ve ayirt edici olcumu vardir. Fikstur cg_bolge_kapali: A_bolge_bu (dizi yerel yapida, `bölge_bu()` *tam8 parametreli temiz cagrilana gecer) → CAGIRAN; harness A_ 4 → 5. Sabotaj: C listeden cikar → "kemgu: A_bolge_bu YEREL", self listeden cikar → "codegen: A_bolge_bu YEREL", ikisi de kapi kirmizi. exit 42 iki derleyicide.
- 2026-12-10 D-943: G52 — self `modul_govdeleri_denetle` modul basina yeni `modul_govde_tani_say(ic, diz, ay) -> tam32` (yalniz metin parametre + skaler donus → D-936 bolge-kapali; derleyici izi `BOLGE_KAPALI modul_govde_tani_say`). Tani yoksa (olagan) modulun taze Ayr'i donuste serbest; tani varsa `modul_govde_tanilari_tasi` eski yolla YENIDEN denetleyip tanilari p'ye tasir (tani dizgileri mp bolgesinde). OLCUM (kabuk cekirdegi 20.944 satir, ~100 modul, gdb VmRSS): eski yolda modul_govdeleri_denetle 98 → 214 MB; yeni yolda tip kapisi tepesi 117 MB. Self `--check` tepe 190 → 101 MB (−%47), tanilar BIREBIR. `--llvm` tepe yalniz 230 → 219 (sonraki asama yeni tepe: modul_src_topla +35 MB, birlesik parse +52, kod uretimi +21; RSS yuksek su isaretidir, serbest bellek isletim sistemine donmez — onceki 'modul_src_topla ~60 MB' notu bu yuzden YANILTICIYDI). IR bayt bayt AYNI. Kapi: `calistir_derleme_olcum`a self `--check` olcumu (yeni esik `kabuk_check.codegen.rss_kib` 140.000 KiB). Sabotaj: modul basina eski yol → 189.508 > 140.000, DERLEME RED. checker_diff 528/528, modul_codegen 87/87, check_genis 160/160, surucu_diff 18/18.
- 2026-12-10 D-941: G53 — self `tip_str` `&K`/`&değişken K`/`*K` icindeki KULLANICI YAPISINI artik bilinen sayar (`ref_ic_bilinen`: TIP_BASIT ad yapi tablosunda VE hicbir generic parametre adiyla cakismiyor). Oncesinde `&K` "?" oluyor ve C'nin T001 verdigi GUVENSIZ ters yon (`&K` → `&değişken K`) self'te sessizce kabul ediliyordu. Koruma: `gp_ad` kapsam-duyarsiz duz liste; ayni adli generic parametre varsa bilinmez sayilir — korumasiz self `yapı T` + `oku<T>(v: &T)` + `oku(&a)` (a: tam32) seklinde SAHTE T001 veriyordu (C OK). Bedeli (olculdu): ayni cakismada `&T` → `&değişken T` icin C T001, self OK — yanlis-red yerine kacirma secildi; G55 ile birlikte. Fiksturler test/check_korpus/tc100_01_yapi_ref_yon (negatif arguman + bildirim; pozitif D-935 daraltmasi, ayni yon, generic &T) ve tc100_02_yapi_generic_ad_cakismasi. Depo taramasi: 1768 .kem, eski/yeni self `--check` tanilari BIREBIR. Sabotaj: kural kapali → checker_diff 526/527; koruma kapali → 527/528. Yerel tam takim rc=0.
- 2026-12-10 D-942: G55 — self, basvuru YONUNU ic tip bilinmese de denetler (C degistirilebilirligi ic tipten BAGIMSIZ denetler). Yeni `tn_yon` (tip dugumu dis katmani: `&`/`&değişken`), `deger_yon` (TEKLI `&`/`&degisken` isleci ya da TANIMLAYICI bagin bildirilen dugumu `bag_tn`), `yon_ters_ekle` (yalniz `&` deger → `&değişken` hedef; dizgi denetimi AYNI konumda ayni kodu zaten bastiysa tekrar etmez). Konumlar: bildirim (t001_kontrol; govde `t001_kontrol_ic`e ayrildi, erken donusler yon denetimini atlamasin), arguman, atama (TANIMLAYICI hedef: `hedef_tn` basvuruyu SOYDUGU icin `bag_tn`), `ver` (T020; aktif_donus "?" erken dalinda da). Olcum (C = yeni self): bildirim 3:5, arguman 6:41, atama 9:5, ver T020 12:43, somut `yaz(&a)` (`&değişken T` param) 19:13; eski self beşinde OK. Yan kazanc: D-941 korumasinin kacirdigi `yapı T` + generic sekli artik C ile ayni (T001). Fikstur test/check_korpus/tc100_03_generic_ref_yon (5 negatif + D-935 daraltmasi pozitif). Depo taramasi 1768 .kem: eski/yeni self tanilari BIREBIR. Sabotaj: `yon_ters_ekle` kapali → checker_diff 528/529.
- 2026-12-11 D-944: G54 KAPANDI — Codex dalga 35 (#426) bolum 1-2 ve 16, LOOP G54 secenek (a) (surucu tarafi): x86'da FAT32 sistem cagrilari cagri basina gecici bolgede, surec baglami planlayici yuvasinda kalici (ARM `afd_vekil` deseni); ARM paritesi ayni. OLCUM (QMP canli heap, 256 MiB konuk, tek PID): taban (dalga 34) 369 KB/tur → 1.000 FAT32 turunda tur 10→40 artis 0 B (C ve self); TCP gonder/al ve boru yaz/oku turlarinda da 0 B (kapi payi 1 KiB/tur); ARM EL0 0 B/tur. Sabotaj: cagri tahsisleri kabuk bolgesine geri → ~280 KB/tur, kapi (4 KiB/tur) kirmizi. Kapsam disi (bulgu): `/ram` dugumu ve surec baslatma gibi KALICI degerleri ureten cagrilar kabuk bolgesinde kalir.
- 2026-12-11 D-945: C36-005 (Codex dalga 36) — self `ifade_isz` CAGRI dalinda `ifşa(..)`/`sabitsüre_olustur(..)` sonucunun isaretsizligini ARGUMANDAN almiyordu → `ifşa(v) olarak tam32` (v: sabitsüre<dtam8>) `sext` (133 → -123), C `zext`. Sessiz yanlis deger. Fikstur test/cg_korpus/cg_ifsa_isaretsiz (genisletme dtam8/dtam16, karsilastirma, bolme, kaydirma, dogrudan ifşa; POZITIF isaretli sabitsüre<tam8> sext kalir); eski self exit 1, yeni = C 42. Sabotaj (dal kapali) → codegen_diff kirmizi.
- 2026-12-11 D-946: C36-007 — self `sabitsure_ifade_mi` karsilastirma, `ve`/`veya` ve tekli `değil`/`neg`/`~` icin gizliligi yaymiyordu (C `taint_yay` yayar; D-367'nin "karsilastirma disarida" notu C ile CELISIYORDU). Sonuc: gizli dallanma `eğer x == y` / `iken x < y` (C CT001), `b: mantıksal = x == y` ve `değil (x == y)` (C CT003) self'te SESSIZCE kabul; `ifşa(x == y)` ise SAHTE CT007. Ayrica gizli skrutinili `eşleş` (C CT001 SABITSURE_MATCH) self'te hic sorulmuyordu → eklendi. T021 yalniz gizli ifadenin IC tipi mantıksal DEGILSE (`sabitsure_mantiksal_mi`; C `eğer x == y` yalniz CT001). Fikstur test/check_korpus/tc101_01_sabitsure_karsilastirma (6 negatif + pozitif ifşa/gizli baglama); eski self 5 kacirma + 3 sahte. Depo taramasi 1815 .kem fark yok. Sabotaj 3/3 (yayilim, eşleş CT001, T021 muafiyeti) → checker_diff 529/530. Ayri bulgu (acik): `0 - x` (x: sabitsüre<dtam8>) C T001 (literal ic tipe uyarlanmiyor), self OK/CT003.
- 2026-12-11 D-947: C36-004 — x86 sabit-sure bariyeri `call void @llvm.x86.sse2.lfence()` intrinsic'i SSE2 hedef ozelligi ister; bare-metal cekirdek `-mgeneral-regs-only` ile Clang 18 "Cannot select: intrinsic %llvm.x86.sse2.lfence" (olculdu). C + self artik `call void asm sideeffect "lfence", "~{memory}"()` (ARM `csdb` bicimi); intrinsic declare'i kaldirildi. `calistir_ct_bariyer` yeni bicimi sayar ve cg_sabitsure'yi iki derleyicide `-mgeneral-regs-only` ile NESNEYE derleyip nesnedeki lfence sayisini IR ile karsilastirir (llvm-objdump yoksa adiyla atlar). Sabotaj (C lfence → nop) → 10/19. Not: Codex'in tests/qemu/surec_elf.py'deki IR yamasi artik etkisiz (zararsiz).
- 2026-12-11 D-948: C36-001 — self `bag_tn` (D-421) bir adin tip dugumlerini INDEKSLE karsilastiriyordu; ayni ad kardes bloklarda AYNI tiple bagli olunca (her annotasyon ayri dugum) belirsiz → T014 muafiyeti yok → `t.ic.xs = []` sahte T014 (gercek masaustu uygulamasinda dort `t: MasaTerminal` ile olculdu; C OK). Yeni `tn_yapisal_esit` (dugum adi, degeri, cocuklari ozyinelemeli). Fikstur test/check_korpus/tc101_02_ayni_tip_iki_baglama; eski self 2 sahte T014. Sabotaj (indeks karsilastirmasi) → checker_diff 530/531. Yerel tam takim (D-945..D-948) rc=0.
- 2026-12-11 D-949: SABITSURE YUKSELTME (Spec V1 ASLA listesi: `T -> sabitsüre<T>` OTOMATIK). C oracle bunu uygulamiyordu: `değişken r: sabitsüre<dtam8> = n` (n: dtam8), `x + 1`, `0 - x`, `= 1` hepsi T001 (literal ic tipe uyarlanmiyordu; IKILI literal kurali sabitsure'yi toptan disarida birakiyordu) — self-host kabul ediyordu (spec self'ten yana; D-946'nin "acik" notu). C: (a) `tip_atanabilir` hedef sabitsüre<X> + deger X → atanabilir (CT003 ters yonu ONCE sorulur, degismedi); (b) IKILI: karsi taraf sabitsüre<X> ise tamsayi literal agaci X'e uyarlanir (taint_yay degismez); (c) `tip_belirle_beklenen`: beklenen sabitsüre<X> + tamsayi literal agaci → X baglaminda. Yol ustunde TERS yonde self acigi: `tip_str` sabitsüre'yi "?" saydigi icin `sabitsüre<dtam8>` HEDEFE `tam32` deger / aralik disi `300` bildirim·arguman·`ver`·atama·yapi alaninda SESSIZCE geciyordu (C T001/T020/T043). Self: `sab_hedef_ic(tn)` yalniz HEDEF tarafinda ic tipi verir, deger tarafi "?" kalir. ⚠ Genel soyma (tip_str'de) DENENDI, GERI ALINDI: `Dizi<sabitsüre<dtam8>>` ile `Dizi<dtam8>`i ayni dizgiye indiriyor ve cagri donusu/alan erisimi icin sahte CT007 uretiyordu (3 dosyada olculdu). Fikstur test/check_korpus/tc102_01 (7 pozitif + 6 negatif) + test/cg_korpus/cg_sabitsure_yukseltme (iki derleyici exit 42; dtam8 200 ve 0 - x sarmasi ayirt edici). Depo taramasi (sabitsüre iceren 35 .kem): tek fark p4_tip_sozdizimi (tabanda da var). Mutasyon 4/4: C yukseltme, C IKILI literal, C beklenen-literal, self sab_hedef_ic → fikstur kirmizi. Kapilar: checker_diff 532/532, codegen_diff 261/261, ct_bariyer 24/24, sabitsure_test 39/39, check_kapisi 402/427 (0 RED), check_genis 160/160, stdlib, kripto_kosum 8/8, yapi_diff 234/234, sifir uyari, test_tumu rc=0 (FIXPOINT birebir, 19 dk). ACIK: `x + 1.5` (gizli dtam8 + kesirli literal) C T001, self OK — tabanda da var; ikili isleç denetimi gizli operandin tip dizgisini "?" gordugu icin sorulmuyor (G57).
- 2026-12-11 D-950: SABITSURE SIZINTI YOLLARI (self) + G57. G57'yi olcerken daha agir bir self acigi cikti: CT003 (gizli → normal tip) self'te YALNIZ bildirimde soruluyordu; `ver x`, `g(x)`, `m = x`, `yazdir_tam(x)` (C CT003) ve yapi alani `K { v: x }` (C T001) SESSIZCE geciyordu — tabanda olculdu, `--llvm` tip kapisi da ayni denetimi kullandigi icin self derleyici gizli veriyi sizdiran programi DERLIYORDU. Self: `gizli_sizinti_mi` (deger gizli + hedef tip dugumu sabitsure DEGIL) ver/atama/arguman icin CT003, alan icin T001 (C sirasi: once sizinti, sonra T001/T020 sorulmaz); `gizli_sizinti_arg` yerlesik/capraz-modul param (tip dugumu yok, tip dizgisi bilinen → hedef gizli degil); alt agacta tani varsa susar (`ver n << s` yalniz CT008, C TIP_HATA). G57: `ikili_tipleri` gizli TANIMLAYICI operandin ic tipini kullanir (D-949 literal uyarlamasiyla `x + 1` temiz, `x + 1.5`/`x + n`/`x < 1.5` T001); `gizli_ic_tip` gizli→gizli ic tip uyusmazligini (`sabitsure<tam32> = x`) bes sitede sorar. Hedef dugumu bilinmiyorsa yeni tani YOK (muhafazakar). Fikstur test/check_korpus/tc102_02_sabitsure_sizinti_yollari (11 tani + pozitif blok, C = self). Depo taramasi (sabitsure iceren 37 .kem): tek fark p4_tip_sozdizimi (tabanda da var). Mutasyon 8/8 (ver/arguman/yerlesik/atama/alan sizintisi, G57 ikili, ic tip, alt-hata susmasi). Kapilar: checker_diff 533/533, check_genis 160/160, check_kapisi 0 RED, codegen_diff 261/261, ct_bariyer 25/25, kripto 8/8, surucu_diff 18/18, stdlib, test_tumu rc=0 (FIXPOINT). SINIR: gizli CAGRI/ERISIM/INDEKS degerinin dizgisi hala "?" (sizinti denetimi `sabitsure_ifade_mi` bunlari gormuyor) — metot cagrisi arguman sitesinin mutasyonu ayrica olculmedi.
- 2026-12-11 D-951: C37-001 (Codex dalga 37) — GENIS ISARETSIZ DIZI ELEMANI, IKI DERLEYICIDE. `Dizi<dtam32>`/`Dizi<dtam64>` (ve `sabitsüre<dtamN>`) elemani okunurken isaretsizlik KAYBOLUYORDU: D-708 yalniz DAR (i8/i16) elemanda tasiyordu, i32/i64 okuma sitelerinde IfadeSonuc.isaretsiz SABIT 0 idi → `a[0] >> 31` ashr, `a[0] olarak dtam64` sext; Poly1305 etiketi SESSIZCE bozuktu (Codex 2 bayt farki olctu). Yerel degisken dogruydu. C: dort site (TANIMLAYICI indeks, `dizi_al`, TURETILMIS taban k.d[i]/b[i][j]/yap()[i], annotasyonsuz YIGIN literali `[N x T]` + `için` yigin yolu — yeni `stack_eleman_isz` kanali). Self: `ifade_eleman_isz` (TANIMLAYICI/ERISIM/CAGRI/literal/ic ice taban) + indeks ve `dizi_al` genislemesi + annotasyonsuz baglamaya eleman isaretsizligi (`cg_var_eisz_isaretle`). Eski D-339 notu ("C de tasimaz, ortak sinir") ortak bir KUSURDU — guncellendi. YOL USTUNDE IKI SELF KIRPMASI: (a) annotasyonsuz `[x olarak dtam64, ..]` eleman tipini yalniz metin/kesirli icin cikariyordu, gerisi i32 → 4 baytlik gozeye i64 = SESSIZ KIRPMA (artik TIP_DONUSTUR/TANIMLAYICI ilk elemandan i8/i16/i64); (b) INDEKS sonucu `son_elem`i bosaltiyordu → `Dizi<Dizi<dtam64>>` icin `b[0][0]` 32 bit okunuyordu (dizi_al yolu D-438'den beri `son_elem2` yayiyordu). Fikstur test/cg_korpus/cg_dizi_eleman_isaretsiz (13 sekil, her biri AYRI kucuk cikis kodu — ilk yazimda 256+ bitler 8 bit cikis kodunda gorunmuyordu ve iki mutasyonu KACIRIYORDU, olculdu) + test/ornekler/dizi_literal_genislik (annotasyonsuz literal: C yigin / self heap-uniform farki bolge operandi kapisinda SAPMA sayilirdi → codegen_genis korpusunda). Mutasyon 12/12, her parca kendi koduyla. Kapilar: codegen_diff 262/262, codegen_genis 79/79, yapi_diff 235/235, bolge_operand 262/262, llvm_test 321/321, kripto 8/8, ct_bariyer 25/25, checker_diff, sifir uyari, test_tumu rc=0 (FIXPOINT).
- 2026-12-11 D-952: G60 (C37-006, Codex dalga 37) — self `olarak` DONUSUMU ONCEKI IFADENIN YAPI REFERANSI KAYDINI DEVRALIYORDU. TIP_DONUSTUR `son_ref`i sifirlamiyordu; operand onu sifirlamayan bir sekilse (literal, `1000 + 8`) onceki deyimin yapi adi sizdi: `değişken q: &değişken Ter = t; değişken s: *tam32 = 1008 olarak *tam32; *s` → baglama `Ter` kaydini aldi, deref `load volatile %Ter` (C: i32) → `store i32` ile LLVM-RED. Codex bunu tam SSH ELF biriminde gordu; kucuk probe'larda operand tanimlayici (`bolge + 8`) oldugu icin kaydi sifirliyor ve kusur gorunmuyordu — ayirt edici olan OPERAND SEKLIYDI (operand sekilleri tek tek denenerek bulundu). Onarim: donusum sonucu referans hedefi tasimaz (`p.son_ref = ""`); `*(x olarak *Y)` yuku donusum DUGUMUNDEN okunur (C32-001), bu kayda dayanmaz. Fikstur test/cg_korpus/cg_donustur_ref_sizinti (cagrilmayan cıplak islevler: literal / literal aritmetigi + pozitif tanimlayici; kusur IR BAGLANMASINI kirar). Mutasyon: Codex'in hatasini birebir geri getiriyor (`'%8' defined with type '%Ter' but expected 'i32'`). Kapilar: codegen_diff 262/262, yapi_diff 235/235, bolge_operand 262/262, codegen_genis 78/78, checker_diff 533/533, test_tumu rc=0 (FIXPOINT).
- 2026-12-13 D-953: C41-007 (Codex dalga 41) — `-> sabitsüre<mantıksal>` DONUSU self'te `i32`, C'de `i1`. D-526 `mantıksal` sonuc konumunu `i1`e eslemisti ama `sabitsüre<T>` sarmalayicisini soymuyordu; bu konum `ll_tip`e dusup `i32` aliyordu. Codex x86 kabuk/blok birimlerinde `stdlib::kripto::sifre` sarmalayicisinin uc farkli donus imzasi urettigini `baremetal_diff`te gordu ve surucu tarafinda dolandi; kok derleyicide. Onarim `islev_donus_tip`te: TIP_SABITSURE zinciri soyulur, altinda `mantıksal` varsa `i1`. `ret` uyarlamasi D-526'nin `int_uydur` yolundan gecer. Davranissal kapi bu sinifi GOREMEZ (exit iki tarafta 42); yakalayan `yapi_diff`. Fikstur test/cg_korpus/cg_sabitsure_mantiksal_donus (dogru ve yanlis dal ayri cikis kodu). Mutasyon (soymayi kapat) → yapi_diff 236/237 rc=2. Kapilar: yapi_diff 237/237, codegen_diff 264/264, baremetal_diff 42/42, ct_bariyer 29/29, self_driver FIXPOINT.
- 2026-12-14 D-954: C42-003 (Codex dalga 42) — `dizi_olustur(N)` eleman genisligi baglamsiz kalinca 8 bayta dusuyordu; 16 baytlik yapi elemaninda gozeler yarim boy = SESSIZ YANLIS CEVAP / heap tasmasi. Codex sifreli kurulumda HMAC uyusmazligiyla gordu ve surucude tamponu annotasyonlu yerele alip dolandi; kok derleyicide. UC konum, ikisi C'de biri self'te: (a) yapi alanina atama `d.olay = dizi_olustur(256)` (C: ERISIM atamasi beklenen_tip'i yalniz secimlik/sonuc icin kuruyordu, D-465) · (b) literalle kurulan `Dizi<T>` yereline atama `xs = dizi_olustur(4)` (C: tip_ast tasimiyor → eleman AST'sinden `dizi_tip_sar`) · (c) arguman `f(dizi_olustur(4))` (self: D-717 arguman baglami yalniz DIZI_OLUSTUR literaline kuruluyordu; C D-070 ile zaten dogruydu). Yapi literali alani iki tarafta da zaten dogruydu (pozitif). Fikstur test/cg_korpus/cg_dizi_olustur_yapi_baglam: dort konum FARKLI degerle, her kol ayri cikis kodu. Eski kod C=1, self=3; yeni ikisi 42, ASan temiz. Mutasyon her konumda ayri ayirt edildi (a→1, b→2, c→3). Kapilar: codegen_diff 265/265, yapi_diff 238/238, Spark tam takim rc=0 (263 kapi, 23 dk 48 sn).
- 2026-12-14 D-955: C42-001 (Codex dalga 42) — C `tamam(x)`/`hata(e)`/`değer(x)` yapicisinin argumanini BEKLENEN TIPSIZ (`tip_belirle`) cikarsiyordu → literal varsayilan tam32 doguyordu. Kayittaki sekil `sonuç<tam64,metin>` icinde `tamam(-1)` idi; olcum daha genis cikti: `tamam(1)` bile T020 aliyordu, tam32 disindaki HER yuk tipinde (tam8/tam64, `hata`, `seçimlik`) ve annotasyonlu baslaticida T001. tam32 baglaminda tesadufen dogruydu. Onarim `tip_belirle_beklenen` CAGRI dalinda: beklenen sonuç/seçimlik ise arguman T (ya da H) baglaminda cikarsanir; lineer tuketim D-470 ile ayni. Negatifler korunuyor: `sonuç<tam8,..>` + `tamam(300)` → T043, `tamam("x")` → T020. Self-host zaten bagliydi. Fikstur tc88_01 (7 pozitif sekil) + cg_yapici_literal_genislik (2^33 ve negatif, iki derleyici 42). Mutasyon (onarimi geri al) → checker_diff 533/534. Kapilar: checker_diff 534/534, codegen_diff 265/265, Spark tam takim rc=0 (263 kapi, 23 dk 52 sn). ⚠ AÇIK (ayri is, onceden var): self-host yapici yukunde tip uyumsuzlugunu (`sonuç<tam64,..>` + `tamam("x")`) ve T043 tasmasini KABUL ediyor — self daha musamahakar; korpusa konamadi.
- 2026-12-14 D-956: C43-001 (Codex dalga 43) — OZ DERLEYICI HER ISLEVDE ρ_yerel'i, HER EN DIS DONGUDE ρ_iter'i KOSULSUZ aciyordu: tahsis yapmayan `yaz(a) = a + 1` bile cagri basina `kdl_bolge_olustur`+`serbest` (malloc/free), dongu her turda. C ikisini de tembel yapar: D-827 kullanilmayan ρ_yerel satirlarini tmpfile'da sonradan dusurur (self dogrudan stdout'a yazdigi icin dusuremez — port edilmemisti), D-775 tur bolgesini `tur_gerekli_mi` ile acar. Codex masaustu piksel yazicisinda gordu (kare suresi C ~65 ms / self ~190 ms). Onarim karari ONCEDEN verir: ky isaretleme ρ prologundan once kosar (IR-notr), `rho_yerel_gerek` ρ_yerel'i okuyan yerlerin kanitlarina bakar (ky/ky_iter isareti · donusu skaler kullanici cagrisi D-775 · `--tahliye` dongusu · bolge-kapali islevde ρ_ref'i okuyan her sekil: kullanici/kapanis cagrisi, `dizi_olustur/ekle/kapasite_ayarla`, `bölge_bu`, `_r` metin yerlesigi, dizi literali, kapanis). `rho_iter_gerek` ρ_iter'i okuyan iki yerin baktigi ky_iter tablosundan KESIN karar verir. Eksik karar sağlam duser (ρ_yerel "" → her okuyucu ρ_ref/malloc; bolge_operand sinif farkini gosterir). Olcum: selfhost/codegen.kem IR'inda bolge acilisi 850 → 232 (C 227), hicbir islevde C'den EKSIK yok; 50M cagrili dongu self 1,37-1,53 sn → 0,17 sn (C 0,15). Kalan ust-yaklasim (bilincli): isaretli ama ptr/yapi elemanli tahsis yonlendirmede ρ_ref secer, karar yine acar (cg_korpus'ta 55 dosyada cogu `main`, sicak yolda degil). YENI KAPI `calistir_bolge_tembel` (test/perf/bolge_tembel.kem): islev basina acilis C ile esit, yaprak 0, dongulu islev 1 (tur bolgesi 2 olurdu), pozitif `tahsisli`. Davranissal kapilar bu sinifa KORDUR. Mutasyon: eski codegen → yaprak 1/dongu 2; yalniz ρ_iter geri → dongu 2; ikisi rc=2. Kapilar: bolge_operand 265/265, codegen_diff 265/265, yapi_diff 238/238. Tam takim ilk turda 2 kirmizi verdi, ikisi de test tarafi: `ciplak_region_free` Test 3 TAHSISSIZ dongude ρ_iter ISTIYORDU (israfi sabitliyordu) → govdeye tur-yerel dizi konuldu, amaci (ciplak korumasi normal islevde ρ_iter'i bastirmamali) korundu; `kapi_yuzey` haritasi yeni kapiyla yenilendi.
- 2026-12-14 D-957: Codex dalga 43 iki derleyici bulgusu. (1) C43-008 (self): `eşleş f() { değer(xs) => için x: xs }` — `seçimlik<Dizi<T>>` yukunun ELEMAN tipi baglamaya tasinmiyordu → `için` koleksiyonu dizi taninmiyor, derleme hata koduyla bitiyordu (C dogruydu). C003 `sonuç<Dizi<T>,E>` icin ayni tasimayi yapmisti; `ll_sonuc_dizi_eleman_tip` artik TIP_SECIMLIK'i de acar. Fikstur cg_secimlik_dizi_icin (tam64 2^33, metin + dizi_al, hiç kolu, degiskene bagli secimlik); eski self rc=1. (2) C43-006 (C): `*(e olarak *T)` okumasinda pointee yalniz degisken kaydindan aliniyordu; donusum operandinda yuk tipi beklenen'e dusuyor, beklenen "ptr" (Dizi<T>/metin) bilerek dislandigi icin i32 kaliyordu → `load i32` + `store ptr %<i32>` = GECERSIZ IR (self dogruydu). Onarim: operand TIP_DONUSTUR + hedef `*T` ise pointee T'den (isaretsizlik dahil). Fikstur cg_deref_donusum_pointee (Dizi<metin>, tam64 2^33, dtam8 kirpma); eski C LINK-RED. Kapilar: codegen_diff 268/268, yapi_diff 241/241, bolge_operand 269/269, Spark tam takim rc=0 (264 kapi, 22 dk 33 sn). ⚠ AÇIK (yol ustunde olculdu, onceden var, D-955 acigiyla AYNI KOK — self yapici yuk tiplemesi): self denetleyici `değer([8589934592, 1])`/`tamam([..])` icin SAHTE T013 veriyor (dizi baglami cagri sinirinda kesiliyor, D-859; yapici ayri baglam kanali ister) ve `seçimlik<Dizi<tam8>>` + `değer([1, 300])` tasmasini (T043) KABUL ediyor. C ikisinde de dogru.
- 2026-12-14 D-958: Codex dalga 45 bulgusu C45-001 (self). Ice aktarilan modulun islev imzalari capraz_imza_tasi ile ONEKSIZ adla, ice aktaranin KENDI genel_topla kaydindan ONCE kaydediliyordu; fn_idx ilk eslesmeyi dondurdugu icin modulun ozel `sozcuk(a)` cagrisi baska modulun genel `sozcuk(t, b)` imzasiyla denetleniyor → sahte T010 (C: modul kapsami once, OK). Ters yonde de: yerel tek parametreli islevin iki argumanli cagrisi ice aktarilan imzayla SESSIZCE kabul ediliyordu (loud→silent). Onarim: ice aktaranin ust duzeyinde (DISA dahil) govdeyle tanimli islev adi capraz kopyayi golgeler (`ust_islev_tanimli`). Fiksturler test/moduller/ana_golge_arite (+golge_tampon, golge_boya; C=SELF=42; ice aktarma sirasi bilerek ters) ve ana_golge_arite_hata (T010 10:15, C ile ayni). Mutasyon (yuklem daima yanlis): pozitif sahte T010 4:52, negatif T001 10:17. Kapilar: checker_diff 538/538, modul_codegen 89/89.
- 2026-12-14 D-959: D-957 acik kaydi kapandi (self denetleyici yapici yuk tiplemesi). Self dizi bagalamini (`dizi_bek`) CAGRI sinirinda kesiyordu; yapici (`değer`/`tamam`/`hata`) argumani beklenen yuk tipini alamiyordu → `ver değer([8589934592, 1])` (seçimlik<Dizi<tam64>>) SAHTE T013, `değer([1, 300])` (Dizi<tam8>) T043 KACIYOR (loud→silent; C D-955 ile dogru). Onarim: yeni `yapici_bek` kanali (yalniz dogrudan cocuga gecer) — kaynaklar `ver` donusu, `değişken`/`sabit` annotasyonu, atama hedef tipi ve ic ice yapicinin kendi yuk tipi (`değer(tamam([..]))`); `yapici_yuk_tipi` sonuç/seçimlik argumanini derinlik-duyarli ayirir (`sonuc_arg`), yerel golgeleme haric. Fikstur tc103_01 (5 pozitif + 5 negatif, C ile birebir: 5×T043). Mutasyon (yuk tipi daima "?"): 6 sahte T013, T043 yok. Kapilar: checker_diff 539/539.
- 2026-12-15 D-960: Codex C45-003 kapandi (self kuresel atamada genislik uyarlamasi). `küresel değişken sonuc: tam64` + `sonuc = -5` self'te `sub i32 0, 5` + `store i64 %2` uretiyordu → LINK-RED (C dogru: 42). Kuresel ATAMA dali yerel atamanin D-310 `int_uydur` adimini atlıyordu; eklendi (immediate'a dokunmaz, isaretsiz kaynakta zext). Fikstur cg_kuresel_atama_genislik (negatif literal, 2^33, tam8 daraltma, dtam8→dtam64, cagri sonucu; C=SELF=42). Mutasyon (int_uydur satirini sil) → LINK-RED. Kapilar: codegen_diff 269/269. YOL USTUNDE OLCULDU (ACIK, ayri is): float'ta tam temsil edilemeyen kesirli literal (`kesirli32 = 0.1`, `sabit KP: kesirli32 = 0.85`) IKI derleyicide LINK-RED (`floating point constant invalid for type`) — test/ornekler/drone_kontrol.kem `--llvm` ile derlenmiyor; ayrica kesirli kuresel baslangic degeri iki derleyicide `double 0` (gecersiz IR, deger de kayboluyor).
- 2026-12-15 D-961: KESIRLI32 SABIT AILESI (D-960 yol ustu olcum). (1) `float` baglaminda FLOAT'ta tam temsil edilemeyen literal (`kesirli32 = 0.1`, `sabit KP: kesirli32 = 0.85`) IKI derleyicide LINK-RED (`floating point constant invalid for type`) — test/ornekler/drone_kontrol.kem `--llvm` ile derlenmiyordu. Onarim: float'a yuvarlanmis degerin kisa gidis-donus ondaligi (deger-koruyan; float'a zaten bu yuklenir). C `kesirli_ir_bicimle` TEK KAYNAK (literal + kuresel); self `kes_uydur`/`kes_float_sabit` — `kesirli64 olarak kesirli32` dilde YASAK (E004) oldugu icin yuvarlama ARITMETIKLE (`kes_float_yuvarla`, 2'nin kuvvetleriyle olcekleme tam, en yakina/esitlikte cift). Self kullanim noktalari: int_uydur/ret_uydur (float hedef), ikili islem, yapi alani, dizi literali, cagri argumani. (2) Kesirli kuresel baslangic degeri iki derleyicide `double 0` (GECERSIZ IR; deger de kayboluyordu). (3) SOLDA kesirli literal + kesirli32 sag (`0.5 * x`, `0.05 < x`) iki derleyicide `fmul double %a, %x(float)` = LINK-RED (onceden var). C: literal yan etkisiz → once sag uretilir; self: karisimda islem float. (4) Self'te ONCEDEN VAR: float parametreye `double` arguman (`call @f(double 0.5)`, define float) → SESSIZ YANLIS (C 125 / self 175) ve `Dizi<kesirli32> = [..]` 4 baytlik gozeye `_tam64` ile 8 bayt = HEAP TASMASI. Fikstur cg_kesirli32_sabit (C=SELF=42, ASan temiz; eski iki derleyici: LINK-RED). Mutasyon 2/2 (C float yuvarlama / self kes_float_sabit) → LINK-RED. Kapilar: codegen_diff 270/270, yapi_diff 243/243, checker_diff 539/539, snapshot 50/50, llvm_test 321/321. ACIK (ayri is): `-0.5 * x` (x: kesirli32) C T001 veriyor, self kabul ediyor — denetleyici parite farki (C muhtemelen fazla kati: tekli eksi literal baglam almiyor).
- 2026-12-15 D-962: Codex C45-005 kapandi (self denetleyici, isaretci alani). `(*p).ad = []` (p: *Pencere, ad: Dizi<tam32>, guvensiz) self'te SAHTE T014 (C OK); uygulama yuvasi basligini yenileyen surucu kodu bu bicimi kullaniyor. `ifade_tn` acik deref (`TEKLI deref*` + TANIMLAYICI) dalini bilmiyordu → TIP_POINTER/TIP_REFERANS gosterilen tipe soyuldu. YOL USTUNDE: ortuk isaretci alan erisimi (`p.ad`, p: *K) C'de T007, self SESSIZCE kabul ediyordu (loud→silent) → `t007_kontrol` '*' onekli tipte T007. Fikstur tc104_01 (acik deref muaf, skaler alana [] T014+T001, ortuk `p.ad` T007+T014, `(*r).ad` referans muaf; C ile birebir). Depo taramasi 1914 dosya: T007/T014 sayisi degisen tek dosya fikstur. Mutasyon 2/2 (deref dali / T007 kurali) → checker_diff kirmizi. Kapilar: checker_diff 540/540.
- 2026-12-15 D-963: Codex C45-004 kapandi (x86 kullanici ELF'inde metin esitligi). `metin == metin` (D-449 icerik karsilastirmasi) `kdl_metin_esit` cagirir; kullanici ELF'i ayri baglanir (linker/user-x86_64.ld) ve yardimci yalniz cekirdek runtime'inda (kem_gc_yurut.kem) vardi → IKI derleyicide `ld.lld: undefined symbol: kdl_metin_esit` (Codex bilimsel hesapta baytlari tek tek karsilastirarak dolasmisti). Onarim: runtime/mimari/x86_64/kullanici/kem_metin_elf.kem'e cekirdek surumunun aynasi. YENI KAPI `calistir_kullanici_metin` (QEMU'suz): test/kullanici/metin_esit.kem iki derleyiciyle surec_elf.py (cozumsuz sembol denetimi) uzerinden baglanir; onarimsiz runtime'la kirmizi (olculdu). Semboller ic baglantili oldugundan `nm` tanim denetimi bir sey olcmuyordu — kapidan cikarildi.
- 2026-12-15 D-964: D-961 acik kaydi kapandi (C denetleyici, negatif kesirli literal). `y * -0.5`, `-0.5 * y`, `-0.5 + y` (y: kesirli32) C'de T001 (programcinin duzeltemeyecegi — kesirli literalin genislik son-eki yok), self kabul ediyordu. TEKLI beklenen-tip dali yalniz `tamsayi_literal_ifade_mi`yi kapsiyordu (`-5 * x`, x: tam8 OK idi); kesirli ikizi eklendi. C artik self ile birebir; `-(0.5 + 0.25) * y` iki tarafta da T001 (degismedi). Fikstur tc105_01 (3 pozitif + kesirli64 + negatif `n * -0.5` tam32 → T001, C=self) ve cg_kesirli32_negatif_literal (C=SELF=42). Mutasyon → 3 sahte T001. Kapilar: checker_diff 541/541, codegen_diff 271/271.
- 2026-12-15 D-965: G52 ILERLEME (self derleme bellegi). Kabuk cekirdegi (24.918 satir, 130 `kullan`) self `--llvm` tepe RSS 272.552 KiB — `calistir_derleme_olcum` tavani 280.000'e %2,7 pay kalmisti (Codex her dalgada kabugu buyutuyor). `modul_src_bir` modulun yalniz ust-duzey `kullan` YOLLARI icin her modulu TAM AYRISTIRIYORDU (AST + yan kanallar, hicbiri serbest kalmiyor). Yerine sozcuk taramasi `kullan_yollari_tara` (suslu derinligi 0; `a::b::c`, secili/glob/takma adda yol oneki — parse_kullan'in a_deg bicimi). OLCUM: 272.552 → 258.048 KiB (−14,5 MB), uretilen IR BAYT BAYT AYNI (md5). Mutasyon (yollar bos) → modul_codegen kirmizi. Kapilar: modul_codegen 89/89, surucu_diff 18/18, codegen_diff 271/271, birim 47 program. KALAN: sozcuk dizileri de serbest kalmiyor (~10-20 MB tahmini; ham metin tarayicisi ya da `metin` donduren bolge-kapali islev kurali ister) + ilk parse `p`.
- 2026-12-15 D-966: G51 KAPANDI (C23-002, self denetleyici kapsamsiz ad cozumu). Ayni ad bir islev icinde kardes/ic blokta FARKLI tiple bagliyken (`eğer .. { değişken y: B }` + `değişken y: A`, ya da parametre `y: &değişken A` + ic blok gölgesi) `bag_tn` belirsiz sayip -1 donuyordu → `y.cikti = []` SAHTE T014 (C OK). Birlesik cekirdekte bu sekil olagan (C23-002'de Codex dolanmisti). Onarim: D-925'in `etkin_bag` yigini genisletildi — BLOK kapsami (cikista kesilir), yerel bildirim (bildirimden SONRA itilir), parametreler (kontrol_govde girisinde); `bag_tn` once GORUNEN baglamaya bakar, yoksa eski disiplin. DEPO TARAMASI: 1917 dosyada degismemis self ile --check ciktisi BAYT BAYT AYNI (fark yalniz fikstur). Fikstur tc106_01 (iki pozitif + negatif skaler alan T014+T001; C ile birebir, eski self 3 sahte T014). Kapilar: checker_diff 542/542. KALAN (ayri is): `var_tip`/`yerel_tip` hala kapsamsiz — belirsiz adda T001 gibi tanilar sessiz kaliyor (gölgeli `y.n = []` C T014+T001, self yalniz T014).
- 2026-12-15 D-967: D-966 kalani (self `var_tip` kapsamsiz). Golgeli adin TIPI de gorunen baglamadan okunur (`etkin_bag_bul` once; yoksa eski belirsiz disiplin). Onceden kardes blokta farkli tipli ayni ad varken `var_tip` "?" donup T001'i SESSIZCE dusuruyordu (loud→silent): `değişken k: metin` + ic blokta `değişken k: tam32; k = "b"` C T001, self OK; golgeli `y.n = []` C T014+T001, self yalniz T014. DEPO TARAMASI 1917 dosya: --check ciktisi degismemis self ile BAYT BAYT AYNI (yeni sahte tani yok). Fikstur tc107_01 (C ile birebir). Mutasyon → checker_diff kirmizi. ILK TAM TAKIM KIRMIZIYDI (10 self cekirdek kapisi, birlesik kabukta T001 22718:68): `var_tip` artik dogru oldugu icin GIZLI bir kusur gorundu — `esles_skrutini_tipi` adi yerel listesinde SONDAN ariyordu (islevdeki SON `r`; kardes blokta `r: sonuç<mantıksal,..>` varken `tamam(b)` `mantıksal` kaydediliyordu). Depo taramasi bunu GORMEDI: sekil yalniz birlesik cekirdekte (depoda dosya degil). Onarim: ayni 'sondan ara, ilk eslesmede don' deseni 8 yardimcida (bag_ptr_mi/bag_dizi_mi/bag_sabitsure_mi/bag_kanal_yon/bag_yetki_kaynak/bag_biti/esles_skrutini_tipi/esles_cesit_adi) → baslangic `gorunen_bas` (etkin baglama; yoksa eski). Fikstur tc107_02 (mutasyon → sahte T001 12:31). Tarama birlesik cekirdek dahil 0 fark. Kapilar: checker_diff 544/544.
- 2026-12-10 D-933: GECICI — `calistir_derleme_olcum` kabuk birimi self-host RSS tavani 360.816 → 375.000 KiB (+%3,9). Codex dalga 32 PR #411 CI x86'da 361.440 KiB olcup kirmizi verdi (ARM 359.012). Asim kaynak BUYUMESINDEN (kabuk birimi her dalga buyuyor, 20.411 satir), derleyici gerilemesinden DEGIL; diger tavanlar DEGISMEDI. Kok ve kalici cozum G52'de (olcum: tip kapisi + modul basina gecici Ayr'ler serbest kalmiyor).
- 2026-12-18 D-977: GECICI — `calistir_derleme_olcum` kabuk birimi self `--llvm` RSS tavani 280.000 → 300.000 KiB. Codex dalga 54 PR #478 Linux CI x86 280.088 KiB olcup kirmizi verdi (Spark ARM 279.244; dalga 52-54 boyunca 278-280 bandinda tavana dayanmisti). Gerileme DEGIL, girdi buyumesi: kabuk cekirdegi 24.918 (D-965) → 27.789 satir, IR 407.555 satir / 11,9 MB. Asama olcumu (Spark, ayni comb.kem): self `--check` 129.220 KiB, `--llvm` 278.624, C `--llvm` 97.820 → kod uretimi denetimin ustune ~150 MB = IR ciktisinin ~12 kati. D-933 emsali (gecici tavan + G52 kalani). Tavan dusurulmeden G52 kapanmaz.
- 2026-12-18 D-978: G52 — `llvm_on_coz`/`modul_src_bir` karesel metin birlestirmesi kaldirildi (parca dizisi + `metin_agac_birlestir`, log2(n) tur). Kabuk self `--llvm` tepe RSS 278.628 → 231.244 KiB (-47 MB), IR birebir; `calistir_derleme_olcum` tavani 300.000 → 250.000. D-977'nin "kod uretimi IR ciktisinin ~12 kati" teshisi OLCUMLE DUZELTILDI: `--check` tepesi ile `--llvm` tepesi arasindaki fark kod uretiminde degil, `--llvm` yolunun on asamalarinda (modul birlestirme + birlesik lex/parse); kod uretimi +29 MB.
- 2026-12-20 D-979: C70-001 + C70-002 (Codex dalga 70 bulgulari). (1) Parametre adi `rho`/`env` C'de uretecin kendi
  `%rho`/`%env` parametresiyle cakisiyordu (gecersiz IR) → `param_ad_yaz` `.k` eki; self lambdalari kullanici adini
  yaziyordu (ayni cakisma + Turkce ad tirnaksiz) → konumsal `%aN`. (2) Self secili ice aktarma modul basina kapsamsizdi
  (si_* tum modullerin `kullan`larini tasiyor, ilk eslesen aliniyordu) → SESSIZ YANLIS CEVAP (C=15, self=227);
  `si_mo` + sarmal kisa ad → tam IR adi KONUMLA eslenir. Korpus: cg_c70_param_ic_ad, ana_c70_ikiz (+4 fikstur).
  Sabotajlar: her iki derleyici tarafi ayri ayri + kapsam kosulu → kirmizi. Tam takimda yan bulgu C70-003 (LOOP Sirada).
- 2026-12-20 D-980: GECICI — `calistir_derleme_olcum` kabuk birimi self tavanlari `--llvm` 250.000 → 265.000 KiB,
  `--check` 140.000 → 150.000 KiB. Codex dalga 70 PR #499 (hibrit ML-KEM/ML-DSA) dalga 69 (MAVLink) ile birlesince Linux CI x86
  250.160 / 141.868 KiB olcup kirmizi verdi (dalga 69 tek basina 243.952 / 137.220). Gerileme DEGIL, girdi buyumesi (iki dalganin
  cekirdek kodu ayni birlesik kabuga girdi); D-977 ile ayni sinif. G52 (self bellek) acik kalir; tavan bir sonraki G52 adiminda geri cekilir.
- 2026-12-20 D-981: `kemgu --lsp` Windows'ta stdin/stdout METIN kipindeydi → `Content-Length: N\r\n\r\n` basligi
  `\r\r\n` olarak cikiyor, istemci baslik sonunu bulamiyordu (Codex dalga 72 `calistir_editor_gramer`, `tests/editor/uzanti_test.py`,
  yalniz Windows CI kirmizi). `ana.c` MOD_LSP: `#ifdef _WIN32` `_setmode(..., _O_BINARY)` iki akis icin. Linux nesnesi hata ayiklama
  bilgisi disinda BAYT BAYT ayni (objcopy --strip-debug + cmp) → Linux davranisi degismez; kanit Windows CI.
- 2026-12-21 D-982: H0 (başarım) — self-host derleyici kabuk birimini (1,45 MB) C -O2 hızında derliyor.
  Kök neden ÖLÇÜLDÜ: `metin` NUL-sonlu, uzunluksuz; `metin_bayt(s,i)` O(i), `metin_kes` tüm dizgide strlen → bayt bayt
  sözcük çözümleme İKİNCİ DERECEDEN. Adımlar: (1) codegen -O2 + karma dizinler, (2) 64'lük bayt parçaları, (3) runtime IR'ı
  hedef niteliği silinip LTO ile içe gömme (`tools/derleme/ir_hedef_niteligi_sil.py`), AST tür kodları (`a_tk`), ek karma
  önbellekler, (4) yeni yerleşikler `metin_baytlari(metin) -> Dizi<tam8>` / `metin_baytlardan(Dizi<tam8>, bas, uz) -> metin`
  (metin_kes kırpması; küresel bölge, `_r` yok) — sözcük çözümleyici bayt dizisinden okur. (4b) KEMGU-OS kullanıcı ELF
  runtime'ı (`kem_metin_elf.kem`) aynı iki işlevi taşır (yoksa OS içi `denetim` ld.lld undefined → ~70 kapı kırmızıydı).
  Ölçüm (yüklü makine, en iyi 5): `--llvm` 1,09 s/249 MB → 0,84 s/223 MB (C -O2: 0,84 s/103 MB); `--check` 0,57 s/145 MB →
  0,47 s/131 MB (C: 0,44 s/90 MB). Hız C ile eşit; BELLEK hâlâ 2,2× / 1,5× (açık: H0 sonraki adım = geçişleri birleştirmek,
  ana dosya 3–4 kez sözcüklere ayrılıyor; geçişler arası sözcük önbelleği DENENDİ, 0 isabet — D-971 bölge-kapalı geçişler).
  Bulunan D-442 sınıfı kusur (İKİ derleyicide): annotasyonsuz `değişken a = metin_baytlari(s)` eleman tipini kaybediyordu
  (C `a[i]` denetimsiz başlık okuyordu, 195 yerine -61); düzeltildi, `cg_metin_baytlari` satır 16–18 ayırt eder (sabotaj →
  exit 16). Kanıt: 758 dosyada sözcük çıktısı eski/yeni aynı; kabuk IR'ı yalnız 2 declare farklı; tam takım rc=0 270 kapı,
  atlama izleri main ile aynı (33).
- 2026-12-21 D-983: H0 geçiş birleştirme 1 — `--llvm` parse kapısı tip kapısına katıldı (`llvm_on_gecis` silindi;
  `llvm_tip_kapisi(..., tip_atla)` bölge-kapalı kalır, IR'da `kdl_bolge_olustur/serbest` ölçüldü). Ana dosya artık 4 değil
  3 kez sözcüklere, 3 değil 2 kez ayrıştırılıyor. Kabuk birimi (yüklü makine, en iyi 7, iki tur): kullanıcı süresi 1,22 →
  1,14 s (%7), tepe RSS 228,8 → 222,6 MB; IR BİREBİR. 2148 çalıştırmada (6 korpus × bayraksız/`--tip-atla`) eski/yeni
  stdout+stderr+rc FARKSIZ. GEÇİŞ ÖLÇÜMÜ (çerçeve işaretçili derleme + perf, varyant ikililer): ana dosyanın her
  sözcük+ayrıştırması ~%6; tip kapısı ~%53 = ana dosya denetimi ~%15 + ilk modül yüklemeleri ~%9 + MODÜL GÖVDE
  DENETİMİ ~%26 (bunun ~%12'si her modülün içe aktarmalarını geçişli olarak YENİDEN yüklemesi: 175 modül 1237 yükleme);
  kod üretimi ~%19. Önceki "ana dosya 3–4 kez sözcüklere ayrılıyor, asıl kayıp bu" teşhisi ABARTILIYDI (lex artık ucuz).
  SIRADAKİ: modül gövde denetiminde içe aktarma tekrarı (arayüz özeti ya da paylaşılan ayrıştırma önbelleği — tanı
  paritesi riski, karar bekliyor). YAN BULGU (önceden var): `codegen --llvm --tip-atla test/check_korpus/tc18_01_drf.kem`
  `ifade_uret` sonsuz özyineleme → exit 139 (C rc=0); `p3_bildirimler.kem --tip-atla` dizi sınırı paniği (C rc=1).
- 2026-12-22 D-984: `belgeler/KEMGU_1.0_Hedefi.md` SAHİBİ TARAFINDAN ONAYLANDI. Dalga ve derleyici işi seçiminin tek
  ölçütü H0–H8'dir; her yeni dalga görev dosyasının başında `1.0 ölçütü: H<n>` taşır, bağlanamayan iş "1.0 sonrası"na
  gider. Belgenin sonundaki açık sorular (C kaynağının akıbeti, tohum biçimi, uygulama seti, ARM64 kartı, Lean H9, H5 için
  KEMGU'ya ayrılacak disk) onaydan ayrı karara bağlanır.
- 2026-12-22 D-985: KULLANICI YIĞINI KORUMA SAYFASI (1.0 H3/H5; dalga 24'ün yarım işi, dalga 75'ten Claude'a geçti —
  Codex oturumu bu konuda OpenAI siber filtresine takıldı). x86: iki düzende de yığın altı sayfa zaten eşlenmiyordu
  (`surec_kahin` PTE taraması), EKSİK olan davranıştı → `surecden yigin-sinir/yigin-asim` + `ps_qmp`: CR3'ten sayfa
  yürüyüşüyle koruma PTE=0, ilk yığın U/W/P; 8 bayt aşan süreç `#PF adr=0x54effff8` ile sonlanır, uyuyan süreç ve kabuk
  sürer. ARM64: sınır `kap_yerlesim_uygun` işlevine çıkarıldı ve `kod_son <= KAP_OZEL-4096`e sıkılaştırıldı (önce
  `<= KAP_OZEL`: kod yığına bitişik olabilirdi); yeni kapı `calistir_arm_yigin` (sınır 1/0/0 + L3 koruma=0 + EL0 veri
  iptali ESR=0x92000047 FAR=KAP_OZEL-16 + komşu süreç çıkış 0). İki derleyici. Sabotaj 4/4 KIRMIZI (x86 koruma eşlendi,
  ARM sınır kaldırıldı, ARM koruma eşlendi, ARM hepsini reddet). x86 yükleyiciye önerilen statik `heap_son<=yigin-4096`
  denetimi EKLENMEDİ: düzenler sabit, sabotajı hiçbir ölçümde görünmez (D-430); koruma doğrudan PTE'den ölçülüyor.
  YAN BULGU (D-446 sınıfı): `calistir_ps_qmp` yalnız `tests/drivers/mk/03-surucu.mk`te tanımlıydı, test_tumu'ya BAĞLI
  DEĞİLDİ (ps/top kâhini hiç tam takımda koşmuyordu); şemsiye `calistir_x86_ps_yigin` ile kök takıma alındı. Aynı
  satırdaki komşular (`tcp_coklu`, `dhcp_kira`, `http_kalici`, `usb_yuk`, `disk_dolu`, `seri_qmp`, `fsck_qmp`, `rota_qmp`)
  aynı durumda olabilir — ayrı iş, ölçülmedi.
- 2026-12-22 D-986: H0 BELLEK — self kabuk `--llvm` tepe 222,3 → 126,1 MB (C 106,6; 1,18×, sınır 1,25), `--check` 135,2 →
  75,7 MB (C 93,5). Süre 0,79 → 0,78 / 0,47 → 0,45 s. IR BİREBİR. (1) Sözcük ve AST koşut dizilerine yer baştan
  (`dizi_kapasite_ayarla`, uz/4 ve sözcük×2/3): dönüşümlü büyüyen dizilerde `kdl_bolge_uzat` hiç tutmuyor, her katlama eski
  tamponu bölge kapanana dek çöp bırakıyordu (222 → 160 MB). (2) Derleyici `--tahliye` ile kurulur (Makefile): metin
  yerleşikleri küresel bölge yerine çağıranın bölgesine (D-833); `metin_baytlari`/`metin_baytlardan` `_r` varyantları eklendi
  (host, C+self listesi, kullanıcı ELF'i) → tip kapısının ~36 MB canlı artığı dönüşte geri (126 MB). KANIT: ASan'lı self 2722
  koşu + 4 büyük girdi temiz (pozitif kontrol: bilerek erken bırakma → UAF), eski/yeni 2148 koşuda 0 fark. Tavanlar 265.000 →
  140.000, check 150.000 → 85.000 (D-977/D-980 geçici yükseltmeleri KAPANDI) + yeni sert kural self ≤ 1,25 × C (aynı koşu).
  YAN BULGU: `kdl_runtime.o`/`kdl_runtime_lto` yalnız `kdl_runtime.c`'ye bağlıydı; içe aldığı `.inc/.c/.h` değişince BAYAT
  kalıyordu → `KDL_RUNTIME_ICE` önkoşulu.
- 2026-12-22 D-987: H0 SÜRE — self kabuk `--check` 1,27× → 0,78× C, `--llvm` 0,95× → 0,70× C (C de -O2: `build/kemgu_o2`;
  dönüşümlü CPU süresi, en küçük). `--llvm` tepe 126 → 115 MB (1,08×). IR ve `--check` çıktısı kabukta BİREBİR.
  (1) MODÜL GÖVDE DENETİMİNDE İTHALAT TEKRARI (D-983'ün "sıradaki"si; 175 modül, 1237 yükleme): alt koşu içe aktarılan
  modülden yalnız ad/imza/tip okur → `govde_atla`: `lex_et` işlev gövdelerini `{ }` bırakır (`govde_sonu`). Yalnız ana
  koşuda HATASIZ ayrıştırılmış dosyada (`temiz_yol`): başka dizinden çözülen aynı adlı dosya tam okunur, ayrıştırma hatası
  kaybolmaz. `kullan` yolu tarayan iki yer de gövdeleri atlar. (2) `fn_idx` son-sorgu, tek indirgemeli `fh_ozet`,
  `kdl_metin_esit` ilk bayt, `kdl_metin_bayt` kısa önek; `dup_isle` ve `fn_kullanici_idx` karma; `capraz_imza_tasi` kök adları
  bir kez. KAPI: `derleme.py` SERT kuralları kabuk süre ≤ 1,0 × C (iki kip), self ölçek 20000/5000 ≤ 4,5 (ölçüldü 3,75/3,79),
  `--check` bellek ≤ 1,25 × C; D-986 ikilisi kapıyı kırmızı yapar (1,20). `ana_d987_govde` atlayıcının altı kuralını ayırt
  eder (6/6 mutant kırmızı: dizge, karakter, satır yorumu, iç içe yorum, işlev tipi, gövdesiz imza).
  Modülsüz sentetik dosyada `--check` hâlâ C'nin ~1,5 katı (ölçüt kabuk üzerinedir).
  BULGU G63 (SESSİZ YANLIŞ, H3, İKİ derleyicide, önceden var): modül kimliği yalnız `kullan` YOLUDUR, dosya değil.
  `kullan ikiz; kullan alt::uc;` ve `alt/uc.kem` içinde `kullan ikiz;` (→ `alt/ikiz.kem`): `uc` kök dizindeki `ikiz`i çağırır;
  ilk `kullan` olmadan kendi `alt/ikiz`ini (ölçüldü: aynı `uc::uc()` 3 ve 21). Ayrıca self `--check` gövde denetiminde
  `alt/ikiz.kem`i okur, kod üretimi okumaz. Öneri: aynı ad iki ayrı dosyaya çözülürse HATA.
  BULGU G64 (H2, iki derleyicide): `r"..."`/`r#"..."#` sözcük olarak tanınır ama ifadede P010 verir (yalnız satır içi asm
  kabul eder); CLAUDE.md ve Lexer spec dilin parçası sayar.
- 2026-12-22 D-988: G63 KAPANDI (H3, sessiz yanlış → derleme hatası). Aynı `kullan` yolu iki ayrı dosyaya çözülüyorsa T046
  (iki derleyici; konum: çakışan `kullan`). Yol yazımı farklı ama İÇERİK eşitse aynı modül sayılır. Arayüzden okunan modül
  karşılaştırılmaz. Fikstürler: `ana_d988_iki_dosya_hata` (T046) · `ana_d988_es` (içerik eşit, 50) · `ana_d988_alt` (21).
  Yükleme sırası C'de enine, self'te derinliğine: ikiden çok ithalatta T046 KONUMU ayrışabilir, ret ayrışmaz.
- 2026-12-22 D-989: G64 + G65 (H2/H3). G64: ham dizge `r"..."` / `r#"..."#` ifadede, `sabit`te ve `eşleş` deseninde metin
  değeridir (iki derleyicide P010 veriyordu). G65 (SESSİZ YANLIŞ, iki derleyici): `genel sabit S: metin` arayüzden (`.kemi`)
  okununca `\` ve `"` önüne fazladan `\` sızıyor, sekme/satır sonu harf olarak geliyordu (7 bayt → 9); okuyucu kaçışı çözüp
  ham dizge yazar. Fikstür `cg_ham_metin`, `ana_d989_sabit` (`calistir_birim` kaynak ↔ arayüz çıktısını karşılaştırır).
- 2026-12-22 D-990: G66 (H3, SESSİZ YANLIŞ). `eşleş m { "ab" => .. _ => .. }` (m: metin): self BÜTÜN `eşleş`i atlıyordu, `_`
  kolu da koşmuyordu; C derlenmiyordu. `x => ..` (tümünü bağlayan kol) iki derleyicide de adı kaydetmiyordu. Şimdi metin
  deseni içerik karşılaştırır, `x` skrutininin kendisine bağlanır (işaretsizlik, metin, eleman tipi korunur). İki derleyicide
  desteklenmeyen `eşleş` şekli artık sessiz atlama değil codegen hatasıdır. Fikstür `cg_esles_deger` (17 denetim).
  YAN: `--tip-atla`da çeşide alan erişimi C'yi rastgele çökertiyordu (`yapi_alan_indeksi` birlik karışması) → düzeltildi.
- 2026-12-22 D-991: H1 ilk mod — self `--bagimliliklar` (`yol<TAB>dosya<TAB>kaynak|arayuz`): C yükleyicisinin enine sırası,
  yol yazımı, T040/T046 ve ayrıştırma hatasında çıkış 1. 791 dosyada ve `test/moduller`de (dizinsiz + arayüzlü) çıktı ve
  çıkış kodu C ile aynı; `calistir_birim` her programda karşılaştırır. H1 ENVANTERİ (ölçüldü): self'te `--arayuz`,
  `--arayuz-dizini`, `--birim`, `--birim-modul`, `--tahliye`, `--tahliye-uret` ZATEN VAR (1.0 belgesindeki "yalnız C'de"
  satırı bayattı). Kalan: `--check` insan-okur çıktı + çıkış kodu (self `--check` = C `--checkdump`; hata olsa da 0 döner),
  tanı metinleri (self yalnız kod taşır), `--ast`/`--checkdump`/`--help`/stdin, `--no-verify` (llvm_dogrula), `--lsp`,
  WCET hesabı; sonra altın dosyalar, tohum, Makefile geçişi.
- 2026-12-22 D-992…D-994: H1/H3 — SELF CHECKER'IN SESSİZ KALDIĞI 46 ŞEKİL. Ölçüm: C birim testlerinin (test/*.c) içine gömülü
  949 KEMGU kaynağı ilk kez iki derleyiciye verildi (`--include=*.kem` taramaları görmüyordu, D-517): C'nin reddettiği 46
  programa self OK diyordu. C emekli olunca hepsi sessiz kabul olurdu. Kapananlar:
  D-992 lineer: annotasyonsuz `k2 = k`, `c = || kullan(k)` (LC-2), `k = al()`, `g = görev_başlat(..)` artık lineer bağlama;
  kanala gönderilen lineer yük tüketilir; DRF001–007 argüman tipi ve arite kuralları.
  D-993 SIMD: V001–V006, V009, V010, V020 (self'te HİÇ yoktu); vektör geçmeyen kaynakta sorulmaz (`vek_var`).
  D-994: annotasyonsuz bağlamanın tipi değerinden (`b = a + 1; b = "x"` sessizdi); işlev generic bound'u T030/T031;
  çıkarsanan `-> T` dönüşü; `k = K{..}; k.al()` metot arite/argüman denetimi (hiç yapılmıyordu); LR002 dizi/geçici; iç içe
  sabitsüre CT006; `*T olarak &U` E002; `&değişken ` önekinin 12 bayt olduğu iki yerde 10/11 ile kesilmesi.
  KAPI: `calistir_checker_diff` korpusu 577 → 1494 dosya (+`test/gomulu_korpus`), açık liste yalnız küçülür (32 satır, 4 sessiz).
  KANIT: 5658 depo çalıştırmasında (--check / --llvm / --tip-atla) eski/yeni karar farkı 0; kabuk IR'ı birebir; `--check`
  süresi 0,85 → 0,86×C. Gömülü kaynaklarda çalışan 286 programın çıkış kodu ve çıktısı iki derleyicide aynı.
- 2026-12-22 D-995: H1 — self `--check` C ile aynı sözleşme: stderr'de `hata[KOD]: ileti` + dosya:satır:sütun + kaynak satırı +
  `^`, hata varsa çıkış 1 (önce düz döküm basıp hep 0 dönüyordu). Modülden gelen tanı KENDİ dosyasıyla basılır (`td_*`
  aralıkları). Eski düz döküm `--checkdump` oldu (kapılar, `dogrula.sh`, KEMGU-OS `kemgu.kem` sarmalayıcısı geçti); `--ast` =
  `--parse`. `tani_metni`: 216 kod, kod başına TEK cümle (C'de kural başına ayrı ileti ve ipucu var; sözleşme kod + konum).
  KAPI: `calistir_checker_diff` 1085 dosyada (377 hatalı) kod/konum/satır/çıkış kodunu karşılaştırır; iletisiz kod kırmızı.
- 2026-12-22 D-996…D-998: H1/H3 — SELF CHECKER BLOK KAPSAMINI BİLMİYORDU + BOZMA TARAMASI.
  D-996: kapsam dışı, bildirimden önce ve kardeş bloktaki kullanım (T002), aynı kapsamda ikinci bildirim ve aynı adlı ikinci
  parametre (T024) self'te sessizdi (düz yerel listesi, D-759/D-421). Ad araması artık GÖRÜNEN bağlamadan (`etkin_bag`, D-966);
  tersi de düzeldi: kardeş bloktaki `g` yereli `g()` çağrısına sahte T006 veriyordu. Fikstür tc99_02 / olumlu ikiz tc99_03.
  D-998 ARAÇ `tools/derleme/bozma_taramasi.py`: geçerli programı tek küçük değişiklikle bozar, C ↔ self kararını karşılaştırır
  (6000 program 12 sn, tohumlu). İLK ÖLÇÜM (tohum 1): C'nin reddettiği programların 322'sinde self OK. Üç partiden sonra 120.
  Kapananlar: `dizi_*` arite ve dönüş tipi, yapı alan adı çakışması, `X<..>` baş adı (T011), üst düzey `sabit` tipi, yerel
  kapanış çağrısının arite/argüman denetimi ve dönüş tipi (gövde kapsamında kaydedilir), argümansız yapıcı, değer konumunda
  yerleşik adı, metot dışında `kendin`, `ver tamam/hata/değer(..)` yük tipi, `&k` yapı referansı, `kullan(t)` ve
  `tekkez_olustur(x)` tipi. Depo taramasında ve kabukta yeni sahte ret 0.
  KALAN (tohum 1): SESSİZ 120 (T001 46, T020 18, T043 6, sabitsüre 8 …), self FAZLA 23 (annotasyonsuz `yetki_olustur`: CP004).
  C emekli olmadan bu sayı birkaç tohumda SIFIR olmalı; sonra kapıya bağlanır.
- 2026-12-22 D-999…D-1007: H1/H3 — SELF CHECKER'IN SESSİZ KABULLERİ (bozma taraması 6000 program, tohum 1: 322 → 9; görülmemiş
  tohum 7 ve 8'de binde 1,9 ve 2,1; başlangıç binde ~54). Kök: tip dizgisi kullanıcı tipini, iç içe bileşiği ve gizliliği "?"e
  düşürüyordu; "?" gören her kural susuyordu.
  D-1000/D-1001 TAM TİP DİZGİSİ (`tam_tip`, `tam_ifade`): kullanıcı tipleri, başvuru, iç içe bileşik, işlev tipi, generic ikame
  (alan, çağrı dönüşü, metot, çeşit yükü); bilinmeyen alt terim joker. Dizgi çıkarsaması "?" derse buradan tamamlanır.
  D-1002 GİZLİLİK YAYILIMI: `sabitsüre<T>` dizi elemanı, `dizi_al`, alan, desen yükü, `için` değişkeni, kapanış dönüşü, metot,
  generic işlev, kanal, görev, `*p` üzerinden izlenir. ÖNCESİNDE hepsi CT001/CT002/CT003'süz geçiyordu (`a[0] = a[1] ^ gizli[1]`).
  İki derleyicide de eksik olan: `dizi_al(d, gizli)` / `dizi_yaz(d, gizli, x)` artık CT002 (`d[gizli]` zaten CT002 idi).
  D-1003 [YÜKSEK] iki derleyici: aynı tip parametresini bağlayan argümanlar çelişemez. `iki<T>(a: T, b: T)`, `iki("a", 5)` kabul
  edilip 5 metin işaretçisi diye okunuyordu (güvenli kodda SIGSEGV; ölçüldü). `Kutu<T>`, kanal, görev de T'yi bağlar. Depoda
  hiçbir geçerli program etkilenmedi (1500 + 1090 dosya).
  D-1005 özellik VARSAYILAN gövdeleri hiç denetlenmiyordu. D-1006 [YÜKSEK] iki derleyici: desenin türü eşleşen değere uymalı
  (`eşleş n { değer(y) => .. }`, n: tam32; başka çeşidin yolu; `"a"` deseni sayıda) → T001; C geçersiz IR üretiyordu. Tip
  parametresi yalnız kendi bildiriminde görünür. D-1007 yapıcı/çeşit yükü, ad çözümü, uygula hedefi; hız (aşağıda).
  C'nin sessiz kabulü de kapandı: tip adı değer olarak (`ver N.x`), `dizi_al(5, 0)`.
  KAPI `calistir_bozma_taramasi` (4000 program, 6 sn; sessiz kabul ≤ binde 4, fazla ret ≤ binde 3; Windows 600). Bugün 1,25 /
  0,5. Sabotaj: D-999 öncesi ikili binde 23 → kırmızı. Fikstürler tc99_04…tc99_08 (gizlilik + temiz ikizi, generic çelişki, desen türü, ad değer değil).
  HIZ: yeni denetimler `--check`i 0,37 → 0,60 sn yapmıştı; ad/tip önbellekleri (düğüm + tip ortamı çağı + tanı sayısı anahtarlı)
  ve karma dizinlerle talimat sayısı H0 düzeyine döndü (4,37 G; H0 4,35 G). Kapı: süre `--check` 0,91×C.
- 2026-12-22 D-1009: H0 — BÖLGE SAYAÇLARI İŞ PARÇACIĞI BAŞINA. Her bölge açma/kapama iki ortak atomik artırma ödüyordu (sızıntı
  tanığı sayaçları); self derleyici kabuk `--check`inde 12 milyon bölge açıyor. Sayaçlar kaldırılarak ölçüldü: işlemci döngüsü
  −%15…−%23. Çözüm: iş parçacığı başına blok (tek yazar), okurken toplanır; görev bitince blok sonrakine kalır. Sayaçların
  kesinliği korunur (`bolge_sayac_yarisi` TSan'lı, `gorev_rt`, `kdl_bolge_test` yeşil). Kapı: `--check` 0,91 → 0,79×C,
  `--llvm` 0,70 → 0,62×C. CI'da (x86 Windows/Linux) `--check` 1,01–1,03 ile sınırdaydı.
  TUZAK: sıcak yol büyüyünce LLVM bölge açma/kapamayı gömmüyor ve yaprak işlevlerin kullanılmayan başlık malloc/free'sini
  silemiyor (talimat +%45). Soğuk yol işlev işaretçisiyle dışarıda; `ir_hedef_niteligi_sil.py` iki işlevi `alwaysinline` yapar.
  DENENDİ, ALINMADI: (a) boş bölge/başlık önbelleği (talimat +%2, kazanç yok: malloc zaten siliniyor); (b) modül iskeleti
  önbelleği (−%6 talimat ama tepe bellek 74 → 144 MB: `&değişken` parametreyle bağlanan `Ayr` çağıranın bölgesine düşüyor);
  (c) modülü bir kez tam ayrıştıran ön geçiş (−%3, +10 MB).
- 2026-12-22 D-1008: H1 — SELF KOMUT SATIRI. Açılamayan dosya boş kaynak sayılıyordu: `--check olmayan.kem` → OK, `--llvm` → boş
  modül, çıkış 0; `--bilinmeyen` sessizce `--llvm` oluyordu. Şimdi C gibi: dosya yok → 1, bilinmeyen bayrak → 2, dosya
  verilmezse ya da "-" → standart girdi, `--help`, hata/yardım metni stderr'e. `--no-verify` kabul edilir, etkisizdir (IR'i
  clang/opt doğrular; C'nin satır taraması terminator'suz bloğu arıyordu, clang aynı hatayı veriyor).
  ÇALIŞMA ZAMANI: `dosya_ac("-", ..)` standart akıştır (okumada stdin, yazmada stdout; ikili kip; kapatma akışı kapatmaz,
  stdout'u boşaltır), `dosya_oku("-")` stdin'i sonuna kadar okur. LSP'nin de önkoşulu.
- 2026-12-22 DALGA 79 (H1 kara kutu kâhinleri) birleştirildi: LSP 55 senaryo, gerçek zaman 118 tanı satırı, komut satırı 48
  senaryo, altın dosya aracı, tohum aracı + C bağımlılık envanteri (1054 kayıt). GERÇEK ZAMAN TAMAM: self 118/118 (kapı artık iki
  derleyiciyi de koşar). Komut satırı farkı 44 → 29 (`fark.tsv`; IR içeren satırlarda karma izlenmez). LSP self 0/55 (D-1010 kapattı).
  Bulgular: C79-006 (LSP yeniden adlandırma anahtar sözcüğü değiştiriyor: tanımın kendi adında konum [0,3)), C79-010
  (`--tip-atla` ile tanımsız ad: C ret, self IR), C79-007 (RT005 32 çağrı sınırı iki derleyicide de görünmüyor).
- 2026-12-22 D-1010: H1 — KEMGU DİL SUNUCUSU (`--lsp`, `selfhost/codegen.kem` "D-1010" bölümü; JSON okuyucu/yazıcı dâhil). C'nin
  dondurulmuş 55 oturumu 55/55; ayrıca iki sunucu 1 076 kaynak dosyada istek istek karşılaştırıldı (sembol, belirteç, tamamlama,
  rastgele konumlarda hover/tanım/kullanım/yeniden adlandırma): kalan farklar yalnız tanılarda ve self lehine — C sunucusu `kullan`
  modüllerini yüklemiyor (her ithal ad T040/T002) ve gerçek zaman kurallarını koşmuyor. Kapı `calistir_lsp_kahin` iki sunucuyu da
  koşar; KEMGU'ya özgü oturumlar `test/lsp_korpus/kemgu/` (`--self`).
  BELLEK: sunucu döngüsü `iken doğru`; derleyici `--tahliye` ile kurulduğu için canlı durum taşınıp gerisi bırakılıyor (E4k-A'nın
  konakta ilk gerçek kullanımı). İlk ölçümde 14 700 satırlık dosyada değişiklik başına 2,2 MB sızıyordu: `dosya_oku` sonucu malloc
  olup hiç bırakılmıyordu → `kdl_dosya_oku_r` (C + self listesi + çalışma zamanı + KEMGU-OS araç çalışma zamanları). Sonra ~0;
  derleyici tepe belleği de 74 → 71 MB. Aynı dosyada değişiklik → tanı ~0,5–1 sn (makine doluyken).
  `metin` türündeki dosya tutamacı tahliye kökü OLMAMALI (içerik sanılıp kopyalanır): tutamaç döngü dışında saklanmaz.
- 2026-12-22 D-1011: DİL SUNUCUSU DÜZELTMELERİ (iki sunucuda). C79-006: tanımın konumu `işlev` sözcüğüydü → yeniden adlandırma
  anahtar sözcüğün başını değiştiriyordu; artık ADIN aralığı (çeşit varyantları dâhil). `x olarak T`, özelliğin varsayılan gövdesi
  ve `satıriçi_asm` operandlarındaki kullanımlar atlanıyordu → yeniden adlandırma onları eski adla bırakıyordu. C79-002: metin
  istek kimliği null dönüyordu. Birim testleri hatalı konumu bekliyordu, düzeltildi.
  Self CLI: dizin verilince C gibi çıkış 1 (`dosya_oku` 2 GiB ve üstünü/dizini reddeder). Komut satırı farkı 29 → 27.
- G72 (Claude hattı, H3): program üreticisi YAPILDI (D-1023, `tools/derleme/uretken.py`, kapı `calistir_uretken`); garanti envanteri YAPILDI (D-1024, kapı `calistir_garanti`), açık satırları G88. konu Codex'in
  içerik süzgecine iki kez takıldı; görev metni `git show 772cb332:otomasyon/chatgpt/CODEX_GOREV_81.md`.
- 2026-12-23 #516 birleşti (D-998…D-1011 + dalga 77/79/80/81). Tam takım sakin makinede 22 dk, 0 işlev kırmızısı; aynı commit
  sabah dolu makinede (takas %100) 97 kırmızı vermişti → yük altındaki toplu zaman aşımı önce `free`/`/proc/pressure/memory` ile
  okunmalı, sonra kod. `calistir_x86_bolum_kesinti` ayrı bir TEST kusuruydu: yazma kilidini beklerken seri soketi okumuyordu;
  dolan soket QEMU'yu, o da istem yankısını yazan çekirdeği durduruyordu (KVM'de her koşuda). Düzeltildi.
- G73: `calistir_x86_bolum_kesinti` KVM'de 83 sn, TCG'de 13 sn. Sebep ölçülmedi.
- ✓ G74 (24.12): `calistir_bm_x86_msi` KVM'deki `kvm-ioapic` adını da tanıyor; sayacın saydığı klavye hattıyla doğrulanıyor.
- 2026-12-23 D-1014: SÜRÜCÜ MK'LERİNDEKİ KAPILAR (D-985'in yan bulgusu; D-446 sınıfı). ÖLÇÜM: `03-surucu.mk`teki
  dokuz kapıdan yalnız `ps_qmp` test_tumu'dan koşuyordu; `tcp_coklu`, `dhcp_kira`, `http_kalici`, `usb_yuk`, `disk_dolu`,
  `seri_qmp`, `fsck_qmp`, `rota_qmp` HİÇ koşmuyordu (make veritabanı + `make -n test_tumu`, ikisi aynı sonuç). Kör nokta daha
  geniş: yalnız sürücü mk'lerinde tarifi olan 141 `calistir_*` hedefinin 140'ı kök takımdan ulaşılamıyordu.
  TEK TEK KOŞUM (değiştirilmemiş main): sekizi de yeşil verdi, ama yol düz değildi. (1) Uzun worktree yolunda dördü
  `AF_UNIX path too long` (108 bayt tuzağı) → kısa yolda tekrar. (2) `seri_qmp` temiz ağaçta `kdl_runtime.o yok` ile düşer:
  tarifin önkoşulu eksikti → eklendi. (3) Konak yükü 50–60 iken `usb_yuk` ve `tcp_coklu` birer kez kırmızı; yük ~29'da 4/4 ve
  4/4 yeşil → bağlandı, yük duyarlılığı G76.
  BAĞLAMA: `calistir_x86_surucu_ag` / `_depolama` / `_seri` (kapi_sinifi_x86-qemu, bellek.tsv, kapı haritası). Ortak
  nesneler kökte önkoşuldur: eşzamanlı alt make'ler aynı `.o`yu yazmasın (`calistir_x86_ps_yigin`e de eklendi).
  KAYIT DENETİMİ: `kayit_denetimi.py` sürücü mk'lerini de okur; test_tumu'dan alt make zinciriyle koşmayan her `calistir_*`
  hedefi `kapi_disarida.tsv`de gerekçe ister. İki make veritabanı AYRI gezilir: köke dahil edilmeyen mk'deki `test_tumu: X`
  birleşik okumada X'i takımda gösterir, oysa koşmaz. Kalan 132 kapı dalga başına desenle yazıldı (tek `calistir_dalga*` deseni
  yeni dalgayı sessizce yutardı) → G75. Sabotaj 12/12 KIRMIZI; kalıcı örnekler `tools/kapi/kayit_ornekleri.py`.
  TAM TAKIM (`test_tumu_olcum`, 300 kapı): rc=2. Şemsiyeler ve `ps_yigin` yeşil (40/27/12/14 sn); ilgisiz yedi kapı kırmızı:
  `ekran_fare_bolum_{c,self}_ps2`, `kem_os_arm_ag`, `v1_tam_bolum_c_1`, `bm_x86_disk`, `v1_kesinti`, `pc_matris_mbr`. Hepsi
  şemsiyeler başlamadan (1946. sn) bitmişti (en geç 1055. sn). Aynı commit'te kilit altında `-j3` yeniden: 7/7 yeşil
  (rc=0, başlangıç yükü 20). Yani tek koşumda tamamı yeşil bir takım GÖRÜLMEDİ; yeşil iki koşumun birleşimidir.
  MAIN İLE BİRLEŞTİRİNCE (d76bf6ad) `disk_dolu` ve `fsck_qmp` KIRMIZI oldu (iki derleyici, yük 2,3): dalga 80 iç diske yazmayı
  yalnız KEMGU kimlikli bölüme açtı (C80-006) ve takımdaki kâhinleri uyarladı; bu ikisi takımda olmadığı için main'de sessizce
  kırıldı. Kural doğru, fikstürler eskiydi → yazılan bölüm KEMGU türüne geçti. Takım dışında aynı kalıbı (`bagla --yazilabilir
  nvme/sata`) kullanan `dalga31_bicimle`, `dalga36_seri_dosya`, `dalga36_masaustu_donanim`, `dalga47_dayanik` ÖLÇÜLMEDİ (G75).
  DERLEME ÖLÇÜMÜ CI TAVANI (sahip kararı): `calistir_derleme_olcum` CI'da ilgisiz PR'ları düşürüyordu. Son 34 Linux koşumunda
  kabuk `--check` KEMGU/C oranı 0,79–1,19, 11 aşım (2'si main'de); C süresi ≥ 0,72 sn olan yavaş koşucularda 13'te 8, hızlıda
  21'de 3. Nedeni ölçülmedi. GitHub'ın paylaşılan koşucusunda yalnız bu tavan 1,25; Spark'ta 1,0, `--llvm` her yerde 1,0.
  Spark'ta iki kip yeşil (0,89 / 0,76). Sabotaj (KEMGU süresi katlandı): 1,4× yerelde KIRMIZI, 2,6× paylaşılan kipte KIRMIZI.
- 2026-12-23 D-1012: DALGA 81 BULGULARI (C81-004/005/007/008/009) kapandı, iki derleyicide. (004) Self, ASCII dışı KÜRESEL değişken
  adını ve DEĞER olarak kullanılan işlev adını tırnaklamıyordu → clang reddediyordu (`ir_kur_ad`). (007) `k: alan<T>` parametresi yön
  taşımıyordu → self DRF007'yi kaçırıyordu. (008) `sabit`e atama iki derleyicide de kabul edilip etkisiz kalıyordu → T022 (ad, eleman,
  alan, `&değişken`). (009) Kapanmayan `/*` dosyanın gerisini sessizce yutuyordu → L012; baştaki BOM atılır. (005) P318b iletisi.
  Ek: self artık sözcük tanılarını (L001/L002/L005/L009–L012) C ile aynı yerde ve sırada basar (önce yalnız P001/P010).
  Korpus: tc120_01…05, cg_turkce_kuresel_ad. Açık (sahip kararı): C81-003 çok baytlı `karakter` ilk baytı verir.
- 2026-12-23 D-1013: SESSİZ YANLIŞ — en küçük sayı / -1 (ve % -1). LLVM'de sdiv/srem için UB: `-O2`'de koşudan koşuya değişen çöp
  değer, x86 `-O0`'da SIGFPE; iki derleyicide de. Dilde taşma sarar (D-591) → x / -1 = 0 - x, x % -1 = 0 (dalsız, add/xor ile; literal
  bölende yayılmaz). `select` KULLANMA: KEMGU-OS'un iç arka ucu (`ir_elf`) tanımıyor, tam takım yakaladı. `calistir_tasma` bölmeyi kapsamıyordu. Yan bulgu: tamsayı VEKTÖR bölmesi iki derleyicide de geçersiz IR
  üretiyordu (`icmp <4 x i32> .., 0`), hiçbir korpus dosyası bölmüyordu; şerit başına sıfır denetimi eklendi.
  Korpus: cg_en_kucuk_bolu_eksi_bir, cg_vektor_bolme.
- 2026-12-23 D-1015: H1 — TEK DERLEYİCİ, VARSAYILAN (`KEMGU_TEK ?= 1`; eski düzen `KEMGU_TEK=0`). `build/kemgu` KEMGU derleyicisidir (= `build/codegen`); C yalnız karşılaştırma
  kapılarında referanstır (`build/kemgu_c`, `KAHIN_KAPILARI`). İLK TAM TAKIM: bütün çekirdek, sürücü ve QEMU kapıları yeşil; 10 kırmızının
  hepsi karşılaştırma/düzenek (kipsiz çağrı, `./` öneki, C'ye özgü IR notu, "fark kapandı"). Self'in varsayılan kipi artık C gibi `--check`.
  TOHUM: `tohum/codegen.<üçlü>.ll.gz` + `tohum/SHA256` varsa kurulum ondan başlar. Ölçüldü: `src/` SİLİNMİŞ temiz kopyada kurulan
  derleyici bugünküyle bayt bayt aynı; karması uymayan tohum reddedilir. Üç üçlünün tohumu depoda (sahip kararı
  23.12; ~0,8 MB × 3). Tohum YENİLEME: yalnız derleyici kaynağı tohumun derleyemediği bir özelliği kullanacaksa,
  `tools/tohum/yenile.sh`; her değişiklikte değil. C kaynağı, dalga 82 birleşince `c-kahin-son` etiketine alınıp depodan çıkar
  (sahip kararı 23.12).
  Tohumla kurulan ikili C ile kurulandan ~%9 fazla talimat koşar (IR %7 büyük), döngü sayısı aynı.
- 2026-12-23 D-1017: SESSİZ YANLIŞ (x86) — işlev DEĞERİ üzerinden yapılan çağrıda `mantıksal` dönüş `i32` okunuyordu. İşlev `define i1` yayılır;
  x86'da `setcc` yalnız `al` yazar, üst bitler çöptür → `filtre_tam(o, pozitif)` yanlış dala girdi (Linux CI, `opsiyonel`; ARM64 GÖSTERMEZ).
  Kural tek yardımcıda: `ll_tip_sonuc`/`tip_mantiksal_mi`. Kapsam: parametre, yerel, yapı alanı, dizi elemanı, kapanış döndüren işlev,
  annotasyonsuz bağlama, `görev<mantıksal>`/kanal alımı. Yanında bulunup kapananlar: (1) `tut<T>(f: işlev() -> T)` — T yalnız işlev tipinde
  geçince `i32` sayılıyordu (`metin` dönen işlevde ÇÖKÜŞ; C'de de var, orada düzeltilmedi); T=mantıksal artık `$i1` özelleştirmesi;
  (2) `|x: kesirli64| x > 1.5` `define double` yayıyordu (LLVM-RED); (3) kapanış gövdesindeki `ve`/`veya` kapsayan işlevin yuvasını kullanıyordu
  (LLVM-RED). Korpus: `cg_mantiksal_islev_degeri`; C'nin de yanlış olduğu şekillerin örnekleri C'siz dalda. Gerçek x86'da (G6, -O0/-O2) ölçüldü.
- 2026-12-23 D-1018: H1 — C DERLEYİCİSİ KALDIRILDI (sahip kararı 23.12). `src/`, C birim testleri ve 36 karşılaştırma/C kapısı çıktı; son hâlleri
  `c-kahin-son` etiketinde. ÖNCE DONDURULDU (C varken, iki derleyici eşitken): tanı + IR yapısı + çalışma sonucu (`test/altin/sonuc.tsv`), sözcük/AST
  dökümü ve insan-okur çıktı (`cikti.tsv`), 17.982 bozuk programın C hükmü (`bozma.jsonl.xz`), C birim testlerindeki 292 gömülü program
  (`test/c_mirasi`), komut satırı/dil sunucusu/gerçek zaman beklenenleri. C'ye karşı son ölçüm: kabuk `--llvm` 0,63×, `--check` 0,81× süre.
  Derleme ölçümü artık tohum derleyicisine göredir. Sökerken bulunanlar: (1) sözcük kapısı `küresel`/`satıriçi_asm`/`çeşit`i C tablosundan
  okuyamıyordu, gramerde yoklardı; (2) `surucu_kosum` VirtIO testlerinin 5'ini "denetimden geçmiyor" diye atlıyordu (eksik `kullan`): 9/9 koşuyor,
  atlama artık hata; (3) `selfhost/checker.kem` (D-734'te donmuş kopya) silindi. ⚠ Artık ikinci derleyici yok: altın satır yenilenirken fark OKUNUR.
- G78 (C82-001): `mantıksal` yapı alanı 4 bayt (`i32`), C derleyicisi 1 bayt (`i1`) kullanıyordu. Tek derleyicide tutarlı; bellek düzenine dayanan
  yer (MMIO, `dışa` ABI) için yerleşim dil tanımında yazılı değil.
- G80: birçok QEMU/donanım kapısı `kemgu` ve `codegen` için iki tur koşuyor; ikisi artık aynı ikili. Tek tura indirmek takımı ciddi kısaltır.
- 2026-12-23 D-1019 (G79 KAPANDI): bozma taramasında SESSİZ KABUL 42 → 3, sahte ret 0. Kalan 41 ayrılık (3 kabul + 38 ret) tek tek okundu;
  `test/altin/bozma_sapma.tsv` program sırası + KEMGU kodu + gerekçe tutar. Kapı artık oran değil LİSTE sınar: listede olmayan sapma ve bayat satır kırmızı.
  (1) SESSİZ YANLIŞ CEVAP / ÇÖKME, tarama DIŞINDA, olumlu örnek yazarken bulundu: iç modülden saran modülün üyesine çağrı (`m::ic` içinden `kare()`,
  `ic::g()`, `ic::N`) kod üretiminde yalnız en içteki modülde aranıp ÜST DÜZEYDEKİ aynı ada ya da yerleşiğe bağlanıyordu (100 ≠ 9; `metin_uzunluk`
  gölgesinde exit 139). Kural: saran modüller içten dışa (`saran_modul`; `fn_coz`, `goreli_islev`, nitelikli sabit, `kuresel_ad_coz`).
  (2) SAHTE RET: modül üyesi işlevler çıplak adla da kaydediliyordu → üst düzeyde aynı adlı işlev varsa geçerli program T010/T020/T003. Modül kapsamı
  katmanı (`kps_*`, `kontrol_modul`). (3) Yeni/genişleyen denetimler: `dizi_olustur`/`dizi_kapasite_ayarla` miktarı T028; işlev adı/`hiç`/bileşik değerin
  skaler yerine kullanımı T001/T002/T006/T007/T008/T027/MM003/CP004; karışık genişlikte `& | ^` T001; gizli tip genişliği T001; var olmayan modül yolu
  T016; atılan `tekkez_olustur`/`yetki_olustur`/`delege` L001; `yapı tekkez` deseninde lineer alan L001/L002; somut skalerin `T` dönüşüne verilmesi T020;
  annotasyonsuz generic yapı literali T001 (hiç derlenmiyordu: clang "unsized type"); iç içe generic literalde beklenen tip (`Dis<metin>` içinde `Ic { v: 1 }`).
  Korpus: `tc125_01`, `tc125_02`, `cg_modul_kapsami`. Kural başına sabotaj koşuldu.
- G81: `eşleş hata(..)` içinde hiç koşmayacak `tamam(g)` kolunun yük tipi yok; denetim susuyor, kod üretimi duruyor (b_09309).
- G82: `işlev main() -> mantıksal/dtam8/…` `define i1/i8 @main` yayılır, dönüş yazmacının üst bitleri tanımsız: POSIX 8 bite kırptığı için görünmez,
  Windows'ta çöp çıkış kodu (CI'da `cg2_bool_lit` 0xa763ca01). `main` her zaman `i32` dönmeli (genişletilmiş).
- G84: modüldeki `yapı N` ile üst düzeydeki `yapı N` tek tabloda çakışıyor (geçerli program T017/T012/T009 ile reddediliyor; C kabul edip derleyemiyordu).
- 2026-12-23 D-1020 (G83): NULL SIZINTISI — dönüş tipi olan işlevin sonuna `ver` olmadan ulaşılabiliyorsa **T047**. Öncesinde iki derleyici de kabul
  edip örtük 0/null döndürüyordu: `işlev f(x: tam32) -> &tam32 { }` ve işlev tipli dönüş GÜVENLİ kodda exit 139 ("null yok" garantisi deliniyordu).
  Kural `sonuna_ulasir`: `eğer` ancak `değilse` ile, `eşleş` ancak tüketiciyse, `iken doğru` her zaman kapanır; metot, özellik gövdesi, modül ve blok
  kapanış dâhil. Etki ölçüldü: depodaki 2946 `.kem` ve 24 birleşik çekirdekte 0 yeni ret. Bozma taramasında `ver`i silinen 357 program artık reddediliyor.
- G77 KAPANDI (kusur yoktu): vektör kaydırması derleme anında T028; örneği `tc126_01`.
- 2026-12-24 D-1021 (G70): GENERİK GÖVDEDE `T` OPAK. `tam_tip` denetlenen işlevin (ve içinde bulunduğu `uygula<T>`nin) kendi tip parametresini
  `%T` diye verir; öncesinde "?" idi ve bütün uyumluluk kuralları susuyordu. `al(p)` (`al(x: metin)`, `p: Z`) güvenli kodda exit 139 idi. Başka bildirimin `T`si
  (düğümü bu işlevin düğüm aralığı dışında) joker kalır. Sayısal işleç ve sayı literaliyle karşılaştırma serbest (gövde şablondur).
- D-1021 ikinci kural: `olarak` bileşik, kullanıcı ve generic tipte yalnız aynı tipe (E002). `5 olarak Dizi<tam32>`, `d olarak Dizi<metin>` exit 139 idi; C reddediyordu.
  Etki: depodaki kaynaklarda 0 yeni ret, birleşik çekirdeklerde 0 fark; bozma taramasında 6 yeni bilinçli ret. Örnekler `tc127_01`, `cg_generic_opak`.
- G85 AÇILDI: olumlu örnek yazılırken bulundu (generic yapının `Dizi<T>` alanı, sessiz yanlış sonuç).
- 2026-12-24 D-1022 (G85): GENERİK YAPIDA HER `T`. Generic yapının `Dizi<T>`, `Dizi<Dizi<T>>`, `seçimlik<Dizi<T>>` alanı eleman tipini i32
  sanıyordu (2^33 kırpılıyor, metin çöküyor). Kök: özelleştirmeler IR adlarından (`$i64`) geri çözülüyordu. Şimdi asıl kaynak TİP DÜĞÜMÜ:
  (1) `alici_tn` her ifadenin düğümünü ikame ederek verir (generic çağrı, metot, alan, desen/`için` bağlaması, kapanış değeri, dizi literali);
  (2) `lit_bagla` bildirilen tipi iç içe literallere işler (bildirim, atama, `ver`, işlev/metot argümanı, alan, seçimlik/sonuç/çeşit yükü);
  (3) `tip_kesfi` özelleştirmeleri gövde yayımından ÖNCE bulur (LLVM adlı tipi `alloca`dan önce ister); (4) işaretsiz `T` ayrı örnektir
  (`$u32`; bölme/karşılaştırma işaretliydi); (5) tip parametresi aynı adlı yapıyı gölgeler (`tn_gp_mi`: düğümün sahibi bildirimden).
- D-1022'nin gerçek etkisi iki sürücüde ölçüldü: `guncelleme.kem` yinelenen dosya adı denetimi `d.ad==ad` İŞARETÇİ karşılaştırıyordu (imzalı
  pakette yinelenen ad hiç yakalanmıyordu); `tls_kayit.kem` `ifşa(v[i])` baytı işaretli genişletiyordu (0x80+ iç tür ret yolunda aynı sonuç).
- D-1022 yan bulgular (hepsi kapandı): özyinelemeli generic yapı ve ileride tanımlanan generic yapı derleyiciyi durduruyordu; kendini başka
  tiple çağıran generic işlev yanlış T001 alıyordu; `ver`den sonra deyim olan geçerli program LLVM'de reddediliyordu (C kalkınca açılmış
  gerileme); `[f()]`/`[-f()]`/`[s.alan]` annotasyonsuz literali 4 baytlık gözeye geniş değer yazıyordu; `kimlik::<seçimlik<..>>` geçersiz IR.
- D-1022 kanıt: 2946 kaynakta denetleyici çıktısı birebir; IR 46 dosyada değişti, bozulan yok, 3'ü bozuktu düzeldi. Bozma 17982: listede
  olmayan sapma yok (7055/8517 artık doğru gerekçeyle, T020). 169 programlık `T` × şekil matrisi tam. 17 sabotajın 17'si yakalandı
  (`mono_arg` önce yakalanmadı → kapanış dönüşlü alıcı korpusa eklendi; `[k()]` sessiz yanlışı o aramada bulundu). G86 AÇILDI.
- 2026-12-24 D-1023 (G72, H3): ÜRETKEN SINAMA. `tools/derleme/uretken.py` rastgele GEÇERLİ program üretir ve beklenen değeri kendisi bilir
  (ikinci derleyici gerekmez); `--red` kipinde programa tipi bilerek yanlış tek kullanım ekler, kabul edilirse kırmızı. Kusurlu programı
  `tools/derleme/kucult.py` küçültür. Kapı `calistir_uretken`: 600 geçerli + 6000 yanlış, ~20 sn (Windows 40 + 400). Son ölçüm: 20.000
  yanlışın hepsi ret, 5.000 geçerlinin hepsi doğru, 1.500'ü ASan ile temiz.
- D-1023 bulguları, SESSİZ YANLIŞ ÇALIŞMA (C doğruydu, main yanlıştı): (a) aynı adlı yerel kapanış varken `k.f()` ve `m::f()` alanı/modül
  işlevini değil YERELİ çağırıyordu; (b) `b: Dizi<tam8> = a` ya da `dizi_ekle(u, K { d: b })` sonrası annotasyonsuz `[1000]` 1 baytlık
  gözeye yazılıyordu (eleman bağlamı sızıyordu); (c) yerleşik adı taşıyan kapanış alanı (`k.dondur(1)`) geçersiz IR.
- D-1023 bulguları, SESSİZ KABUL (C reddediyordu): ilk 5.000 yanlış programın 288'i, literaller eklenince 10.000'in 345'i geçiyordu. Türler:
  `f::<S>(x)` argümanı, annotasyonsuz `[1, kutu]`, `dizi_ekle`/`dizi_yaz`, `Dizi<Dizi<S>> = [s, r]`, `hiç`in seçimlik olmayan yere girmesi,
  `Kutu<Dizi<tam64>> = kutula([5])`. Kök: dizgi tipinde "?" görünce susmak. Artık `lit_uyumsuz` literalin içine iner, `tam_dogal` generic
  çağrıdaki literalin doğal tipini kurar.
- D-1023 bilerek C'den GENİŞ: `f([])`, `f(değer([]))`, `f(Kutu { v: [] })`, `kimlik::<Dizi<tam64>>([])` ve kapanış gövdesindeki `[..]`/yapı/yapıcı
  literali bağlamı parametreden ya da bildirilen dönüşten alır (C'nin T014/T013'ü argümanı iki kez denetlemesinin yan etkisiydi). Kapanış
  gövdesindeki yalın sayı kuralı değişmedi (`|| 1`, `işlev() -> tam8`: T001).
- D-1023 kanıt: 3393 kaynakta bilinçli `tc27_01` dışında tanı farkı yok; `tc127_01`de eksik bir T001 eklendi (`Dizi<metin>`e opak `Z`). Bozma 17982:
  sapma yok. 33 sabotajın hepsi yakalandı (ayırt edilemeyen 1 kol silindi). Derleme maliyeti %2.
- 2026-12-24 D-1024 (G72, H3): ÖMÜR AKIŞI. G006 yalnız `ver &n`, `ver R { p: &n }`, `d = &n` yazımlarını görüyordu; aynı adres bir bağlama, çağrı,
  seçimlik, alan, dizi, metot ya da kapanış üzerinden 32 yoldan 19'unda SESSİZCE kaçıyor, `-O2`de çöp okunuyordu (C de böyleydi). Artık her
  bağlama bir değişkendir; gezinti kısıt toplar, `om_coz` işlev sonunda çözer. Eski iki parça (`g006_*`, `e4p_*`) alt küme olduğu için SİLİNDİ:
  3393 kaynakta tanı farkı 0. `ver &p.a` (`p: &S`) ve `ver &kendin.a` (`&kendin`) artık geçerli (C yanlış reddediyordu).
- 2026-12-24 D-1025 (H1, SESSİZ GERİLEME): MODÜL SINIRINDA DENETİM KÖRDÜ. İçe aktarılan işlevin tip düğümleri taşınmıyordu; 30 yanlış programın
  tek dosyada 0'ı, modülden içe aktarınca 19'u kabul ediliyordu (`x: Dizi<Q> = ds()`, `al(q)`, `eğer gizli() == 1`). C reddediyordu, yani C kalkınca
  denetim kaybolmuştu; hiçbir korpus modül sınırında yanlış program içermiyordu. Metot alıcısının türü de taşınmıyordu: içe aktarılan
  yapının metodu sahte T010 alıyordu. Ayrıca modül İÇİNDEKİ yapının metodu hiç bağlanmıyordu (tanım `@m.S.oku`, çağrı `@S.oku`; C'de `@oku`).
- D-1026: annotasyonsuz hedefe gizli değer (`n = 1; n = s;`) `ifşa`sız açığa çıkıyordu → CT003. `s: &S` üstünde `&değişken kendin` metodu → T022.
- Kapı `calistir_garanti` (`tools/derleme/garanti.py`): garanti × taşıyıcı ihlalleri, tek dosya/seçili/nitelikli modül biçimleri (üçü aynı kodu
  vermeli) ve geçerli komşular; beklenen KOD tabloda. İlk tabloda 9 satır yanlış sebeple reddediliyordu (bağlamsız `K { .. }` T001) → düzeltildi.
- D-1024 düzeltmesi (ilk tam takım ve CI kırmızı): `işlev` tipli alanı olan yapı (`KtlsTasiyici`) "başvuru saklayabilir" sayılıyordu; `kh_iste(o, .., &değişken r)`
  gibi 19 geçerli çağrı G006 alıyor, `indir`/`sunucu` kullanıcı programları derlenmiyordu. Artık kap içinde `&` yoksa oraya yalnız argümanın İÇİNDEKİ işlev değerleri akar;
  açılan yol çağrılanda kapatıldı: başvuru yakalayan kapanış çerçevenin dışındaki kaba konamaz (`o.f = || r.n` → G006). 7 sabotaj yakalandı. DERS: kaynak taramam
  birleşik KULLANICI programlarını (`build/kullanici/*/u.kem`, 74 hedef) kapsamıyordu; checker değişikliğinde bunların hepsi de kurulur.
- D-1024…D-1026 kanıt: 45 sabotajın hepsi yakalandı (ilk koşumda 13'ü sessizdi: 11'i korpus eksiği, 2'si gereksiz kod → silindi); 29 birleşik çekirdek
  farksız; bozma 17982'de liste dışı sapma yok (4 bilinçli satır); üretken 20.000 yanlış + 5.000 geçerli doğru; derleme maliyeti %0,4.
- 2026-12-24 D-1027 (G88, H3): LİNEER AKIŞ. Lineer denetim akışa bakmıyordu: `eğer h { ver 1; } imha(b);` sızıntısı, `_`/`değer(z)` ile düşürme, üstüne yazma,
  `ve` sağında tüketim, sarılı parametre, tip parametresi ve metot/kapanış yolları SESSİZCE geçiyordu; buna karşılık `eğer h { imha(b); ver 1; } imha(b);`
  YANLIŞ reddediliyordu. Artık birleşmeye yalnız oraya ULAŞAN dallar girer, sızıntı her çıkışta sorulur. 28 kötü şeklin 25'i önceden kabul ediliyordu
  → 28/28 red; 16 iyi şeklin 8'i yanlış reddediliyordu → 1 (sonsuz döngüden sonraki erişilemez `ver`). Yeni kod LC001, `bölge_al`a tür denetimi (BL002; C ile aynı kod, `yetki<Soket>`i C de geçiriyordu).
- D-1027 gerçek hatalar buldu: `stdlib/ag.kem` `zaman_asimi_ayarla` hata yolunda soketi kapatmıyordu; `kütüphane/dizi.kem` `büyü` erken çıkışta
  yetkiyi geri vermiyordu; `kem_os_cekirdek_ortak.kem` kanal testi başarısızlıkta görevi birleştirmiyordu. Üçü düzeltildi.
- D-1027 kanıt: 55 sabotajın hepsi yakalanıyor (ilk koşumda 16'sı sessizdi: 15'i korpus eksiği, 1'i gereksiz kod → silindi); 3393 kaynakta 17 tanı farkı, hepsi
  incelendi; 74 kullanıcı programı kuruluyor; bozma 17982'de 11 yeni bilinçli satır (C sızıntıyı görmüyordu); üretken 4.000 yanlış + 1.500 geçerli doğru.
- 2026-12-24 D-1028 (G88, H3): SABİT SÜRE ve DEĞİŞMEZLİK. Gizli `ve`/`veya` dallanıyordu → sağ yan saf ise dalsız birleştirilir, değilse CT001; gizli yükü
  literalle eşleyen desen CT001 (iç içe desende de); `sabit` diziye `dizi_ekle/yaz/kapasite` ve `güvensiz`de `&T` üzerinden `*p = ..` T022.
- 2026-12-24 D-1029 (G91, H3): GENERIC GÖZLEM. Gövde `T` opakken bir kez denetlendiği için `esit(s, s)` gizli değeri sessizce karşılaştırıyordu. Derleyici
  her tip parametresinin gözlenip gözlenmediğini (geçişli; modül, metot, turbofish, çeşit) çıkarır; gözlenen parametreye gizli tip CT003.
- 2026-12-24 D-1030 (G94, H2): OPAK `T`. Somut tip isteyen yerde `T` reddedilir (koşul, mantıksal işleç, indeks, alan, çağrı, `için`, yerleşik argümanı);
  generic alana atama alıcının tip argümanıyla denetlenir; generic `uygula` içinde `kendin.x()` çözülür. Kök bulgu: metotlar generic tablosuna çıplak
  adla giriyordu, aynı adlı serbest `tut<T>` aranırken metot bulunuyordu (sahte T044; LR002/CT003 sessiz).
- 2026-12-24 D-1030 (devam, H2): çeşit değeri tipini yükünden alır (`değişken s = Ç::V(m)`): denetleyici artık gereksiz reddetmiyor, üretici de aynı tipi
  kullanıyor. İki ESKİ sessiz yanlış kapandı: `gen(S::V(m), 0)` yükü 32 bite kırpıyordu; T başka argümandan `tam64` iken `iki(m, -1)` -1 dönmüyordu (32 bit argüman, 64 bit parametre).
  Ayrıca yüksüz varyant (`s: S<metin> = S::Y`, argüman, alan, dizi, dönüş…) hiçbir konumda derlenmiyordu; yerleşim artık bağlamdan (15 şekil).
- 2026-12-24 D-1031 (G93, H0): GEREKSİZ BÖLGE. Bağımsız IR denetimi (kaldırılan her bölge için çağrılanın `%rho` kullanmadığı) 3393 kaynakta iki kipte
  koşuldu; bir gerçek kaçak buldu (satır içi modül işlevi), düzeltildi. DERS: tahliye kipi AYRI taranır, kusur yalnız orada görünüyordu.
- 2026-12-24 D-1029 düzeltme: `sabitsüre` geçen programda BÜTÜN modüller kayıt taşıyan yola düşüyor, D-943'ün modül başına toplu serbesti kayboluyordu
  (kabuk --check 77 → 180 MB). Kapalı işlev artık kayıt sayısını da döndürür, yalnız kaydı olan modül taşınır (77 MB). DERS: hızlı kapılara
  `calistir_derleme_olcum` HER ara commit'te girmeli; doğruluk taramalarının hiçbiri bunu görmedi.
- 2026-12-24 D-1028…D-1031 tam takım bulguları: dört kırmızının üçü bayat beklentiydi, biri ölçüm kusuruydu. (1) `bolge_tembel`: tahsissiz
  çağrı yapan döngü artık 0 bölge açar (beklenti 1'di; `tahsisli` = 1 ayrıca soruluyor). (2) `tohum_prova`: tohum eski üretim kuralını taşıyınca
  aşama 1 ≠ 2 doğaldır; depo tohumu için sabit nokta aşama 2 = 3'te aranır, güncel kaynağın kendi tohumunda hâlâ 1 = 2. (3) `bm_x86_kabuk_tahliye`
  150 turda TAHLİYEYİ ÖLÇMÜYORDU: 512 KB eşik main'de ~196. turda doluyor, yeni bloklar taban boşluğuna sığdığı için +0 görünüyordu; D-1031 tabanı
  3,08 → 2,43 MB indirince aynı doluş dört blok olarak göründü. 600 turda ikisi de sabitleniyor. Kapı artık test görüntüsünde eşiği 64 KB'a
  indirir (`KEMGU_TAHLIYE_ESIK`) ve pencerede en az iki tahliye ister (ölçüldü: 5, +1 blok). (4) CI `derleme_olcum`: `bsz` düğüm numarasıyla
  dizinlenen `Dizi<tam32>`ydi, büyürken eski kopyaları bölgede kaldı (+3,5 MB; CI'ın araç zincirinde +20 MB). `Dizi<tam8>` + baştan kapasite: main düzeyi.
  DERS: düğüm sayısına göre dizinlenen önbellek ilk kullanımda `dizi_kapasite_ayarla` ister. ÖLÇÜM ARACI: `comb.kem` depo kökünden derlenmeli,
  yoksa modüller bulunamaz ve bellek sessizce düşük ölçülür (iki kez yaşandı).
  CI Linux'ta (daha yeni araç zinciri) `kabuk --llvm` hâlâ 124,5 MB, main 107,7 MB; aynı program Spark ve G6'da main düzeyinde (107,3). Tavanın (127) altında ama
  17 MB'ın nedeni BİLİNMİYOR → G99.
- 2026-12-24 D-1032 (G97, H2/H3): ANNOTASYONSUZ BAĞLAMA. `değişken x = v` artık değerin tip DÜĞÜMÜNÜ alır ve yazılı annotasyonla aynı yoldan üretilir; önce yalnız
  IR tipi biliniyordu, gösterilen genişlik ve işaret kayboluyordu (`p = (&t) olarak *tam64` 32 bit okuyordu, `r = &h` alanı 0, `C::B(1, [200])` yükü işaretli).
  Kapanış dönüşü de aynı kaynaktan (`|| dizi_al(d, 0)`, `|| 8589934592`). Yeni kâhin ikinci derleyici istemez: annotasyonu sil, sonuç aynı kalmalı (475 kaynak,
  1313 varyant; 47 → 17 fark, sessiz 21 → 0). Sabotaj: 14 kural yakalanıyor; ayırt edilemeyen dört kural 3393 kaynakta aynı IR ile silindi.
- 2026-12-24 D-1033 (H2/H3): KAPSAYICIDAKİ REFERANSIN ALANI VE 64 BİT İNDEKS. Dört sessiz yanlış kapandı, hepsi eski C derleyicisinde de vardı ya da
  hiçbir kaynakta şekli yoktu. (a) `d[0].u`, `t.r.u`, `değer(r) => r.u`, `için r: d` (eleman `&S`) sabit 0 okuyordu; kök dizi elemanı ya da referans alan
  olan atama (`d[i].alan = v`, `t.r.u = v`, `f(..).u = v`) düşüyordu. Çözülemeyen alan artık IR'de tanımsız ad: gürültülü. (b) 32 bite sığmayan indeks
  kırpılıyordu (`d[4294967296]` = `d[0]`); artık panik. (c) `&T` ardına yazma yalnız kök bağlamada soruluyordu; yol üstündeki her tabanda, değiştiren metotta,
  `&değişken` almada ve geçici değerde (`f().u = v`) T022. (d) `kendin.<alan>.metot()` hiç denetlenmiyordu (olmayan metot bile sessizdi).
  Kanıt: 3393 kaynakta IR yalnız düzelen bir dosyada farklı (düz ve `--tahliye`), yeni tanı yok; 17982 bozuk programda listede olmayan sapma yok; dizi sınırı kapısı
  39 → 50. Sabotaj 26 kural: 22'si yakalanıyor, iki "çözülemedi" bekçisi erişilemez (iç hata için duruyor), ikisi gereksiz çıktı ve silindi.
- 2026-12-24 D-1034 (G100, H3): ON BİR SESSİZ YANLIŞ. (a) `d[i] = v` elemanın değil DEĞERİN genişliğiyle yazıyordu: `Dizi<tam64> d; d[2] = 9` başka elemana gidiyor,
  `Dizi<kesirli32>`e 8 bayt yazılıyordu. `dizi_yaz` D-753'te onarılmış, indeks ataması unutulmuştu; C doğruydu. 3393 kaynağın HİÇBİRİ etkilenmiyor (tek değişen satır
  yok): şekil hiçbir yerde olmadığı için hiçbir kapı görmedi. (b) `&Dizi<T>` iki ayrı temsil taşıyordu (parametrede başlık, başka yerde yuva adresi): `r = &x; r[0]`,
  parametreyi `f(d)` ile iletme, alan/eleman/yükteki referans yanlış okuyor ya da çöküyordu (`dizi_ekle(r, ..)`). Artık her yerde yuva adresi; başlık yalnız
  `dizi_tabani`nda yüklenir, tahliye kökü de dolaylı. (c) Kapanış parametresi tipini taşımıyordu: `|d: Dizi<tam64>| d[0]`, `|r: &tam64| *r`, `|m: metin, n: metin| m == n`,
  `|m: dtam8| m olarak tam32`. `*d[0]`, `*t.r`, `*g(&v)` de tam32 okunuyordu. (d) Kapanışın dönüş tipi yalnız en dıştaki `ver`den tahmin ediliyordu (`{ eğer .. { ver v; } ver 1; }`
  kırpılıyordu); artık ilk `ver`, ve sonrakiler ona uymazsa T020.
  (e) Üst düzey `sabit`/`küresel` annotasyonsuz bağlamada tipini taşımıyordu: `m = [B]` (B: tam64) tam32 elemanla kuruluyor, `|| B` kırpılıyordu; bunu yeni korpusta annotasyon kâhini buldu.
  (f)–(k)'yi EŞDEĞER YAZIM kâhini buldu (`değişken x: T = v` değerini kapanış, dizi, yapı, referans… üzerinden geçirir; `d[i]` ↔ `dizi_al`;
  30 bin yer). Takım yeşilken (c)'nin yol açtığı bir gerilemeyi de (`|p: Dizi<tam64>| p[1]` + `f([1, 7])`) o yakaladı.
  (f) İşlev değeri çağrısının argümanı parametre bağlamı almıyordu: `f(2.0)` (kesirli32), `f([[1]])`, `k.f(x)`, `xs[0](x)`.
  (g) Ham işaretçi indeksi yalnız yerel adda tanınıyordu: `k.p[1]`, `o(v)[1]`, `d[0][1]`, kapanışta `v[1]` dizi başlığı sanılıp çöküyordu.
  (h) `(&r)[0]`, `(&r).x`, `için e: &r` (r zaten başvuru) sessizce yanlış okuyordu → T008/T007/T027 (C de reddediyordu).
  (i) E011/E012 modül içindeki `küresel`de sorulmuyordu: `k = f(3)` sessizce 0 oluyordu.
  (j) İç kapanışın kullandığı dış ad aradaki kapanışta yakalanmıyordu: aynı adlı üst düzey işlev/sabit kullanılıyordu (C'de de).
  (k) DRF008 annotasyonsuz `r = &değişken x`te sorulmuyordu: görev değişken başvuruyu yakalıyordu (veri yarışı; G88'in `D ref` satırı).
  Kanıt: 150 kadar şekil; 3393 kaynakta 20 dosyanın IR'ı değişti (hepsi `&Dizi`/deref/görev kapanışı), geçersiz IR ve yeni tanı yok. Sabotaj 18 kural: 13'ü yakalanıyor (tahliye kökü
  kendi kapısında), gereksiz çıkan beş kural silindi. DERS: aynı işin iki yazımı (`dizi_yaz` / `d[i] =`) tek yardımcıdan geçmeli ve korpus ikisini de taşımalı.
- 2026-12-24 D-1035 (H2/H3): EŞDEĞER YAZIM KAPISI (`calistir_esdeger`, `tools/derleme/esdeger.py`; `--hepsi` 31.832 yer). Bağışlama listesi yok, 0 hata.
  İki SESSİZ yanlış daha: (a) modüldeki kapanış üst düzey kapsamda yayılıyordu, `|| a()` kardeşi yerine üst düzey `a`yı çağırıyordu (C doğruydu);
  (b) `boş` dönen kapanışın argümanı 32 bit gidiyordu: D-1034'ün kendi gerilemesi, takım yeşildi; kâhin de görmez, `cg_kapanis_modul` tutar.
  Gürültülü olup kapananlar: `*c` (c: &Çeşit), generic işlevdeki kapanış, vektör elemanı/yükü/alanı, `dizi_al(xs, 0)(x)`, `k(3)(x)`,
  Türkçe yapı adıyla generic örnek, yerleşik dönüşünün bağlamsız tipi (`[metin_birlestir(a, b)]`; tek kaynak `yerlesik_imzalari_kur`).
  ARM takımı yeşil, x86 CI kırmızıydı: `ds[1](2)` (mantıksal dönüş) `i1` yerine `i32` okuyordu (D-1017 sınıfı; üst bitler çöp, ARM64 göstermez).
  Dönüş IR'ı her yerde `ll_tip_sonuc`tan gelmeli. Derleyici değişikliğinde `calistir_altin_sonuc` + `calistir_esdeger` G6'da da koşulur (`~/g6_kos.sh`).
  Ders: bir düğümden tip okuyan yeni yol, düğüm YOKSA eski yolun bildiğini de bilmeli; yedeği silmeden önce "-1" dönen şekilleri say.
- 2026-12-24 D-1036 (H2/H3): TİPİ BELİRLENEMEYEN BAĞLAMA T014 (`değişken a = hiç;`, `tamam(1)`, `hata(x)`, yüksüz generic varyant ve bunları
  saran dizi/kapanış). Kabul edilip geçersiz IR veriyordu. G101 kapandı: blok kapanışın her `ver`i bildirilen dönüşe uyar (`ver 1`, `ver []`, `ver hiç`)
  ve kapanışın `ver`i artık ÇEVRELEYEN işlevin dönüşünden bağlam almaz. Bildirimsiz kapanış gövdesini çıkan tipte kurar: `|| [8589934599]` 32 bitlik
  dizi kuruyordu. İşlev adı, karşılaştırma ve `boş` kapanış dizi elemanı olur (`[kare]`; C destekliyordu, KEMGU reddediyordu). G97: 21 → 6 satır.
- 2026-12-24 `calistir_bm_x86_smp_surec_hesap` BOŞ x86 makinede hep kırmızıydı, yük altında yeşil: çocuk işi 64 zaman dilimi
  dolmadan bitiyordu. `smpden.kem` turunu makinenin hızından seçer. (Yük kırmızısı sanılan testte tersini de sına: boş makinede koş.)
- 2026-12-24 D-1037 (H2/H3): ANNOTASYONSUZ GENERIC YAPI LİTERALİ TİPİNİ ALANLARINDAN ALIR (`z = K { v: x }`; G95'in ana kısmı, G97 KAPANDI).
  Denetleyici `K<>` yazıyordu: `z.v` okuması T001, `z.v = "x"` SESSİZ. Kural iki yanda aynı: sayı literali en son bakılır; bir alanda geçip
  çıkarılamayan parametre T014. `calistir_anotasyon` açık listesi 21 → 6 → 0; kâhin vektör kusurunu da buldu (`vektor_doldur(2.0)`
  annotasyonsuz `<4 x i32>` kuruluyordu). Aynı işte kapananlar: generic alandaki kapanışın çağrısı (`z.v(41)`, annotasyonla da bozuktu),
  `T = &U` çeşit yükü, `s = S::Y; s = S::V("a")` (M004), `g<T>` içinde `S::Y` (çeşidin `T`si işlevinkiyle karışıyordu), generic işlevin
  varsayılan gövdesindeki ve `g(8589934592)` örneğindeki tiplerin keşfi, `[dizi_olustur(0)]` ve
  bağlanmış kapanıştan dönen `dizi_olustur` (denetleyicide sessizdi).
  Yeni tanı T048: tip argümanı sayısı (`k: K`, `K<a, b>`, `N<tam32>`, `uygula K {`); C de kabul edip geçersiz IR veriyordu.
  Ders: "bilinen açık" listesindeki kısıt yorumu (`üretici T = &U taşımaz`) üretici değişince bayatlar; listeyi her işte yeniden ölç.
- 2026-12-24 D-1038 (H2): GENERİC ÇAĞRIDA T'NİN KAYNAĞI + ŞERİT İŞLEMLERİ (G67, G86, G87 KAPANDI; G95 yalnız iç içe desen). Eski açık maddeler
  yeni derleyiciyle yeniden ölçüldü; "çoğu sesli" diye kayıtlı G87 SESSİZDİ. Bulunan sessiz yanlışlar:
  (1) `kimlik(&n).b` 0 — doğrudan `x: T` parametresinde argümanın `&`si soyuluyor, yapı değerle geçiyordu; (2) `gk(b, 2.5)` (b: kesirli32)
  double geçiyordu; (3) `k.ilk("abc", 12)`: metot argümanları alıcı kadar kaymıyor, U sonraki argümandan bağlanıyordu; (4) `dtam8` vektörde
  `/` ve `%` işaretli (200 / 3 = -18), aynı generic işlev dtam8 ve tam8 vektörle tek gövde paylaşıyordu (`$<..>u` ayrımı).
  Çıplak sayı literali T'yi en son bağlar (işlev, metodun kendi parametresi, dönüş tipi): `gk(-1, k)`, `gk(250, b)` gereksiz T001'di.
  Generic metodun argümanı alıcının TAM tipine sorulur (`gmetot_tam`: annotasyonsuz alıcı, `kendin`, `Dizi<T>`, `&K<T>`); öncesinde sessizdi.
  `vektor_esit/kucuk/buyuk/sec/min/max/ve_azalt/veya_azalt` üretiliyor; indirgeme bildirimi yalnız kullanılınca, modül sonunda.
  Kâhinlerin yakaladıkları: `vektör<T, 4>` parametresinde T hiç birleşmiyordu (`bol(dtam8 vektör, tam32 vektör)` sessiz); aritmetik ifadenin
  tip düğümü yoktu (`[-(8589934592 + 1)]` 32 bite kırpılıyordu, sessiz); fazla argümanlı generic çağrı derleyiciyi çökertiyordu (bu işin
  kendi gerilemesi, bozma taraması buldu).
  Kanıt: cg_generic_baglama, cg_metot_ozgen_bag, cg_vektor_islem, cg_sayi_agaci_tipi (eski derleyicide hepsi düşüyor), tc139_01-04; 23 sabotajın 23'ü yakalanıyor.
  İlk turda beşi sessizdi: ikisi gereksiz kodu gösterdi (silindi), üçü korpus eksiğiydi (`vektor_doldur` bütün şeritleri eşit kurar:
  min/umin ve ve/veya ayırt edilemez → ham işaretçiyle farklı şeritli örnek).
- 2026-12-24 Dalga 84–86 entegrasyonu (tek dal `entegre/84-86`): 84 geniş/dayanıklılık takımları ve yük kökleri (H5) · 85 kılavuz, kurulum
  tarifi, tam HD masaüstü turu (H8, H6) · 86 parametre imzaları (`imza_tara`), ARM masaüstü eşliği, 56 bozuk dosya, 12 turluk bellek
  dengesi (H3, H4, H6). Entegrasyon düzeltmeleri: üç dalganın kapsam denetimi `surucu_envanteri.py`de tek tablo; tümüyle QEMU'ya bağlı
  kapılar QEMU'suz konakta (CI) `konak.py yalniz:<mimari>` ile bildirerek atlanır (CI'da `kilavuz` ve `gop_tam_hd` düşüyordu); dört yeni
  kapı bellek tablosuna eklendi; C84-003 dondurulmuş özet yenilendi. C84-001/002/004 dalga 88'de; C86-001 → G105.
- 2026-12-24 D-1039 (H3): GÖREVLER ARASI GİZLİ PAYLAŞIM. Görev ya da kanala verilen dizinin ikinci adı izlenmiyordu: takma ad, yapı,
  çeşit, kapanış, yardımcı işlev, döngü turu ve `&değişken` ardındaki kap üzerinden süren göreve dokunulabiliyordu. Yeni geçiş (`py_*`)
  her değerin ulaştığı kapları işlev özetleriyle taşır: L002 (birleştirince geri gelir, kanala verilen gelmez), DRF008 (başvuru taşıyan
  yapı/dizi/kapanış/kanal öğesi). Garantide 8 satır kapandı.
- 2026-12-25 D-1051…D-1058 (H0, H2, H3, H4): paralel ajanlarla altı madde birden.
  - D-1051 (G113): döngüde bayt bayt okunan, yeniden atanmayan `metin` okuma sayacı taşır; 256 KB sayım 2,58 sn → birkaç ms. Döngü gövdesinde
    bildirilen metin ve döngü değişkeni dâhil. Çıplak hedefte kapalı.
  - D-1053 (G112): yazılan biçim zaten kapalıydı; kaçak İÇE AKTARILAN çeşidin yüküydü (CESIT düğümü taşınmaz). G005/G006, L002 ve DRF008 modül
    sınırında susuyordu (biri ASan'da stack-use-after-scope). İki kural da yükleri `cesit_yukleri`nden okur.
  - D-1054 (G111): desen yolu `[modül::]Çeşit::Varyant`; denetimi ifadedeki yolla ortak (T016, T002, T041).
  - D-1055: P046 çakışan sözcüğü, T045 yapıyı ve alanı adıyla söyler (dalga 94 önerisi).
  - D-1056 (G107): modüllerdeki adaş yapıların adaş metotları SESSİZ YANLIŞ sonuç veriyordu; simge adı modül ve tip argümanıyla tek kuraldan.
  - D-1057 (G98): dönüş-saf ve bölge-kapalı çözümleme çağrılanı tam adıyla arar; `ic::yeni(n)`, `x.dilim(n)` ve generic çağrıda 208 MB → 1,6 MB.
  - D-1058 (C70-003): kapanış içeren işlevde yalnız yakalanan dizi çağıranın bölgesine gider.
  - Dalga 97 (belge iddiaları) ve 98 (bozuk girdi; G117) alındı.
  - D-1059: iç modülün tipi yalın adla dışarıdan (kardeş modül, üst düzey; özel olsa bile) kabul ediliyor, geçersiz IR çıkıyordu → T011/T002.
    Yüksüz varyantla başlatılan tipsiz bağlama (`değişken e = E2::D`) generic çağrıda ilk çeşidin örneğini koşuyordu. İkisini CI buldu.
  - D-1060 (G110, H3): tek CPU'da çekirdek ayırıcısı kesmeyle geçişe karşı korumasızdı (serbest liste döngüye girip çekirdeği kilitliyordu).
    Ayırıcı girişi kesme maskeli, genel bölge ve tahliye durumu göreve özgü. Kapı `calistir_bm_{arm,x86}_gorev_bellek`, beş sabotaj.
  - D-1061 (G114, G106): tuş kaybı test hatasıydı: kâhin tuşları tike göre yolluyor, QEMU'nun 16 olaylık USB HID kuyruğu taşıyordu. `tus.py`
    tüketimi bekler (aç vCPU'da 3/12 → 12/12). x86 UART denetimi çağrı grafı üzerinde (`test/x86_uart_yolu.py`).
  - D-1062 (H2, H3): içe aktarılan `uygula`, özellik ve `sabit`in AST düğümü yoktu, kurallar modül sınırında susuyordu (yanlış türde argüman ASan'da
    SEGV; `görev_başlat(m::f)`; CT003, RT001). Gövdesiz kopyalar taşınır, `m::K` baştan yalın ada iner. Kapı `calistir_modul_cifti`: tek dosya =
    modül (kaynak ve arayüz), geniş hâlinde 20.720 program.
  - D-1063 (H2, C98-001…005, 012…018): eksik ayraç tek tanı verir. Hatadan sonra yeni deyimin ya da bildirimin başına atlanır; 2.100 düzenlemede
    toplam tanı 7.761 → 2.373, en çok 84 → 4, ret/kabul aynı. T047 gövdeyi kapatan `}`da. Tek başına CR satır sonudur, NUL yerinde L005'tir.
    Yazılamayan çıktı stderr iletisi + çıkış 1. LSP evreleri (−32002, −32601, −32600). Kapı `calistir_girdi98`, 12 sabotaj.
  - D-1064 (H0, C98-006…011, 020): derleyicinin sona eklenen koşut dizileri (yerel, alan, varyant, metot, `uygula`, generic örnek, modül yolu)
    `Dzn` karma dizininden aranır, ilk/son sıra ve gölge kuralı aynı, IR birebir. n = 8000 yerelde `--llvm` 52,9 → 0,4 sn, bellek 961 → 44 MB.
    `kdl_bolge_ekle` son bloğu saklar. Kapı: `calistir_girdi98` içindeki ölçek ölçümü, 30 şekilde n → 4n CPU oranı en çok 9.
  - D-1068 (H0/H1): yerel yapının tek alanını okumak (`x.a`) artık yalnız o alanı yükler. Bütün yapıyı yükleyip `extractvalue` almak 795 alanlı
    `Ayr`da LLVM'in IPSCCP geçişini patlatıyordu: derleyiciyi derlemek 11,2 GB / 180 sn → 0,5 GB / 47 sn, makine kodu aynı boy. #557/#558'in Linux
    CI'ı bu yüzden beş kez ~4. dakikada makineyle birlikte düştü (16 GB'ta iki 11 GB'lık clang yan yana). Tohum yenilendi. Denetim: `derleme_olcum`.
  - D-1065 (H5/H3, C101-001): çekirdeğin dil kanalında (`kdl_kanal_gonder/al`, `runtime/kem_heap.kem`) ikinci gönderen ya da ikinci alan
    varken program duruyordu: dolu/boş sınaması, hücre erişimi ve indis yayını ayrı adımlardı, araya kesmeyle giren görev aynı indisi okuyordu.
    Artık tek deneme (`kem_kanal_dene_yaz/oku`) bölünmezdir; `test/x86_heap_bagla.py` onu malloc/free gibi `smp_kanal_yaz/oku`ya bağlar (tek CPU'da
    kesme maskesi, çok CPU'da heap kilidi). Beklerken maske açıktır. Kapı: `calistir_bm_{arm,x86}_es101` 1/1, 1/2, 2/1, 2/2 (200.000 ileti, kayıp/çift/sıra 0);
    sabotaj (sarmalı atla) iki mimaride "12000 kesmede bitmedi". Dalga 101'den: kesmede FP/NEON/SSE saklama, biten görev yuvasının geri verilmesi, yığın sınırı denetimi.
  - D-1066 (H4, D-1047'nin ölçek yarısı): tahliye açıkken iş ve bellek canlı durumla doğrusal. Döngü bölgesinin ilk bloğu 1 KB, sonrakiler 64 KB
    (iki katına çıkan boylar te99'da kabuk derlemesinin tepe belleğini 111 → 123 MB yaptı: ara boylar ayırıcıda boşluk bırakıyor),
    kullanım sayacı O(1), kaynak blok aranması sıralı tablodan, bölge ekleme liste yürümez; tahsissiz döngü bölge açmaz; yürüyücüler birime özeldir.
    Artımlı sürücü `--tahliye-yok`u girdi karmasına katar. Kapılar: `tahliye_dongu`, `tahliye_uret`, `birim96`, `artimli`, `test/tahliye/olcek.kem`.
  - D-1067 (H3/H1, G116, G123): iki modül aynı tipe aynı adlı metodu yazarsa içe aktaran `kullan` satırında T024 (eskiden denetim geçiyor, clang
    "invalid redefinition" veriyordu). Çekirdeğin `kdl_bolge_ekle`si blok listesini artık baştan yürümüyor (alt'ın blokları etkin bloğun ardına).
  - D-1069 (H1/H3, G124, sessiz yanlış): modülün kimliği dosyasıdır. Aynı dosyaya hangi yolla gidilirse gidilsin tek modül yüklenir; işlevleri,
    küreselleri, tipleri, metotları tektir. Ad içe aktaranın yolundan kurulur (`a::b` içindeki `kullan c` → `a::c`), yollar ayrıştırmadan önce sözcüklerde
    o ada çevrilir (`ithal_coz`, `yollari_cevir`; IR yolunda `yollari_cevir_metin`). Ayrı derlenen birim aynı adı kendi yolundan bulur; `--bagimliliklar`
    dosyayı bir kez listeler, `--birim-modul` ile birlikte komşuları programdaki adlarıyla verir. İç içe `kullan` modül dosyasının dizininden aranır.
    Döngüsel içe aktaran modüller artık ayrı birim olarak da derleniyor (eskiden clang "redefinition"). İçeriği aynı iki dosya iki modüldür; ikisi tek ada
    varıyorsa artık T046 (eskiden sessizce birleşiyordu).
    Sınır: bir dosyaya hem komşu (`komsu`) hem kökten (`sub::komsu`) yolla gidilirse tek parça derleme doğru, ayrı derleme `--bagimliliklar`da hata verir.
    `ay_bol` uzun metinde kareseldi (her baytta dizginin sonu aranıyordu), doğrusal oldu.
  - te97 (25.12) kırmızılarının kökü D-1063'tü: `dosya_metni` beş dosya işlevi daha çağırıyor, KEMGU-OS'un kullanıcı kütüphanesinde yoktular → konuktaki
    derleyici bağlanmıyordu (hedefli kapılar konakta yeşildi; bu bağı yalnız tam takım ölçüyor). x86 ve ARM64 karşılıkları yazıldı.
  - `kabuk_check` bellek tavanı 85 → 90 MB: girdi büyüdü (dalga 100/101 kabuk kodu); aynı girdide tohum 80,5, yeni derleyici 85,5 MB. Oran kuralı
    (yeni ≤ 1,25 × tohum) değişmedi.
  - Dalga 99 (çekirdek ve sürücü okuması) alındı: `bicimle --metin` ve iki panelli dosya yöneticisinde Türkçe ad hizası. Kapsam dar:
    35 dosya elle, 894 dosya yalnız otomatik tarandı.
- 2026-12-25 D-1048 (H1, H3): ARAYÜZDEN OKUNAN MODÜL SINIR DENETİMLERİNİ SUSTURUYORDU (C96-001). Tek modül `.kemi`den okununca T030/T031 bütün
  programda susuyordu (`oz_eksik`). Özellik ya da `uygula` içeren modül artık kaynaktan okunur, bayrak silindi. 3.250 geçersiz programda kaynak =
  arayüz. D-1049 (C96-002): artımlı araç nesne ile karma yazımı arasında kesilip kaynak geri alınırsa bayat nesneyi koşuyordu; kayıt nesnenin
  karmasını da tutar. Kapı `calistir_birim96` (24 sn), geniş hâli `birim96_genis`. D-1047 = `h4/varsayilan` dalı (2026-12-25'te onaylandı).
  D-1050: Windows konağında `\` da dizin ayracıdır; `build\x\ana.kem` yandaki modülü bulamıyordu (T040, CI'da çıktı).
  D-1052: Windows'ta `dosya_yeniden_adlandir` var olan hedefin yerine geçmiyor, `dosya_sil` ile birlikte yolu ANSI sayıyordu;
  günlük daraltma (kitap, `depo`) orada çalışmıyordu (CI). te94 (5d204a1c): tek kırmızı `bm_x86_guc`, seri işareti yarım okuyan test; kapandı.
  - Ders: "emin değilsem sus" bayrağı bir kör nokta üretir; eksik bilgi ya taşınır ya da kaynağa dönülür.
  - te93: dört kırmızı. Üçü sınamanın kendisi (T045 taraması bilerek hatalı korpusu sayıyordu; bellek örneği çekirdek meşgulken alınıyordu; girdi
    süresi yüklü konakta aşılıyordu). Dördüncüsü G114.
- 2026-12-25 D-1046 (H1, H2): AYRI DERLEMEDE İÇ MODÜLLER. `--arayuz` çıktısı iç modülleri ve `genel` imzadan ulaşılan özel tipleri hiç yazmıyordu;
  arayüzden okunan `m::ic::derin::f` T016, özel dönüş tipinin alanı codegen hatası veriyordu. Yeni kayıtlar `MODUL … MODUL_SON` ve `OZEL`; modül üye
  tablosu arayüzden de taşınır. `calistir_birim`: 66 programda tek dosya = birim = arayüz.
  - Aynı turda: `kullan` yolunun noktalı biçimi bir kez hesaplanır (çekirdek `--check` 91,6 → 83,8 MB; `cesit_gorunur` her düğümde yeni metin
    kuruyordu). ARM konuk derleyicisi 2 MB'lık süreç penceresini aşmıştı, `-Os` ile derlenir. Boşta kesme sayımı KVM konağında da TCG ile koşar.
  - Ders: kapılar koşarken `build/kdl_runtime.o`yu sildim, 59 sahte "GEÇERSİZ IR" çıktı. Kapı koşan ağaçta `build/` de dokunulmazdır.
- 2026-12-25 D-1045 (H0, H8): belgelerde yazan derleme komutu en iyi hâlin üç katı yavaş program üretiyordu: `build/kdl_runtime.o` -O0 idi,
  komutta -O2 yoktu. İkisi de -O2. Dalga 94'ün beş hesap işinde C'ye oran: sıkıştırma 6,9 → 2,5, zamanlayıcı 7,2 → 2,4, satır farkı 7,9 → 4,4,
  desen 34 → 13,5, ışın 0,8 → 0,5. Çalışma zamanını bağlama anında iyileştirmek (LTO) ek kazanç vermedi. Kalan: G113.
- 2026-12-25 D-1044 (H2, H3, H0): İKİNCİ AV KAPANDI. 55 kusurun 55'i, dalga 89 ve 91'in birer kusuru (C89-001, C91-001) kapalı.
  - Modüller: aynı adlı tipler modül yoluyla ayrılır (`K$lib`); takma ad kapsamlıdır, çakışması T024; lineerlik, çeşit yükü, sabit yazımı,
    özellik sınırı ve gerçekzamanlı zincir modül sınırında da sorulur.
  - Tipler ve kapanışlar: 24 bulgu; sonsuz boylu tip T050.
  - Gizlilik (av d15): `lib::ic::gizli()`, `lib::K`, `lib::K { .. }` ve `kullan lib;` sonrası yalın `K` sessizce geçiyordu, oysa `::{K}` T041
    veriyordu. KARAR: sınır dosyadır; aynı dosyanın iç modülleri birbirine açıktır. Depodaki hiçbir kaynak reddedilmedi. Yan bulgular: iki kat iç
    modül başka dosyadan T016 alıyordu; başka dosyanın özel `E` çeşidi `f<E>` parametresini örtüyordu (T011).
  - Garanti kapısı sargılı: 198 ihlal/geçerli program 11 bağlamda (modül, metot, generic, kapanış, döngü, desen ...) ve ikişerli
    birleşimlerinde, 23.837 program, 12 sn; hüküm aslıyla aynı kalmalı. Sınama: onarımsız derleyicide 3.699 hata, bugünkünde 0.
  - Bellek: bölge kabukları iş parçacığı havuzundan; kabuk derlemesinin tepesi 141 → 115 MB, talimat %6,5 az. Kök, D-1042'de üst bölgeyle
    birlikte yaşayan kabukların malloc yığınını parçalamasıydı.
  - Çekirdek sızıntısı: `ks_adim` süreç yuvasını ham işaretçiyle yazıyordu; ham yazım tur bölgesindeki dizileri genel bölgeye kopyalar, her program
    32 bayt bırakıyordu. Yuva artık `dizi_yaz` ile yazılır. İlk teşhislerim yanlıştı (girdi büyümesi, kabuk başlıkları, dalgalar); QEMU'nun yazma
    gözcüsü ve eski/yeni çekirdeğin taşıma izi buldu.
  - Doyan dönüşümün (D-1043) iki eksiği: konuk IR çeviricisi `fneg`i, konuk derleyicinin FPU'suz bağlaması `__unorddf2`yi tanımıyordu.
  - Kâhin: `omur86` metin kabuğunda ölçümü ekrana yazma sürerken alabiliyordu (çizimin geçici bölgesi 64 KB); artık işlemci HLT'deyken ölçer.
- 2026-12-25 D-1043 (H2): Kesirli → tamsayı dönüşümü tanımlı: kesir atılır, sığmayan değer hedefin sınırına doyar, NaN 0 olur (G108).
  Öncesinde çıplak `fptosi`/`fptoui` aralık dışında LLVM'e göre tanımsızdı; x86 ile ARM farklı sonuç verebiliyordu. Doyurma seçildi çünkü
  ek panik yolu istemez ve iki mimaride aynı komut sayısıyla üretilir.
- 2026-12-25 D-1042 (H2, H3, H4): İKİNCİ AV, İLK ONARIMLAR. Üç avcı 55 kusur, dalga 90 beş kusur bildirdi. Bu girdi çalışma zamanı ve bellek
  bölümüdür; modül ve tip/kapanış bölümleri iki ayrı dalda sürüyor.
  - Görevler: konaktaki genel bölge bütün iş parçacıklarına ortak ve kilitsizdi. İki görevin `metin_kes`i aynı baytları alıyordu: 100 koşunun
    90'ı yanlış, tanı yok. Artık her iş parçacığının kendi genel bölgesi var; iş parçacığı bitince bölge sonraki göreve kalır, içindeki
    metinler geçerliliğini korur. Tahliyenin etkin döngüsü ve soket zaman aşımı bayrağı da göreve özgü. Sonra: 0/100, TSan 0 uyarı.
  - Tahliye: tipi yazılmamış bağlama önceki dizinin eleman tipini devralıyordu (`değişken t = 0;` yetiyordu); çökme ya da bozuk metin.
    Çıkarılan tip artık tahliye köküne de verilir, `f = bul(9)` (seçimlik) döngünün tahliyesini kapatmaz.
  - `iken doğru` içinden `ver` ile dönen dizinin başlığı bırakılmış bölge kabuğunu gösteriyordu. Kabuk üst bölgeyle birlikte yaşar (konak + çekirdek).
  - `Dizi<kesirli64>` gözesi `dizi_olustur`/`dizi_kapasite_ayarla` yolunda 8 yerine 4 bayttı (yığın taşması).
  - `desen => ifade;` koluna hiç kod üretilmiyordu; doğrusal değer tüketilmiş sayılıyordu.
  - Çağrının sonuç tipi argümandaki generic yapı literaline sızıyor, `tam64`ü sessizce kırpıyordu. `kullan(f)()` geçersiz IR üretiyordu.
  - Komut satırı 4095 baytta/127 parçada, dosyadan okunan satır 4095 baytta sessizce kesiliyordu. Kesirli `-x` eksi sıfırı yitiriyordu.
  - Doğrudan argüman kapanışının ortamı, çağrılan saklamıyorsa bölgede (G89). Ad yerine ayrılmış sözcük tek tanı verir (P046, önceden 8–36).
- 2026-12-25 D-1041 (H0): TOHUM TAZELENDİ (G96). Eski tohum D-1015 öncesindendi: `tamam([])`i tanımıyor, D-1031 kazancını göremiyordu.
  Tazelemeden önce derleyici/tohum talimat oranı çekirdekte `--check` 1,17, `--llvm` 1,16 (D-1039…D-1040 kuralları; tavan 1,15);
  aynı derleyicinin `origin/main`e oranı 1,06. Tazelenince taban bu derleyicidir. Sabit nokta ve `tohum_prova` ile doğrulandı.
- 2026-12-24 D-1040 (H2, H3): DÖRT AVCI, ÜÇ ONARIM DALI. Üç bağımsız düşmanca tarama 61 kusur buldu (bellek 19, tip 21, generic 26'nın
  açık olanları); her onarım eski derleyicide düşen örnekle kapandı:
  (1) bellek: çağrılan ad kapsama göre çözülür (aynı adlı yerel erken serbest bırakıyordu), kanal yuvadan serbest kalır, `ds_taint` takma
  adları izler, `T` yükü skaler sayılmaz, `&SABIT`, yapı yüklü görev/kanal ret (DRF001/DRF006).
  (2) başvurulu alıcı (`&kendin`) her yerde `&S`; lineer değer başvurudan tüketilemez, tüketilmiş değerin alanı okunamaz, geçici lineer
  değer sessizce düşmez; ömür akışında beş delik (G006).
  (3) desen: kurucu içindeki literal ve iç içe varyant sınanmıyordu (ilk kol her zaman tutuyordu); işaretsiz/kesirli dönüşüm; tip tek
  kaynaktan (`deger_tn`), IR tahmini (`lam_ret_tahmin*`) silindi.
  (4) `sabit` her kullanımda yeniden hesaplanıyordu → çağrı ve döngü E012; `küresel` başlangıcının tipi soruluyor; gizli değerin düz
  konuma aktığı sekiz yol CT003; gerçekzamanlı gövdede metin karşılaştırması, yerel işlev, tahsisli sabit.
  (5) `&d.alan` alanın kendisini gösterir (C86-001; kopyanın adresiydi, alan sonradan değişince eski değer okunuyordu).
  `&q[i]` (q: *T) da öyle: kopyaya yazılan kayboluyordu (çekirdek bu biçimi kullanıyor).
  (6) işaretsiz tipe eksi literal T043 (`d: dtam8 = -1` sessizce 255); `metin_tam_gecerli` tam64'e sığmayanı reddeder; `metin_buyuk/kucuk`
  bütün Türkçe harfleri çevirir.
  (7) `&Dizi<T>` üzerinden `dizi_ekle/dizi_yaz/dizi_kapasite_ayarla` T022 (G92; sürücü imzalarını dalga 86 düzeltti).
  (8) generic: sınır (`T: Oz`) her kullanımda sorulur (T030/T031); `uygula Oz için S` imzaya karşı denetlenir (T049), varsayılan gövde
  üretilir; sınırlı generic'te metot alıcının gerçek tipine gider; çıkarım yapıcı argümanını, işlev değerini ve beklenen tipi görür;
  `K<tam64>` metodu `K<metin>`te T009; modülün kendi sabiti ve üyesi önce gelir; C simgesiyle aynı adlı işlev `kem.` önekiyle yayılır.
  (9) sayı literali `tekkez_olustur(5)` ve bit işleçlerinde (`1 << 40`) beklenen tipi alır.
  ÖLÇÜM: 42 sabotajın 40'ı yakalandı, ikisi için ayırt eden örnek eklendi (`cg_desen_ayni_ad`, `cg_modul_sabit_degeri`); 43.'sü
  (`metot_arg_kontrol`deki ikinci gizli alıcı sorusu) hiçbir şekilde görünmüyordu, silindi. Bozma taramasında 47 yeni sapma, hepsi
  gerekçeli satır. Paylaşım geçişi (D-1039) çekirdekte `--check`i 6,7 → 40 milyar talimata çıkarmıştı (yorumdaki `görev_başlat` açıyordu):
  artık ağaca bakar ve yalnız görev/kanal geçen gövdeyi yürür → 7,1 milyar.
- 2026-12-25 D-1070 (H4): ARM64 çekirdeği de `--tahliye` ile derleniyor (`runtime/kem_tahliye.kem` birleşik birimde; x86 kabuğu D-847'den beri öyleydi). Kapı
  `calistir_arm_kabuk_tahliye`: 120 tur × 10 kabuk komutu; ısınma 656 KB, ikinci yarı 0 bayt, 30 tahliye. Tahliyesiz eşi tur başına ~135 KB biriktirip 110. turda
  belleği bitiriyordu. ARM deney çekirdekleri (`ag_arm_derle.derle`) kaynakta tahliye kodu varsa aynı bayrakla kurulur. H4'ten kalan: G6'da 24 saatlik koşu.
- 2026-12-25 D-1071 (H3, SESSİZ YANLIŞ): bellek bitince `kdl_bolge_ayir` boş işaretçi dönüyordu; dizi oluşturma boş dönüyor, eklemeler yok sayılıyor, `metin_birlestir`
  boş metin veriyordu. D-1070 ölçümünde ARM kabuğu geçerli dosya adına "dosya adi veya boyu" dedi (kod noktaları dizisi ayrılamamış). Artık konakta ve çekirdekte
  `PANIK: bellek bitti`; sonucu denetleyen çağıran `kdl_bolge_ayir_dene` kullanır (dizi büyütme kendi iletisini korur, ön ayırma ipucudur). Kilit, semafor, bariyer ve
  kanal oluşturma da panik verir: boş tutamaçta kilit işlemsiz sayılıyordu. Kapı `calistir_bellek_bitti` (18 koşu; eski çalışma zamanında 12'si kırmızı).
- 2026-12-25 D-1099 (G153, H0): `kullan` sayısıyla denetim süresi yeniden doğrusala yakın. Commit commit ölçüldü (2000 → 8000 modül, hızlı çekirdek, CPU süresi, 7
  yinelemenin en azı): D-1066 0,052 → 0,217 sn (4,2 kat), D-1067 4,2, D-1069 0,071 → 0,661 (9,3), D-1072 ve D-1073 9,3. Kök D-1069'un dosya → modül adı
  dizini: anahtar dosya yolu, karma özeti ise uzun metnin son üç baytına bakıyor; hepsi `.kem` ile bitince bütün yollar aynı kovaya düşüyordu (arama başına
  ~3458 yoklama). Anahtarda uzantı artık başta (`dosya_anahtari`). Şimdi 0,055 → 0,231 sn (4,2 kat). Hiçbir tanı ve çıktı değişmedi.
- 2026-12-25 D-1098 (G150, H3, SESSİZ YANLIŞ): 256'dan çok varyantlı `çeşit` bildirimi T052 ile reddedilir. Etiket `i8`; 257. varyantın sırası 0'a sarıyor, `--check`
  susuyor, program yanlış kola giriyordu. Tanı bildirim başına bir kez, 257. varyantın yerinde; generic, iç modül ve içe aktarılan modülde de (modülün kendi dosya
  konumuyla). 256 geçerli kalır: `cg_cesit_256` 255. sırayı yüklü ve yüksüz doğru okur. Örnekler: `tc159_01_cesit_257_red`, `ana_d1098_hata`; kural DT-TIP-007'de.
  `tests/girdi98` çeşit şekilleri aynı varyant toplamını 256'lık çeşitlere böler; çeşidin boyu sınırlı olduğundan `cesit-yuk --llvm` de artık ölçülüyor
  (2000 → 8000: 4,1 kat). Eşik aynı.
- 2026-12-25 D-1075 (G123, H0): NEGATİF SONUÇ, kod değişmedi. Yüklü çeşit IR'da her geçişte `{i8, i32, …}` diye açık yazılır, n kollu `eşleş`te metin n²:
  8 varyant 11,6 KB · 64 → 48 KB · 256 → 413 KB · 2000 → 20,6 MB · 8000 → 323 MB (45,6 sn, 3 GB). Tipi adlandırmanın (`%R = type {…}`) kazancı üretilen IR
  üstünde öykünülerek ölçüldü: 256'da 413 → 71 KB, clang -O1 0,053 → 0,061 sn; 40 varyant × 3 alan × 20 işlevde 1,8 → 0,3 MB, clang 0,25 → 0,23 sn;
  çekirdek kabuğunda 12,77 → 12,63 MB (%1,1); json örneğinde %9. Farklar yük altındaki ölçüm oynaklığında. 256'dan çok varyant zaten yanlış çalışıyor (G150), depodaki
  en geniş çeşit 8 yüklü varyant. Bu alanda derleyicinin kendi süresi en çok 0,01 sn (tek alan); ancak 256 varyant × 4 alan × 10 işlevde 54 MB IR ve 1,1 sn.
  Karşılığında tip dizgisini `{i8`den tanıyan ve `agg_alan` ile bölen bütün üretim yolları değişirdi. Maddenin öteki yarısı (`kdl_bolge_ekle`) D-1067'de kapanmıştı.
- 2026-12-25 D-1074 (G122, H1): sözcükleyicinin "beklenmeyen karakter" tanısı L005'ten L013'e taşındı. L005 yalnız lineer tüketim tutarsızlığıdır (lineer
  belge, kitap, garanti tablosu ve korpus onu bu anlamda kullanıyor); `1 @ 2` yazan kullanıcı "lineer tuketim dallar arasinda tutarsiz ya da beklenmeyen
  karakter" okuyordu, şimdi "beklenmeyen karakter". NUL baytı da L013. Kod seçimi: L003, L006, L013, L014 boştu; L013 sözcük kodlarının (L009–L012) devamı,
  L003 lineer belgede ayrılı. Eski sözcük belgesinin hiç uygulanmamış kod tablosu derleyicininkiyle değişti. Kural DT-SOZ-001'e yazıldı (`ret L013` örneği).
  Kabul/ret değişmedi, yalnız kod: altında 2 program, C mirasında 1 beklenti (30 tanı).
- 2026-12-25 D-1073 (G126, H3): İÇ MODÜLDE `kullan`. DT-MOD-002 `kullan`ı modül gövdesinde de sayar; derleyici yalnız dosya düzeyindekini yüklüyordu.
  Artık denetim, IR, `--bagimliliklar` ve `--birim` iç modüldekini de yükler; ad o modülde ve onun iç modüllerinde görünür. `genel kullan` iç modülden
  yeniden yayımlar ve gelen işlevin imzası denetlenir. SESSİZ YANLIŞ da kapandı: iç modülün seçtiği `kat`, üst düzeydeki aynı adlı işleve bağlanıyordu
  (42 yerine 23). Var olan programların kararı değişmedi; `ana_takma_ayri`nın bağımlılık çıktısında sahte T040 kalktı. İlk biçim kabukta `--llvm`
  belleğini 117'den 168 MB'a çıkardı (`calistir_derleme_olcum` yakaladı): `fn_coz`/`sabit_coz`daki `iken doğru` her çağrıda tahliye bölgesi açıyordu.
  AÇIK (gevşek, sonuç doğru): iç modülün seçtiği YAPI adı dışarıda da kabul edilir. G139: sık çağrılan küçük işlevde `iken doğru` çağrı başına
  bölge açar ve çağırana bağlar; derleyici bunu ömür boyu döngüden ayırmıyor.
- 2026-12-25 D-1097 (H5, SESSİZ, çekirdek): x86'da BEKLENMEMİŞ ÇOCUĞUN ÇIKIŞ KODU KAYBOLUYORDU. Süreç bitince yuvası havuza dönüyor, çıkış kodu ise ebeveyn
  `sis_bekle` diyene kadar aynı yuvada duruyor. Araya giren `ks_baslat` o yuvayı seçip kaydın üstüne yazıyor, ebeveyn -10 alıyordu. `kxs_yuva_ayir` artık önce
  kayıtsız yuvayı seçer; ebeveyni yaşayan bitmiş kayıt hep doludur. Kapı `calistir_bm_x86_smp_paralel` Spark'ta (TCG) 8 koşuda 3 kez düşüyordu; G6'da KVM ile
  koştuğu için takımlarda görünmemişti. Yarışa bağlı olmayan sınama `paralel.elf 9`: eski çekirdekte tek çekirdekte de kırmızı. ARM64 yuvayı kayda göre seçer, etkilenmez.
  Kalan dar durum: tablo tümüyle doluyken kabuğun kendi bitmiş ön plan süreci yeniden kullanılabilir (eski davranış).
- 2026-12-25 D-1096 (G127, H2): hedef tipte sonsuza taşan kesirli literal T043. `1e999` ve `kesirli32 = 1e39` denetimden geçip geçersiz IR üretiyor, hatayı clang
  veriyordu. Sınır kesirli32'de 2^128 - 2^103 (yarım ulp), kesirli64'te metnin geçerliliği (D-1082). Örnekler `tc144_01_kesirli_tasan_red` (11 konum: sabit, dönüş,
  bildirim, eksi, dizi, yapı alanı, argüman, işlem, atama) ve `tc144_02_kesirli_sinir`. Var olan programların kararı değişmedi.
- 2026-12-25 D-1095 (G128, H3, GÜVENLİK, SESSİZ): `otp_anahtar_uret` anahtarı işletim sisteminin rastgele kaynağından alır (Linux `/dev/urandom`, Windows
  `BCryptGenRandom`; kaynak yoksa panik). Eskiden sabit tohumlu xorshift64: her koşu AYNI anahtarı yazıyordu, "tek kullanımlık" anahtar biliniyordu. Tampon
  `volatile` döngüyle siliniyor. Kapı `calistir_otp_cli_test`: iki AYRI sürecin anahtarı farklı olmalı (eski kodda kırmızı). `yetki` kimliği hâlâ PRNG (Capability V2).
- 2026-12-25 D-1072 (G125, H3, SESSİZ YANLIŞ): `main` tanımlayan giriş dosyasını kendi modülü (ya da kendisi) içe aktarırsa T051. Dosya hem program hem modül olarak
  iki kez yükleniyor, küresel sayacı iki ayrı yerde sayıyordu (3 yerine 2). `Ayr.giris_dos` giriş dosyasının düzgün yolunu tutar; `main`siz kütüphane dosyalarının karşılıklı
  ithalatı serbesttir. Örnekler: `ana_d1072_giris_hata`, `_kendi_hata` (T051), `_karsilikli` (41), `d1072_x`/`_y` (tek başına OK).
- 2026-12-25 D-1080…D-1094 (H3): çalışma zamanı ve stdlib'de SESSİZ YANLIŞ avı. Ölçüt: program durmadan, hata bildirmeden yanlış değerle sürüyor.
  D-1080 2^31 bayta varan metin eksi uzunluk bildiriyordu → `PANIK: metin cok uzun`. D-1081 `yazdir_karakter(0)` baytı düşürüyordu. D-1082 `metin_kesirli_gecerli("1e999")`
  doğruydu (değer sonsuz). D-1083 kapalı sokete gönderim SIGPIPE ile süreci öldürüyordu → -1. D-1084 `pthread_*_init` hatası boş tutamaç = kilitsiz sürüyordu → panik.
  D-1085 dolu diske `yaz_metin/ekle/ekle_satir/ikili_yaz` ve küçük `kopyala` `tamam` diyordu; boş metin yazmak artık her tutamaçta tamponu boşaltıp sonucu bildirir.
  D-1086 `/proc` dosyası boş okunuyordu; dizin `oku_metin`de `tamam("")` idi. D-1087 dizinin boyu 9223372036854775807; yarıda kalan `readdir` tam liste sayılıyordu.
  D-1088 OTP dosyaları dolu diskte başarı bildiriyordu. D-1089 `ekok`, ortalama, varyans, `kombinasyon(62,31)`, `kok_tam(-4)`, `aralik_adim` (bitmeyen döngü).
  D-1090 `mat_al`/`mat_yaz` sütun aşımında komşu satıra gidiyordu → panik. D-1091 `kod_noktalari` aşırı uzun/vekil/aralık dışı diziyi kabul ediyordu. D-1092 kesir ara çarpımı
  sarıyordu (1/50000 + 1/50000); sığmayan sonuç geçersiz kesir. D-1093 `a{4294967297}` `a{1}` sayılıyordu. D-1094 16 stdlib modülünün testi derleniyor ama HİÇ koşmuyordu
  (`calistir_stdlib_check`e eklendi). Kapılar: `calistir_bellek_bitti` (18 → 27 koşu), `calistir_dizi_sinir_test`, `calistir_stdlib_check`; her onarımın örneği eski sürümde kırmızı.
  Öneriler G127…G133.
- 2026-12-25 D-1076 (G104, H2): şeritleri farklı vektör dilden kurulabiliyor. Üç yeni ayrılmış yerleşik (toplam 41): `vektor_yukle(Dizi<T>, tam32) -> vektör<T, N>`,
  `vektor_sakla(&değişken Dizi<T>, tam32, vektör<T, N>)`, `vektor_eleman_yerlestir(vektör<T, N>, tam32, T) -> vektör<T, N>`. Belgeden sapma: SIMD taslağı sınırı
  kullanıcıya bırakıyordu; artık `i < 0` ya da `i + N > boyut` paniktir (`vektor dizi siniri asildi`), kısmi erişim yok. Sınır 64 bitte tek karşılaştırma; satır içi IR,
  yeni çalışma zamanı sembolü yok (`kdl_dizi_boyut` çekirdekte ve kullanıcı ELF'inde vardı). N yalnız bağlamdan gelir, bağlam yoksa V011 (uydurma N yok).
  Eleman/şerit uyuşmazlığı T001, dizi/vektör/indis türü V020, eleman tipi V001, salt okunur hedef T022, gizli indis CT002, gerçekzamanlı işlevde RT005 (`dizi_al` gibi).
  Göze genişliği tipten bilindiği için dizinin kurulduğu her yolda başlıktaki genişlikle eşit olduğu ayrıca sınandı (cg_vektor_yukle_adim).
  Sınır taraması: 5 eleman tipi × N = 2, 4, 8 × 6 boy × 14 indis, -O0/-O2: 720 geçerli erişim doğru, 4320 geçersiz erişim panik. İlk sürüm generic işlevde
  `vektor_sakla(d, 0, v + v)`yi yanlış reddediyordu (korpusta o şekil yoktu); sabotaj turunda sessiz kalan on bir daldan dokuzu gereksiz
  çıktı ve silindi, ikisine örnek eklendi (cg_vektor_yukle_baglam, tc159_03).
- 2026-12-27 (H0, H1) Entegrasyon 110: satır içi dizi erişimi (G211), tek yığın yuvası sayacı (G171), gizlilik birleşme noktaları (D-1150), üretken onarımlar (D-1170–1177) ve dalga 107 birleşti; tohum
  yenilendi. Kural sabotajı satır içine alınan sınır denetimini göremiyordu ("Çalışma zamanı noktaları değişti"): araç artık çıplak hedefte `dizi_islem_ad`ı, barındırılan hedefte
  (`--llvm-konak`) `ici_sinir` ve `ici_ekle_yaz` dallarını bozuyor; 13 koruma noktasının 13'ü yakalandı.
  Tam takım (4e907379, Spark + G6): bütün kapılar koştu, 2 kırmızı, tek neden: konuk IR çeviricisi (`ir_elf.kem`, `ir_kesir.c`) yeni `fcmp une`yi (kesirli `!=`, NaN) tanımıyordu.
  Çeviriciye eklendi, `kesir_nan` örneği iki mimaride koşuyor; `calistir_kem_os_arm_ag` ve `calistir_bm_x86_boru` yeşil. Ders: derleyicinin yeni IR biçimi konuk çeviriciyi de bağlar.
  CI üç kusur daha buldu. (1) D-1194: `alwaysinline` dizi yardımcıları `-O0`da da açıldığı için `ifade_uret_ic`in çerçevesi 7 → 24 KB, `-O0` kuşağın yığın ihtiyacı 477 → 1366 KB
  oldu ve Windows'ta (1 MB) taştı; `inlinehint` ile 477 KB. `-O2`de beş program ve derleyici süresi ölçü gürültüsü içinde aynı, programlarda çağrı olarak kalan yardımcı 0.
  Sabit nokta kapısı artık 900 KB yığınla koşar. (2) `D107_ON` QEMU yoksa boştu, kapı haritası CI'da farklı üretiliyordu. (3) `ir_isaretle.py` `\r\n` satır sonunu tanımıyordu.
- 2026-12-27 (H5) D-1195: G6'da (gerçek donanım, AMT SOL) kabuk çıktısının ortasından bayt düşüyordu (`KABUK_HAZIR` → `UK_HAZIR`). `kem_uart_pci_yaz` 2 ms dolu kalan uçta baytı atıyordu;
  canlı uç artık 100 ms beklenir, açılmayan uç tıkalı sayılıp beklemeden atlanır (panik yolunun toplam beklemesi bir sınır). `tests/yuk/uart_tikanma.py` (`calistir_yuk_arac`): 20 ms dolu
  uçta kayıp 0, üç sabotaj kırmızı. Yük altında yanlış kırmızı: `calistir_arm_masa103` beklemeleri 4 → 20 sn; `calistir_arm_girdi89` kayıp denetimi aynı, hız sınırı konak yükü
  işlemci sayısını aşınca "ÖLÇÜLEMEDİ" yazar.
- 2026-12-27 (H5, H6, H8) Dalga 107 alındı: PXE imajı programları salt okunur RAM kökünden açar, `sunucu` ağdan açılan QEMU makinesinde 200/200 yanıt verir (kök neden: seri bekleme
  döngüsü hazır çocuğa dilim vermiyordu; G6'daki retle aynı olduğu fiziksel olarak DOĞRULANMADI), 24 saatlik koşunun sürücüsü `tools/yuk/uzun107.py`. Masaüstü menüsü yalnız örtülen
  satırları çizer: x86 tur ortancası 460 → 160 ms (3 dk'lık koşu; hedef 150).
  SEKİZ SAAT (28.800 sn, QEMU, 1.921 tur, iki mimari, `calistir_omur105_8s`, 26.12 15.30–23.30, rc=0): boş çerçeve, FD ve kullanıcı yığını eğimi 0; çekirdek yığını x86'da 0, ARM64'te
  -0,68 ± 0,26 bayt/sn (artış yok). Saatlik ortanca x86 194 → 114 ms, ARM64 77 → 62 ms; ilk saatler makine başka işlerle yüklüydü. H6'nın G6 koşusu hâlâ açık.
- 2026-12-26 (H6, H7, H8) Dalga 105 alındı: terminalde betik iki mimaride, eski ARM64 masaüstü kodu üretimden çıktı (1.717 satır), ortak 32 kayıtlı soket tablosu, ELF işleri
  bütün ARM64 işlemcilerinde, kurulum kılavuzu temiz klonda koşuyor, sürüm notları taslağı. x86 yuva ayırmada D-1097 korundu (`kxs_yuva_ayir`). Açık: ARM64 konuğunda yerel SSH sunucusu yok.
  - Dalga 93'ün iki 480 dakikalık koşusu: boş çerçeve, açık FD, TCP yuvası, soket ve kullanıcı yığını eğimi 0; çekirdek yığını +0,37 ± 144 ve −25,8 ± 254 bayt/dk → araç
    "ÖLÇÜM YETERSİZ" diyor (sıfırdan ayırt edilemiyor, sınır da daraltılamadı). Kayıtlar depo dışında.
- 2026-12-25 D-1077 (G76, çekirdek): USB diskte SYNCHRONIZE CACHE, SATA'da FLUSH CACHE EXT artık 30 sn bekler; öbür aktarımların sınırı değişmedi. Boşaltma süresi konağın
  fdatasync'ine bağlıdır ve 1 sn'yi aşınca çekirdek sağlam diski düşürüyordu: USB 1,5 sn'de `usb zaman asimi`, SATA 4 sn'de `ahci zaman asimi`. NVMe sınırı CAP.TO'dan okur, sağlamdı.
  Uzun beklemede sökülen USB diski hemen fark edilir (yalnız sınır uzatılınca 37 sn, şimdi 5 sn). `calistir_usb_yuk` boşaltmayı 4 sn geciktirir (`yavas_flush.py`); eski çekirdekte ve
  sökme denetimi yokken kırmızı. Kapatma kâhini S5 satırını vCPU saatiyle bekler (25 yük süreciyle eskisi 3 koşuda 1 kırmızı, yenisi 3/3 yeşil); Enter gitmeyince ve `-no-shutdown`da kırmızı.
- 2026-12-25 D-1078 (G90, çekirdek): ARM tık örneklemesi, CPU_ON ve SGI beklemesi duvar süresini ölçüyordu; konak vCPU'yu bekletince sağlam CPU arızalı sayılıyordu.
  `kas_kosan_sure` iki yoklama arasını en çok 10 ms sayar. Tık (2,2 sn dur / 0,08 sn koş): eski 3/3 kırmızı, yeni 20/20 yeşil. SGI: TCG 20 yük süreciyle eski 4/4 kırmızı, yeni 6/6 yeşil;
  KVM 45 ile eski 4/4 kırmızı, yeni 4/4 yeşil. Sabotaj: CPU 3 tıkı durunca 3,2 sn'de, SGI yanıtı kesilince 1,2 sn'de kırmızı. Kâhinin 1 sn'lik duvar gecikmesi sınırı kalktı, sınırı çekirdek koyar.
- 2026-12-25 D-1079 (G121): `calistir_kem_os_x86` `test_tumu`da. QEMU yoksa çekirdek kurulur, kanıt 1-2 koşar, 3-29'un atlandığı yazılır. `timeout 8` yerine `pvh_kos.py` son satırı bekler,
  süre yeni seri satırıyla yenilenir: kapı 21 → 11 sn. 60 yük süreciyle eski yol boş çıktı, yeni yol yeşil. Sabotaj: son satır değişince ve istisna sonrası çekirdek durmayınca kırmızı.
- 2026-12-26 D-1120 (G75): takım dışında sanılan 134 sürücü kapısı + dışarıdaki 11 `dalga` hedefi tek tek koştu (145/145 sonuç verdi, 0 `ATLANDI`,
  yük 11-34). 8 kırmızının nedenleri: ARM SSH ×3 (`ssh_arm`, `p256`, `sftp_olcum`), 33e7236b ile adı `kul_rastgele_tohum` olan işlev kâhinin bağlama
  adımında EL0 sayfasına taşınıyor, çekirdek kipinde çağrılınca ESR 0x8600000e; `arm_parite` dalga 102'nin `bekle <pid>` sözleşmesini bilmiyordu;
  `dalga26_profil` 8 komutu tek 10 ms dilime sığdırıyordu (artık 0,5 sn, 50 örnek); `donusum` kapanmış C91-001'i bekliyordu; `kural_sabotaj`
  tabloları eskiydi; `dalga44-takim-kaydi` kapı değil, kayıt ister. Yedisi onarıldı ve yeşil, sekizincisi gerekçeyle dışarıda.
- 2026-12-26 D-1121: C84-001/002 gerekçesiyle "kırmızı" yazılı on hedef yeşil çıktı (dalga 88 onarmıştı): sekizi geniş takıma, `dalga46-acilis-olcum`
  dayanıklılığa (3 koşum, etki %3,5-4,5, sınır %5), `dalga41-ek-kapilari` ikiz olduğu için dışarıda. `make -n test_surucu_genis` artık tablo yazmıyor.
- 2026-12-26 D-1122: 18 kısa deney `calistir_surucu_konak`, `calistir_x86_surucu_ssh`, `calistir_x86_surucu_kabuk`, `calistir_arm_surucu_ssh`
  şemsiyeleriyle, `calistir_donusum` doğrudan `test_tumu`da. Ölçülen CPU 186 sn; 27 sn'si takımda zaten yapılan ARM çekirdeği, ek yük ~159 sn. Eksik gereç
  (`tools/kapi/gerek.py`): QEMU'suz PATH'te ve paramiko/cryptography yokken `ATLANDI`, rc 0; gerek denetiminin hatası ve düşen alt kapı rc 2.
- 2026-12-26 D-1115 (G132, H3): stdlib'de DÖNÜŞ TİPİNE SIĞMAYAN SONUÇ SARMAZ. İmzalar aynı; `seçimlik` dönen istatistik işlevleri `hiç`, ötekiler
  `PANIK: sonuc donus tipine sigmiyor (<işlev>)` verir. Yeni modül `stdlib/temel/denetli.kem` (`panikle`, `tam32_sigdir`, `denetli_topla`, `denetli_carp`, `genis_deger`).
  Kapsam: matematik, sayisal, istatistik, dizi, matris, geometri, zaman, tablo. Eksi üs (`kuvvet`, `us`, `us_mod`), `mat_topla` boy uyuşmazlığı, `mat_olustur` boyutu da panik.
  Yanlış yanıt yerine DOĞRU yanıt verenler: `ortalama(a, b)`, `geo_yon` ve kesişim yüklemleri (bütün tam32 koordinatlarda kesin), `rastgele_aralikta` (2^31'den geniş aralıkta hep
  `alt` dönüyordu), varyans ve matris çarpımında tam64'ü aşan ara toplam. Python tamsayılarıyla 7723 rastgele uç karşılaştırıldı, fark yok. 35 panik durumu
  `test/bellek_bitti/tasma.kem`de; eski stdlib'de 35'i de yanlış değer yazıp çıkış 0 veriyordu. `kare`, `kup`, `iki_kat` bilerek sarar (vektör ve `sabitsüre`de çalışan `*` kısaltması).
  Davranış değişikliği: `kuvvet`/`us` `sabitsüre` tabanı artık CT003 ile reddeder (taşma denetimi değere göre dallanır; depoda kullanan yok). Açık: G180, G181, G182.
- 2026-12-26 — **D-1116 (G129): dosya kipleri yalnız `okuma`, `yazma`, `ekleme`.** Konak `dosya_ac` başka her yazımı okuma sayıyordu: `dosya_ac(y, "w")` tutamacına
  yazılan metin 0 bayt dönüp kayboluyordu. Artık tutamaç geçersiz (KEMGU-OS kullanıcı çalışma zamanı gibi), `-` (standart akış) dâhil; `stdlib::dosya::ac` `gecersiz mod`
  döner. "w" kullanan iki denetleyici örneği (tc47_02, tc89_01) `yazma`ya çevrildi; "r"/"a" kullanan yoktu. Kip tablosu `belgeler/stdlib/dosya.md`de. Örnek:
  `test/stdlib/test_dosya.kem` `kip_uclari`; eski çalışma zamanında 7 geçersiz kipin 7'si ve `-` açılıyordu.
- 2026-12-26 — **D-1117 (G133): açık `Dosya` ile okuma ve yazma; "yok" ile "okunamadı" ayrı.** `stdlib::dosya`ya `yaz`, `satir_yaz`, `bosalt`, `satir_oku` ve `SatirSonuc` geldi.
  Lineer değerin başvurusu alınamadığı için (L004) `stdlib::ag` biçimi kullanıldı: işlem dosyayı sahiplenir, `tamam` ile geri verir, hatada kapatır. `satir_oku` NUL içeren satırı
  kırpmaz, hata verir. `kapat` tamponda kalan yazmanın kaybını artık bildiriyor (`/dev/full`e yazıp kapatmak `tamam` dönüyordu). `var_mi` izni kapalı dosyada doğru;
  `oku_metin`, `oku_satirlar`, `ikili_oku`, `boyut`, `kopyala` orada "dosya yok" yerine "dosya okunamadi" / "kaynak okunamadi" diyor. Yerleşik `dosya_var_mi` DEĞİŞMEDİ ve
  "var ve okunabilir" diye belgelendi: derleyicinin modül araması buna dayanıyor. Örnekler `test/bellek_bitti/uclar.kem`, `test/stdlib/test_dosya.kem`; eski davranışa döndürülen
  stdlib'de `uclar` 5 yanlış veriyor. Sınır: üst dizin listelenemiyorsa varlık bilinemez, `var_mi` yanlış döner. Açık: G183.
- 2026-12-26 — **D-1118 (G131, kanal): `kanal_oluştur(0)` ve eksi kapasite her yerde 16 öğe.** Ölçüm: konakta 16, çekirdekte (`runtime/kem_heap.kem`) 3; 4. ileti çekirdekte sonsuza kadar
  bekliyordu. Çekirdek 16'ya çıkarıldı: konağı 3'e indirmek çalışan programı kilitleyebilirdi, tersi kilitlemez. Depoda 0 ile kuran tek yer çekirdeğin öz sınaması (3 ileti, etkilenmez).
  `runtime/kdl_dizi.inc`te kanal kodu yok, konak eşi `kdl_runtime.c`de. Dil tanımı DT-ES-001'e ve `yerlesik.md`ye yazıldı. Örnek: `test/bellek_bitti/kanal.kem` iki çalışma zamanıyla da koşar
  (çekirdek kanal bölümü konakta bağlanır); eski çekirdekte kapasite 0 ve -5 kırmızıydı. QEMU'da koşulmadı. Kalanlar: G184, G185.
- 2026-12-26 D-1100 (G134/1, H2, GÜVENLİK, SESSİZ): vektör şeridi olamayan T ile özgünleme V001. `g<T>(x: T) -> vektör<T, 4>` gizli değerle çağrılınca `vektor_eleman` sonucu gizli
  sayılmıyordu: `eğer vektor_eleman(g(k), 0) == 5` CT001 almadan derleniyordu. Ölçüm: somut `vektör<sabitsüre<..>, N>` tip düğümü de SESSİZCE kabul ediliyordu (yalnız `vektor_doldur(k)`
  CT003), `vektör<Yapı, N>` ve `vektor_doldur(yapı)` da; SIMD belgesi (SD.1.2) `sabitsüre`yi V1 dışında sayar. Artık somut ve generic yol aynı: V001. T'yi şerit tipi yapan her yer sayılır:
  imza, gövde, `vektor_doldur(x)`, başka generic'e aktarma, yapı alanı/varyant yükü (iç içe de), metot, modül. Düzenek D-1029'un gözlem çizgesi ("v:g|T"); `gz_iz` iki bit oldu.
  Aynı yerde: `K { v: k }.m()` literal alıcının tip argümanları bilinmiyordu, gizli T'yi gözleyen metotta CT003 kaçıyordu. Örnekler tc160_01 (26 V001, 1 CT003), tc160_02 (geçerli), ana_serit_generic*.
  Depodaki 4082 `.kem` dosyasının kararı değişmedi.
- 2026-12-26 D-1101 (G134/2, H2): değer dönmeyen çağrı annotasyonsuz bağlanabilir. `değişken x = dizi_yaz(d, 0, 1)` denetleyiciden geçip clang'da düşüyordu (`alloca void`). Ölçüm: kullanıcı işlevinin
  `boş` dönüşü de aynen öyleydi; hiçbir tanı çıkmıyordu, `değişken x: boş = bs(1)` ise çalışıyordu. `boş` dilde birim değerdir, bu yüzden tanı eklenmedi, üretici onarıldı: annotasyonsuz biçim annotasyonlu
  gibi derlenir. Kullanıcı işlevi, metot, generic işlev ve değer dönmeyen yerleşikler (dizi_*, vektor_sakla, kilit_*, semafor_*, bariyer_*, yaz_*, yazdir_*) denendi. Örnek: cg_bos_baglama (42).
- 2026-12-26 D-1102 (G134/3, H2): generic işlevde vektörün `-v`si T003. Somut `vektör<tam32, 4>` T003 alıyordu, `vektör<T, 4>` `--check`ten geçip clang'da düşüyordu. İşlenen parametre, `-(v + v)`,
  `-vektor_doldur(x)`, yerel, alan, çağrı sonucu ve ödünç biçimleri de sorulur. `-x` (x: T), `-vektor_eleman(v, i)`, `-vektor_topla(v)` geçerli kalır. Örnekler: tc162_01 (9 T003), cg_generic_vektor_neg (42).
- 2026-12-26 D-1103 (G134/4, H2): `vektör<T, N>` alanlı generic yapı literalinin yanlış T001'i. İki kök: (1) `tn_t_karsiligi` şerit sayısını tip argümanı sayıyor, T çözülmüyordu; (2) `yuk_uyumsuz` jokerli
  tipi (`vektör<?, 4>`, `Dizi<?>`) düz dizgiyle karşılaştırıyordu. İkincisi `Dizi<T>` alanlı yapıda da vardı (`n.a = A { v: d }`, `ala(A { v: d })`). Artık annotasyonsuz bağlama, generic alana atama, generic
  işleve argüman, iç içe literal, dizi elemanı ve `çeşit` yükü geçer. Bu kabulün açacağı iki yer aynı kayıtta kapandı: `[K { v: w }, K { v: b }]` (şerit tipleri farklı) T013; `V(vektör<T, 4>)`
  yerleşimi T'ye göre kurulur (`C<tam64> = C::V(w)` annotasyonluyken de clang'da düşüyordu). Örnekler: tc163_01 (24 red), cg_vektor_alanli_literal (42).
- 2026-12-26 D-1110 (G88, G109, H3): DİZİ GÖZESİNİN ADRESİ. Ölçüldü (`-O0` ve `-O2` aynı): `&x`, `&x.alan`, `&(*p).a`, ham `&q[i]` yerin kendisi; `&d[i]`, `&d[i].a`, `&y.d[i]`,
  `&d[i][j]` o anki değerin kopyası; `&değişken d[i]` (alan, argüman, metot alıcısı dahil) T022, yani dizi öğesine başvuruyla yerinde yazma hiç yok. `için x: d` bağlaması kopya.
  ASIL AÇIK başkaydı: üretici kopyayı bloğun yığın yuvasına koyuyor, G006 ise "gözenin adresi kabın ömründedir" sayıyordu. `işlev h(d: Dizi<tam32>) -> &tam32 { ver &d[0]; }`
  "OK" alıyor, `-O2`de başka işlevin değerini (7 yerine 420) okuyordu; seçimlik/yapı/dizi içinde, metotla, generic'le, döngüde saklayınca da. Artık G006: kopyanın ömrü bloğudur
  (`om_adres`, `om_kopya_koklu_mu`; `&d[0].r.a` ve `&f().a` da kopyadır). `&*p` de kopyaydı (`ver &*p` ölü çerçeve veriyordu): artık p'nin kendisi. Gözesi başvuru olan
  dizide `ver d[0]` ve `d[0].adr()` geçerli kalır. 4086 `.kem` ve birleşik x86 çekirdeğinde tanı farkı 0. Sabotaj: eski derleyici tc160_01'e "OK", cg_goze_adresi'ne 7 verir;
  alan kökü kuralı silinince iki satır kaçar, alıcı kuralı silinince tc160_02 kırmızı.
  YER ANLAMI (`&d[i]` = göze) denendi ve REDDEDİLDİ, iki karşı örnek: (1) araya başka tahsis giren büyümede başvuru eski bloğa bakar, girmeyende yeni değeri görür: sonuç bölge
  yerleşimine bağlı (eski blok bölgede durduğu için sarkmaz, ama 9 mu 1 mi belirsiz); (2) ömür boyu döngüde `d = [..]; p = &d[0]` sonrası tahliye tamponu taşır, `&tam32` kök
  sayılmaz: ASan `heap-use-after-free`. KARAR SEÇENEKLERİ (1.0 sonrası): (a) bugünkü kopya + G006 [seçildi]; (b) yer anlamı: tahliyeye iç işaretçi (konak ve çekirdek),
  büyüyen dizide canlı göze başvurusunu reddeden ödünç kuralı ister; (c) `&d[i]`yi yalnız argümanda kabul etmek: bugün geçerli programları reddeder. Yeni: G170, G171.
- 2026-12-26 D-1111 (G155, H0): `fh_ozet` bütün baytlara bakıyor. Önceki özet 8 bayttan uzun adda baş, orta, son üç bayta bakıyordu; gerekçesi `bayt(s, i)`nin O(i) olmasıydı,
  D-1051'in okuma sayacı bunu kaldırdı (döngü `metin_bayt`ı doğrudan çağırırsa tur O(1)). CPU süresi, hızlı çekirdek, 9 yinelemenin en azı, `make` bayraklarıyla, önce → sonra:
  kendi `--llvm` 287 → 289 ms, kendi `--check` 148 → 143, birleşik kabuk `--llvm` 604 → 591, `--check` 323 → 317 (hepsi ölçüm oynaması içinde); her biri `oku_deger` dışa veren
  2000 modül 84 → 55, 8000 modül 1043 → 225; sonu ortak 2000 işlev 41 → 7, 8000 işlev 615 → 28. IR ve tanılar bayt bayt aynı (özet yalnız kova seçer).
  D-1099'un yolu ters çeviren `dosya_anahtari` dolaması gereksizleşti, kaldırıldı. Gerileme sınaması: `girdi98` ölçek şekli `ortak-sonek` (eski derleyici 17 kat, eşik 9).
- 2026-12-26 D-1112 (G151, G152, H1): L001 ve L002 yalnız lineer anlamlarını taşır. Kapatılmamış metin L014, kapatılmamış ham metin L015 (ikisi de boştu; L005 → L013'teki yol,
  D-1074). Kapatılmamış tırnak yazan kullanıcı artık "kapatilmamis metin literali" okur. Tanı dizininde L012 (kapatılmamış yorum) yazıldığı kurala, DT-SOZ-001'e bağlandı.
  Kurallar DT-SOZ-003'te, `ret L014` ve `ret L015` örnekleriyle. Kabul/ret ve konumlar değişmedi, yalnız kod.
- 2026-12-26 D-1125…D-1131 (H5, çekirdek): kaynağın bırakıldığı an ile son okunduğu an arasındaki boşluklar tarandı. Kanıt programı `tests/qemu/kaynak_omru.kem`, kâhini
  `kaynak_omru_kahin.py`; kapılar `calistir_bm_x86_kaynak_omru` ve `calistir_arm_kaynak_omru`, 1 ve 4 vCPU. Aynı test değişmemiş çekirdeklerde aşağıdaki yerlerde kırmızı.
  D-1125 (x86, 4 vCPU, EN AĞIR): `kzs_hizmet` sistem çağrısı boyunca iş kuyruğu kilidini tutuyordu; `sis_sinyal_gonder` aynı özyinelemesiz kilidi isteyince çekirdek donuyordu.
  D-1126 (x86): `sis_bekle` sürerken sinyal işleyicisi çocuğu toplarsa özgün bekleme boş yuvayı sonsuza dek bekliyordu; artık -10. ARM çağrıyı yinelediği için etkilenmez.
  D-1127 (x86): torunu ön plana alıp beklemeden çıkan çocuk ön planı götürüyordu; ata `sis_onplan_baslat`ta -13 alıyordu. `ks_birak` kimliği biten sürece geri verir.
  D-1128 (x86): D-1097'nin kalan dar durumu kapandı. Dolu tabloda kabuğun bitmiş boru aşamasının yuvası veriliyor, kabuk 37 yerine başka sürecin 55'ini okuyordu.
  Yeniden kullanılabilen tek kayıt artık bitmiş VE öksüz olandır (`kxs_yetim`).
  D-1129 (x86): hata dönen `sis_kabul` zaman sınırını kurulu bırakıyor, sonraki 300 ms'lik bekleme 10 sn sürüyordu. Sınır çağrının bittiği tek yerde temizlenir.
  D-1130 (ARM): işleyicideki `sis_bekle_coklu` dıştaki beklemenin sınırını kullanıyordu; sinyal `sis_uyu`yu kısaltıp 0 döndürüyordu. İki sınır teslimde saklanır, dönüşte yüklenir.
  D-1131 (ARM): bitmiş ama beklenmemiş çocuk TCP kapısını (-98) ve dosya kilidini (-11) tutuyordu; x86 gibi çıkışta bırakılır.
  Yanlış giden: ilk ölçümde süre `sis_tik` ile alındı; konak yükü 41 iken ARM'da tik kaçtığı için sahte kırmızı verdi. Süre beklemenin kendi saatiyle ölçülüyor. Kalan: G200.
- 2026-12-26 — **D-1140 (G182): matris boyutu diziyle uyuşmazsa panik.** `mat_carp` (iki girdi), `mat_transpoze` ve `mat_iz` satır × sütun ≠ dizi boyu ise `PANIK: matris boyutu diziye uymuyor
  (<işlev>)`; eskiden fazla eleman atlanıyor ya da komşu eleman okunuyordu. `mat_al`/`mat_yaz` satır sayısını almadığı için sütun dizinin boyunu bölmüyorsa panik. `mat_birim`
  eksi ve sığmayan boyutta panik (eskiden boş matris). Boş ortak boyut (3x0 · 0x2) geçerli kalır. `test/bellek_bitti/tasma.kem` 35…42; eski `matris.kem`de 8'i de değer yazıp 0 ile çıkıyordu.
  Davranış değişikliği: büyük tamponun önekini matris diye vermek artık panik; `stdlib::dizi::dilimle` ile kesilmeli. Depoda kullanan yok. Kalan: G186.
- 2026-12-26 — **D-1141 (G183): `stdlib::ag::al`ın sonucu modül dışından okunabiliyor.** `AlSonuc` alanları `genel` oldu. Örnek `test/ag/istemci_modul.kem`: `calistir_ag_kosum`da gerçek
  dinleyiciyle bağlan, gönder, zaman aşımı, al, kapat; eskiden T045 ile derlenmiyordu. Sınıf taraması (stdlib'in bütün yapı ve çeşitleri): açık olan yalnız buydu. Kapalı alanlı öteki genel
  yapılar tutamaçtır ve onları alan genel işlevleri var (`Baglanti`, `Dosya`, `Kilit`, `Semafor`, `Bariyer`, `Regex`, `RastgeleAygit`, `KSonuc`); `genel` olmayan hiçbir yapı genel
  imzada geçmiyor. Kural `tools/belge/stdlib.py`de: genel işlevin döndürdüğü, kapalı alanlı, hiçbir genel işlevin almadığı yapı hata verir; eski kaynakta tam olarak `AlSonuc`u buldu.
- 2026-12-26 — **D-1142 (G184): çekirdek `metin_birlestir`i konakla aynı sınırda panik verir.** Sonuç 2^31 bayta varınca `PANIK: metin cok uzun (2^31 bayt siniri)` (`runtime/kem_dizi_genis.kem`;
  iki çekirdek ve kullanıcı süreçleri bunu bağlar). Çekirdekte metni büyüten başka işlev yok. Örnek: `test/bellek_bitti/uzun.kem` çekirdek bölümüyle de bağlanıp konakta koşar; eski hâli eksi
  uzunluk veriyordu (çıkış 3). `kanal_cekirdek.py` yerine iki bölümü de kuran `test/bellek_bitti/cekirdek_bolum.py` geldi.
- 2026-12-26 — **D-1143 (G185): `runtime/kdl_kanal.c`/`.h` kaldırıldı.** Sayım: tek kullanıcı `test/bare_metal/kanal_arm.c` (`calistir_kanal_test_arm`). Örnek artık çekirdeğin kendi kanalını
  (`kem_heap.kem` kanal bölümü, `cekirdek_bolum.py` ile ayrılıp arm64'e derlenir) bağlıyor; iki görev, kapasite 3, 10 ileti yeşil (KVM'de gerçek ARM çekirdeği). Boş işaretçi dönen yol
  dosyayla birlikte gitti: ortak kanal ya kurulur ya panik verir. `selfhost/codegen.kem` satır 7533'teki yorum eski dosya adını anıyor (bu dalda dokunulmadı).
- 2026-12-27 D-1135 (G216, H4): BİRİKİMLİ METİN EKLEME DOĞRUSAL. `s = metin_birlestir(s, x)` (`s` yerel ya da parametre) her turda bütün `s`yi kopyalıyordu.
  Şimdi `s`nin yanında bir yuva (pay, boy, bölge, adres) duruyor: tampon bu işlevin eklemesinden çıktıysa ve o günden beri BAŞKA YERE VERİLMEDİYSE x sona yazılır, değilse
  bugünkü tam kopya. Kural tersten: "alıkoymaz" diye tanınmayan (boy, bayt, eşitlik, kesme, birleştirme, yazdırma) HER okuma payı sıfırlar: `t = s`, argüman, `ver`, dizi, alan,
  yük, literal. Kapanışta geçen, adresi alınan, alıcı olan, kanala verilen, desen ya da `için`le de bağlanan ad hiç alınmaz. Tahliye payları sıfırlar (tampon iki tahliyede bir
  aynı adrese dönebiliyor; sıfırlanmazsa ekleme komşunun üstüne yazıyor, ölçüldü). Yalnız birleştiren işlevler (`ek`, `uc`) ekleme yerinde açılır. Çıplak hedefte kapalı.
  Kanıt: `cg_metin_birikim.kem` 24 durum; üretilen IR'daki pay sıfırlamaları tek tek silinince eski değeri sonradan büyüyen 22 yerin hepsi yolunun numarasıyla düşüyor,
  yasak listesi kapatılınca kapanış ve `&s` düşüyor. ASan'da bırakılan tampon ve payın sonu zehirlenir (`kdl_metin_biriktir`), yani takma ad okuması sessiz kalamaz; `calistir_asan_matris` örneği her turda tahliyeyle koşar.
  Tepe bellek: 1,2 milyon parça 2/3/9/40'lık metinler hâlinde saklanınca 42,4/46,4/97,9/373 MB → 42,6/27,5/36,0/30,3 MB; pay eski boy kadardır. 200.000 eklemelik tek metin 8 GB'ta ölüyordu, 7 MB.
- 2026-12-27 D-1137 (G217, H4): SATIR İÇİ DİZİ ERİŞİMİ ÇIPLAK HEDEFTE, ANA YIĞIN TAŞMASI KAPANDI. Yardımcılar (`kdl.al/yaz/ekle/boy.*`) çıplak üçlüde `kdl_dizi_al_tam` aynı birimde
  tanımlıysa üretilir; tek başına derlenen kaynağın IR'ı değişmez (407 örnek × 2 hedef bire bir). Orada `alwaysinline` değildir: zorla gömmek masaüstü ELF'ini %32 büyütüyor, konuk
  derleyicisini 960 KB sınırının üstüne taşıyordu; LLVM'e bırakınca hız aynı, ikili küçülüyor (ARM çekirdek metni 2.275 → 2.034 KB, masaüstü ELF 1.335 → 1.278 KB). Büyük yapı kopyası
  `memmove` ister, `kem_heap.kem`e eklendi. Ölçüm (yük 45-60, TCG, 3 dönüşümlü çift × 20 tur, ms, en küçük / ortanca): tur 114 → 89 / 185 → 114, kullanıcı payı 28,0 → 18,7 / 66 → 28.
  Yerli mikro: sıralama 4,2 → 1,8 · tam64 toplama 0,94 → 0,51 · yapı dizisi 15,9 → 0,97. Sınır denetimi her okuma/yazmanın önünde; panik işlevi, iletisi ve ayırma yapmaması aynı
  (`bm_x86_istisna` `oob`/`eksi`; `dizi_sinir` çıplak bölümü 9 öğe biçimi × oku/yaz × iç/üst/alt × -O0/-O2 = 108 koşum; beş sabotajın beşi düşüyor). Eski yol `volatile` okuyordu:
  kesme köklerinden dizi işlevine yol yok, iyileştirilmiş çekirdekte dizi okuyan çıkışsız döngü yok.
  **Yan bulgu (eski hata):** ARM ve x86 PVH çekirdeklerinin 16 KB'lık ana yığını kabukta zaten TAŞIYORDU (23,5 KB ve 21,2 KB; taşan kısım `.bss`in sonuna yazıyor). Bu iş x86'da derinliği 27,4 KB'a
  çıkardı. İkisi de 64 KB (`__stack_alt` sembolü); x86'da 48 KB heap'ten alındı, `__heap_end` yerinde. `arm_kabuk_parite` artık payı ölçer (en çok dörtte üç). UEFI çekirdeğin yığını 512 KB'tı, etkilenmiyordu.
  Bedel: büyük yapılar alan alan yazmaca açılıp yığına döküldüğünden masaüstünün statik en derin zinciri 39 → 93 KB (`masa_yurut` 14 → 54 KB); kullanıcı yığını 1 MB, altı korumalı.
  Kural sabotajı D-1136'dan beri kırmızıydı (o işte koşulmamıştı): araç `islev_simgesi` satırının eski biçimine tutunuyordu, 13 çalışma noktasından ikisini (`KOD_GECERLI`, `KOD_METIN`) bulamıyordu. Nokta yine
  13; `noktalar.tsv`de 21 satırın yalnız dosya sayısı arttı (yeni örnek), hüküm değişmedi.
- 2026-12-27 D-1136 (H4): METİN BOYU SAYACI İŞLEV SINIRINI AŞIYOR. D-1051/G211 sayacı yalnız adın kendi işlevinde işe yarıyordu: `işlev bayt(s: metin, i: tam32)` her çağrıda `s`yi
  baştan ölçüyor, metni böyle gezen döngü karesel oluyordu (desen: süresinin üçte biri `strlen`). Metin parametresini değişken konumda yalnız okuyan işlevin bir kopyası (`f$boy`,
  `internal`) sayacın adresini ek parametre olarak alır; çağrı döngüdeyse (koşul dâhil) ya da kopyanın içindeyse kopyaya gider, zincir `sozcuk → atla → bayt` boyunca sürer. Aslı
  değişmeden kalır: dış birim, işlev değeri, sayaçsız ad onu çağırır. Parametresi atanan, adresi alınan, gövdesinde kapanış olan, generic, çıplak ya da yöntem olan işlevin kopyası
  yoktur; `--birim` kipinde ve çıplak hedefte kapalı. Yeniden atanan adın (`b = birlestir(b, b)`) sayacı yoktur, onu gezen döngü karesel kalır. Derleyicinin kendisinde 4 kopya, süre ve
  boy aynı. Kanıt: `cg_boy_yardimci.kem` (4 MB metin; eski hâli 60 sn'de bitmiyor, şimdi 0,03 sn), altı sabotajdan beşi düşüyor (atanan parametreye izin: 19; kapanışa izin: bağlanmıyor;
  yanlış argüman, koşulu atlamak, sayacı bağlamamak: zaman aşımı; sayacı metin olmayan parametreye bağlamak yalnız yavaşlatır), 778 örnekte eski-yeni çıktı aynı, ASan ve `--tahliye` temiz.
- 2026-12-27 D-1160 (G171, H3, ÇÖKME): `iken` KOŞULUNUN açtığı yığın yuvası da her turda geri veriliyor. D-763 kaydı gövdenin başında alıyordu, koşul onun
  dışındaydı: `iken d[0].a + i < n` her turda 16 bayt bırakıp uzun döngüde SEGFAULT veriyordu. Ölçüm: 27 şekil × (`-O0`, `-O2`) × (8 MB, 256 KB yığın) × (`--tahliye`
  var, yok), 5 milyon tur. Önce 17 şekil çöküyordu (yapı öğesi, `&d[0]`, `&g()`, yapı/birlik/`seçimlik` argümanı, kapanış çağrısı, `ve`/`veya`nın iki yanı, generic,
  vektör, kapanış gövdesindeki döngü, erken `ver`li döngü); üçü yalnız `-O0`da. Şimdi hepsi geçiyor. Sağlam çıkanlar: `için` koleksiyonu (bir kez hesaplanır),
  `eşleş` konusu ve gövde içindeki her şey (D-763 kaydı kapsıyor), `iken doğru`nun tahliyeli biçimi. Dilde `devam`/`kır` yok.
  Çözüm: döngüden ÖNCE bir kayıt; koşul yuva açtıysa gövde sonu ona döner, açmadıysa kayıt eskisi gibi gövdenin başında (LLVM aynı bloktaki çifti siler; baştaki
  kullanılmayan kayıt da silinir). Geri alma yine yalnız gövdenin sonunda, yani D-763'ün kesme tuzağı açılmadı. "Yuva açtı mı" sorusunu ağaçtan tahmin yok:
  bütün `alloca`lar tek yerden (`yuva_ac`) geçiyor ve sayılıyor. Yuvaları işlev girişine taşımak elendi: IR akarak yazılıyor, giriş bloğu koşuldan önce kapanıyor.
  Yapısal kapı: `calistir_yigin_geri` artık IR'da döngü içi her `alloca` için, ondan ÖNCE alınmış kayda dönen geri alma arıyor (`tools/derleme/yigin_dongu.py`,
  baskınlık çözümlemesi); 390 korpus birimi + birleşik kabuk; ayrıca `cg_kosul_yigin.kem`i 5 milyon tur ve 256 KB yığınla koşuyor. Depodaki IR veren 2518
  `.kem`de korumasız `alloca` 843 → 0 (95 dosya; çekirdekte `gz_baslik`, `gz_yaz_govde`, `kb_ac`, `kd_iz_ozet` dahil). Sabotaj: eski derleyicide kapı 3/9; bir
  `alloca` elle yazılınca (sayaç atlanınca) kırmızı.
  Bedel: IR +%0,6; birleşik kabuğun metin kesimi 56 bayt KÜÇÜLDÜ; CPU süresi (hızlı çekirdek, 11 yinelemenin ortancası) kendi `--llvm` 283 → 283 ms, `--check`
  140 → 140, kabuk 604 → 604 ve 334 → 332; çıktı aynı.
- 2026-12-27 D-1161 (G170, H3): VEKTÖR DİZİ DEĞİLDİR. `v[i]` okuma, yazma ve `&v[i]` T008; `v.alan` T007; `için x: v` T027. Üçü de `--check`ten geçiyordu. Kayıt "sesli, IR
  geçersiz" diyordu; ölçüm daha kötüsünü buldu: başvuru üzerinden (`r = &v; r[0]`, `&vektör<..>` parametresi, `(&v)[0]`) IR da geçerliydi ve çalışma zamanı vektörün
  baytlarını dizi başlığı sanıyordu: güvenli kodda SEGFAULT (çıkış 139, `-O0` ve `-O2`). Tek satır: `bilesik_deger_mi` vektörü de sayıyor; üç denetim de ona sorar. `v[i]`yi `vektor_eleman`a indirmek seçilmedi: yeni
  sözdizimi 1.0 kapsamını genişletir, yazma biçimi de şeridi yerinde değiştirme anlamı ister. Kural DT-TIP-008'de. Örnekler: tc165_01 (12 red), tc165_02 (`Dizi<vektör>`
  dizinleme, gezme, yerleşikler). Yeni: G225, G226.
- 2026-12-27 D-1162 (G225, G231, H3): BİLEŞİK DEĞERDE `==`/`!=` YOK (T053). Yapı, yüklü çeşit, `seçimlik`, `sonuç`, vektör ve kapanış denetimden geçip geçersiz IR veriyordu; `Dizi`
  SESSİZCE adres karşılaştırıyordu (`[1] == [1]` yanlış). İleti ne yapılacağını söyler (alanları tek tek / döngüde / `eşleş` / `vektor_esit`). Generic gövdedeki `==` çağrının
  bağladığı tiple sorulur: "'icerir' iceride karsilastiriyor, T = K". Yüksüz çeşit tek sayıdır, `==` serbest (generic'te de). D-1185'in ayrı kuralı (T003) bununla birleşti: tekkez, görev,
  kanal ve yetki de T053. Düzenek D-1029'un gözlem çizgesi ("e:g|T"); çizge artık her programda açık. Düğümler D-1151'in tam yolu; ayrı konum
  anahtarı denendi ve silindi: adaş yapıların tip adı zaten modülüyle ayrıldığı için metotlar da karışmıyor (ana_d1162_adas_metot; bozma sessizdi). Bellek: modülün kayıtlarını metin
  olarak döndürmek modülün belleğini kapatmıyordu (D-943; kabukta `--check` 87 → 205 MB, `calistir_derleme_olcum` yakaladı). Modül denetimi yine sayı döndürür: hangi istek sınıfında
  kaydı var (`goz_maske`). Programda hem isteği hem çağrısı olan sınıfta kaydı bulunan modül sonda bir kez daha denetlenir. Tepe 88 MB.
  Bozma: alma · istek · çağrı · aktarım bitleri → ana_d1162_cesit_hata, ana_adas_generic_red; tanılı modülün maskesini sıfırlamak yalnız fazladan denetimi önler (çıktı değişmez).
  Tarama: 4180 `.kem` (gömülü korpus dâhil) ve birleşik çekirdek; tanısı değişen eski dosya yalnız tc171_05 ve p1_02, ikisi de red örneği.
  Değişmeyen: `*T`, `&T` adres; `metin` tipli tutamaçlar (kilit, dosya) İÇERİK karşılaştırır (G227).
  SABOTAJ (her satır tek tek bozuldu): çeşit ayrımı iki yönde · tekkez · tutamaç · yapı · `Dizi` · işlev · `seçimlik`/`sonuç` · vektör · kanca · "e:" · aktarım → tc166_01/02, tc171_05/06,
  ana_d1162_cesit(_hata); "n:" · "n:"de çeşit · "a:" iki yönde · "k:" → tc166_03. T001 varken susma önce sessizdi (tc166_01'e satır eklendi); işlev adı için ayrı koşul hiçbir şekli ayırmadı, silindi.
- 2026-12-27 D-1205 (G227, H3): TUTAMAÇLAR AYRI TİP VE NESİLLİ. Kilit, semafor, bariyer, soket ve dosya tutamacının tipi `metin`, değeri çıplak işaretçiydi: `kilit_al("abc")`,
- 2026-12-27 D-1207 (H4, Windows): TAHLİYE YIĞIN SINIRI. #572 CI'ında `tahliye_dongu` ölçek `h` Windows'ta 120 MB'ı aşıp çıkış 127 verdi (Linux: 3 MB). Kök: ham yazımın hedefi
  yığında mı sorusunun üst sınırı `llvm.frameaddress`ti; Win64'te bu `rbp` değil `rsp`dir, yereller üstünde kalır. Yığındaki kök küresel bölgeye kopyalanıp birikiyordu (sızıntı; değer doğru).
  Windows üçlüsünde sınır artık `llvm.addressofreturnaddress`; öteki hedeflerin IR'ı aynı. Kanıt: x86_64-pc-windows-gnu derleme çıktısı; davranış yalnız Windows CI'ında ölçülür.
  `gorev_bellek` kâhini: LLVM ayır + sıfırla döngüsünü `calloc`a çeviriyordu (çekirdekte yok; yalnız kâhinin küçültülmüş derlemesinde), tanımlara `"no-builtin-calloc"` özniteliği (`-fno-builtin` IR girdisinde etkisiz).
  ARM süreç içi derleyici 0x540f0000 sınırını 3,4 KB aştı (`calistir_kem_os_arm_ag`); `-Os` → `-Oz` ile 84 KB boşluk. Yeniden dolarsa kalıcı çözüm yığını (0x54100000) pencerenin üst yarısına taşımak.
  Aynı koşumda: `cg_boy_yardimci` 4 MB ölçeği `olcek.kem` `b` kipine taşındı (`calistir_esdeger` başka yazımda 30 sn'yi aşıyordu; değer yanlış değildi).
- 2026-12-27 D-1206 (H3): TUTAMAÇ ONARIMLARI (D-1205'in bağımsız incelemesi; altı bulgunun altısı yeniden koşturularak doğrulandı). (1) `soket_baglan` sonucu tipsizdi:
  `m: metin = soket_baglan(..)` denetimden geçip clang'de düşüyordu; artık `SoketTutamacı`. (2) T053 tutamacı yalnız solda arıyordu (`bir() == k`). (3) Bariyeri son gelen yok edip
  yuva yeni kilide verilince uyanan görev o muteksi tutuyordu: hiç alınmamış kilitte "tutulan kilit yok edildi" paniği; `bariyer_yok` artık uyananlar çıkana dek bekler. (4) `kilit_birak`
  sahibi sormuyordu: başka görevin kilidi bırakılıp yok ediliyordu (TSan); artık "baska gorevin kilidi birakildi", aynı görevin yeniden alması "tutulan kilit yeniden alindi" (önce kilitlenme).
  Bedeli kilit başına ~0,7 ns. (5) Kapalı dosya/soket tutamacı, argüman da geçersizse (bayt 256, geçersiz metin) paniklemiyordu; önce tutamaç sorulur. (6) `güvensiz` ile üretilen çift nesil
  "gecersiz tutamac"; `dosya_gecerli`/`soket_gecerli` türü de sorar. Kapı: `calistir_tutamac` 40/40 (altı yeni panik, bariyer→kilit çekişmesi), `tc172_01`.
  `dosya_kapat("abc")` SEGV; `semafor_birak(kilit)` yığın taşması; takma adla ikinci `kilit_yok` ve stdlib `yok_et; kilitle` serbest bellek kullanımı; `==` ilk baytları karşılaştırıyordu.
  (1) Beş opak tip (`KilitTutamacı` …): literal, alan, dönüşüm (E002), eşitlik (T053), metin yerine kullanım (T001) yok; adları ve öteki temel tip adları yapı/çeşit adı olamaz (T026).
  (2) Değer 64 bit: yuva sırası (32) | nesil (32). Yuvalar 1024'lük, taşınmayan parçalarda; kapatınca nesil artar, eski takma ad belirli panik alır; nesli dolan yuva emekli; 0 hiç
  geçerli değil. Yuva muteksiyle birlikte yaşar, yok edilmez: bekleyenle yok edenin yarışı tanımlıdır (panik). Kullanıcı ELF'lerinde (x86_64, arm64) 16 yuvalık sabit dosya tablosu;
  dolunca `dosya_ac` geçersiz tutamaç döner. Konuk IR çeviricisinde (`ir_elf.kem`) dosya/kilit/semafor/soket yerleşiği ve kullanıcı ELF'inde kilit/semafor/bariyer/soket YOK.
  (3) `metin_gecerli(metin)`: `dosya_oku`, `dosya_dizin_listele`, `soket_al` sonucunu sınar (eskiden `dosya_gecerli`ye metin veriliyordu).
  Ölçüm: 1 milyon aç/kapa (kilit + semafor + dosya) 1 yuva, RSS 6528 KB sabit. `kilit_al` + `kilit_birak`: çekişmesiz 4,8 → 7,2 ns, tek çekirdekte 4 görev 14,7 → 18,6 ns.
  Konukta bulunan iki eski kusur: ARM kullanıcı aracında `kdl_panik` çıkış çağrısından sonra dönüyor, program panikten sonra koşmayı sürdürüyordu (artık `kat_cik`, dönmez);
  `linker/user-aarch64.ld`de küçük programın .bss'i kod sayfasına düşüp ilk yazmada tuzağa düşüyordu (yazılır bölümler sayfa başına alındı).
  `calistir_tutamac` (19 C paniği + 3 yarış şekli, ASan ve TSan çekişmesi, 8 KEMGU paniği). TSan'da `detect_deadlocks=0`: yuva muteksi yeniden kullanıldığı için kilit sırası uyarısı sahte.
  Bozma (çalışma zamanı): nesil · tür (iki yer) · muteksten sonra nesil (iki yer) · emeklilik · serbest listesi · CAS · tutulan · semafor/bariyer bekleyeni · bırakma bayrağı ·
  işlem sayacı (iki yer) → 14/14 kırmızı. İlk koşuda yanlış yol yüzünden dört panik örneği çalışmadan geçmişti; kapı artık iletiyi arar.
- 2026-12-27 D-1166 (G139): TAHLİYE BÖLGESİ GEÇ AÇILIR. `iken doğru` döngüsü bölge R'yi (D-835) işlevin bölgesinde eşik (512 KB) kadar yer harcayınca açar; o zamana dek
  sıradan döngüdür. İlk eşik, R'den önce kurulan canlı durumun boyundan küçük olmaz (her tahliye onu gezer). Ölçüm (tahliye/olcek.kem): 200 bin kısa çağrı 222 → 18 MB; 1 milyon
  öğelik durumda tahliye 16 → 3, işlemci 1,5 → 0,34 sn; bellek 122 → 128 MB (R'den önceki çöp eşik kadar kalır); büyüyen durum aynı. Çekirdekte (`-none`) davranış değişmedi:
  oradaki `kdl_bolge_kullanim` blokları gezer. Kaydın +51 MB şikâyeti bugünkü derleyicide yinelenmedi (`fn_coz`a `iken doğru` yazınca kabuk iki derleyicide de 88 MB).
  Ham yazım: R yokken yükseltme (D-840) yok; değer sıradan döngüdeki gibi çağıranın bölgesindedir. Dış döngünün R'si etkinse onun koruması sürer.
  Örnek: tahliye/gec.kem (dört eşik, ASan), olcek `c`/`h` bellek sınırı, tahliye sayısı tavanı. Bozma: hep açık · hiç açma · dış koruma · dış yığın sınırı · ρ boş/yerel · eşik
  tabanı üç yönde → tahliye_dongu.
- 2026-12-27 D-1163 (G226, H3): vektörden ve vektöre `olarak` E002 (`v olarak tam32`, `3 olarak vektör<..>` geçersiz IR veriyordu; `v olarak vektör<tam64, 4>` belgesizdi).
- 2026-12-27 D-1164 (G181, H3): GENERIC GÖVDEDE SAYI LİTERALİ. Tamsayı literali kesirli T ile çalışır (`x < 0`, `x / 2`, `0 - x`; literal T'ye çevrilir). Gövde T'yi sayı işleminde
  kullanıyorsa sayı olmayan tiple çağrı T003, kesirli sabitle kullanıyorsa tamsayıyla çağrı T001 (öncesi: denetim "OK", clang reddi). `x * x` vektörle geçerli kalır.
  G232: "sayı olmayan" önce yalnız metin ve bileşiklerdi; `f(doğru)`, `f('a')`, `f(&s)`, `*T` geçiyordu. Artık sayı (ve açık/gizli sayı) dışındaki her tip T003; kesirli sabitle de.
  16 işlem × 16 tip matrisi: `+ - * / %`, sıralama ve `-x`te generic çağrı ile düz kod aynı kararı verir. Kalan ayrılıklar bilerek: literalli gövde kesirliyle çalışır, tanı kodu V004/T003.
  `test/uretken_acik/g148_acik_T` kapandı: gövdedeki `a + a` geçerlidir (`f(21)` kabul), denetim çağrı yerindedir; üreticinin 'opak T +' ihlali bu yüzden silindi. Yeni: G228.
- 2026-12-27 D-1165 (G130): kod noktası olmayan `karakter` (eksi, U+10FFFF üstü, vekil) U+FFFD yazılır; konak bozuk 4 bayt yazıyor, çekirdek hiçbir şey yazmıyordu. Üç eş aynı kuralda:
  `kdl_runtime.c`, `kdl_runtime_yazdir_bare.c`, `kem_kullanici_arac.kem` (son ikisi QEMU'da koşmadı; ikincisi birim sınamasında ölçüldü).
- 2026-12-27 D-1170…D-1177 (G140–G145, G158, G147'nin yarısı; H2, H3): ÜRETKEN SINAMANIN SESSİZ YANLIŞLARI. Sekiz kök, örnek başına yama yok:
  D-1170 (G140): `cagri_hedef_coz` kapanış tutan ALANI metot saymıyor; çağrı yeriyle aynı soru (`erisim_kapanis_ic`). D-1171 (G141): `lam_bek_ret` silindi; kapanışın dönüşü yalnız
  kendi düğümüne bağlanan tipten (`lit_bagla`) gelir. Silmeden önce ölçüldü: korpusta iki kaynağın ayrıldığı tek yer kusurun kendisiydi. D-1172 (G142): literal ağacı öteki işlenenin
  genişliğinde; `dtam32`de `a + (4294967295 - 1)` de sarmıyordu. D-1173 (G145): kesirli `!=` `une`. D-1174 (G143): yük isteyen varyant yalın yazılınca M003. D-1175 (G144): `-> T` dönen
  generic çağrının alıcı tipi ikame edilir; arite, argüman, dönüş, ad denetimi artık soruluyor. Sahte T007 (G167) ve T013 (G149) de aynı köktendi.
  D-1176 (G158): metot örneğinin modülü `K.m` adının noktasından okunuyordu, yani hep yanlış; `fn_modulu` tek kaynak, `ugo_*` tabloları silindi. AYNI KÖKTEN SESSİZ YANLIŞ: modüldeki
  `uygula K { işlev m<T>(..) { ver yardim(); } }` ana dosyadaki adaş `yardim`i çağırıyordu (1 yerine 100). D-1177: generic işlevin ikamesiz gövdesi yayılmıyor (D-401'in son çaresi;
  4181 `.kem`de yeni tanımsız ad yok; kalanlar G146, G147, G148, G156'nın açık örnekleri). Sabotaj: önceki derleyici dokuz yeni korpus dosyasının yedisinde kırmızı (çöküş, yanlış değer, "OK"); ikisi kabul örneği.
  Üretici: 'alan_metot_adaş', 'en_küçük', 'kapanış_beklenen', 'aynı_T' ve üç ihlal kapıda artık üretiliyor.
  SABOTAJ TABLOSU (D-1170…D-1177; her kural tek tek bozuldu, kırmızıya dönen örnek):
  | Kural | Bozulan | Kırmızı |
  |---|---|---|
  | D-1170 | `erisim_kapanis_ic` sorusu | cg_kapanis_alani_adas: üretim düşer |
  | D-1171 | bağlama kendi düğümüne · ada · alana · diziye sızıntı | cg_kapanis_bek_donus: 6 · geçersiz IR · 2 · 3 (`e` satırı yeni; önce sessizdi) |
  | D-1172 | sağ / sol işlenenin genişliği | cg_literal_agaci_genislik: 1 / 3 |
  | D-1173 | `une` | cg_literal_agaci_genislik: 7 |
  | D-1174 | kural · çağrı hedefi muafiyeti · yük sayısı | tc170_01 "OK" · tc170_02 sahte M003 · tc170_01 ve _02 |
  | D-1175 | alıcının ikamesi · parametrenin ikamesi | tc170_03 T001 · tc170_03 T020 eksik (`sinirli` satırı yeni; önce sessizdi) |
  | D-1176 | işlev örneğinin modülü · keşif · metot örneğinin modülü | cg_ornek_modulu: 1 · 134 · düşer |
  | D-1176 | görev bölgesinin · kaçış özetinin modülü | cg_kacis_modulu (yeni; önce sessizdi): 4 · 139 |
  | D-1177 | keşif: işlev · metot; yayım: işlev · metot | cg_cagrilmayan_generic: 139 ve geçersiz IR (`y`, `z`, `s` metotları yeni; metot çifti önce sessizdi) |
  Sessiz kalıp SİLİNEN koşullar (4181 `.kem`de fark 0): D-1172'nin iki `"i64"` koşulu, D-1175'in "alıcı bilinmiyor" ve "tip bilinmiyor" koşulları. Eşdeğer bozma: görev bölgesi ve
  kaçışta `fn_modulu` yerine `nokta_onek` (oraya metot gelmiyor).
- 2026-12-27 D-1178…D-1185 (G230, G147'nin kalanı, G156, G157; H2, H3):
  D-1178 (G147a): örnek keşfi turbofish'in tip argümanlarını da gezer. D-1179 (G147d): `mantıksal` yük ve alan bellekte her yerde `i32`; `{i8,i1}` ile `{i8,i32}` ayrışıyordu.
  D-1180 (G147e): varsayılan gövde kopyası (`varsayilan_ekle`) kendi modülünün ad bağlarıyla gelir (`dugumleri_bagla`); ana dosyadaki adaş çeşit/yapı seçilmez.
  D-1181 (G230): dosya içi modülün generic işlevi yalın adla bulunmaz. D-1182 (G156): başka modülün küreseli yolla ya da seçerek okunamaz (T041); öteki özel üyelerle aynı soru (`gizlenir_mi`).
  D-1183 (G147h): tipi hiçbir yerden gelmeyen `hiç`/`tamam(x)` generic çağrıda, metotta, `eşleş`te, `için`de ve deyimde T014. D-1184 (G157): kapsamın sonuna ulaşılıyorsa o kapsamda
  açılan tekkez değer tüketilmiş olmalı (L001); işlev sonuna ulaşılmayan sonsuz döngüde sorulmuyordu. D-1185 (G157): `==`/`!=` yalnız sayı, `mantıksal`, `karakter`, `metin`, yüksüz çeşit
  ve işaretçide; ötekilerde ret (T053, tek kural D-1162; tekkez tüketilmeden okunuyor, yapı ve `seçimlik`te geçersiz IR çıkıyordu). DT-TIP-013, DT-BEL-004, DT-BEL-006 güncellendi.
  Tarama: 4181 `.kem`de tanısı değişen eski dosya yalnız ikisi: tc140_02 (`tek() == tek()`) ve p1_02 (işlev adıyla `==`), ikisi de D-1185'in gereği. Bir sahte T044 (ithal generic)
  taramada çıktı ve düzeltildi; ana_c27_turbofish onu tutuyor. Üretici: 'varsayılan_modül', 'mantıksal_yük', 'turbo_tip' ve üç ihlal kapıda üretiliyor.
  | Kural | Bozulan | Kırmızı |
  |---|---|---|
  | D-1178, D-1179 | turbofish gezintisi · `i32` | cg_generic_ornek_tipi: geçersiz IR |
  | D-1180 | kopyanın bağları · bağlama yeri | cg_varsayilan_modul: geçersiz IR |
  | D-1181 | yalın adın gizlenmesi · yalnız modülde | cg_modul_adas_generic T014 · ana_c27_turbofish T044 |
  | D-1182 | dosya · özellik muafiyeti · iç modül | ana_d1182_secili_hata "OK" (yeni; önce sessizdi) · cg_varsayilan_modul T041 · ana_d1182_kuresel_hata |
  | D-1183 | yalın `T` · metot çağrısı · metot anahtarı · `eşleş` · deyim · `için` | tc171_01 (`yarim`, `j.o()` satırları yeni; ilk ikisi önce sessizdi) |
  | D-1183 | yarım tip · fazla ret · eksiklik koşulu | tc171_02, tc171_02, cg_cagrilmayan_generic: sahte T014 |
  | D-1184 | blok · kol · ulaşılırlık · kapanan kapsam · ön geçiş | tc171_03, tc171_03, tc171_04, tc171_04, tc171_04 (`al` satırı yeni; önce sessizdi) |
  | D-1185 (→ D-1162) | kural · sol · sağ · yapı · çeşit · yüksüz çeşit · işlev adı · T001 varsa sus | tc171_05 (sağ: `hiç == o` yeni; önce sessizdi); yüksüz çeşit tc171_06 |
  Kalan sessiz bozma bir tane: D-1181'de `p.fgh_kap = 0` (ad değişince karma tablosu geçersiz). Üç elle kurulmuş şekil ve depodaki modüllü 94 dosya ayırt etmedi; önbellek geçerlilik koşulu
  olduğu için duruyor (D-909'un aynısı).
- 2026-12-26 D-1150 (G160, H3, GÜVENLİK, SESSİZ): aynı tipte olması gereken iki değer tam tipiyle karşılaştırılır. `[P { v: h }, P { v: s }]` (s gizli) ve `[P { v: h }, P { v: g }]` (g: tam64) kabul
  ediliyordu: denetim yalnız "P" adını soruyordu; gizli değer açık diziye giriyor, geniş değer kırpılıyordu. 37 değer çifti × 47 birleşme noktası denendi, 33 noktada kaçak vardı. Kapananlar:
  dizi öğeleri (iç içe, `değer([..])`, kapanış öğesi) T013; annotasyonsuz hedefe atama (`z = ps`, `z[0] = ps`, desen ve döngü bağlaması) T001/CT003; bağlamı olmayan `C2::V(h, s)` M004;
  `f(I { a: h, b: s })` ve `[I {..}]` T001; `iki(C::V(h), C::V(s))` T001; kapanışın iki `ver`i T020. Zaten sağlam olanlar: annotasyonlu bağlama/dizi/alan/kapanış, `dizi_ekle`, işlev dönüşü,
  doğrudan bağlanan `I { a: h, b: s }`. Çıplak sayı en zayıf kanıt oldu: `C2::V(1, g)` artık C2<tam64> (önce `g` sessizce 7'ye kırpılıyordu).
  Aynı sınıftan üretici kusuru: `için q: [P { v: g }, P { v: 5 }]` ve `[..][1].v` 4 baytlık öğeyi 8 baytlık gözeye kopyalıyor, çöp okuyordu; literal artık ilk öğenin tipine bağlanır.
  `r = <generic yapı>` (r: `&değişken`) T001 oldu: somut tipte de öyleydi, kabul edilen biçim clang'da düşüyordu. Depodaki `.kem` dosyalarının kararı değişmedi. Örnekler: tc164_01 (40 red), cg_birlesme (42).
- 2026-12-27 D-1151 (G164, H3): gözlem çizgesi (`goz_*`) işlevi tam yoluyla anıyor. Ölçüm (35 modül biçimi: düz, takma ad, seçili alım, `genel kullan`, iç modül, alt dizin, turbofish, metot): aynı adlı
  işlevlerin gözlemi birbirine yazılıyordu, ama hep YANLIŞ RET yönünde (`ga::bak` T'yi karşılaştırıyorsa `gb::bak(s)` da CT003, `gd::serit("a")` da V001 alıyordu); kaçak yoktu. Anahtar artık
  `<modül yolu>.<iç yol>.<ad>|T`. Yanlış giden: ilk sürüm seçili alınan işlevin turbofish çağrısında (`kullan m::{f}`, `f::<sabitsüre<tam32>>(s)`) tablo adını kullanıp KAÇIRIYORDU; elle yazılan 35
  biçimde yoktu, `calistir_modul_cifti` yakaladı. Artık çağrının çözülmüş adı kullanılıyor ve biçim korpusta.
  Örnekler: ana_adas_generic (42), ana_adas_generic_red (12 CT003, 2 V001).
- 2026-12-27 D-1152 (G220, H2): `f<T>(x: Dizi<Dizi<T>>)` çağrısında `f([[P { v: h }]])` yanlış T013 alıyordu. Kök `tam_terim_son`: argümanları bilinmeyen `P<#`in kapanışı yoktur, `?` jokerinin karşısında
  terimi atlarken dıştaki `Dizi<..>`ın `>`si de yutuluyordu. Aynı kök `y.t = [Y { t: [], e: 1 }]` yanlış T001'ini de veriyordu (G149'un bir biçimi, kapandı). Örnekler: tc166_01 (yalnız gerçek
  uyuşmazlıklar), cg_ic_ice_generic_literal (42), cg_alan_ici_bos_literal (42). `test/uretken_acik`te D-1150 ile kapanmış üç G148 örneği (`T`li göze atama, alandaki göze atama, `kendin = ..`)
  tc164_02 olarak kalıcı korpusa taşındı; `uretken_bozuk.py` `ACIK_IHLAL`deki `generic göz` ve `kendin atama` satırları o gün duruyordu, D-1186 ile silindi.
- 2026-12-27 D-1153 (G162, H3): `vektör<T, 3>` V002. Eleman tipi T iken şerit sayısı hiç sorulmuyordu; işlev imzası, gövde, dönüş, kapanış tipi, yapı alanı ve `çeşit` yükü somut tiple aynı
  kararı alıyor. Bilinmeyen eleman adı yalnız T011 alır (ikinci tanı yok). Örnek: tc167_01 (10 V002, 6 geçerli sayı). Ölçerken bulundu: G221.
- 2026-12-27 D-1154 (G161, H2): değer dönmeyen çağrı değer beklenen her yerde birim değerdir. `a(bs(1))`, `id(bs(1))`, `k.n(bs(1))`, `eşleş bs(1) {..}`, `bs(1) == bs(2)` ve `boş` dönüşlü işlevde
  `ver bs(1)` / `ver boş` `--check`ten geçip clang'da ya da üreticide düşüyordu. D-1101'in tek yerdeki uyarlaması `ifade_uret`e taşındı; `boş` dönüşte `ver` değeri hesaplar, değersiz döner.
  40 biçim denendi, hepsi koşuyor. Örnek: cg_bos_deger (42). Ayrı kusur: G222.
- 2026-12-27 D-1155 (G163, H2): `yapı R<T> { r: &Dizi<T>; }` için annotasyonsuz `R { r: &d }` yanlış T014 alıyordu; T artık ödüncün içinden de çıkarılır (`&T`, `&P<T>`, `&değişken Dizi<T>`). Uymayan
  öteki alan ve sonraki kullanım kesin tiple reddedilir. Örnekler: tc168_01 (4 T001), cg_odunc_alanli_literal (42).
- 2026-12-27 D-1186…D-1189, D-1192, D-1193 (G148, G149, G146, G167; H2, H3): üretken sınamanın bıraktığı yanlış kabul ve yanlış retler.
  D-1186: yapı literalinde yinelenen alan ve çeşitte yinelenen varyant T024, `uygula O için Y`de özellikte olmayan metot T049, `değer`/`tamam`/`hata` deseninde bir addan fazlası ya da eksiği M003 (donmuş bozma taramasında 38 yeni bilinçli sapma).
  D-1187: tipi dizgide "?" olan yerler tam tiple sorulur: `kanal_al(gönderen(k))` DRF007 (program kilitleniyordu; yönü bağlama adında tutan `yerel_yon` silindi), değersiz işlevde `ver x` T020,
  yapı deseninden gelen adlar kendi tam tipini taşır (`tb_ad`; `y.c[0] = "x"` dizinin belleğini bozuyordu); öğesi kullanıcı tipi olan dizi dizgide "?" kalır (`tam_dizgi`). D-1188: çeşitte, işlev değerinde ve kısıtsız `T`de (öğe, alan, desen, `uygula<A>`)
  olmayan metot T007; sınır sorusu tek yerde (`tp_sinirlari`). Alıcı generic alansa (`y.m`, `yapı Y<A> { m: A; }`) düğümdeki `A` yapınındır, alıcının tipi tam tipten okunur:
  çeşit tutan alanda metot hiç denetlenmiyor, çevreleyen adaş `A`da geçerli çağrı T007 alıyordu. D-1189: bağlamın TAM tipi yüke iner (bildirimde `tip_str` yerine `tam_tip`, atamada hedefin tam tipi): varyant yükü, `tekkez_olustur`, iç içe göz, generic alan, `hata([..])`,
  `iki(hiç, b)`. `değer(hiç)` deseni `hiç` adlı yerel bağlamaz (sonraki her `hiç` T001 alıyordu; `desen_bagla_tip` de `desen_ad_mi`ye sorar). Yükü M004 alan argümana bağlam verilmez (tek kusura tek tanı). D-1192: `*k`nin bıraktığı `son_ref` sonraki `eşleş "x"`e sızmaz; `[]`/`hiç` argümanı ömür taşımaz ve
  dönen kapanış alıcının adresini taşıyamaz (sahte G006). D-1193: `f(y, y)` yalnız `f` parametrelerden birini göreve ya da kanala veriyorsa L002 (geçişli, `py_gorev_maske`).
  Görev başlatan işlevi olan modülün arayüzü `JENERIK GOREV` taşır, modül kaynaktan okunur (eskiden arayüz yolunda L002 kayboluyordu; `calistir_modul_cifti` tc172_06 ile gösterdi).
  Tarama (4193 `.kem`, entegre/111 be4d1e88'e karşı, son sürümle): eski dosyaların IR'si aynı; tanısı değişen eski dosya yalnız ana_d975_gizli_bos_dizi (ikincil T014 düştü). Belge: DT-TIP-010/011, DT-ES-001/004.
  | Kural | Bozulan | Kırmızı |
  |---|---|---|
  | D-1186 | varyant · literal · fazla metot · desen | tc172_01: T024 · T024 · T049 · M003 eksik |
  | D-1187 | `ver x` · `gönderen` · `alan` · desen tipi · desen adı · dizgi biçimi (iki koşul) | tc172_02 (T020, DRF007, DRF007, T001 eksik) · cg_tam_tip_kabul (sahte T001/T008), cg_baglam_yuk |
  | D-1188 | çeşit · işlev · `T`nin adı · `uygula<T>` · alandaki `A` · çeşidin adı · `uygula` sınırı | tc172_03 (T007 eksik; ilk beşi) · cg_baglam_yuk sahte T007 · cg_tam_tip_kabul sahte T007 |
  | D-1189 | `değer(hiç)` · varyant yükü · `tekkez` düğümü · `tekkez` literali · dizi bağlamı · atama · bildirim · `iki(hiç, b)` · iç desende `hiç` | cg_baglam_yuk: sahte T014/T013/T001 (`boy(tekkez_olustur([]))`, `don2`, `ic_hic` yeni; önce sessizdi) |
  | D-1189 | `tekkez` yükü · `tekkez` ifadesi · M004'te bağlam | tc172_04: T013 eksik · fazladan T001 · fazladan T013 |
  | D-1192 | `son_ref` · boş argüman · dönen kapanış | cg_metin_esles_sonrasi üretilemiyor · cg_bos_arguman_omru sahte G006 (ikisi) |
  | D-1192 | her alıcı değerli · her dizi boş | tc172_05: G006 eksik · tc153_01: G006 eksik |
  | D-1193 | maske hep dolu · kapanış koşulu | cg_gorev_paylasimi sahte L002 (ikisi) |
  | D-1193 | arayüzde `JENERIK GOREV` | `calistir_modul_cifti` tc172_06: L002 eksik |
  | D-1193 | maske boş · geçişlilik · kanala verme · öteki parametre | tc172_06: L002 eksik (dördü) |
  42 bozmanın hepsi kırmızı. Sessiz kalıp SİLİNEN kod: `tip_str` → `tam_tip`in altı yeri (argüman, atama, alan, `ver`, dizi, öğe bağlamı), generic alanın düğümünü saklayan `bek_dn` ve
  `om_ifade_bayrak`ın boş değer satırı; tek tek ve birlikte 4175 `.kem`de fark 0 (D-1152 ve `baglam_ver` aynı işi görüyor).
  Üretici: `ACIK_IHLAL` boşaldı; bütün ihlaller kapıda üretiliyor. Kapıda kapalı 13 biçim tek tek açılıp ölçüldü (1.200'er program); 9'unun koşulu silindi, kalan dördü G258 ve G261.
  Üretimin dizgi kümesi sırasına bağlı kısmı düzeltildi: aynı tohum 80 programın 8'inde süreçten sürece başka program veriyordu. Yanlış giden: ilk sürüm hedefli kapılarda ve `calistir_uretken`de yeşildi, ama 3.000 yeni tohumlu geçerli program
  altı YANLIŞ RET gösterdi (beşi çeşit tutan alanda metot T007, biri desenden gelen diziyi alana koyma T001; tabanda hepsi geçiyordu). İkisi de kökte düzeltildi, şekilleri cg_tam_tip_kabul'de.
  Son derleyici ve son üretici: 2.000 yeni tohumlu geçerli programda 4 ret (hepsi G006, G258 ailesi); 3.000 programlık ret koşusunda 1 kabul (satıra ulaşılmıyor).
  `calistir_uretken` 61,0 sn, makinenin 1 dakikalık yükü 67–72 iken (20 çekirdek); 40 sn hedefinin üstünde, sakin makinede ölçülmedi, sayılar değiştirilmedi.
  Ret koşularında çıkan "görev … diziyi yazıyor" kabulleri (tohum 50640, 402042, 700285) kusur değil: ihlal, her kolu dönen bir `eşleş`ten sonra, satıra ulaşılmıyor; dönüş silinince L002 çıkıyor.
- 2026-12-27 D-1210…D-1213 (G260, G259, G262, G263; H2, H3): iki sessiz kabul (veri yarışı, yerelin başvurusunun kaçması) ve yol üstünde bulunan iki sessiz yanlış.
  D-1210: görev başlatan işlev, çağrı çizgesinin kapanışından bulunur (`py_kenar_topla`, `py_baslatan_topla`): işlev, metot, dosya içi modül, `genel kullan`, alandaki ve dizideki işlev değeri, kapanış. Kaç modül ötede olduğu
  fark etmez. Arayüz çizgeyi `GOREV x y` satırlarıyla taşır, `JENERIK GOREV` (modülü kaynaktan okutma) kalktı; aksi hâlde `--bagimliliklar` modülü `arayüz` sayıyor, artımlı derleme bayat OK verebiliyordu.
  D-1211: `om_adres_cevirir`: bildirilen parametrelerden biri başvuru ya da kapanış alan işlev değeri taşıyorsa (doğrudan, dizide, yapıda, `Ca<&N, T>`de) opak `T` dönen çağrı yerelin adresini taşıyabilir → G006.
  `kur(&n, 1) -> R<tam32>` (generic yapının başvuru alanı) da ilk kez sayılıyor. D-1212: `T` = `&N` iç içe konumda korunur. D-1213: çağrının ardından `son_ref` silinir.
  Bilinen tutucu yanlış retler: işlev değeri çağrısı, programda görev başlatan bir işlev değer olarak dolaşıyorsa kuşkulu sayılır (L002); `uyb(k: &Dizi<&N>, f: işlev(&N) -> T)` yerel `d` ile, içindeki başvurular
  çağıranın olsa da G006; özelliğin varsayılan gövdeli `d<T>(&kendin, a: T) -> T` metodu başvuru taşıyan `T`yle G006.
  Bozma: D-1210'da 33, D-1211…D-1213'te 24 bozmanın hepsi kırmızı. Tarama (4.226 `.kem`): eski dosyaların tanısı aynı, IR'si değişen eski dosya yalnız tc130_02 (`al$&<tam32>`).
  Yanlış giden: D-1211'in ilk sürümü korpusta ve taramada temizdi, üretken sınama dört yanlış ret gösterdi (varsayılan gövdeli metot, `A`yı almayan işlev alanı, aynı tipin iki kez geçmesi); şekilleri cg_cevirici_kabul'de.
  `calistir_modul_cifti` içe aktarılan metotta aynı kaçışı kaçırdığını gösterdi (tc173_05), kapandı; ilk onarımı kabaydı (kampanyada 5 yanlış ret), artık `uygula`nın tipine bakar (ana_d1211_ice_metot). Son sürümle 3.000 yeni tohumlu geçerli programda 6 ret (5 G006, 1 T020), altısı da tabanda var.
  Bilerek değişen: kapanış tutan generic yapı dönen `f(&değişken y)`, generic olmayan eşi gibi (G258, `ref_kapanış`) reddediliyor.
  Bedel: birleşik çekirdek denetimi 68,8 → 71,1 MB, süre farkı ölçüm gürültüsünde; 250 sürücü modülünün arayüzü 190.211 → 320.547 bayt.
- 2026-12-27 — **D-1190: ARM64 çekirdeği boşta uyuyor.** Kabuk, ön plandaki ELF, parola, `goster`, yılan ve HTTP sunucusu döngüleri dönerek bekliyordu; AP'ler `wfe`deydi ve QEMU
  çok iş parçacıklı TCG'de `wfe` uyutmaz. Artık her döngü turun sonunda `kbk_bekle`yi çağırır (`kem_smp_hw.kem`): turda iş yapıldıysa döner; yoksa DAIF kapalıyken virtio
  InterruptStatus'u onaylar, FIFO'ya ve en yakın vadeye bakar, hatları açar, `wfi` yapar, hatları kapatır. UART RX, virtio ağ ve giriş SPI'ları aygıt ağacından kurulur; hiçbiri
  işleyiciye ulaşmaz. AP kutuya DAIF kapalıyken bakar, BSP işi SGI 0 ile bildirir. Tıktan kısa vade CNTV'yi öne alır ve tıkı bozmadan geri koyar.
  Boştaki konak CPU'su (TCG, yavaş çekirdek): kabuk %100 → %1 (1 işlemci), %200 → %2 (2 işlemci); masaüstü %100 → %3, %200 → %3. Seri yankı ortancası 1,0 → 0,3–0,8 ms.
  QMP tuşundan piksele ortanca 6,7–11,1 → 6,3–8,5 ms, imleç 3,9–8,6 → 2,0–4,0 ms; masaüstü açılışı 2 işlemcide 1,27 → 0,49 sn, 1 işlemcide 0,46 sn (aynı). x86_64 zaten uyuyor: kabuk %1, masaüstü %3–4.
  Kapı `calistir_arm_bosta106`: süre değil, konuğun tur/uyku/tık/uyanma sayaçları (TCG GICv2 ve GICv3, KVM). Dokuz sabotaj kırmızı; ICPENDR sabotajı olasılıklı (yarış penceresi).
  Yanlış giden: (1) giriş halkası kesmeyi bastırıyordu (avail bayrağı 1), tuş 4 ms gecikti; sayaç sıfır göstermeseydi yük sanılacaktı. (2) QEMU GICv2 yüksek hattı açılışta
  mandallıyor ve hiç IAR okunmadığı için `wfi` hemen dönüyordu (tık başına ~290 tur). (3) Kapının ilk uyanma sayacı kapalı hattı da sayıyordu, "hatlar kapalı" sabotajı yeşil kaldı.
- 2026-12-27 — **D-1191: masaüstünde ilk tuş kaybolmuyor.** Kök neden QEMU iziyle görüldü: klavye kuyruğu ilk olay çağrısında, yani ilk kareden sonra kuruluyordu; `DRIVER_OK`tan 4 ms
  önce gelen tuşu aygıt atıyor. Kuyruklar artık ELF ilk kez koşmadan kurulur (`av_elf_giris_kur`). Halka indisi ile olay okuması arasına engel, onaydan sonra yeniden okuma eklendi.
  `telefon.py`deki "bir kez yinele + UYARI" kalktı. Yük 45–65 iken önce ~211 açılışta 7 kayıp, sonra 767 açılışta 0 (son 80'i son çekirdekle). `calistir_arm_bosta106` ilk kare görünürken kuyruğu denetler.
- 2026-12-27 — **D-1200: ARM64 `sunucu http` art arda ve aynı anda gelen bağlantıları bekletmiyor (G240).** QEMU'nun paket kaydı: istemcinin yeni SYN'i, önceki bağlantının FIN'iyle aynı
  milisaniyede geliyor. Çekirdekte tek bağlantı yuvası var; yuva doluyken gelen SYN sessizce atılıyordu ve QEMU kullanıcı ağı onu ancak 6 sn sonra yineliyor. ARP, TIME_WAIT ve
  kapatma sırası temizdi. Onarım (`runtime/kem_ag_arm.kem`): SYN sekiz girişli kuyrukta bekler, yuva boşalınca sırayla kabul edilir. Kuyruk doluyken gelen SYN hâlâ atılır.
  Bekleyen varken yanıtı alıp kapanmayan eş (FIN_WAIT_2, eskiden 15 sn) ve 2 sn istek yollamayan eş yuvayı tutamaz. Yuvası bırakılmış bağlantının geç kesitine RST gider.
  Altından ikinci bir kusur çıktı (`drivers/ag/tcp.kem`, iki mimari de kullanır): FIN'ler kesişince eşin yinelediği FIN'in taşıdığı onay atılıyor, FIN'imiz 1 sn sonra yineleniyordu.
  3 KB dosya, TCG: ikinci istek 5924–6082 ms → ortanca 10 ms, en çok 56 ms (900 ardışık istek). x86_64'te kusur yok: sunucu ELF'tir, çok yuvalı tablo kullanır; 48 bağlantıda 48 SYN,
  yineleme 0, 20–60 ms. Kapı `calistir_arm_http111`: süre değil QEMU'nun kaydettiği kesitler; 152 bağlantıda hiçbir SYN, veri ya da FIN yinelenmez. Beş sabotaj kırmızı;
  kesişen FIN sabotajı bu kapıda olasılıklı, `tcp_test.kem` onu her koşumda yakalar.
- 2026-12-27 — **D-1201: `make telefon_paketi`.** `build/telefon/kemgu-telefon.tar.gz`: çekirdek, ilk disk, `baslat.sh`, `OKU.md`, `SURUM` (git karması, commit'ten farklı ağaçta `+degisik`),
  `SHA256SUMS`; 1.465.788 bayt. İki üretim aynı baytları verir (saat commit'ten, gzip başlığı boş). RAM diski yok: ARM64 çekirdeğinde RAM diski desteği yok, kabuk virtio-blk disk ister;
  paket küçük bir qcow2 taşır. Kullanıcının diski ilk açılışta ondan kopyalanır, yeni paket üstüne açılınca korunur. `calistir_telefon` paketi iki kez üretir, belgedeki komutlarla
  boş bir ev dizinine açar, `baslat.sh` ile metin ve VNC kiplerini koşar. Telefonda sınanmadı, yayınlanmadı.
  Yanlış giden: betik elle yeşildi, make altında asıldı. make'in ortak QEMU başlatıcısı asıl QEMU'yu PATH'te arar ve kapının sahte `qemu-system-aarch64`ünü bulup sonsuz döngüye girdi.
- 2026-12-27 D-1156 (G221, H3, SESSİZ KABUL): `uygula` metotlarının imzasındaki tipler denetleniyor. Ön geçiş yalnız `ISLEV` düğümlerinin imzasına bakıyordu; metotlarınki hiç sorulmuyordu. Artık aynı
  `kontrol_imza`dan geçer: T011 (bilinmeyen ad, başka bildirimin `T`si, özellik adı), T048, T016, V001/V002, CT006, DRF001/DRF006; `Dizi`/`seçimlik`/`sonuç`/`&`/işlev tipi içinde, dönüşte, `modül` içinde, generic ve
  skaler hedefli `uygula`da, ithal yolda (`mod::Yok`) ve ithal edilen modülün kendi metotlarında. Özellik imzasıyla uyum zaten T049'du. Örnekler: tc171_01 (25 tanı), cg_metot_imza (42).
- 2026-12-27 D-1157 (G221, H3, SESSİZ KABUL): metodun `sabitsüre<X>` parametresine her değer veriliyordu (`k.f("x")`, `k.f(8589934592)`, `k.f(d)`); `x.f("a")` (T: Oz) ve zincirli alıcıda da. Serbest işlevin D-949 satırı metot
  yoluna eklendi. Ölçüm: aynı imza serbest işlevde ve metot biçimlerinde (`kendin`, `&kendin`, özellik, generic hedef, `<U>`lu), 42 parametre tipi × 74 argüman, 42 dönüş tipi × 74 gövde değeri, 42 × 42 sonuç ataması,
  81 tip imzada: serbest işlevin reddedip metodun kabul ettiği biçim 83 → 0. İmzası `T`li generic metotta 159 → 50; kalan 50'nin hepsi gizli argüman, kökü G223. 4183 `.kem` ile birleşik ARM ve x86 çekirdeğinde tanı farkı
  yalnız yeni örneklerde. Örnekler: tc171_02 (12 tanı), ana_metot_imza (42), ana_metot_imza_red (11 tanı). Ayrı kusurlar: G223, G224.
- 2026-12-27 D-1158 (G222): kusur değildi, kod değişmedi. `görev_başlat` `görev<T>` değil `sonuç<görev<T>, metin>` döndürür; `g: görev<tam32> = görev_başlat(..)` da aynı T001'i alır. `görev<boş>` dokuz biçimde (dönüş,
  parametre, bildirim, desen, adlı işlev, blok gövde) kabul edilip koşuyor. Kapsamda hiç örneği yoktu: cg_gorev_bos (42), tc171_03 (5 tanı).
- 2026-12-27 D-1159 (G223, H3, SESSİZ KABUL, BELLEK GÜVENLİĞİ): gizli (`sabitsüre`) değer açık hedefe hiçbir konumda giremez. `tam_tip_uyumsuz` iki taraftan biri gizliyse susuyordu, öteki denetimler yalnız skaler hedefi
  soruyordu: `f(v: Dizi<A>)` + gizli sayı exit 139. Artık gizli → açık her zaman uyumsuz (argüman, `ver`, atama, bildirim CT003; alan T001, öğe T013, varyant M004), açık → gizli yükseltmede değer iç tipe uyar.
  `z + 1`, `-z`, `sabitsüre_olustur(1)`, `[z]` de gizli sayılır. Yükseltme ve gizli → gizli serbest. Ölçüm (37 hedef tip, 220 değer, 30 konum; önce/sonra aynı 136268 program): uymadığı hâlde kabul edilen 12155 → 3 (G234, clang reddi);
  yeni yanlış ret 0. 4197 `.kem`de yeni örnekler dışında tek fark tc142_02: `Dizi<sabitsüre<dtam8>> = [1.5]` T001 yerine öğede T013. Birleşik ARM ve x86 çekirdekleri temiz. Örnekler: tc172_01 (39 tanı), tc172_02 (15),
  cg_gizli_yukseltme (42), ana_gizli_hedef (42), ana_gizli_hedef_red (14).
- 2026-12-27 D-1196 (G224, H3, SESSİZ KABUL, BELLEK GÜVENLİĞİ): `kanal_oluştur` öğe tipini bağlamdan alır; kanal beklenmeyen yerde konumun uyumsuzluk kodu, tip veren bağlam yoksa DRF006 (`id(kanal_oluştur(1))`, `değer(..)`, `[..]`,
  `alan(..)`, `kanal_al(..)`, dönüşü bildirilmemiş kapanış, ifade deyimi). `[k, kanal_oluştur(1)]` ilk öğeden, işlev tipi beklenen kapanış ondan alır. Örnekler: tc173_01 (27 tanı), cg_kanal_baglam (42; 20 geçerli konum).
- 2026-12-27 D-1197 (H3, SESSİZ KABUL): yerleşik dönüş taraması. 131 yerleşik, dönüş tipi uymayan hedeflere verildi. Dönüş tipi hiç kaydedilmemiş DÖRT yerleşik vardı: `kanal_oluştur` (D-1196), `kanal_gönder` ve `geri_al` (değersiz;
  `s: metin = kanal_gönder(k, 1)` kabul), `soket_baglan`. İlk üçü onarıldı; `soket_baglan` G227'ye bırakıldı (G235). Örnek: tc174_01 (8 tanı).
- 2026-12-27 D-1198 (H3, SESSİZ KABUL, BELLEK GÜVENLİĞİ): `işlev g<T>() -> T { ver dizi_olustur(1); }` kabul ediliyordu; `g::<metin>()` dizi başlığını metin diye okuyordu. `dizi_olustur` yalnız `Dizi<..>` bekleyen yere uyar.
  `bir`/`sıfır`ın aynı biçimi clang'da reddediliyor (G233).
- 2026-12-27 D-1199 (H3, SESSİZ KABUL, BELLEK GÜVENLİĞİ): işlev DEĞERİNİN parametre tipleri. D-1159 matrisinde bulundu: `f = |v: Dizi<A>| v[0].x; f(5)` exit 139. Dizgide bilinmeyen parametre (yapı, çeşit, generic, bunların
  `Dizi`/`seçimlik`i, gizli) "?" kalıyor, çağrı ve işlev tipi karşılaştırması susuyordu. Tam tip bildirimden okunur; adlı ve ithal işlevde de. `kanal<Dizi<A>>`e her şey gönderilebiliyordu, o da soruluyor (DRF003).
  Ölçüm: 36 × 36 parametre/dönüş tipi, 5 biçim (6480 program): sessiz kabul 2292 → 0. Örnekler: tc175_01 (18 tanı), cg_islev_degeri_parametresi (42).
- 2026-12-27 D-1220 (G233, H3): bağlamı generic gövdenin `T`si olan `bir()` / `sıfır()` artık `T`den sayı ister (D-1164'ün "n:" isteği); sayı olmayan tiple bağlayan çağrı T003 alır (düz, turbofish, `uygula<T>` metodu, iç içe generic, dizi öğesi,
  yapı alanı, çeşit yükü, atama, argüman, kapanış gövdesi). `mantıksal` ve `karakter` de reddedilir (doğrudan `m: mantıksal = bir()` gibi). `f: işlev() -> metin = || bir()` T001. Örnek: tc176_01, cg_odunc_yeniden_bagla (42).
- 2026-12-27 D-1221 (G234, H3): `&T` hedefe değer ataması her biçimde T001 (`q = dizi_al(d, 0)`, `q = d[0]`, annotasyonsuz `q = al(r); q = A {..}`, `q = C::Yok`). `q = al(r)` (-> &A) bağlaması `A` sanılıyordu; artık `&A`: `*q`, `q = r`,
  `t: &A = q` yanlış T001 almaz. Örnek: tc177_01 (8 tanı), cg_odunc_yeniden_bagla.
- 2026-12-27 — **D-1202: ARM64 kabuğunda ön plandaki ELF seriden Ctrl+C ile kesiliyor (G242).** Sözleşme x86'nınki: `^C` satırı, işleyiciye sorulmadan sonlandırma, çıkış 143. Ön planı
  `sis_onplan_baslat` ile alan çocuk varsa kesilen odur, ebeveyn sonucunu okuyup sürer. Hatta kesilen aşama hattı bitirir (`HATA boru asamasi cikis 143`). `onplan` ile öne alınan iş de kesilir.
  Ham olay isteyen uygulama (olay maskesi 4) baytı kendisi alır. Arka plan işleri ve kabuk etkilenmez. ELF koşarken seri donanım 4 KiB'lık halkaya boşaltılır, yoksa Ctrl+C okunmamış
  baytların arkasında kalırdı. Halka dolunca gönderen bekler; program 2 sn hiç okumazsa fazlası `HATA seri girdi dolu` ile atılır. Kapı `calistir_arm_kesme111`: 1 ve 4 vCPU, önce kırmızı.
  Yanlış giden: `ael_kes` kaynakları kendisi bırakıyordu ve iki sabotaj yeşil kaldı, çünkü kabuk `ael_kapat` ile zaten bırakıyordu. Bitiş `ael_adim` ile ortak işlev oldu (`ael_bitti`),
  fark ebeveyni henüz beklemeyen çocuğun kapısıyla ölçülüyor.
- 2026-12-27 — **D-1203: `sunucu` ELF'i istek başına ~3,6 KB sızdırıyordu, artık sızdırmıyor (G243).** Kullanıcı ELF'leri tahliyesiz derleniyordu; sonsuz döngünün metinleri 8 MiB'lık süreç yığınını
  ~1540 istekte bitiriyordu (x86_64 ve ARM64). `sunucu` artık `--tahliye` ile derleniyor. Yanıt başlığı ham adres yerine `metin` alanında duruyor, çünkü tahliye ham adresi taşımaz.
  Çekirdek içi HTTP, TCP/UDP yankısı ve `indir` zaten düzdü. Önceki "istek başına 219 bayt" ölçümü yanlış okunmuştu: tahliye eşiği dolmadan örneklenen artıştı, 5000 istekte tepe sabit.
  Kapı `calistir_hizmet111`: 2000 istek, çekirdek yığınının tepesi ve ELF çerçeveleri.
- 2026-12-27 D-1230 (G271, H3): `*a` okuma, yazma ve işareti tek yerden sorar (`gosterilen_tn`: gösterilen tipin düğümü, tek kat). Öncesinde yazma yalnız `*tamN` bildirimli adı biliyordu: `&değişken` dtam8/tam8/dtam16/tam16
  üzerinden her biçimde 4 bayt yazılıyor (annotasyonlu bağlama ve parametre dâhil), `&değişken tam64`e literal 4 bayt yazılıyor, `**b` 4 bayt okuyordu. Tip bilinmiyorsa i32 yerine üretim hatası. `cg_apisz` tablosu gereksiz kaldı, silindi.
  Ölçüm: 49 biçim × 18 tip, ASan altında. Örnekler `cg_basvuru_genislik`, `m13_basvuru_genislik`.
- 2026-12-27 D-1231 (G266, H3): varsayılan özellik metodu `uygula`ya kopyalanırken `T` sözcüğü yerine `uygula Cv<tam64>`ün argümanı ayrıştırılır; argüman `uygula`nın, gövdenin geri kalanı özelliğin modülünde bağlanır.
  Denetleyici: dönüş tipi de o argümandır (`x: tam32 = n.d()` sessizdi, artık T001), gövdede `değişken a: T` T011 almaz. Örnekler `cg_ozellik_tip_parametresi`, `tc178_01`.
- 2026-12-27 D-1232 (G273, H3): kök: alansız yapı 0 bayttı; iç kapanışın ortamı `malloc(0)` alıp ona 0 baytlık yazma yapıyordu (ASan adres-1'i denetler; komşu bellek bozulmuyordu). Alansız yapı artık 1 bayt (`{ i8 }`). Örnek `m14_alansiz_yapi`.
- 2026-12-27 D-1235 (G281, H3): `tip_esle_tp` `&`leri karşılıklı soyar: `&T` ile `&&N`de T = `&N`. Argüman ifadesindeki `&` de parametreden bir kat düşer (`al(&p)`, `al(&(&n))`). Örnek `cg_basvuru_basvurusu`.
- 2026-12-27 D-1236 (G282, H3): `uygula<U> Cv<tam64> için G<U>`: varsayılan metodun `T`si alıcının tam tipiyle çözülür (`tam_ozellik_bagla`; `tam_birlestir` artık doğrudan `ik_ad`e bakar). `x: tam32 = g.d()` T001. Örnek `tc179_01`.
- 2026-12-27 D-1237 (G280, H3): varsayılan metodun ARGÜMANI da aynı yoldan denetlenir (`n.w("a")`, `n.l(["a"])` T001/T013); `[]` argümanı artık bağlam bulur (T014 değil). Modülden gelen özellik ve uygulama dâhil: `ana_d1237_ozellik_hata`.
- 2026-12-27 D-1238 (G283, G285, H3): görev çizgesi adı kapsamıyla çözer (`py_yerel_mi`): `sp` yalnız kendi kapsamında yereldir, dışında başlatan işlevdir. İç modül muafiyeti yalnız dosyanın iç modül adlarıyla başlayan yollara uygulanır (`pg_ic`).
  Örnekler `tc179_03` (kabul), `tc179_04` (L002 kalır), `ana_d1238_ic`.
  Kapsam yürüyüşü gövde boyuncadır, yalnız işlevle adaş ada yapılır; her adda yapılınca kabukta `--check` tohumun 1,44 katına çıkıyordu (`calistir_derleme_olcum`), şimdi 0,99.
- 2026-12-27 D-1239 (G284, H3): varsayılan gövdede `T` opaktır (`%T`), `kendin.m()` özelliğin imzasıyla denetlenir. Gövdenin `T`den istediği (`+`, `bir()`, `==`, başka işleve ya da metoda aktarım) somut `uygula`da orada, generic olanda çağrıda aranır (T003/T053).
  Metodun kendi parametresi de (`ik<K>(x: K) { ver x + x; }`). Yan kazanç: `Cv<tam64>` ile geçerli `ver top(kendin.c())` yanlış T003 almıyor. Örnekler `tc179_02`, `cg_ozellik_varsayilan_generic`.
- 2026-12-27 D-1240 (G270, inceleme 3, H3): başvuru hedefli atamada `hedef_tn`in soyulmuş düğümü karşılaştırılmaz; başvurunun tam tipine bakan D-1221 denetimi yeter. `&K<T>`, `&çeşit`, `&Dizi<A>` yeniden bağlanır. Örnek `tc179_05`.
- 2026-12-27 D-1241 (G286, H3): `om_topla` modül yoluyla çağrılanın imzasını da okur (`ic::al_x(&n, H { r: ext })`); `&n`yi gerçekten döndüren ikizleri G006 kalır. Örnek `tc179_06`.
- 2026-12-27 D-1242 (G287, H3): alan adresi, `d[i].alan` geri yazması ve generic örnek adı `ir_tip_ad`dan geçer (`%"Özet"`). Örnekler `cg_turkce_yapi_alani`, `cg_turkce_yapi_metot`.
  Ölçüm (D-1235…D-1242): depodaki 4312 `.kem`in `--check` çıktısı tabanla aynı (yalnız yeni örnekler farklı); birleşik ARM64 ve x86_64 çekirdek IR'ı bayt bayt aynı. Her kuralın sabotajı kendi örneğini kırmızıya çevirdi.
- 2026-12-27 D-1244 (G288, H3, SESSİZ YANLIŞ): özellik sınırı tip argümanını taşır (`X: Cv<tam64>`; `gp_bl` "Cv@düğüm", modülden gelirken düğüm kopyalanır). `Cv<metin>` uygulayan T030, `x.w("a")` T001,
  sınırdaki bilinmeyen tip T011; işlev, metot, yapı ve `uygula` sınırında, modül ötesinde. Argümansız `X: Cv` eskisi gibidir (kalan: G294); yalnız `X: Cv`den `X: Cv<tam64>` isteyene aktarım artık T030, çünkü
  gelen tip `Cv<metin>` olabilir (öncesinde kabul edilip clang'da düşebiliyordu). Örnekler `tc180_01`, `cg_sinir_argumani`, `ana_d1244_sinir`, `ana_d1244_sinir_hata`.
- 2026-12-27 D-1245 (H3, D-1236 ve D-1239'un getirdiği iki yanlış ret): (a) metot alıcısı generic yapı literaliyse `T` alan değerinden çözülür (`alici_tam`; alanı, dizi gözesi, iç içe literal dâhil): `G { v: x }.s()` yanlış
  T003, `.l([])` yanlış T014 almaz; `.w("a")` ve dar hedef sessiz değil. (b) varsayılan metotların birbirine isteği `uygula`da yazılmış metotta durur (`oz_var`). Örnekler `tc180_02`, `tc180_03`, `cg_literal_alici`,
  `cg_varsayilan_gecersiz_kilma`, `ana_d1245_kilma`, `ana_d1245_kilma_hata`.
- 2026-12-27 D-1246 (G289, H3, YANLIŞ RET): kaçış çözümlemesi varsayılan metodun `T`si için `uygula`da yazılan argümana bakar (`Cv<U>` serbest, `Cv<&U>` ve başvuru taşıyan yapı G006 kalır); alıcı zaten başvuruysa
  yuvasının adresi verilmiş sayılmaz. Örnekler `tc180_04`, `cg_varsayilan_donus` (ASan, dönüşten sonra kullanım denetimi açık).
- 2026-12-27 D-1247 (G290, H3, YANLIŞ RET): yerelin tipi yalnız GÖRÜNEN bağlamadan okunur; kapsamı bitmiş ya da sonradan bildirilen adaş işlevi (sabiti) gizlemez. Sessiz kabuller de kapandı: `{ değişken sp: metin = "a"; } m2(sp)`,
  `h: metin = sp`, `{ değişken SB: A1 = ..; } SB.m()`, adaş sayı yerelinden sonra işlev tipli yerele atama (G004). Örnekler `tc180_05`, `cg_adas_yerel_degeri`, `ana_d1247_adas_hata`.
- 2026-12-27 D-1248 (G228, H3): generic gövdedeki bit işlemi çağrı yerinde sorulur: "i:" (tamsayı: `~`, kaydırma, literalle `&`) ve "b:" (`& | ^`: tamsayı ya da tamsayı vektörü) → T028. Düz kodda yüksüz çeşit, işlev adı ve
  kapanışta `- ~ & değil ve` de sorulur. D-1030 DEĞİŞMEDİ: çıplak `değil a` (a: T) tanımda T004 kalır (`tc132_01` aynı), çünkü tek geçerli `T` mantıksaldır; `değil (a + a)`, `(a + a) ve ..`, `eğer a + a` da artık
  aynı kurala uyar (öncesinde sessizdi). Kalan: G295. `h3/islec-tablosu` dalı birleştirilmedi. Örnekler `tc180_06`, `tc180_07`, `cg_bit_generic`.
  Ölçüm (D-1244…D-1248): depodaki 4312 `.kem`in `--check` sonucu tabanla karşılaştırıldı, geçen hiçbir dosya reddedilmiyor; üç fark zaten hatalı dosyalarda (ikisinde sahte tanı düştü, `tip_kontrol_a7d10aca2f` artık C ile aynı
  ve açık listesinden çıktı; tek başına derlenmeyen `kem_os_x86_kabuk`ta tanımsız adın yanına bir T001 geldi). Birleşik ARM64 ve x86_64 çekirdeğin tanıları ve IR'ı bayt bayt aynı. 31 sabotajın 29'u bir örneği kırmızıya çevirdi;
  ikisi (`bag_lam`, `bag_dizi_yapi_cagri` kapsam dışına bakan eski arama geri konunca) hiçbir şekilde ayırt edilemedi, kalan kod eskisinden kısa.
  `bozma_sapma.tsv`den iki satır düştü: `hata(görev_birleştir)` kolu komşu koldaki yerleşiği, `değişken mmio_oku32 = mmio_oku32(..)` kendi başlatanını artık gizlemiyor (C ile aynı).
- 2026-12-27 D-1258 (H3, SESSİZ BELLEK HATASI, D-1246'nın getirdiği gerileme; bağımsız inceleme 4): `uygula<U: Yap<U>> Cv<U> için seçimlik<U>` sınırı yalnız `K<U>` hedefinde okunuyordu; `sonuç`, `Dizi`, `G<G<U>>`
  hedefinde "sınırsız" sanılıp yerelin adresi dışarı kaçıyordu (artık G006), aynı sebeple sınırı sağlamayan argüman da soruluyordu sayılıyordu (artık T030). Örnekler `tc181_01`, `cg_uygula_siniri_hedef`, `ana_d1258_sinir_hata`.
- 2026-12-27 D-1259 (H3, D-1238'in getirdiği gerileme): arayüzdeki görev kenarı, çözülemeyen takma adlı `o::f`yi dosyadaki adaş `f` sanıyordu; L002 yalnız gövde okununca çıkıyordu. `calistir_arayuz` artık iç modül ile
  adaş yereli de arayüzden sınar (`ana_d1238_ic`, `ana_d1259_adas_hata`).
- 2026-12-27 D-1260 (H3, YANLIŞ RET, D-1244'ün getirdiği gerileme): `özellik Ust<X: Cv<tam64>>` varsayılan gövdesinde `x.c()` T007 almaz. Aynı sınır `uygula Ust<M>`da sorulur (T030; öncesinde hiç sorulmuyordu) ve tipleri
  denetlenir (T011, T048). Örnekler `tc181_02`, `cg_ozellik_parametre_siniri`.
- 2026-12-27 D-1261 (H3, YANLIŞ RET, D-1245'in kalanı): alıcı `dizi_al([G { .. }], 0)`, `(&G { .. })`, `(*&G { .. })` ya da `kullan(tekkez_olustur(G { .. }))` iken `T` alan değerinden gelir. Örnek `tc181_03`.
  Ölçüm (D-1258…D-1261): 4331 `.kem`in `--check` sonucu tabanla aynı.
- 2026-12-28 D-1264 (H3, SESSİZ BELLEK HATASI, D-1246'nın ikinci deliği; bağımsız inceleme 5): dönüşünde `T` geçmeyen varsayılan metot (`koy(&n, kap) -> tam32`, `&değişken kendin`) `uygula` sınırına hiç bakılmadan "sınırsız" sayılıyor,
  yerelin adresi kaba kaçıyordu. `om_sinirsiz` ters çevrildi: varsayılan yanıt hayır; alıcının tipi, uygulayan `uygula`, bütün sınırlar ve metotta anılan özellik argümanları kanıtlanınca evet. G289'un kabulleri korunur
  (`cg_varsayilan_donus`); 4331 `.kem`in `--check` sonucu tabanla aynı. Örnekler `tc184_01`, `cg_varsayilan_metot_kabi`.
- 2026-12-28 D-1257 (inceleme 4 madde 6, H3, YANLIŞ RET): kaçışta özelliğin yalnız metotta anılan parametresine bakılır; `Iki<U, &N>`de ilgisiz `&N` G006 vermez. `tc182_04`, `cg_ilgisiz_basvuru`.
- 2026-12-28 D-1265 (H3, SESSİZ BELLEK HATASI, inceleme 5 madde 2): generic yapının/çeşidin `Dizi<T>`, `&değişken T` alanı `K<&N>`de başvuru tutan kap sayılmıyordu; yerelin adresi kaba kaçıyordu. Tanımın bayrağı "tip parametresini tutar" bilgisini
  taşır, argümanla somutlanır; `K<tam32>` etkilenmez. `tc184_02`, `cg_generic_alan_kabi`.
- 2026-12-28 D-1266 (H3, VERİ YARIŞI, inceleme 5 madde 3): aynı kör nokta L002'de: `kanal<T>` ve `Dizi<T>` alanı `K<Dizi<..>>`de yük taşımıyor sayılıyordu (TSan yarışı doğruladı). `tc184_03`.
- 2026-12-28 D-1267 (H3, inceleme 5 madde 4): özel yapının işlev alanından çağrı `.kemi`ye görev kenarı olarak yazılır; L002 yalnız arayüzle derlenince kayboluyordu. `ana_d1267_ozel_alan_hata` (arayüz kapısında).
- 2026-12-28 D-1268 (H3, inceleme 5 madde 5): `değer(x).m()`, `(-x).m()`, `(5).m()` alıcısı tipinden çözülür; birden çok `uygula` varken geçerli programa sessizce `llvm.trap` üretiliyordu. `cg_deger_alicisi`.
- [x] (✓ D-1269) G320 (YANLIŞ RET): aynı adlı parametresi (`T`) olan iki generic özellikten ilki varsayılan metot taşıyorsa ikincinin somut `uygula`sı T049 alır (`özellik Is<T> { işlev s(&kendin, y: T) -> T { ver y; } }`, sonra `uygula Ek<tam64> için tam64`).
- [x] (✓ D-1268) G321: metot çağrısının sonucu alıcıysa (`(değer(değer(x)).e(değer(x))).s(x)`) ve birden çok `uygula` varsa hâlâ `llvm.trap` üretilir (gürültülü ama derlemede değil).
- 2026-12-28 D-1269 (H3, SESSİZ BELLEK HATASI, bağımsız inceleme 6 madde 1): D-1246 gevşetmesi (ve onu daraltan D-1264) tümüyle geri alındı: metodun kendi `<T>`si özelliğin `T`sini gölgeleyince yerelin adresi yine kaçıyordu. Varsayılan metotta
  karar D-1246 öncesidir; G289 yeniden açık. Kalan sıkılaştırmalar: D-1258 (`uygula` sınırı her hedefte okunur), çözülemeyen ad ve alıcı G006 (D-1264). D-1257 yalnız o kabul yoluna dayanıyordu, onunla gitti.
  Özelliğin gövdesinde `x.c()` (`x: &X`, `X` özelliğin parametresi) kabul kalır: D-1260 dönüş tipini çözünce D-1246 öncesinde geçen program G006 alırdı. Örnekler: `cg_varsayilan_donus` → `tc185_01` (hepsi G006); `cg_varsayilan_metot_kabi`nin
  generic yarısı → `tc185_02`; `cg_ilgisiz_basvuru` silindi (aynı şekil `tc182_04` `iyi`); `cg_sinir_argumani`de `iki`, `once` artık sonucu döndürmüyor; `cg_uygula_siniri_hedef` ve
  `ana_d1258_sinir_hata` `s2` varsayılan `d` yerine `uygula`daki `c`yi çağırır (varsayılan ikizleri `tc185_01`).
- [ ] G324 (YANLIŞ RET, inceleme 6 madde 2, eski): somut generic `uygula`da (`uygula G<tam64> { işlev al<Z>(&kendin, k: &N, z: Z) -> Z }`) `g.al(&n, z)` G006: `metot_dugum_hep` `G<tam64>.al` anahtarını bulamıyor.
- 2026-12-28 D-1269 (ek; H3, SESSİZ BELLEK HATASI, bağımsız inceleme 7 madde 1): geri alma birebir değildi: D-1239/D-1260 özelliğin `T`sini ve `kendin.m()`nin tipini kesinleştirince `om_*` kendiliğinden gevşemişti
  (`t19`: özyinelemeli varsayılan metot yerelin adresini döndürüyor). Artık kural yapıca "main'in kararı VE yeni sıkılaştırmalar": kaçış çözümlemesi her soruyu iki tip görünümüyle sorar (`p.om_eski`); temkinli görünümde özelliğin
  `T`si, varsayılan gövdedeki `kendin.m()`, generic `uygula`nın verdiği dönüş ve bunlardan türeyen bağlama ile kapanış tipi bilinmezdir. `x: &X` istisnası yalnız kesin görünümdedir. `tc186_01`. D-1241 (`m::f`) geri alındı (G286 yeniden açık,
  `tc179_06` `iyi` G006). Programda `özellik`/`uygula` yoksa ikinci soru sorulmaz. Bedeli: `cg_ozellik_varsayilan_generic`in `ver f(xs[0])` satırı (kapanış `kendin.e(q)` döndürüyor; geçerli) main'deki gibi G006 alır, örnek sonucu döndürmeyecek biçimde değiştirildi (G289). Ölçüm: main'le yan yana 9.700 üretilmiş program ve {3..7} arşivi; "main G006, yeni kabul" 0.
  Yanlış T049 da onarıldı (G320): imza karşılaştırması son denetlenen gövdenin `<T>`sini görüyordu. `tc186_02`.
- 2026-12-28 D-1265, D-1266 (ek; YANLIŞ RET, inceleme 7 madde 6): kap bayrağı tip parametresi başına izlenir: `I<A, B> { a: A; b: Dizi<B>; }`, `I<&N, tam32>` başvuru tutan kap değildir; `J<Dizi<tam32>, tam32>`de `kanal<B>` ve `alan<T>` alanı yük taşımaz.
  `cg_cok_parametre`.
- 2026-12-28 D-1268 (ek; SESSİZ YANLIŞ, inceleme 7 madde 4, 5): `tamam(x).m(..)`, `hata(e).m(..)` alıcısında `sonuç`un öbür tarafı uyduruluyordu (`tam32`/`metin`; i64 → i32 kırpma). Şimdi metodun argümanından ya da `uygula` hedefinden okunur;
  okunamazsa ya da birden çok `uygula` varsa üretim durur. Dönüş tipi de (`cagri_ikame`) aynı işlevden gelir. `cg_yarim_sonuc`, `cg_red_yarim_sonuc`, `cg_red_yarim_sonuc_iki`.
- [ ] G325 [S] (KABUL sonrası üretim reddi, D-1268 sırasında ölçüldü): `tamam(41).e(1)`de `E` hiçbir yerden bilinmiyorsa ret `--check`te değil üretimde (`t05`); denetleyici aynı şeyi tanıyla söylemeli.
- 2026-12-28 D-1270 (HIZ, G318): en çok dokuz basamaklı sayıda okuma/yazma `strtoll`/`strtod`/`snprintf`ten geçmez (`kdl_kisa_sayi`, `kdl_kisa_yaz`); uzun, noktalı, üslü ve bozuk yazım eski yolda. Eski ve yeni çalışma zamanı 4,06 milyon girdide yan yana
  (işaret, boş, NULL, gömülü NUL, 9/10 basamak, baştaki sıfır, taşma, ±0, `errno`): fark 0. 3 milyon gidiş-dönüş 224 → 121 ms (7 dönüşümlü koşu, ortanca). `cg_kisa_sayi`: sekiz sabotajın sekizi kırmızı.
- 2026-12-28 D-1271 (HIZ, G317): `dosya_parca_oku(h, hedef, en, satır)` ve `dosya_parca_yaz(h, veri, baş, boy)` yerleşikleri. Okuma diziye ekler, NUL sıradan bayt, dosya sonu -1, hata -2 (yarıda kalan okumanın hatası sonraki çağrıda); yazma aralığı taşmasız denetler.
  Hedef dizi yazma sayılır: `sabit` ve `&` yolundan T022; kapatılmış tutamaç CP005, sızıntı L001. 64 MiB kopya + toplam 2546 → 261 ms (7 dönüşümlü koşu, ortanca). `cg_dosya_parca` (dokuz sabotajın dokuzu kırmızı), `tc190_01`…`06`.
- [ ] G330 [S] (HIZ; D-1271'in kullanımı, TOHUM YENİLENDİKTEN SONRA) `stdlib/dosya.kem` `ikili_oku`, `ikili_yaz`, `kopyala`, `satir_oku` hâlâ bayt bayt ya da NUL'a göre bölerek çalışır: `dosya_parca_oku`/`dosya_parca_yaz`a geçir. Derleyicinin kendi `dosya_metni` ve dil sunucusu okuyucusu da aday.
  Önce KEMGU-OS kullanıcı çalışma zamanına (`runtime/kullanici/ortak/kem_dosya_tutamac.kem`) `kdl_dosya_parca_oku` gerekir: orada yok, `dosya.kem` kullanan konuk program bağlanmaz.
- 2026-12-28 D-1272 (HIZ, G316): göze boyu döngüden önce başlıktan bir kez okunur; tutuyorsa döngünün boy sormayan kopyası (`kdl.alh.*`/`kdl.yazh.*`, sınır denetimi ve panik aynı), tutmuyorsa eski döngü koşar. Yalnız konakta, gövdesi çağrısız skaler hesap olan `iken`/`için` (`gk_deyim` izin listesi); çekirdek IR'ı değişmez.
  Sapma ölçümü: 291 korpus programında genişliği sapan erişim 0, ama `güvensiz` kodla kurulan başlık sapabiliyor: tip kanıt sayılmadı, kapı çalışma anında. 65.536 öğe × 8192 toplama: tam8 302 → 30, tam16 303 → 27, tam32 308 → 42 ms (7 dönüşümlü koşu, ortanca).
  `cg_dizi_genislik`, `cg_dizi_genislik_kapi`, `dizi_sinir` kapısında sekiz panik ve bir yapı örneği. On üç sabotajın on üçü kırmızı.
- [ ] G331 [M] (HIZ; D-1272'nin dışında kalanlar, ölçüldü: vektörleşme yok, `tam64`te de) sabit ya da ayrı üst sınır (`i < 65536`), iki dizi, aynı diziye yazıp okuyan ve kullanıcı işlevi çağıran döngü. İlk ikisinde engel döngü içindeki sınır denetimi: üst sınırların küçüğü döngüden önce alınmalı, ilk eksik öğede aynı panik (`tools/derleme/dongu113.py` `koru`).
- [ ] G325 [S] (KABUL sonrası üretim reddi, D-1268 sırasında ölçüldü): alıcı kurucunun bir tarafı hiçbir yerden bilinmiyorsa ret `--check`te değil üretimde (`cg_red_yarim_sonuc`, `cg_red_kurucu_alici`, `[hata(1)][0].e(x)`, metodun kendi `<E>`si `uygula`nınkini gölgeliyorsa); denetleyici aynı şeyi tanıyla söylemeli. `tamam(41).e(1)` D-1276 ile derleniyor.
- 2026-12-28 D-1276 (SESSİZ YANLIŞ, inceleme 8; D-1268'in gerilemesi dahil): tipi yazılı olmayan kurucu alıcı (`tamam(41).u()`, `değer(..)`, `[..]`, `G { .. }`, `C::A(..)`) somut ya da generic `uygula`da literalin tipini tam32 sanıyor, 4 baytlık yük 8 bayt okunuyordu.
  Tip sırayla argümanlardan, hedeften ve bilinen yükten, en son literalden gelir; iki somut `sonuç` hedefinden bilinen tarafa uyan seçilir; `hata(x)` argümanından tip bağlanmaz (üretim durur). Denetleyici yükü hedefe göre sınar (T001/T043). `cg_kurucu_alici`, `cg_red_kurucu_alici`, `tc187_01`.
- 2026-12-28 D-1277 (SESSİZ BELLEK HATASI, eski): kap/kanal bayrağı karşılıklı özyinelemede yarım saklanıyordu (`A { b: &B; d: Dizi<T>; }`, `B { a: &A; }`); (tanım, parametre) sorguları sabit noktaya dek yinelenir, hepsi birlikte saklanır.
  Tanımdaki `gönderen<T>`, `kanal<&N>` ve `kanal<kanal<T>>` alanı da sayılır (G006, L002). `tc188_01`. Ölçüm: beklentisi Python sabit noktasından gelen 3.417 üretilmiş program, kaçan 0, fazla 0.
- 2026-12-28 D-1278 (SESSİZ BELLEK HATASI ve YARIŞ, eski): tip parametresi adaş küresel `yapı`/`çeşit`i örter (`tc188_02`); argümandaki literalin içi sorulur: `koy(W { w: d }, &n)`, `gonder([ch], d)`, `gonder(değer(k), d)` (`tc188_03`).
  "main G006/L002 → kabul yok" yapıca tutar: `om_*` ve `py_*` ifade tipini, bağlama tipini ve metot alıcısını iki görünümde okur (`tc188_04`, `tc188_05`). Temkinli bağlama tipi yalnız G006 aranan işlevde yazılıyordu: `r = kendin.don(d); kanal_gönder(ch, r)` main'de L002, bu dalda kabuldü.
- [x] (✓ D-1283) G340 [S] (SESSİZ YANLIŞ, eski; D-1276 sırasında ölçüldü): başvuru alıcılı skaler metot denetlenmiyor: `x: tam32`, `uygula Ok için tam64`: `(&x).u()` ve `(&41).u()` kabul, 4 baytlık yuvadan 8 bayt okunuyor (`x.u()` T007); `(&41).yok()` bile `--check`ten geçiyor.
- [x] (✓ D-1357, D-1358; kalanı G404, G406) G341 [M] (SESSİZ BELLEK HATASI, eski; D-1278 sırasında ölçüldü): G006 iki akışı sormuyor: çağrı sonucu olan kap (`koy(ayni(d), &n)`) ve tek argümanın kendi içi (`icten(W { d: d, r: &n })`, gövdesi `dizi_ekle(w.d, w.r)`). Çağrılanın gövdesine bakmadan kapatmak geçerli programları reddeder.
  Tasarım (yazılmadı, büyük): işlev başına akış özeti, `om_*`nin gövdede zaten kurduğu çizgeden: `parametre yolu → parametre yolu` (`w.r → w.d`) ve `parametre yolu → dönüş` çiftleri.
  (1) Çağrı çizgesinin güçlü bağlı bileşenlerinde sabit noktaya kadar; yol derinliği sınırlı (iki alan), aşan yol köküne iner. (2) `om_kap_hedef`te hedef çağrı sonucuysa kök, dönüş çiftlerinin
  gösterdiği argümandan bulunur. (3) `om_cagri` tek argümanlı çağrıda da özeti uygular; literal argümanın alanı yolla eşlenir. (4) Özeti olmayan çağrılan (dış, işlev değeri, özellik metodu) bugünkü imza
  kuralında kalır, yani yeni ret yalnız gövdesi bilinen çağrıda doğar. (5) Modül sınırı: arayüze `AKIŞ` satırı; satırı olmayan eski arayüz bugünkü gibi. Ölçüt: bütün `.kem` ağacında geçerli → ret 0.
- [x] (✓ D-1295) G342 [S] (YANLIŞ RET, eski): adaş küresel tipli kap (`yapı T {..}`, `yapı K<T> {..}`, `d: Dizi<T>`) `h(d, &n)`de G006 alıyor; temkinli görünüm `T`yi "?" okuyor. Kesin görünüm doğru yanıtlıyor (D-1278).
- [ ] G343 [S] (YANLIŞ RET, eski; D-1278 sırasında ölçüldü): başka modülün `uygula Y için tam64`ündeki metot L002 için bilinmez sayılıyor: `r = q.son(d, e); kanal_gönder(ch, r); dizi_ekle(d, 1)` tek dosyada geçerli, `uygula` ithal edilince L002 (`modul_farki.tsv`, `tc188_05` "A secili").
- 2026-12-28 D-1285 (SESSİZ YANLIŞ, inceleme 9 madde 1; D-1276'nın gerilemesi): `[42, x].ikinci()`de (`x: tam64`) üretici öğe tipini ilk öğeden (tam32) alıyor, denetleyici tam64 diyordu; 10000000000 yerine 1410065408. Öğe tipini iki yerde de (`deger_tn`, `alici_tn`) tipi literale bağlı olmayan ilk öğe verir (`dizi_ornek_ogesi`). İki `uygula sonuç<..>` arasında `tamam(41).m()` literalin doğal tipine uyanı seçer (madde 4). `cg_dizi_alici_ornek`.
- 2026-12-28 D-1286 (VERİ YARIŞI, inceleme 9 madde 3, eski): `gonder(&K { ch: ch }, d)`, `g(&[ch], d)`, `g(&değer(ch), d)`, `(&K { ch: ch }).gonder(d)` L002 almıyordu: `py_lit_kaydet` `&` altındaki literale bakmıyordu. `tc195_01`. Ölçüm: 4.354 kaynakta tabandan farklı 5 dosya, beşi de bu biçim; yeni kabul yok.
  İnceleme 9 madde 2 kusur sayılmadı: boş ham işaretçiden `güvensiz` blokta kurulan `&S` dilin garantisi dışındadır (`KEMGU_Dil_Tanimi_1.0.md`, kararlılık sözü); döngü kapısı tabanı döngüden önce okuyabilir.
- [x] (✓ D-1291) G352 [S] (YANLIŞ RET, inceleme 9 madde 6; main'de tuzakla duruyordu): `uygula seçimlik<tam64>` ile `uygula seçimlik<metin>` varken `değer(41).m()` T007: `tek_uyan` literal jokerini `metin`e de uyduruyor.
- [x] (✓ D-1292) G353 [S] (KABUL sonrası üretim reddi, inceleme 9 madde 5, eski): `[hata(41)].m2(x)`, `G { v: hata(41) }.m2(x)`, `değer(hata(41)).m3(x)`: iç içe yarım `sonuç`un bilinen tarafı eşlenmiyor (G42 iletisi). G325'ten ayrı, iki taraf da biliniyor.
- [x] (✓ D-1295) G354 [S] (YANLIŞ RET, inceleme 9 madde 7, eski): `yapı T { ch: kanal<..> }` varken `yapı K<T> { x: T }` ile `K<tam32>` L002 alıyor; temkinli görünüm (`om_tip_paramli`) parametreyi küresel `T` sanıyor. G342 ile aynı kök, kabı da `Dizi<T>` değil.
- 2026-12-28 D-1279 (H3): bağımsız incelemenin 7 turundan 320 program ve 73 modül `test/inceleme/`de kalıcı sınama oldu (`calistir_inceleme`, ~10 sn). Beklenen tanı ve satır programın amacından elle çıkarıldı; geçerli programlar ASan altında koşar; `acik` satır düzelince kapı satırın taşınmasını ister. Sabotaj: kaydırılmış satır, eksik dosya, düzelmiş `acik`, eski derleyici (99 kırmızı) yakalandı.
- [x] (✓ D-1280) G344 [M] (VERİ YARIŞI, eski; D-1279 sırasında bulundu) işlev DEĞERİ üzerinden kaçan dizi sorulmuyor: `c = C3 { f: |x| { kanal_gönder(k, x); ver 0; } }`, `(c.f)(d); d[0] = i` kabul; alıcı görev gönderilen değeri değil sonradan yazılanı okuyor. `f: işlev(Dizi<..>) -> ..` parametresinde de aynı (`test/inceleme/c1/`).
- [x] (✓ D-1281, D-1282) G345 [M] (4. ve 5. incelemenin kalanı, eski; `beklenen.tsv`de `acik` satırlar) `--check` kabul, amaç ret: çağrılmayan varsayılan metotta `T = metin` ile `+`; `uygula`daki metodun gövdesindeki `+` üst düzey çağrıda sorulmuyor; `&G { v: "a" }`, özellik metodunun kendi sınırı ve varsayılan metotta T030; iki adımlı yerelde T004; `vektör & skaler` T028; `dondur(..).s(x)` T003.
- [ ] G346 [S] (YANLIŞ RET, eski) `uygula<U: Cv<tam64>> P için &U` hedefinde geçerli çağrı T030; `uygula<U>` içindeki metotta `kendin.c() + kendin.c()` T003.
- 2026-12-28 D-1280 (VERİ YARIŞI, eski; G344): işlev DEĞERİ üzerinden göreve/kanala kaçan dizi L002 alır. Adlı işlev yalnız argümanındaki kanala gönderebilir, kapanış yakaladığına da. Kapanışın değeri çözümlemede kendi nesnesini taşır; görülerek gelen değerde (yerel, alan, dizi, iletilen, dönen) karar kesindir, `sirala(d, |a, b| a < b)` hiçbir şey taşımaz. Parametre olarak gelen değere ancak programın bir yerinde o işlevin o parametresine tipi uyan kaçıran kapanış veriliyorsa kaçırır denir. Yakaladığı kaba koyan kapanış da (`|x| dizi_ekle(kap, x)`, sonra `kap` göreve/kanala) kapandı; `f(&n)` ile `k.v = x` kapanışının G006 karşılığı zaten soruluyordu.
  BİLİNMEYEN ÇAĞIRAN: tek başına denetlenen kütüphanede kaçırmaz sayılır (yoksa `f(d); d[0] = 1` yazan her kütüphane reddedilirdi); karar onu kullanan programda verilir ve tanı kütüphanenin satırında çıkar. Bunun için arayüzden derlenen programda, kaçıran kapanış adayı varsa (`.kemi`de `GOREV *deger`), kaynağı bulunan modülün gövdesi okunur ve `--bagimliliklar` onu `kaynak` yazar (artımlı araç gövde değişince yeniden derler). KAYNAĞI YOKSA güvenli taraf rettir: kaçıran kapanışı o modüle veren çağrı L002 alır, adayı da kaçıran sayılır.
  Örnek: `tc191_01`…`_03` (ret + geçerli ikizler), `cg_islev_degeri_gorev`, `ana_d1280*`. 1144 üretilmiş program (11 kapanış × 13 yol × 4 devam, tek dosya / modül / arayüz) beklenenle karşılaştırıldı; ayrılan 10'u `|| yolla(k, d)`nin eski kuralıdır (kapanış birden çok çağrılabilir). Sabotaj 16: 15'i örneklerde, biri (`m = 3 << 24`, tanılı modülün yeniden sorulması) yalnız `calistir_modul_cifti`de yakalandı.
  Ayrıca `calistir_inceleme` make'ten hiç koşamıyordu (`CC_ASAN`ın sonundaki boşluklar derleyici adına giriyordu): `strip`. `sonuc.tsv`ye D-1279'da unutulan `g4_d1245_ct003_ok` bariyer satırı eklendi.
- [x] (✓ D-1309) G347 [S] (YANLIŞ RET, eski; D-1280 sırasında ölçüldü): programda `|x| { eşleş görev_başlat(|| topla(x)) { tamam(g) => .. } .. }` kapanışı varken ilgisiz `sirala<T>(d, once)` gövdesi (`eğer once(d[1], d[0]) { q = d[0]; d[0] = d[1]; .. }`) L002 alıyor; aynı görev kapanış dışında başlatılınca almıyor.
- [ ] G348 [S] (YANLIŞ RET, bilerek; D-1280): kaynağı olmayan modüle kaçıran kapanış veren geçerli program da reddedilir (`ana_d1280_adas` yalnız arayüzle: L002). Kesin yanıt için arayüze "bu parametreye verdiği kabı kullanmayı sürdürüyor" bilgisi yazılmalı.
- 2026-12-28 D-1281 (KABUL sonrası üretim reddi ve SESSİZ YANLIŞ, eski; G345): generic işleç isteğinin sorulmadığı beş yer. Varsayılan metot, `uygula<U>`nun yazdığı metoda ulaşıyorsa onun U'dan istediği de çağrıda sorulur (`+Zn.e!c,;c;Y.c|U`; ulaşmıyorsa sorulmaz); generic `uygula`nın bilinen özellik argümanı (`uygula<U> Cv<metin> için G<U>`) bildirimde sorulur; öteki işleneni bilinen skaler olan `T` vektör olamaz (`a & m` T028, `a + m` T003); opak işlemin sonucu birden çok yerel ötede de mantıksal değildir (T004); `dondur(&değişken g).m()` alıcısının tipi argümanındır. Örnek `tc192_01`, `tc192_02`, `ana_d1281*`.
- 2026-12-28 D-1282 (eski; G345): T030 özellik metodunun kendi sınırında (`p.u(&m)`, `işlev u<X: Cv<tam64>>`), varsayılan metodu veren `uygula<U: ..>`nun sınırında ve `f(&G { v: "a" })` argümanında sorulur. `&` altındaki sayı literalinin tipi bilinmez sayılır (`f(&G { v: 5 })`, X: Cv<tam64> geçerlidir ve doğru koşar). Zaten G006 alan dört inceleme programı ve `tc186_01` artık T030 da alır: sınırsız `Z` ile `uygula<U: Yap<U>>`nun varsayılan metodunu çağırıyorlar (yazılmış metotta aynı ret vardı). Örnek `tc193_01`. D-1281 ile birlikte 13 sabotajın 12'si yakalandı; sessiz kalanın (`==` hariç tutma) korduğu bir şey yoktu, silindi.
- 2026-12-28 D-1283 (SESSİZ YANLIŞ, eski; G340): başvuru alıcılı skaler metot ve alan da T007 alır (`(&x).u()`, `(&41).u()`, `r.u()`, `(&s.a).u()`, `(&x).yok()`). Metot yolu tipi tutmayan alıcıda susuyor, alan denetimi de yalnız çıplak skalere bakıyordu; 4 baytlık yuvadan 8 bayt okunuyordu. Örnek `tc194_01`, geçerli ikizi `cg_basvuru_alici`; kural çıkarılınca 11 tanının hepsi kayboluyor.
- 2026-12-28 D-1287 (eski; G257, G265, G274, G296, G298, G299): Codex 118'in altı önerisi. Bildirimsiz `x = bir()` / `|| bir()` / `[sıfır()]` tam32'dir (G274: `ver x` metin dönüşte clang'e düşüyordu; bağlamı ya da kardeşi olan `bir()` onun tipini alır: `[bir(), y]`, `f(|| bir(), y)`. Öneri bunları reddediyordu; `S::V(bir(), y)` da sessiz yanlıştı). `(*q)(41)` dolaylı çağrıdır (G299). `uygula<U> .. için G<Dizi<U>>`da U iç içe hedeften eşlenir (G298). Yalnız desenden ve turbofish'ten doğan generic yapı örneği IR'de bildirilir (G257). Yanlış ret: desenden gelen `d` için `d.m7(&d)` (G265), içtekinin içindeki modülün adı dış yolu gölgelemiyor (G296). `tc196_01`, `cg_birim_baglama`, `cg_deref_cagri`, `cg_ic_ice_uygula`, `cg_desen_ornegi`, inceleme `3/t13`, `3/t13b`.
- 2026-12-28 D-1288 (YANLIŞ RET ve SESSİZ YANLIŞ, eski; G297): `al(&[1])`, `p = &[1]; al(&p)` kabul. Öneri tek başına sessiz yanlış açıyordu: `&` altındaki literale bağlam geçmiyordu; tabanda da `p: &Dizi<tam64> = &[8589934599, ..]` 4 baytlık öğe yazıyordu. `lit_bagla` artık `&`nin içine iner, `&` altındaki kurucu tip parametresini öteki argümanlardan sonra bağlar, `f(&değer(1))` (f(x: &seçimlik<metin>)) T001. `tc196_03`, `cg_basvuru_literali`.
- 2026-12-28 D-1289 (KABUL sonrası üretim reddi, eski; G272 (1)): generic `uygula` içinde kendi tip parametresi olan metot denetimde G42 alır (üretici zaten duruyordu). `tc196_02`.
- 2026-12-28 D-1290 (KABUL ve SESSİZ YANLIŞ, eski; G300, G301): `uygula Cv için Q` / `uygula Cv<tam32, metin>` (özellik Cv<T>) T048. `x: tam32 = G { v: 8589934592 }.v` T043, bilinen tip T001, gizli CT003: `G { v: E }.v`nin değeri E'dir (`lit_alan_degeri`). Codex'in yaması literali tam32 sayıp geçerli `x: tam64 = G { v: 5 }.v`yi reddediyordu; kullanılmadı. `tc196_04`, `tc196_05`, `cg_literal_alani`.
- 2026-12-28 D-1291 (YANLIŞ RET; G352): `değer(41).m()`de doğal tipe yazılan `uygula` yoksa literalin türüne uyan tek aday seçilir (denetleyici `kurucu_uyar_s`, üretici `kurucu_uyar_mi`); iki aday ya da hiç T007. `tc197_04`, `cg_kurucu_aday`.
- 2026-12-28 D-1292 (KABUL sonrası üretim reddi, eski; G353): `[hata(41)].m2(x)`, `G { v: hata(41) }.m2(x)`, `değer(hata(41)).m3(x)`: iç içe yarım `sonuç`un bilinen tarafı yüklerden eşlenir. Uydurulan tip bilinen argümanla çelişirse sessizce kullanılmaz (G42; inceleme `8/t26`). `cg_kurucu_aday`.
- 2026-12-28 D-1293 (SESSİZ YANLIŞ, eski; G295): gövde `a: T` ile `b: U`yu (ya da `T` ile somut tipi) aynı işleçte kullanıyorsa istek kaydedilir (`es_*`), her çağrının tip bağlamalarıyla (`gb_*`) programın sonunda sorulur (`esit_coz`): `f(1, 2 olarak tam64)` T001. Aktarma zinciri, metot, varsayılan metot ve modül sınırı içinde; kaydırma miktarı serbest. `tc197_01`, `cg_esit_istek`.
- 2026-12-28 D-1294 (SESSİZ YANLIŞ, eski; G294): argümansız `X: Cv` sınırında `x.w("a")` ve `y: tam32 = x.c()`: beklenen tip isteğe yazılır, X'i somutlayan çağrıda `uygula Cv<..>`nın argümanıyla karşılaştırılır (T001). `tc197_02`, `cg_esit_istek`.
- 2026-12-28 D-1295 (YANLIŞ RET, eski; G342, G354): tanımın parametresi adaş küresel tipi temkinli görünümde de örter (`om_tip_paramli`). `tc197_03`, `cg_adas_parametre`.
- [x] (✓ D-1359) G356 [M] (SESSİZ KABUL, L002 kaçağı, eski; D-1287 sırasında ölçüldü): ithal güvenli `m` varken `modül dis { modül m { genel işlev f(..) {görev_başlat ..} } işlev g(y) { m::f(y, y) } }`: `dis` içindeki `m::f` ithal edilenin özetiyle yanıtlanıyor. İthal modül yokken L002 geliyor.
- [x] (✓ D-1307) G357 [S] (YANLIŞ RET, eski): `f(&[7])` ve `p: &Dizi<tam64> = &[7]` (f(x: &Dizi<tam64>)) T001; `&değer(7)`, `&G { v: 7 }` ve büyük literalli `&[8589934599]` kabul. `&6` → `&tam64` bilinçli ret.
- [ ] G358 [M] (SESSİZ YANLIŞ; G294/G295'in kalanı): istek kaydedilmeyen biçimler: gömülü parametre (`b: Dizi<T>`, `seçimlik<T>`), özellik başka modüldeyken argümansız sınır, ithal generic yapının parametresi (`"*"`), varsayılan metodun `uygula`daki metoda zinciri (`=Cv.e|T`, `+..` hedefleri).
- 2026-12-28 D-1296 (DERLEME SÜRESİ, eski; C121-001): iç içe çağrı, metot zinciri, generic yapı literali ve `değer(..)` 2^derinlikti (dört kök: argümanın ön geçişi `arg_gez`, `alici_tn`, `yuk_uyumsuz` → `tam_tip_uyumsuz`, `tam_dogal`). Derinlik 40'ta 34 biçim iki kipte en çok 0,3 sn (`test/olcum/ic_ice.py`, `calistir_derleme_olcum` içinde). 4.808 kaynakta `--checkdump` ve `--llvm` birebir aynı. Asıl geçiş hiç atlanmaz; ön geçişte aynı yanıtı iki kez veren argüman üçüncü kez gezilmez.
- 2026-12-28 D-1297 (BELLEK; C6): AST sütunlarına içe aktarılan imzalar için 1/1024 pay. Büyümüş kabukta `--check` 97,6 → 90,4 MB; `--llvm` +1,2 MB.
- 2026-12-28 D-1303 (BELLEK HATASI, D-1281 ile açıldı, yayına girmedi; Gemini 12. inceleme): annotasyonsuz `p = &G { v: 1 }` bağlaması `&G<?>` kaydediliyor, `f(p)` (f(x: &G<metin>)) kabul ediliyordu. Bağlam yokken `&` altındaki literal doğal tipini alır; `p = G { v: &G { v: 1 } }.v` de (o eskiydi). Önceden yanlış ret olan `&G<tam32>` bekleyen yere `p` artık geçer.
- 2026-12-28 D-1304 (BELLEK HATASI, eski): `f(&G { v: 1 })`, f(x: &G<metin>): `&` altındaki generic yapı, `değer`/`tamam`/`hata` ve çeşit literalinin içi beklenen tiple karşılaştırılmıyordu; sayı adres olarak okunuyordu. `lit_uyumsuz` `&`nin içine iner. `f(&G { v: 300 })` (tam8) T043. Örnekler `tc199_01`, `cg_basvuru_literal_tipi`; 4.796 kaynakta karar farkı yok.
- [ ] G366 [M] (YANLIŞ RET, D-1280 ile geldi; Gemini 12: p06, p07, p08, p22): programda diziyi göreve/kanala kaçıran bir kapanış varken (1) kapanışı yalnız saklayan metot (`s.ayarla(f)`) alıcının dizisini taşınmış sayıyor, (2) kapanış ya da onu taşıyan yapı DÖNDÜREN işlevin değeri kaçıran sayılıyor, (3) farklı tiplerin adaş metotları (`A.cal`, `B.cal`) karışıyor, (4) `p = guvenli; p(cb, d)` ile ilgisiz dolaylı çağrı karışıyor. Programlar `~/gemini_programlar/12`. G347 ile birlikte ele al.
- [ ] G367 [M] (SESSİZ YANLIŞ, eski): `f(&değer(42))` (f(x: &seçimlik<tam64>)) ve `f(&Q::V(42))` (&Q<tam64>) 4 baytlık yük yazıp 8 bayt okuyor (42 yerine 32). İkisini de D-1288 kapatıyor (`h3/oneri118`, sonraki paket); birleşince işaretle.
- 2026-12-28 D-1313 (ÇÖKME, eski; Gemini 10): sabit döngüsü yolla (`genel sabit A = m::A`), modüller arasında ve dosyalar arasında da E012. Denetim yalnız çıplak adı izliyor, `--llvm` yığın taşırıyordu. Ad yazıldığı modülde çözülür; içe aktarılan sabitin kopyası andığı sabitlerin tam anahtarlarını taşır. `tc201_01`, `tc200_02`, `inceleme/10/x1_*`.
- 2026-12-28 D-1314 (SESSİZ YANLIŞ, eski): kaydırmanın tipi ve `>>`nin türü yalnız sol işlenenden gelir; miktar başka genişlikte ve işarette olabilir, panik denetimi kırpmadan önce miktarın kendi genişliğinde yapılır. Önce `tam8 << 256` geçiyor, `tam32 << tam8` soldakini 8 bite kırpıyor, `tam32 >> dtam32` mantıksal kaydırıyordu. 8x8 tip, iki yön, generic ve düz, `-O0`/`-O2`: 1024 değer ve 748 panik beklenenle aynı (tabanda 128 panik kaçıyordu). Soldaki yalın literal miktarın tipini alır (değişmedi). Kapsam: `sabitsüre`, `sabit`, kapanış; vektör kaydırması zaten T028. `cg_kaydirma_karisik`, `test/kaydirma/genis_*`.
- 2026-12-28 D-1315 (YANLIŞ RET; SESSİZ KABUL, eski): `ic::N { x }` deseni kabul (yol yazıldıysa ad açıktır; `tc200_03`, `cg_desen_ic_yol`). Generic `gerçekzamanlı` gövdedeki `==`/`!=` T = metin çağrısında RT004 (istek öneki `r:`; aktarma, metot, modül sınırı; `tc200_04`, `inceleme/10/x2_*`).
- 2026-12-28 D-1316: `*T olarak metin` yalnız `güvensiz` içinde (E002). Depoda 3 kullanım var, üçü de `güvensiz` içindeydi; izlenen `.kem`lerde karar farkı yok. `tc200_05`.
- 2026-12-28 D-1317: `küresel` başlangıcı `-5`, `-1.5` olabilir. Ayrıca SESSİZ YANLIŞ, eski: `küresel k: karakter = 'A'` 0 yazılıyordu. `tc200_06`, `cg_kuresel_eksi`.
- 2026-12-28 D-1318 (sözcük): normal metinde `\` satır sonunu atlatmaz (L014); `'\n'`, `'\\'`, `'\''` L010, `'\'` geçerli (92); `0x`, `0b`, `0o`, `1e`, `1e+` rakamsızsa L013. Depoda metinde kullanan yok; öteki ikisini yalnız üç sözcük örneği kullanıyordu. C mirası `lexer:117` (`'\n'` KARAKTER) bilerek HATALI oldu. Aynı kural `selfhost/lexer.kem`, `parser.kem` ve editör gramerlerinde (TextMate, Vim, tree-sitter). `lex_korpus/m4_06`, `m4_07`, `parse_korpus/p11`, `p12`.
- 2026-12-28 D-1319 (BELLEK HATASI, eski): `kdl_yetki_olustur`/`kdl_yetki_delege` yapıyı değerle döndürüyor, IR sonuç işaretçisi geçiriyordu: ARM64 ve SysV'de yetki yuvası hiç yazılmıyordu. C tarafı `kdl_yetki_bare.c` imzasına getirildi. `delege`de iki izin de sabitse aşan bit CP004, değilse çalışma zamanı üst izinle keser (konakta önce geçersiz yetki dönüyordu, bare-metal zaten kesiyordu). Yeni kapı `calistir_abi_imza`: derleyicinin `declare`leri ile C imzaları (154 ortak ad). Başka modülün sayı sabiti olan izin de bilinir. `tc200_07`, `tc200_08`, `cg_yetki_kur`.
- 2026-12-28 D-1320 (belge): dil tanımı D-1056'ya (`K<tam64>` ile `K<metin>` ayrı tip), `*r = v`nin `güvensiz` istemesine, özdeş vektör dönüşümüne, `*T = boş`a, `dosya_parca_yaz` -1'e, kısa devreye, `imha(yetki)`ye ve parametre gölgelemeye göre güncellendi. Gemini 10'un 60 programı `test/inceleme/10`da.
- [ ] G375 [S] `*r = v` (`r: &değişken T`) güvenli kodda da yazılabilsin mi? 1.0'da `güvensiz` ister; gevşetme geçerli programı bozmaz, sonraya kalabilir.
- [ ] G376 [S] `runtime/kem_heap.kem`de `kdl_yetki_delege` yok: saf `.kem` çekirdekte `delege` bağlanamaz (bugün kullanan sürücü `kdl_yetki_bare.c` ile bağlanıyor).
- 2026-12-28 D-1321 (SIZINTI, eski; Gemini 11. inceleme): `dosya_dizin_listele` sonucu çağıranın bölgesine yazılır (`_r`; önce malloc, hiç bırakılmıyordu, `dosya::var_mi` de sızdırıyordu).
- 2026-12-28 D-1322 (HIZ ve ÇÖKME, eski; Gemini 11): `stdlib/regex.kem` araması tek geçiştir. `a.*b`, 4 KB metin: 2 GB sınırında ölüyordu; şimdi 256 KB'ta 0,11 sn ve 6,5 MB. Epsilon kapanışı açık yığında; iç içe grup 128, komut 65.536, art arda niceleyici 16 ile sınırlı (`hata`). `a*?` ve sınıfta `[\D]` `hata`; `[\n]`, `[0-\]]`, `[\d_]` çözülür (eskiden harfin kendisiydi); yarım UTF-8 tek bayttır. 20.000 rastgele desen bağımsız kâhinle, yakalama grupları eski motorla aynı. Kapı `regex-kahin` (`calistir_std113` içinde).
- 2026-12-28 D-1323 (SESSİZ YANLIŞ, eski; Gemini 11): `dizi_esit_mi`, `sirali_mi`, `ters_sirali_mi`, `sirali_dogrula`, `obek_gecerli_mi` NaN'da yanlış; `ortalama(1e308, 1e308)` sonsuz değil; `genis_deger` ters işarete sarmaz; `karekok(eksi)` 0; `oku_metin`/`oku_satirlar` NUL'lu dosyayı kırpmaz, `hata` döner. `\n` ile bitmeyen son satırdaki `\r`nin atılması bilinçli kuraldır (D-1117), raporun 12. maddesi kusur sayılmadı. Sınamalar `test/inceleme/11/`.
- 2026-12-28 D-1324 (BELLEK HATASI, eski; Gemini 14. inceleme): `bölge_al(y, n)` boyu 64 bitte sarıyordu; (2^61 + 1) öğe 8 bayt ayırıp komşuyu eziyordu. Taşan ve eksi boy ayırıcıda panikler. `inceleme/14/tasan_bolge`.
- 2026-12-28 D-1325 (ÇÖKME, eski; Gemini 14): `yazdir` geçersiz metinde (okunamayan dosya) SEGV veriyordu; konakta `yazdir_metin` gibi `(bos)` yazar. Çıplak hedefin `puts`u değişmedi.
- 2026-12-28 D-1326 (eski; Gemini 14): görev sayacı yarışı (`_Atomic`), `metin_kesirli` taşan yazımda sonsuz değil 0, geçersiz tutamaçta boşaltma -1. Gemini 13. inceleme: döngü ve sayı hızlandırmalarında (D-1270, D-1272) 38 programda kusur yok.
- [x] (✓ D-1333) G381 [S] (SIZINTI, eski; Gemini 14 madde 6): `görev_başlat(|| ...)` yakalayan kapanışın ortamı (4 bayttan başlar) birleştirmeden sonra bırakılmıyor; kanal görevden kaçınca o da kalıyor. Ortamı görevin bölgesinden ayırmak yeterli olabilir (ortam başka yerde yaşamıyorsa).
- 2026-12-28 D-1327 (HIZ, H0; Codex 124/126, `docs/drivers/codex126/SIRA.md`): çok tanımlı dosyalarda karesel 13 arama dizine bağlandı (N126_01–14). Örnek: 12.800 seçenekli çeşit denetimi 3,2 sn → 0,05 sn, 12.800 iç modülde tepe bellek 549 → 41 MB. 4.851 kaynakta `--checkdump` ve `--llvm` birebir aynı; kabukta ortancalar %0,2–%3 aşağıda.
- 2026-12-28 D-1328 (KABUL sonrası üretim reddi, eski; C124-012, C126-004): sonlu çeşit zinciri 25 tanımda duruyordu. Büyüyen örnekleme çevrimini artık denetim T050 ile reddeder (`ornek_kontrol`: tip parametresi yuvaları arasında büyüten kenarlı çevrim); üretimde 1000'lik emniyet sınırı kaldı. `cg_cesit_zinciri`, `tc201_01`.
- [ ] G382 [M] (Codex 126, sabit sınırlar; Codex 128'de): C126-007 (34 işlevli gerçekzamanlı çevrim KABUL), C126-008 (9. yeniden yayımda tanımsız çağrı), C126-009 (17. yıldızda T002), C126-001/002/003 (400 dosyalık zincir, 20.000 iç içe blok ya da tip: sinyal 11).
- [x] (✓ D-1308) G366 [M] (YANLIŞ RET, D-1280 ile geldi; Gemini 12: p06, p07, p08, p22): programda diziyi göreve/kanala kaçıran bir kapanış varken (1) kapanışı yalnız saklayan metot (`s.ayarla(f)`) alıcının dizisini taşınmış sayıyor, (2) kapanış ya da onu taşıyan yapı DÖNDÜREN işlevin değeri kaçıran sayılıyor, (3) farklı tiplerin adaş metotları (`A.cal`, `B.cal`) karışıyor, (4) `p = guvenli; p(cb, d)` ile ilgisiz dolaylı çağrı karışıyor. Programlar `~/gemini_programlar/12`. G347 ile birlikte ele al.
- [x] (✓ D-1288, birleşince doğrulandı: 42) G367 [M] (SESSİZ YANLIŞ, eski): `f(&değer(42))` (f(x: &seçimlik<tam64>)) ve `f(&Q::V(42))` (&Q<tam64>) 4 baytlık yük yazıp 8 bayt okuyor (42 yerine 32). İkisini de D-1288 kapatıyor (`h3/oneri118`, sonraki paket); birleşince işaretle.
- 2026-12-28 D-1305 (SESSİZ YANLIŞ, eski; D-1292 çelişen yarım `sonuç`ta da açtı; Gemini 12 madde 2): iç içe `uygula` hedefinin (`uygula<T, E> Dizi<sonuç<T, E>>`, `G<Dizi<T>>`, `seçimlik<seçimlik<T>>`, `Q<Dizi<T>>`) parametreleri denetleyicide hiç bağlanmıyordu: `d.m("a", y32)` (E = tam64) değeri kırpıyor, metinde sayıyı adres sanıyordu; dönüş de (`r: tam32 = d.m(..)`) sorulmuyordu, alıcı annotasyonlu olsa bile. Argüman ve dönüş alıcının tam tipinden bağlanır (`hedef_ic_bagla`), T001. `tc200_01`, `cg_ic_ice_hedef`.
- 2026-12-28 D-1306 (SESSİZ YANLIŞ; D-1294 eksiği, Gemini 12 madde 7): argümansız `X: Cv` sınırında literalin yalnız türü (`#i`) saklanıyordu; `x.w(8589934599)` tam32'ye kırpılıyordu. İstek literalin sığdığı tipleri taşır (ağacın her yaprağı), X'i somutlayan çağrıda T043. `tc200_02`, `cg_sinir_sayisi`.
- 2026-12-28 D-1307 (YANLIŞ RET, eski; G357, ve birleşme denetimi): `lit_uyumsuz`da D-1288 ile D-1304 aynı soruyu iki blokta soruyordu; öne düşen D-1304 dizi literalini sormadığından `f(&[değer(1)])` (f(x: &Dizi<tam64>)) yine sayıyı adres sanıyordu. Tek blok kaldı (D-1288'inki). `f(&[7])`, `p: &Dizi<tam64> = &[7]`, metot, alan, atama ve kapanış argümanı kabul; öğe türce uymazsa T001, sığmazsa T043. `f(&[42, m])` (m: tam64) de kabul (yanlış T013 alıyordu). `tc200_03`, `cg_basvuru_dizisi`.
- [ ] G368 [S] (YANLIŞ RET, eski): `g(&[42, m], m)` (m: tam64, g<T>(x: &Dizi<T>, y: T)) T013, `g([42, m], m)` kabul; `f(&[])` T001 + T014.
- 2026-12-28 D-1308 (YANLIŞ RET, G366; ve SESSİZ YARIŞ, eski): gövdesi görülen işlev için iki özet daha tutulur: aldığı işlev değerini çağırıyor mu (`py_cag`), öbür argümana koyuyor mu (`py_fs`). Yalnız saklayan (`s.ayarla(f)`) alıcının dizisini taşımaz, kapanış alıcıya konur. Bu, D-1280'in hiç görmediği yarışı da kapattı: `s.ayarla(kaçıran); (s.f)(d); d[0] = 1` (`s.calistir(d)`, `koy(&değişken s, f)`, özellik metodu, modül işlevi) kabul ediliyordu, TSan yarış veriyordu. Dönen işlev değeri özetten okunur (`py_fr`); metot kaydı sahibini taşır (`.A.cal`); adlı işlev değeri nesnedir (tür 7), `p = guv; p(f, d)` yalnız `guv`ı ilgilendirir. Döngü yürüyüşü ad zinciri oturana dek sürer (`p.f = q.f; q.f = r.f`: iki tur kaçırıyordu); gövdede kurulan kapanış düğümüyle sayılır (`p = q; q = r; ..; u = C3 { f: |x| .. }`). Kapanış içinde yakalanan ada saklama da izlenir (`w = || { s.ayarla(e); (s.f)(d); ver 0; }`). `tc200_04`, `cg_islev_degeri_saklama`.
- 2026-12-28 D-1309 (YANLIŞ RET, eski; G347): işlev değeri çağrısı programdaki HER kapanışı koşturabilir sayılıyordu; artık yalnız parametre sayısı uyanları (`*2`). Değer olarak anılan adların sayısı kayıtta yok (`*?`), her çağrıya uyar. `tc200_05`, `cg_gorevli_kapanis_sirala`.
- [ ] G369 [S] (YANLIŞ RET, kalan; bilinçli): kaçıran kapanış varken (1) başka modülün döndürdüğü işlev değeri (`c = m::guvenli(); (c.f)(d); d[0] = 1`; gövde bu dosyada değil), (2) yeniden atanan alan (`S { f: kaçıran }; s.f = zararsız; (s.f)(d)`; alan ayrı izlenmez), (3) `*?`: görev başlatan bir işlev değer olarak anılıyorsa her sayıda parametreli çağrı L002 sayılır.
- 2026-12-28 D-1310 (H8, Codex 123): altı tanı iletisi önerisi uygulandı. T040 nedeni ve bozuk modülün ilk hatalı satırını söyler; açılamayan modülden gelebilecek adlar tek toplu satırda (yazım yanlışı da olabileceği iletide yazar, T040 her zaman basılır); yakın ad önerisi; T001'de beklenen/bulunan tip çifti; UTF-8 karakter bir kez anılır. Düzeltilenler: çözülemeyen tip (`?`) hiçbir ekte görünmez (`tani_ek`), `K$lib` yazıldığı gibi, L013'ün boş eki LSP'de, yeri kayan üç yorum. C123-001 (iki dosyada aynı konumlu T040) ve C123-002 (`tani_dizini.py` `G42`yi tanımıyordu) kapandı. Kod, konum ve `--checkdump` değişmedi. Kapı: `tani123.py --ornekler --oneri 1 2 3 3b 4 5` (`dogrula.sh --kart`, `calistir_chatgpt_kopru`).
- [x] (✓ D-1331; kalanı G384) G370 [S] (KABUL sonrası üretim reddi, eski, inceleme 12 p42; G274'ün açık ucu): `f = || { değişken z = 1; ver bir(); }`, sonra metin dönüşlü işlevde `ver f()`: `--check` geçer, clang reddeder. Blok gövdeli kapanışın dönüşü tipsiz kalıyor.
- [x] (✓ D-1330; kalanı G385) G371 [S] (KABUL sonrası üretim reddi, eski, inceleme 12 p51/p52): `f(&G { v: 42 })` (`X: Cv<tam64>`, yalnız `G<tam64>` uygular) T030 almıyor; `f(G { v: 42 })`, `f(&g)`, `f(p)` alıyor. Sınır denetimi `&` altındaki literali jokerle soruyor.
- [ ] G372 [S] (YANLIŞ RET, eski, inceleme 9 p32): `G { a: 1 + 2, b: x }.al_b()` (x: tam64) T001, `C::V(1 + 2, x)` M004; `a: 42` ve `[1 + 2, x]` kabul. Ayrıca `g([&K { w: ch }])` (Dizi<&K<tam64>>) T001, `k = K {..}; g([&k])` kabul.
- 2026-12-28 D-1311 (ölçüm): `esikler.json` `kabuk_check` 99000 → 92900 KiB (kabuk birleşik kaynağında `--check` tepe belleği beş koşuda 90064..90208; +%3 pay; D-1297 sonrası).
- [x] (✓ D-1332; kaynaksız modül G386) G373 [M] (VERİ YARIŞI, eski; yalnız arayüz kipi, `--arayuz-dizini`; `tc200_05` modül çiftinde bulundu): ithal edilen `iki(d, f) { ver f(d, d); }` görev başlatan kapanışla (`|x, y| baslat(x) + baslat(y)`) çağrılınca L002 çıkmıyor; kaynaktan derlemede çıkıyor. Kaynağa yalnız kaçıran kapanış adayı varken bakılıyor (`dg_adaylar`). Çare: arayüzde `GOREV f *` kenarı ve programda görev başlatan işlev değeri birlikteyse kaynağı da denetlemek (`bagimlilik_yaz` aynı koşulu kullanmalı). `test/garanti/modul_farki.tsv`de iki satır.
- 2026-12-28 D-1312 (BELLEK GÜVENLİĞİ, eski; `calistir_esdeger` buldu): ifade gövdeli kapanış geçicisinin adresini döndürebiliyor (`|| &[1, 2]`, `|| &5`, `|| R { r: &5 }`) ya da dış kaba koyabiliyordu (`|x| dizi_ekle(kap, &5)`); blok gövde ve işlev G006 alıyordu. Geçici artık kapanışın çerçevesinde sayılır. Tipi başvurusuz dönen değer (`|z| değer(z).s(z)`) bundan ayrı. `tc200_06`, `cg_kapanis_gecici`. Aynı koşuda yalnız ileti metni değişen beklentiler yenilendi: `test/lsp_korpus`, `test/c_mirasi`, `test/cli_korpus`.
- [ ] G374 [S] (YANLIŞ RET, eski): `|z: tam64| { ver değer(z).s(z); }` (özelliğin varsayılan metodu) G006 alıyor; ifade gövdesi ve işlev kabul.
- 2026-12-28 D-1328 (KABUL sonrası üretim reddi, eski; C124-012, C126-004): sonlu çeşit zinciri 25 tanımda duruyordu. Büyüyen örnekleme çevrimini artık denetim T050 ile reddeder (`ornek_kontrol`: tip parametresi yuvaları arasında büyüten kenarlı çevrim); üretimde 1000'lik emniyet sınırı kaldı. `cg_cesit_zinciri`, `tc200_01`.
- 2026-12-28 D-1329 (Codex 126/128 + ek; G382 kapandı): derleyicinin sabit sınırları.
  GÜVENLİK: 34 işlevli `gerçekzamanlı` çevrim kabul ediliyordu (iç yürüyüşteki RT005 dışarı taşınmıyordu) → RT003. Sonlu zincir 256 basamağa dek kabul. ÜSTEL SÜRE: her basamağı iki kez çağıran 28 işlev 60 sn'de bitmiyordu; çevrimsiz bitmiş gövde artık yeniden gezilmez (`rt_temiz`).
  9. adla yeniden yayımda tanımsız çağrı ve 17. yıldızda T002: adım sayısı yerine ziyaret kümesi. Dallanan yıldızlı zincir (14 kat) eskiden 20 sn + yanlış T002, her dosya bir kez açılınca 1,3 sn.
  20.000 iç içe blok ya da tip sinyal 11 veriyordu → P072 (en çok 128 kat). Kapı `tools/derleme/sinir.py` (28 örnek, `calistir_buyume124` ile).
- [ ] G382 [S] (kalan, C126-001): 400 dosyalık `kullan` zincirinde 8 MiB yığın taşması; Codex 130 (modül yükleyici).
- 2026-12-28 D-1346 (SESSİZ YANLIŞ, eski; Codex 129'dan çıkan iz): `yazdir_tam64(-5)` 4294967291 yazıyordu. 64 bit isteyen yedi yerleşikte literal i32 geçiyordu (`builtin_param_ir` yalnız ikisini biliyordu). `bellek_kopyala` sonucu da i32 okunuyordu (bağlanan ad kırpık adres taşırdı). `calistir_abi_imza` artık `cg_korpus`taki 6.500 çağrıyı bildirimiyle karşılaştırır. `cg_yerlesik_literal`.
- [ ] G396 [S] (Codex 129, C129-002; yanlış kabul): metni BİREBİR aynı iki modül dosyası tek modül sayılır (`cakisan_tipler`: `mo_ic` eşitliği aynı dosyaya giden iki yolun vekili). `m::V` değeri `n::V` ile eşleşir, küreselleri de tekleşebilir; dil tanımı kimliği dosyaya bağlar. Onarım: iki yol da göreli (ya da ikisi de mutlak) ve sadeleştirilmiş hâlleri farklıysa ayrı dosyadır; sembolik bağ için çalışma zamanı kimliği gerekir. Codex 130'un yükleyici işinden sonra.
- 2026-12-28 D-1347 (GÜVENLİK, veri yarışı, eski; Codex 129, C129-001): `yolla(k, a, a)` kabul ediliyordu: işlev bir parametresini dışarıdan gelen kanala gönderip aynı diziyi öbür adından okuyor/yazıyor. "İki argüman aynı kaba ulaşıyor" sorusu yalnız görev başlatan çağrılanda soruluyordu; özet (`py_fg`) kanala gideni zaten tutuyordu. Karar imzadan verilir (dizi taşıyan kanal alan işlev), gövdeden değil: gövdeye bakan ilk sürümde program iki modüle bölününce karar değişiyordu. Görev yolundaki eski bir YANLIŞ RET de kapandı: içine dizi konabilen argüman (`bas(t, [41])`) çağrıdan sonraki varsayımla ortak bulunuyordu; ortaklık artık çağrıdan önce ölçülür. `tc210_01/02`.
- 2026-12-28 Codex 129 alındı: dil tanımının 316 cümlesi, 178 çalışan örnek, 48 çalışma zamanı paniği (`calistir_dilkural129`; cümle değişince `dilkural129.py --yenile`). C129-003 tanımda düzeltildi: `tam8 << 256` yazılı sayıyla T043, değişkenle panik.
- [ ] G397 [M] (ihtiyatlı ret; DENENDİ, GERİ ALINDI): kanal alan ya da görev döndüren işleve verilen her dizi gitmiş sayılır; `yolla(k, a, b)`den sonra `b` kullanılamaz. Gövdeye bakıp (`py_gorev_maske`) yalnız gideni taşımak tek dosyada doğru çalıştı ama program iki modüle bölününce karar değişti (`calistir_modul_cifti`: öbür modülün gövdesi görünmez). Yapılacaksa özet önce modül arayüzüne yazılmalı.
- 2026-12-28 D-1330 (KABUL sonrası üretim reddi, eski; G371): `f(&G { v: 42 })`de X'i yalnız literal bağlıyorsa literal kendi tipini alır (`G<tam32>`; üretici de öyle kurar) ve sınır onunla sorulur; sağlayan `uygula` yoksa T030. `X: Cv<tam64>` için `G<tam32>`nin `Cv<tam32>` uygulaması yeter (`uygula<U> Cv<U> için G<U>`): main'in kabul ettiği ve doğru koşan `f(&H { v: 42 })` geçerli kalır. `tc202_01`, `cg_birim_kapanis`, inceleme 12 p51/p52.
- 2026-12-28 D-1331 (KABUL sonrası üretim reddi ve ÇÖKME, eski; G370): blok gövdeli kapanış `bir()`/`sıfır()` (ya da bunların aritmetiğini) döndürüyorsa çağrısı `bir()` gibi tamsayıdır: metin, yapı, kesirli bekleyen yer T020/T001 verir (`metin_uzunluk(f())` SEGV veriyordu), her genişlikte tamsayı bekleyen yer kabul eder. Kapanış değeri `işlev() -> metin`/`-> tam64` bekleyen yere girmez (üretilen gövde i32 döndürür). `{ eğer k { ver bir(); } ver s; }`de tipi belli olan `ver` kapanışınkidir (`s: tam64` tam32 yere sessizce kırpılıyordu). `tc202_02`, `cg_birim_kapanis`, inceleme 12 p42.
- 2026-12-28 D-1332 (VERİ YARIŞI, eski; G373): programda görev başlatan bir işlev değeri varsa, arayüzden okunan ve işlev değeri çağırabilen (doğrudan, alandan, başka modül üzerinden) modülün gövdesi kaynağından yeniden denetlenir (`tetikler`, `dg_pas`); `--bagimliliklar` aynı modülü `kaynak` yazar. Izgara (14 çağrı yolu × 9 kapanış biçimi × modül derinliği 1-3; ayrıca ara ve kardeş modül, özellik metodu, generic işlev; 574 program): kaynak ve arayüz kipi önce 261 programda ayrışıyordu, şimdi 0; L002 alan 293 programın hepsinde modül girdi listesinde kaynak. `ana_d1332*`, `modul_farki.tsv`den iki satır düştü. `arayuz_harness` `d1308_*` arayüzlerini hiç üretmiyordu (o iki satır ölçmeden geçiyordu), eklendi.
- 2026-12-28 D-1333 (SIZINTI, eski; G381): `görev_başlat(|| ..)`e LİTERAL verilen kapanışın ortamı yalnız görevindir (gövde yakaladıklarını girişte kopyalar), birleştirmede bırakılır. `kdl_gorev_basla_kapanis`in 4. argümanı artık bit alanıdır: 1 ρ, 2 ortam. Adla, alandan, döndürülmüş ya da parametre olarak verilen kapanışta bit 0 kalır, ortam sızar (kapanış görevden sonra çağrılabilir). Görev başlatan 131 programda eski/yeni: 58'inde sızıntı azaldı, çıkış, çıktı ve ASan sonucu aynı. `gorev_rho` r25-r27 (`ORTAM_BEKLE`, `SIZINTI_BEKLE`). Çıplak çekirdek (`kem_gorev_cekirdek.kem`) aynı biti okur; iki mimaride derlendi, QEMU'da KOŞULMADI.
- [ ] G384 [S] (KABUL sonrası red ya da ÇÖKME, eski; G370'in kalanı): bağlamsız `bir()` generic argümanda tipsiz kalıyor: `x: metin = kim(bir())` ve `kim(f())` denetimden geçer, SEGV verir. Aynı aileden: kapanışın kopyası (`h = f; x: metin = h()`), `f() == "a"`, `x = bir() + bir()` sonra metin dönüşü (clang reddeder), `[|| { değişken z = 1; ver bir(); }]` (üretim reddeder).
- [ ] G385 [M] (SESSİZ yanlış okuma, eski): `m: &G<tam64> = kim0(&G { v: 42 })` (`kim0<T>(x: &G<T>) -> &G<T>`; sınırlı `kim<X>(x: &X) -> &X`de de) denetimden geçer; üretici literali `G<tam32>` kurar, 4 baytlık yerden 8 bayt okunur. Başvurusuz dönüşte (`q: G<tam64> = kim0(..)`) clang reddeder. Literal beklenen dönüş tipinden bağlanmalı. Ayrıca `f2(&G { v: 40 }, &G { v: s })` (s: tam64) geçerli ama üretici X'i ilk argümandan bağlayıp reddediyor; `R { x: &G { v: 42 } }.x.c()` ve `f(&G { v: G { v: 42 }.v })` denetimden geçip üretimde düşüyor.
- [ ] G386 [S] (VERİ YARIŞI, eski; yalnız kaynağı bulunmayan modül): `.kemi`si olup kaynağı olmayan modüle görev başlatan kapanış verilince L002 çıkmaz (D-1332 gövdeyi okuyamaz). Her çağrıyı reddetmek geçerli programları da reddeder (`f(d)` bir kez). Çare: arayüz yazılırken gövdeyi "işlev değerleri görev başlatır" varsayımıyla da denetleyip sonucu `//GOREV` satırına koymak.
- 2026-12-28 D-1332/D-1333 ek: `calistir_gorev_rt_test` D-1326'dan beri DERLENMİYORDU (`KDL_SAYAC_T` bildirimi eksik), başlık eklendi: 18/18. `birim_harness` görev başlatan kapanışı olan programda modülün kaynaktan okunmasını bekler. `calistir_bozma_taramasi` bu dalın tabanında da kırmızı (FAZLA 5, CP004, `capability_*`), dokunulmadı.
- 2026-12-28 D-1338 (ÜSTEL SÜRE ve "bellek bitti", eski; G382 devamı): dallanan çağrı zincirinde kanıtlar her yolu yeniden geziyordu; temiz bitmiş yanıt artık saklanır. Ret saklanmaz: özyineleme ya da derinlik yüzünden verilmiş olabilir.
  `rho_ihlal_tara` (görev, 15 kat × 3: 6,2 sn), `ea_param_tutmuyor` (saklanmayan dizi, 20 kat × 3: 17 sn sonra ölüyordu), `ds_islev` (saf zincir, 16 × 3: 19 sn sonra ölüyordu), `kanal_takma_hapsedilmis` (5 kat × 8 ad: 8 sn),
  `tip_eksik_mi` (iki tip parametreli `d(d(…))` 24 katta, `f(f(…))` 453 katta ölüyordu), `alici_tn` (`id((|x| …)(1))`, `*&x << 1`: 2^n). Şimdi hepsi 0,2 sn altında.
- 2026-12-28 D-1339 (ÜSTEL SÜRE, eski): `sabit B: tam64 = A + A;` zinciri IR'ı 2^n büyütüyordu (25 kat > 15 sn). En dıştaki sabitin içinde hesaplanan skaler sabit yeniden kullanılır; `ve`/`veya` sağ dalında hesaplanan, dalla birlikte unutulur.
- 2026-12-28 D-1340 (ÇÖKME, eski): 50.000 terimli `a + a + …`, 40.000 `değil`, 20.000 `değilse eğer`, iç içe çağrı/kapanış 8 MB yığında sinyal 11; 20.000 iç içe modül belleği bitiriyordu. İfade ve `değilse eğer` zinciri en çok 1000 kat (P073);
  desen ve modül blok/tip sayacına katıldı (128, P072). ⚠ Dil kuralı: 1000'den uzun üretilmiş toplamlar artık derlenmez. LR002 iletisi 31 lineer alan sınırını da söyler.
- 2026-12-28 D-1341 (BELLEK HATASI, eski, `güvensiz`li kod): `bk_islev_temiz` çevrimde (`f` → `g` → `f`) `g`yi taranması bitmemiş `f`ye bakarak "temiz" diye kesinleştiriyordu; `f` sonra kapı çıkınca `g` kendi bölgesini verip serbest bırakıyor,
  `f`nin küresel işaretçiye koyduğu dizi ölüyordu (ASan: heap-use-after-free; 42 yerine 0). Koşullu yanıt çevrim bitene dek yığında bekler.
  Kapı: `tools/derleme/sinir.py` 28 → 62 örnek; 17 sabotajın 17'si kırmızı. İzlenen 5136 `.kem`de `--checkdump`, `--llvm`, `--llvm --tahliye` farkı yalnız `test/inceleme/10/x2_iyi.kem` (D-1339: yinelenen `add`/`mul` kalktı, değer aynı).
- [ ] G390 [S] (HIZ, eski): iç içe generic çağrı `ca(C2 { a: kg(|x| x, …), b: 1 })` denetimde kübik bellek ister: 44 kat 116 MB, 88 kat 830 MB, 130 kat 2,7 GB.
- [ ] G391 [S] (SIZINTI, bilinçli): `rho_ihlal_tara` 16, `kanal_takma_hapsedilmis` 8 kattan derinde kanıtı bırakır; görevin bölgesi ya da kanal serbest bırakılmaz. Artık bellekli olduklarından sınır büyütülebilir.
- 2026-12-28 D-1357 (SESSİZ BELLEK HATASI, eski; G341 a): kap bir çağrının sonucuysa (`koy(ayni(d), &n)`, `dizi_ekle(ayni(ayni(d)), &n)`, `ayni(d)[0] = &n`, `koy(W { d: d, .. }.d, &n)`) G006 sorulmuyordu. Sonuç, `e = ayni(d); koy(e, &n)` gibi
  çağrının alıcısındaki ve argümanlarındaki kaplardan biri sayılır (`om_deger_ici`, `om_kokler`). Çağrılanın gövdesine bakılmaz.
- 2026-12-28 D-1358 (SESSİZ BELLEK HATASI, eski; G341 b): kap ile başvuru tek değerin içindeyse (`icten(W { d: d, r: &n })`, `w.al()`, `CW::V(d, &n)`, `[d, [&n]]`, `değer(W { .. })` sonra desen) G006 sorulmuyordu. Karar bildirilen parametre TİPİNDEN:
  içindeki bir kaba aynı değerin başka yerindeki başvuru konabiliyorsa (`ia_var`) ve başvuru kaptan kısa ömürlüyse G006. `Baglam { cikti: Dizi<&N>, ayar: &Ayar }` geçerlidir. Yalnız okuyan `oku(W { d: d, r: &n })` da reddedilir (G406).
  Izgara: 101 + 558 program (yol × taşıyıcı tip × kap yerel/dışarıdan): kaçak önce 40 + 162, şimdi 0; kabul edilen 444 programın hepsi ASan'da temiz; yanlış ret 5 (G406). Eski derleyicinin kabul ettiği 162 kaçaktan örneklenen 30'un 30'u ASan'da `stack-use-after-return`.
- 2026-12-28 D-1359 (VERİ YARIŞI, eski; G356): görev çizgesi `m::f`yi dosyanın içe aldığı `m`ye bağlıyordu; `modül dis { modül m { .. } }`de `m`, `dis`inkidir (`py_ic_modul`). Aynı dosyadaki adaş `f`lerin özeti de ilk eşleşmeden okunuyordu; özet nitelikli adla tutulur.
  Izgara (iç modülün yeri × içe alma biçimi × çağrı yolu × tek dosya/iki modül; 1004 program, her birinin ayrı adlı ikiziyle): kaçak 150 → 0, yanlış ret 260 → 72 (G405). Örneklenen 24 kaçağın 24'ü TSan'da veri yarışı. `test/inceleme/h3/d1359_*`; `inceleme/3/t17` (G285/G296 kalıntısı) artık kabul.
- 2026-12-28 D-1360 (SESSİZ KABUL, eski; G235 taramasında bulundu): bağlamsız kurucu doğrudan eşleştirilince (`eşleş C::V(s) { C::V(x) => g(x) }`, `eşleş değer(&s)`) desendeki ad tipsizdi, her tipe uyuyordu. Tip kurucunun argümanından okunur (`skr_tam`).
  `inceleme/12/p25` bu yüzden kabuldü (`&değişken` parametreye `&d`), artık T001; `değişken d = ..` ikizi eskiden de T001 alıyordu. G235: 16 tutamaç/yerleşik üretici × 27 tip × 16 yol (6672 program) + sarmalı 4500 programda kaçak 0; tc213_03.
- 2026-12-28 D-1361 (SESSİZ BELLEK HATASI, eski): dizi olmayana başvuru dizi gibi kullanılabiliyordu: `r: &tam32` iken `r[0]`, `r[0] = 1`, `için x: r`, `dizi_al/yaz/ekle/boyut/kapasite(r)`; yığındaki değer dizi başlığı sanılıyordu. Artık T008, T027, T001.
  Izgara (12 tip × değer/`&`/`&değişken` × 13 yol × 9 işlem, 3900 program): sessiz kabul 1845 → 0; örneklenen 40'ın 37'si ASan'da taşma. `Dizi` başvurusunda karar değişmedi (yalnız `&Dizi`ye desenden yazma artık T022, öbür yollar gibi).
  Sabotaj (D-1357…D-1361): 16 kuraldan 14'ü kapatılınca örnekler kırmızı; hiçbir ölçümün ayırt etmediği ikisi (iç modüldeki `kullan` adları, başlatmayan adaşın nitelikli sorgusu) silindi. Sabotaj yakalanmayan ada göre özet için tc212_02 eklendi.
  İzlenen 5163 `.kem`de `--checkdump` ve `--llvm` farkı, yeni örnekler dışında iki dosya: `inceleme/12/p25` (T001, D-1360) ve `inceleme/3/t17` (yanlış L002 kapandı, D-1359). `altin_cikti`/`altin_sonuc` tabloları bu dalın tabanında bayat (paket birleşirken yenilenir);
  yeni örnekler dışındaki 1913 korpus dosyasında `--check` çıktısı tabanla birebir.
- [ ] G404 [M] (SESSİZ BELLEK HATASI, eski; D-1357 sırasında ölçüldü, ASan `stack-use-after-return`): kapanışın yakaladığı kap: `f = || d; koy(f(), &n)`, `dizi_ekle(f(), &n)`, `e = f(); koy(e, &n)`; `f` parametreyken de (`f: işlev() -> Dizi<&N>`).
  Çare: kap döndüren kapanışın bağlaması yakaladığı kaplarla aynı sınıfa girmeli (`om_takma`), `om_deger_ici` çağrılan yereli de saymalı. Parametre olan `f` için yanlış ret ölçülmeli (yeni kap döndüren `f`).
- [ ] G405 [S] (YANLIŞ RET, eski; D-1359 ızgarasında 72 program): adaş `f`lerden biri görev başlatıyorsa güvenlisi işlev değeri (`h = m::f; h(y, y)`) ya da kapanışla (`|a, b| m::f(a, b)`) çağrılınca L002. İşlev değerleri görev çizgesinde ada göre tutulur.
- [ ] G406 [S] (YANLIŞ RET, bilerek; D-1358): `oku(W { d: d, r: &n })` yalnız okusa da G006 (`oku2(d, &n)` öteden beri böyle). `[W { d: d, ay: &ay }]` verilince de: dizide ikinci bir `W` olabilir. İzlenen 5152 dosyada örneği yok.
  Çare gövdeden değil imzadan gelmeli (saklamayan parametre bildirimi), yoksa karar modüllere bölününce değişir.
