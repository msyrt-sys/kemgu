# Dalga 221 · Derleyici yama sonuçları
18 görev kaydı ve 13 yama incelendi. Derleyici kaynakları değişmedi.
Önerilen 12 yama altı kapıdan geçti. 5.718 dosyada kabul veya ret değiştirmedi.
G423-sonuc ayrıca beş örneği çalıştırıyor ama iki kayıtlı T014 tanısını kaldırıyor. İncelemeye ayrı bırakıldı.
Kapanış kapıları geçti. Seçili takım tabanda da görülen HIZ185 sayaç farkında durdu.

## Karar ve kapsam

[Bulgu dizini](codex221_yamalar/C221-ornekler.md) her kaydı çalıştırılabilir örneğe, en yakın geçersiz girdiye ve önerilen yamaya bağlıyor.
[İlerleme notu](../../otomasyon/chatgpt/codex221_ilerleme.md) elenen denemeleri ve kapanış kapılarını içeriyor.
Yerel Linux ARM64 ölçümünün tabanı `9328d6bb1`, ebeveyni `644a6c0e1`. Derleyici ve üretici kaynaklarını yalnız geçici kopyalarda değiştirdim.

1. **Önce.** G412 ve G422’de denetimi geçen programlar Clang aşamasında kırılıyordu. G520’de LLVM üretimi duruyordu. G414’te üretici denetlenmeyen bir yere ihlal ekliyordu. G400’de bildirilen panik, G398’in metot kolu ve G411’in yerel işlev kopyası bu tabanda tekrarlanmadı.
2. **Kökler.** G412 doğrudan çağrılan kapanışta LLVM imzasının bağlanmasıyla ilgili. G417 ve G421’de gövdeye denetim sırasında bağlam ulaşmıyor. Bu ikisi G398’in iç dizisi, G418, G419 ve G420’nin başvurulu biçimleriyle birlikte G418’de çözüldü. G420’nin yalın sayı dizileri ayrı bir öncelik sorunu. G423’te boş iç dizinin bağlamı ve karşılıklı eksik sonuç kolları farklı yolları izliyor.
3. **Sonra.** Önerilen kümede 43 program değerini sınayıp 42 döndürüyor ve dört tanı örneği hedeflenen hataya gidiyor. İsteğe bağlı sonuç yamasıyla bu sayılar 48 ve dört. Her iki durumda 22 sabit tanık, 33 yakın ret ve G414’ün 1667 tohumu ayrıca denetleniyor. `520m` tabanda kabul edilen bir metin atamasının T001 almasını şart koşuyor. Bunlar üretilmiş küçük girdiler, izlenen dosya taramasının dışında.
4. **Kalanlar.** G412’nin başvuru kolunda T001 ve G006, G424’te G006, G524’ün iç içe doğrusal deseninde L001 devam ediyor. G523’te tam32 ve tam64 dönüşlerini açık tip olmaksızın genişletme kararı verilmedi. T020 aynen kaldı. G427’nin ifade konumunda P046 ilk tanı, ardından P082 ve P010 var.

## Uygulama sırası

Sıra `G411 → G412 → G414 → G415 → G418 → G420 → G422 → G423 → G427 → G520 → G523 → G524`.
G414 yalnız üreticiye, diğerleri derleyiciye yöneliktir. İki T014 beklentisinin değiştirilmesi ayrıca kararlaştırılırsa G423-sonuc, G422 ile G423 arasına eklenebilir.
Her dosya tek başına da tabana uygulanabiliyor. Aşağıdaki önizleme çalışma ağacına yazmaz.

```sh
git apply --check docs/drivers/codex221_yamalar/*.patch
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/mk/221-yama.mk calistir_yama221
/home/msyrt/sinirli.sh python3 -B tests/yama221/kapi.py --temel --tara
/home/msyrt/sinirli.sh python3 -B tests/yama221/kapi.py --tek 420
```

Varsayılan kapı bütün önerileri örnekler üzerinde sınar. `--temel` yalnız G423-sonuc’u dışarıda bırakır. `--tek 423` iç dizi, `--tek 423-sonuc` sonuç kolu içindir. `--tara` iki derleyiciyi aynı izlenen kaynaklarda çalıştırır. Kapı geçici dosyalarda yamaları ters sırayla geri alır ve kaynakları bayt bayt karşılaştırır.

## Altı kapı ve depo taraması

Sütunlar sırasıyla `calistir_codegen_bootstrap`, `calistir_check_kapisi`, `calistir_kural_korpus`, `calistir_altin_cikti`, `calistir_altin_sonuc`, `calistir_uretken`. Sabit nokta sütununda iki üretimde birebir aynı kalan IR satırlarının sayısı var. İşaret, komutun sıfırla çıktığını gösterir.

| Seçim | Sabit nokta (IR satırı) | Tip | Kural | Çıktı | Sonuç | Üretken | Kabul/ret farkı |
|---|---:|---:|---:|---:|---:|---:|---:|
| G411 | 365149 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G412 | 365198 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G414 | 365099 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G415 | 365112 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G418 | 365470 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G420 | 365296 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G422 | 365219 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G423 | 365168 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G423-sonuc | 365288 | ✓ | ✓ | **2 fark** | **2 fark** | ✓ | 0 |
| G427 | 365119 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G520 | 365186 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G523 | 365507 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| G524 | 365139 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| 11 · iki G423 hariç | 366504 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| 12 · önerilen | 366573 | ✓ | ✓ | ✓ | ✓ | ✓ | 0 |
| 13 · tüm yamalar | 366762 | ✓ | ✓ | **2 fark** | **2 fark** | ✓ | 0 |

