# Dalga 91 · H2 ve H3

25 Aralık 2026, İstanbul. ARM64 Linux. İlk çalışma 02.07'de f06bd676 üzerinde başladı. Devam koşumunda görev tabanı `origin/entegre/86-90` (522ac6d6) birleştirildi. `git merge origin/main` değişiklik getirmedi (2b0a4ccd). Dalga 91 farkı için `git diff --name-only origin/entegre/86-90` kullanılabilir. Ana dala göre fark önceki entegrasyonun dosyalarını da içeriyor.

## A · Üretici (02.07–02.12)

- 24 özgün program, 30 işlem, 435 sırasız çift. 5 birim testi geçti. Her işlemi tek başına ve her girdiyi geniş iç diziyle derleyip çalıştırdım. İlk denemede yazma hedefi ve iki farklı genişliğin toplanması geçersizdi. Yapı alanı ve açık tip ile düzelttim. Eş adlı tipler C91-001 kaydında ele alındı.
- Sabotajda üst bit 33 yerine 32 olduğunda ayırt edici test 8589934593 değerini bulamadı. İlk kopyanın yolu yanlıştı, bu koşumu kanıt saymadım. Önceki koşumda dil kartı ve 320 köprü testi geçti.
- Varsayım gereği yalnız son ifadesi tek bir tam32 değeri olan belirli girdiler dönüştürülür. İlk değer bir kez hesaplanır. Eklenen pozitif fark çıkarılır, çıkarma öncesinde bütün bitler sınanır. Girdilerin çıkışı 253 olamaz. Görev başlatma hatası sıfır üretir ve denetimi düşürür.

### Dil tanımıyla gerekçe

| İşlemler | Kural | Değişmeyen özellik |
|---|---|---|
| modul, takma, secili, yildiz, bol, esad | DT-MOD-001/002/003, DT-TIP-004 | Her dosya kendi özel tipini ve alanını kullanır. Dışarıya yalnız açık işlev ve skaler sonuç geçer. |
| genel, acik, genel_yapi | DT-TIP-006 | Tek somut T hem giriş hem çıkış tipidir. |
| sar, bagla, alan, liste, varyant | DT-TIP-004/005/011 | Yalnız bir sayı yakalanır. Kapanış aynı kapsamda tek kez çağrılır. |
| secimlik, sonuc, cesit, zincir | DT-TIP-007, DT-SOZDIZIM-002 | Doğru yük açılır. Zincirde yan etkisiz aynı ad ve ayrık sabitler şarttır. |
| kisa, blok | DT-TIP-007, DT-SOZDIZIM-002, DT-BEL-001 | Tek çağrı aynı yazılabilir alanı günceller. |
| tip, tipsiz, ara, dogrudan, golge | DT-TIP-002, DT-MOD-001, DT-CAL-001 | Sağ tarafın tipi bellidir. İç bağ dış sıfırı değiştirmez. |
| dongu, alici, odunc | DT-SOZDIZIM-002, DT-TIP-006 | İlk turda dönüş yapılır. Metot yalnız değer alanını okur. |
| gorev | DT-ES-001 | Kopyalanabilir sayı yakalanır, başarılı görev tek kez birleştirilir. |
| genis, icdizi | DT-TIP-002/003/004, DT-BEL-005 | Açık genişletme ve dinamik iç dizide geçerli indis kullanılır. Daraltma öncesi yüksek bitler denetlenir. |

## B · Koşucu ve küçültücü

Yirmi girdi `test/cg_korpus`, dört girdi `test/ornekler` altındadır. Sabit listeye yeni dosya kendiliğinden girmez. Her kök iki defa derlenir. Düz, tahliyeli ve tahliye eşiği sıfır olan çalıştırmalarda beklenen çıkış ve stdout baytları doğrulanır. Dört işçi en çok 32 türevi aynı ikilide çalıştırır. Sırayla her stdout ve ardından tam dönüş değeri karşılaştırılır. Farklı paket ikiye bölünür. Yalnız toplu koşumda görülen fark hata verir.

Eş adlı yapılar ayrı derlenir. Her biri için ikinci özel yapının adı ayrılarak bir kontrol de koşulur. Her 97. örnekte tahliyeli LLVM işlevlerine `sanitize_address` niteliği eklenir. clang ile ASan bağlantısı ve ikilide erişim denetimi doğrulanır. Bu örneklem KEMGU'nun ürettiği IR'yi kapsar. Hazır çalışma zamanı nesnesi ayrıca araçlanmadı, sızıntı denetimi kapalıydı.

