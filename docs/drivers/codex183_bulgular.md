# Dalga 183 · H3.2 kural koruması

## Sonuç

| Sınıf | Önce | Sonra | Fark |
|---|---:|---:|---:|
| yakalandı | 546 | 596 | +50 |
| gizli | 66 | 23 | -43 |
| izsiz | 20 | 17 | -3 |
| değişti | 35 | 32 | -3 |
| aynı | 17 | 16 | -1 |

İlk ölçümde, eski kayda göre 11 noktanın koruması kaybolmuştu. Yeni örnekler bunların 10’unu yeniden yakaladı. Kalan nokta `T006 kontrol_dugum_ic`. Eski tanığın reddini artık 881008673 üretiyor. Kalan gizli noktaların her birinde ret sürüyor. Örneğin bağlamlı dizilerde T013 silinse de T001, bozuk modül yüklemesinde ayrıştırma tanısı silinse de T040 kaldı. Bunlar taranan girdilerin sonuçlarıdır. Başka hiçbir tanığın bulunamayacağı anlamına gelmez.

`gizli` sınıfında susturulan tanının satırında bir tanı daha var. `değişti` sınıfında döküm değişti ve ret sürdü. `aynı` sınıfında ne hüküm ne de izlenen çıktı değişti. `izsiz` noktaya hiçbir deney ulaşmadı. 500 çift kapatmanın 494’ünde ret değişti, altısında kabul geldi. Bu altı sonucu tekil yakalama sayısına eklemedim.

## Ölçümün sınırı

Taban `f6803d35b`. Aynı dalın 684 noktasını yeni tanıklar eklenmeden ve eklendikten sonra ölçtüm. Eski kayıt 641 noktaydı. Eski ve ilk ölçümün simetrik farkı 523 satır. Karşılaştırıcı kod, işlev ve türü kullanıyor. Aynı gruptaki dalları yerel sırayla ayırıyor. Bir işlevin tanıları `_ic` gövdesine geçince bunu ayrıca bildiriyor. Aynı kodun arasına eklenen bir dal sıra numaralarını kaydırabilir. Bu nedenle daha önce kayıtlı çiftleri tek tek yeniden sınadım.

- Normal ret tanığı, tam bir kod, satır ve sütun üretir. İkizi kabul edilir. Noktayı kapatınca ret kalkar. Muafiyette kabulün reddedilmesi aranır. `388296473` kapalıyken değiştirilebilir başvuruyu döndüren kapanış tek DRF005 verir. Ret ikizinde aynı kodun asıl kayıt noktası da tek başına kapatılır.
- `P072` ve `P073` için sınırın iki yanı 128/129 blok ve 999/1000 parantezdir. Ana dosyada tanı kapatılınca `selfhost/codegen.kem` içindeki 2442 ve 3006 sonrasındaki kapanış sayacı 44251'de P000 üretir. İçe aktarılan dosyada `--bagimliliklar` yalnız ilgili noktayı kapatınca 1'den 0'a döner. `P124` ve `P354` için de aynı ölçüm yapılır. Ana dosyada T011 ve V002 kalır. Beş başka ayrıştırıcı tanığında `--arayuz` çıkış kodu ve başlık da sınanır. Ana dosyanın yedek tanıları ayrıca donduruldu.
- `hatali_ekle` hem kayıt hem HATALI belirteci üretir (1210–1212). Yalnız kaydı susturunca üst düzeyde 4721'den P001 gelir. On sözcük tanığında bu ret, yalnız P001'i susturunca asıl ret ve ikisi birlikte susturulunca kabul zorunludur. Ek `çağrı/` deneyinde seçilen tek çağrının tüm etkisi kaldırılır. Belirteç de üretilmediğinde hüküm kabul olur. Bu satırlardaki yakalama çağrı düzeyindedir. Kayıt düzeyindeki yedeklilik sürer.
- Eski P211 ve LR002 örneklerinde yedekler M001 ve ikinci LR002'dir. İki denetimi beraber kaldırmak kabul verir. Bu birleşik sonuçlar tekil yakalama sayısına girmedi. Yeni tekil örneklerde sırasıyla joker kolu ve aynı tip parametresini iki kez kullanan sonuç alanı var.
- T006 için 35926, 30924 ve 35927 sırası belirleyicidir. Yedi çağrı biçimi de önceki denetimde reddedildi. Bu tarama tüm olası girdilerde erişilemezlik kanıtı sunmaz. 122412169 paket 117'nin işaretlenen kimlikleri arasında yok. Eski sınır deneylerini tuttum ve gerekçeyi kaldırdım. Sabit zincirinin tanığı artık 963231489'a gider. 1766178213 için `bir()` ayrı bir tanıktır.