- **Kabul/ret fark listesi boş.** Her satırda tüm izlenen `.kem` yolları aynı kaldı. `git ls-files -z -- '*.kem'` ile alınan 5.718 dosyada 3.440 kabul ve 2.278 ret. Zaman aşımı veya başka dönüş yok. G414 aynı derleyiciyi kullanıyor.
- **Altın farkları.** `test/check_korpus/tc129_01_tip_karisma_red.kem` konum 48:20 ve `test/check_korpus/tc137_01_tip_eksik_red.kem` konum 17:20. İki dosyada da `[hata("x"), tamam(5)]` için T014 kalkıyor. Diğer tanılar aynı. Her iki dosya da başka hatalar nedeniyle ret. Korpus ve altın tablolar değiştirilmedi.
- **Kapsam.** Sabit noktada 754 dosya ve 624 hatalı örnek, tip kapısında 725 geçen ve 25 muaf, kural korpusunda 173 çift ve 350 hüküm. Altın çıktı 4.585, sonuç 4.080 satır. Üretkende 300 ve 3.000 program, 120 karma geçerli ve 1.200 karma ret. Üretkenin mevcut açık listesi bir kayıt gösteriyor.
- **Düzen.** Her seçimin dosyalarını `git archive 9328d6bb1` ile oluşturulan geçici kökte tabandan kurdum. Üretilmiş `selfhost/konak.kem` ve çalışma zamanı nesnelerini de kopyaladım. İlk G414 sabit nokta denemesinde konak dosyası eksikti. Dosya sağlanınca kapı geçti. Yamalı derleyiciyi tabandaki `build/codegen --llvm --tahliye` ve `clang -O0` ile kurdum. G414 tek başınayken taban derleyicisini kullandım. Geçici kökte aynı ikiliyi `build/codegen` ve `build/kemgu` olarak kullanıp her hedefi ayrı çağırdım.

```sh
# Hazırlanan geçici kökte her hedefin çıkışını ayrı kaydet.
for ad in codegen_bootstrap check_kapisi kural_korpus altin_cikti altin_sonuc uretken
do
  /home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/mk/95-kural.mk \
    -o build/codegen -o build/kemgu "calistir_$ad" \
    URETKEN='python3 -B -X utf8 tools/derleme/uretken.py --derleyici build/codegen --runtime build/kdl_runtime.o --is 2'
  printf '%s %s\n' "$ad" "$?"
done
```

Bazı tekrarlar tek işlemciye sabitlenerek `-j1` ve `--is 1` ile yapıldı. Ölçütler tanı, IR, çıkış kodu ve geri alma. Yüklü konaktaki süre değişimlerinden hızlanma sonucu çıkarılmadı.

## Kırmızı kontroller ve ek turlar

- Her yamanın hedef davranışını yamasız derleyiciden veya üreticiden isteyince 13 ayrı sınama başarısız oldu. G412 ve G422’de Clang, G520’de üretim, G414’te beklenmeyen kabul, G427’de yanlış tanı, diğerlerinde geçerli girdinin reddi yakalandı. Sınamalar Clang’ın rastgele bir başarısızlığını geçersiz IR saymıyor.
- G412’nin geniş denemesi `cg_lineer_akis` ve `cg_bagli_lineer_kapanis` için yanlış LLVM dönüş tipi üretti. Yalnız doğrudan çağrılan kurucu gövdesine bağlama yapınca iki örnek düzeldi. Ek turda parametre ve sıfır dönüşü de ölçüldü.
- İlk G418 üç altın tanıyı değiştirdi ve `test/inceleme/12/p28.kem` için T013 üretti. Beklenen tipin kapsamı daraltıldı. Son turda p28 iki optimizasyon düzeyinde 42 verdi. G420’de genişlik kararını alıcıya taşımak p05’te sessiz kesilmeye yol açtı. Bu deneme elendi, açık tipli diziyle aynı metot 42 verdi.
- G423’te yalnız denetimi değiştirmek geniş hata yükünde geçersiz IR bıraktı. İki yükün yerleşimini ayrı çıkardım. Ters sıra, iki boş iç dizi ve geniş değer ölçüldü. G523’te eksik öğeli `[hiç]` hâlâ T014. Yerel adların iki dönüşte farklı değerlere bağlandığı biçim çalıştı. Üçüncü turdaki 72 programın tamamı hem `-O0` hem `-O2` ile 42 verdi.
- G414’te 1667 tekil ve altılı denemede düzeldi. G415’in 40131 tohumu olağan ve `--acik` kiplerinde altışar programda sıfır kusur verdi. G424 için 720042 ile 720158 iki kipte, 721276 olağan kipte geçti. 721276 açık kipte G006 üretti. İlgili korumalar için yalnız inceleme ve alternatif örnek var.

## Kapanış

İstenen kapılar ve lint geçti. Seçili takımda `calistir_hiz185` sıralama deneyi 81 yerine 83 saklama saydı.
Temiz taban arşivinden yeniden kurulan derleyiciyle aynı hatayı aldım. [C221-020](codex221_yamalar/C221-ornekler.md) iki ek işlemin kaynağını ve kapsam dışı kapı için ölçüm önerisini gösteriyor.
Konak hedeflerini hata sonrasında da sürdürdüm. `calistir_yama221` geçti. HIZ185 dışında iki kapı daha tabanla aynı hatayı verdi. `calistir_hedef131` konuk C köprüsünde beklenen ve bulunan dönüş tiplerini farklı görüyor. `hedef131-kanit` ayrılmış IR içinde `kem_nul_ara` tanımını bulamıyor. Bunlar aynı dizinde C221-021 ve C221-022 olarak kayıtlı.
Geniş koşum kaydı bulunmadığından yerleşim denetimi uyarı verdi. Paralel koşum talimatıyla tam, geniş ve dayanıklılık takımları çalıştırılmadı.