Küçültücü aynı kip ve tanı çokluğunu korur. Dönüşümleri tek tek çıkarır. Derleme hatalarında işlev ve satırları da dener. Çıktı karşılaştırmasında anlamı değiştirebilecek serbest satır silme yapılmaz. İlk sürümde bir yapı bildirimi silinince aynı tanı kodları kalabiliyordu. C91-001 için her iki bildirim ve ayrık adlı kontrolün özgün sonucu artık zorunlu.

## C.6 ve C.7 · Ölçüm

```sh
python3 -B tools/donusum/kos.py --tohum 91 --adet 26100 --is 4 --rapor build/tarama91.json
python3 -B tools/donusum/kucult.py build/tarama91.json 1 build/ornek91
```

Ham koşucu bilinenler dahil her sapmada raporu yazıp 1 döndürür. Küçültücü rapordaki sıfır tabanlı türev numarasını ve yeni bir dizini alır. İsteğe bağlı `--kip tahliye` ve `--asan` gözlemi seçer.

| Ölçüm | Değer |
|---|---:|
| Özgün programların doğrulanması | 2,217 sn |
| Türev, kontrol ve örneklem için derleyici çağrısı | 8.518 |
| Türevlerin toplam duvar süresi | 135,317 sn |
| Duvar süresi / çağrı, dört işçiyle | 15,886 ms |
| Farklı türev | 26.100 |
| Sırasız çift | 435 |
| Çift başına en az ve en çok türev | 305 ve 411 |
| ASan için seçilen | 270 |
| ASan ile çalıştırılan | 231 doğrudan ve 39 ayrık adlı kontrol |

[Tabloda](codex91_kapsam.tsv) satırdaki işlem ile sütundaki özelliğin aynı türevde bulunma sayısı verilir. Köşegen tekil sıklıktır. Boş hücre yoktur. Kontroller ve tekrarlar matrise dahil edilmedi. Bu tablo üretim kapsamını ölçer. Özel adlar çakıştığında derleme aşamasında duruldu.

[İlk 20 örnek ve dil kuralları](codex91_bulgular.md) tek köke indirildi. 6.877 ret gözleminin 6.838'i iki olağan derleme kipinden, 39'u ASan örnekleminde derleme sırasında geldi. C.8 kapsam dışında kaldı.

## D · Sabit kapı

```sh
make -j4 -f Makefile -f tests/drivers/mk/91-donusum.mk calistir_donusum
```

10 birim testi ve 435 türev geçti. 64 ayrık adlı kontrol ve 5 ASan örneği çalıştı. Kökler ve türevler 5,073 saniye sürdü. Kapı numara, adımlar, kip, ASan seçimi ve tanı çokluğunu C91-001 ile karşılaştırır. 128 bilinen ret görüldü. Yeni ve kapanan kayıt sayıları sıfırdı. Kök Makefile tek başına yeni parçayı yüklemediği için geniş takımda `dalga57-derle` üzerinden kayıtlıdır.

Yalnız dönüştürücünün geçici kopyasında iki sabotaj uygulandı. Ara değerden 1 yerine 2 çıkarılınca 320 yeni sapma, özel tip adları hep ayrılınca 128 kapanan kayıt görüldü. İki koşum da 1 döndürdü. Derleyici değişmedi.

## E · Teslim

- `make -j4 -f tests/drivers/Makefile.drivers calistir_donusum` sabotajdan sonra geçti.
- `make -j4 calistir_kapi_kayit` 828 kapı ve 104 gerekçeli istisna bildirdi.
- `make -j4 calistir_chatgpt_kopru` dil kartını ve 320 testi geçti.
- Üretilenler için kaynak grafı bütün kapı betiklerini açtığından, dışarıda bırakılan C.8 betiği olmadan geçici bir ağaçta `make -j4 uretilenler_yenile` ve `make -j4 calistir_uretilenler` kullanıldı. İlk karşılaştırmada yalnız kapı yüzey haritası ve dönüşüm matrisi bayattı. Bu iki çıktı son commit'te birlikte yenilenir.
- `make -j4 -f tests/drivers/Makefile.drivers D84_KOPRU_HAZIR=1 lint` geçti. Bu seçenek ayrı yapılan üretilenler kontrolünün yinelenmesini önler.
- Tam takım ve geniş takım çalıştırılmadı. Derleyiciye müdahale edilmedi. C91-001 giderilince kapıdaki açık kayıtlar yeniden değerlendirilmeli.