## Tekrarlama

Aşağıdaki komutlar depo kökünde çalışır. İlk iki komut eski kayıt ile son ölçümü karşılaştırır. Kapı kayıtlı beş tabloyu yeniden ölçer. Son komut yalnız bilinçli bir yenilemede kullanılır. Araç kanıtların tümünü denetledikten sonra yazar.

```sh
git show f6803d35b:tests/kural/noktalar.tsv >build/kural_eski.tsv
python3 -B tools/kural/fark.py build/kural_eski.tsv tests/kural/noktalar.tsv
make -j2 -f Makefile -f tests/drivers/mk/95-kural.mk calistir_kural_korpus calistir_kural_sabotaj
python3 -B -X utf8 tools/kural/olc.py --is 4 --yenile
```

## C183-001 · Belirsiz argümanda DRF muafiyeti

`işlev f() { dondur(hiç); }` tek başına kabul ediliyor. Aynı biçimde `kanal_al(hiç)` ve `görev_birleştir(hiç)` de kabul edildi. Üçünde de argümanı `1` yapınca sırasıyla DRF005 (1,21), DRF004 (1,23) ve DRF002 (1,32) geldi. `dondur((|a: tam32| a)(1))` de kabul edildi. 29266'da bilinmeyen tip için erken dönüş var. 388296473 susturulduğunda ilk üç örnek karşılık gelen DRF tanısını veriyor. Bu kabulleri geçerli dil örneği olarak eklemedim. Örnekleri yalnız tip denetiminden geçirdim, çalıştırmadım.

Her örneği tek satır olarak `build/d183/bulgu.kem` dosyasına yazıp iki komutla ölçtüm. İlk komut her durumda 0 döner ve döküm karşılaştırılır. İkincisi kabulde 0, rette 1 döner.

```sh
build/codegen --checkdump --mimari arm64 build/d183/bulgu.kem
build/codegen --check --mimari arm64 build/d183/bulgu.kem
```

## Nokta başına karşılaştırma

Önce ve sonra aynı paket 117 derleyicisi kullanıldı. Tabloda tabandaki bütün gizli ve izsiz noktalar, değişen sınıflar ve görevdeki ek hedefler var. # aynı işlevdeki sıradır. Son sütunda ilk tanık veya tekil susturma sonrasında süren ret yer alır. Satırlar `selfhost/codegen.kem` içindir. İzsiz denemelerin kaynak satırları `tests/kural/izsiz.tsv` içinde. Tanı dizilerinin tamamı `tests/kural/tekil.tsv` içinde.

| Kimlik | Kod ve işlev | Önce | Sonra | Tanık veya engel |
|---:|---|---|---|---|
| 1663208326 | parse_hata_konum `hatali_bildir` #1 | gizli | gizli | L012:3:1 kalktı, P001:3:1 kaldı |
| 1872699760 | L013 `op_emit` #1 | gizli | yakalandı | `çağrı/1872699760` |
| 1989570762 | L013 `op_emit` #2 | gizli | yakalandı | `çağrı/1989570762` |
| 93214039 | L013 `sayi_ekle` #1 | gizli | yakalandı | `çağrı/93214039` |
| 1171640611 | L014 `dize_emit` #1 | gizli | yakalandı | `çağrı/1171640611` |
| 1089226027 | L009 `karakter_emit` #1 | gizli | yakalandı | `çağrı/1089226027` |
| 2004949441 | L010 `karakter_emit` #1 | gizli | yakalandı | `çağrı/2004949441` |
| 1854425211 | L010 `karakter_emit` #2 | gizli | yakalandı | `çağrı/1854425211` |
| 1601475966 | L011 `ham_emit` #1 | izsiz | izsiz | (1197, 1472, 1568) ham_basi_mi açılış tırnağını arıyor. Üç eksik başlangıç da ham_emit çağrılmadan ayrıştı. |
| 1484602786 | L015 `ham_emit` #1 | gizli | yakalandı | `çağrı/1484602786` |
| 1424673907 | L013 `lex_et` #1 | gizli | yakalandı | `çağrı/1424673907` |
| 1428727364 | L012 `lex_et` #1 | gizli | yakalandı | `çağrı/1428727364` |
| 1888762465 | ph_ekle `kapanis_bekle` #1 | gizli | yakalandı | `P062_kapanis_bekle_1.kem` |
| 381481224 | P000 `bekle` #1 | izsiz | izsiz | (2314, 2345) bekle tanımlı ama çağrısı yok. Bozuk imzalar ve eksik noktalı virgül, kodlu bekle_k yoluna gitti. |
| 888915558 | P318 `parse_generic_args` #1 | izsiz | izsiz | (2543, 2969 → 2410, 2416) parse_generic_args iki yerde de açılış işaretine bakıldıktan sonra çağrılıyor. Boş tür listesinde aynı kodu üreten sonraki dal çalıştı. |
| 2114355783 | P072 `ayr_derin` #1 | izsiz | yakalandı | `bağımlılık/P072_ayr_derin_1.kem` |
| 1340041970 | P354 `parse_tip_ic` #1 | gizli | yakalandı | `bağımlılık/P354_parse_tip_ic_1.kem` |
| 684196139 | P124 `parse_tip_ic` #1 | gizli | yakalandı | `bağımlılık/P124_parse_tip_ic_1.kem` |
| 1131781081 | P318b `parse_tip_ic` #1 | gizli | yakalandı | `P318b_parse_tip_ic_1.kem` |
| 2072429088 | P130 `parse_yapi_olustur` #1 | gizli | yakalandı | `arayüz/P130_parse_yapi_olustur_1.kem` |
| 761733800 | P046 `parse_birincil` #1 | gizli | yakalandı | `arayüz/P046_parse_birincil_1.kem` |
| 1665245825 | P120 `parse_sonek` #1 | gizli | yakalandı | `P120_parse_sonek_1.kem` |
| 74327868 | P073 `ifade_derin` #1 | izsiz | yakalandı | `bağımlılık/P073_ifade_derin_1.kem` |
| 470583527 | P212 `parse_desen_ic` #1 | gizli | yakalandı | `P212_parse_desen_ic_1.kem` |
| 84269405 | P212 `parse_desen_ic` #2 | gizli | yakalandı | `P212_parse_desen_ic_2.kem` |
| 411169877 | P214 `parse_desen_ic` #1 | gizli | yakalandı | `P214_parse_desen_ic_1.kem` |
| 508180158 | P211 `parse_desen_ic` #1 | gizli | yakalandı | `P211_parse_desen_1.kem` |
| 1386052318 | P221 `parse_esles_kolu` #1 | gizli | yakalandı | `P221_parse_esles_kolu_1.kem` |
| 1912418736 | P231 `parse_esles` #1 | gizli | yakalandı | `P231_parse_esles_1.kem` |
| 2053744356 | P263 `asm_kisit_al` #1 | izsiz | izsiz | (3826, 3849, 3887, 3898) Şablon, çıktı ve girdi ayrıştırıcıları metin olmayan belirteci asm_kisit_al öncesinde reddetti. |
| 718692753 | P269 `parse_satirici_asm` #2 | gizli | gizli | P269:5:71 kalktı, P261:5:72, P261:5:73 … kaldı |
| 621238814 | P260 `parse_satirici_asm` #2 | gizli | gizli | P260:5:1 kalktı, P071:5:1 kaldı |
| 334822290 | P010 `parse_blok_ic` #1 | gizli | yakalandı | `P010_parse_blok_ic_1.kem` |
| 710595831 | P040 `parse_kullan` #1 | gizli | yakalandı | `arayüz/P040_parse_kullan_1.kem` |
| 672950958 | P043 `parse_kullan` #1 | gizli | yakalandı | `arayüz/P043_parse_kullan_1.kem` |
| 731430592 | P041 `parse_kullan` #1 | gizli | yakalandı | `arayüz/P041_parse_kullan_1.kem` |
| 1796627420 | T001 `arite_arg_kontrol` #2 | gizli | gizli | T001:7:77 kalktı, T022:7:78 kaldı |
| 470903626 | T001 `arite_arg_kontrol` #3 | gizli | gizli | T001:31:10 kalktı, CT003:31:10, CT003:31:37 … kaldı |
| 1872943474 | CT003 `arite_arg_kontrol` #1 | gizli | yakalandı | `CT003_arite_arg_kontrol_1.kem` |
| 815951849 | LR002 `metot_arg_kontrol` #1 | yakalandı | yakalandı | `LR002_metot_arg_kontrol_1.kem` |
| 699088467 | LR002 `metot_arg_kontrol` #2 | gizli | yakalandı | `LR002_metot_arg_kontrol_2.kem` |
| 1588334277 | LR002 `metot_arg_kontrol` #3 | gizli | yakalandı | `LR002_metot_arg_kontrol_3.kem` |
| 244295270 | T001 `t001_kontrol` #1 | izsiz | izsiz | (26864 → 26961–26962) Üç bağlamada da T001 daha önce kaydedildi. yon_ters_ekle aynı konum ve kodu görünce ikinci kaydı atlıyor. |
| 823599072 | T001 `t001_kontrol_ic` #1 | izsiz | izsiz | (26890–26893) Üç vektör doldurma uyuşmazlığında T001 başka noktadan geldi. Bu dal hem bilinmeyen ifade tipi hem bilinen uyumsuz öğe istiyor. |
| 1062485858 | kod `yon_ters_ekle` #1 | gizli | gizli | T001:7:77 kalktı, T022:7:78 kaldı |
| 1840471606 | CT003 `gizli_acik_hata` #1 | gizli | gizli | CT003:5:63 kalktı, T011:5:30 kaldı |
| 824075424 | T020 `t020_kontrol` #3 | izsiz | izsiz | (27086–27096) Bilinmeyen dönüş tipi yolu ve yön uyuşmazlığı birlikte gerekli. Üç başvuru dönüşünde de T020 başka noktadan geldi. |
| 796586243 | T020 `t020_kontrol` #4 | izsiz | izsiz | (27093–27099) Opak dönüşe skaler verilince tam tür karşılaştırması T020 kaydetti. Sonraki dugumde_hata_var aynı tanıyı önlüyor. |
| 1484636565 | T020 `t020_kontrol` #5 | izsiz | izsiz | (27124, 27128 → 26961–26962) Üç dönüşte de T020 zaten var. yon_ters_ekle aynı kodu aynı konuma ikinci kez eklemiyor. |
| 1891302954 | T021 `t021_kontrol` #1 | gizli | gizli | T021:3:5 kalktı, CT001:3:5 kaldı |
| 1570175391 | T001 `t001_ikili_kontrol` #1 | değişti | yakalandı | `T001_t001_ikili_kontrol_1.kem` |
| 865638579 | T001 `t001_ikili_kontrol` #3 | gizli | yakalandı | `T001_t001_ikili_kontrol_3.kem` |
| 528949355 | T043 `tekli_kontrol` #1 | izsiz | yakalandı | `T043_tekli_kontrol_1.kem` |
| 1018754629 | E002 `cast_kontrol` #1 | değişti | yakalandı | `E002_cast_kontrol_1.kem` |
| 950116106 | T031 `sinir_sor` #1 | gizli | gizli | T031:1:79 kalktı, T031:1:35 kaldı |
| 686182819 | CT006 `ct_cagri_kontrol` #1 | gizli | gizli | CT006:2:78 kalktı, CT006:2:36 kaldı |
| 388296473 | MUAF `drf_arg_tipi` #3 | gizli | yakalandı | `DRF005_drf_arg_tipi_3_ok.kem` |
| 155220666 | MUAF `drf_arg_tipi` #4 | izsiz | izsiz | (29262, 29266–29267) İşlev değerleri için tam imza ve bilinmeyen tip dönüşleri ad denetiminden önce. Üç adla da bu son muafiyet görülmedi. |
| 2110236466 | DRF001 `drf_cagri_kontrol` #6 | gizli | gizli | DRF001:1:63 kalktı, DRF001:1:28, T001:1:14 kaldı |
| 2039447364 | MM003 `soket_kontrol` #1 | gizli | yakalandı | `MM003_soket_kontrol_1.kem` |
| 265027626 | T013 `dizi_eleman_kontrol` #2 | gizli | gizli | T013:13:126 kalktı, T001:13:97 kaldı |
| 2026582204 | T013 `dizi_eleman_kontrol` #3 | gizli | gizli | T013:1:46 kalktı, T001:1:14 kaldı |
| 1722787103 | T013 `dizi_eleman_kontrol` #4 | gizli | gizli | T013:8:51, T013:8:69 kalktı, T001:8:5 kaldı |
| 296261001 | T013 `dizi_eleman_kontrol` #5 | gizli | gizli | T013:4:46 kalktı, T001:4:5 kaldı |
| 144819251 | T013 `dizi_eleman_kontrol` #6 | gizli | gizli | T013:5:145 kalktı, T001:5:144 kaldı |
| 404674978 | T013 `dizi_eleman_kontrol` #9 | gizli | gizli | T013:3:44 kalktı, T001:3:37 kaldı |
| 1942337954 | T013 `dizi_eleman_kontrol` #11 | izsiz | izsiz | (30665–30680, 30775–30776) Bağlamlı dizide beklenen öğe türü biliniyorsa ilk döngüden dönülüyor. Üç ikinci öğe de daha önce T013 aldı. |
| 704202687 | T007 `t007_kontrol` #4 | değişti | yakalandı | `deneme/704202687/0` |
| 1983465622 | T006 `t006_kontrol` #1 | izsiz | izsiz | (35810–35817, 35926 → 30924) t006_kontrol yalnız yol veya tanımlayıcı hedefe çağrılıyor. İndisli çağrılar islev_degeri_cagrisi tarafından reddedildi. |
| 1948956894 | MUAF `t006_kontrol` #4 | izsiz | izsiz | (30979–30983) Yerel işlev, seçimlik ve dizi çağrılarında önceki işlev muafiyeti veya bilinen bileşik tür yolu çalıştı. Başka türler için erişim kanıtlanmadı. |
| 1873155205 | LR002 `lin_tip_argumani` #1 | gizli | yakalandı | `LR002_lin_tip_argumani_1.kem` |
| 1476143354 | LC001 `lin_bagli_kapanis` #1 | gizli | yakalandı | `LC001_lin_bagli_kapanis_1.kem` |
| 1209272908 | LR002 `lin_atama` #1 | gizli | gizli | LR002:49:61 kalktı, T022:49:61 kaldı |
| 1081054956 | L002 `dg_cagri` #1 | izsiz | izsiz | (34516) dg_ky içinde kaynağı okunmayan modülün adı aranır (D-1280). Tarama --arayuz-dizini kullanmaz, kaynak hep eldedir. calistir_arayuz ana_d1280_adas ile sınar. |
| 651624880 | DRF008 `drf008_gorev` #1 | gizli | gizli | DRF008:13:76 kalktı, DRF008:13:72 kaldı |
| 580588084 | G005 `g005_yaz` #1 | gizli | gizli | G005:22:9 kalktı, G006:22:9 kaldı |
| 392085890 | G005 `g005_dogrudan_kontrol` #1 | gizli | gizli | G005:22:9 kalktı, G006:22:9 kaldı |
| 1719090876 | RT005 `kontrol_dugum` #1 | gizli | yakalandı | `RT005_kontrol_dugum_1.kem` |
| 479237667 | CT003 `kontrol_dugum_ic` #1 | gizli | yakalandı | `CT003_kontrol_dugum_ic_1.kem` |
| 420073060 | T006 `kontrol_dugum_ic` #1 | izsiz | izsiz | 1(), doğru(), metin, kesirli, boş, dizi ve karakter çağrılarında 35926 önce islev_degeri_cagrisi çağırır. 30924’te bilinen işlev dışı tip T006 ile döner, 35927’deki literal_dugum_mu çalışmaz. |
| 1814834286 | T001 `kontrol_dugum_ic` #4 | gizli | yakalandı | `T001_kontrol_dugum_ic_4.kem` |
| 1397558988 | LR002 `kontrol_dugum_ic` #3 | gizli | yakalandı | `LR002_kontrol_dugum_ic_3.kem` |
| 2005860487 | LC001 `kontrol_dugum_ic` #1 | gizli | yakalandı | `LC001_kontrol_dugum_ic_1.kem` |
| 1923020559 | CT003 `kontrol_dugum_ic` #3 | gizli | yakalandı | `CT003_kontrol_dugum_ic_3.kem` |
| 18096037 | dizi_al `modul_yukle` #1 | gizli | gizli | P046:1:8, P046:1:15 … kalktı, T040:2:1, T045:2:53 kaldı |
| 651489792 | T040 `kullan_yukle_hepsi` #3 | gizli | gizli | T040:2:1 kalktı, P046:2:30, T045:2:53 kaldı |
| 1230578775 | L002 `kd_yuru` #1 | gizli | yakalandı | `L002_kd_yuru_1.kem` |
| 1958842541 | RT003 `rt_yuru` #2 | izsiz | izsiz | (42292–42310, 42341–42342) İç çağrı çevriminde rt_sessiz açıkken RT003 bilgisi rt_dongu ile üst çağrıya aktarılıyor. İki, üç ve dört işlevli çevrimde asıl kayıt dışarıda. |
| 1766178213 | RT005 `rt_yuru` #1 | gizli | yakalandı | `RT005_rt_yuru_bir.kem` |
| 1382438978 | bag_tani `bagimlilik_yaz` #1 | aynı | yakalandı | `bağımlılık/P072_ayr_derin_1.kem` |
| 1482635828 | P000 `derleyici_ana` #1 | izsiz | izsiz | (2138–2140, 44251) Yedek P000 için pozitif hata sayacı ve boş ph_kod birlikte gerekli. ph_ekle ilk hatayı kaydeder, yinelenen konumu ancak bir kayıt varsa atlar. Üç bozuk girişte de kodlu tanı var. |
