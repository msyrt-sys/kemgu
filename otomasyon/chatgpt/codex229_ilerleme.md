# Dalga 229 — küçük disk yazmaları

Taban `h0/k119-onar` (e8e6b8111), görev 3532b9f89, dal `codex/dalga229`. Paralel koşum ekine göre tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı. Seçici geniş takım ya da yasak hedef seçtiğinde yalnız bölüm kapıları çalıştırılır.

1. 10.55–10.58. ARM çekirdeği ve imaj197 derlemesi geçti. 4 yük × 4 aygıt, her bölümde Dalga 209 bağımsız okuması geçti. TCG dökümünde ARM 32 yazma 21.075.073 komut. PC'de değişken bekleme süresi yüzünden bm_gc_olay_bekle ayrı sayıldı. Harita eklenmeden seçici test_tumu seçti, çalıştırılmadı.

2a. 10.58–11.02. FAT aynalarında aynı sektör boyunca iki düzenleme tamponunu tuttum. ARM 16 ekleme 6.218 M, 32 yazma 19.205 M, taşıma 1.064 M, akış 17.819 M. Dört G/Ç sayacı tabanla aynı. dogrula.sh fat32_sektor_yaz_test ve yazma209 geçti. 100.000 işlemde her aşamanın izi ve son imajlar cmp ile eşit. Ayna üst bitlerini birincilden almak izi bozdu, dizin uzantısının kesimini kaldırmak 30. adımda FAT bozuk zincir verdi. Seçici test_tumu seçti.

2b. 11.02–11.07. Planın başındaki veriyi FAT ve FSInfo aramasında, PC günlüğünde ve sonraki aşamalarda atladım. ARM 32 yazma 18.202 M, AHCI 41.809 M. Günlük işlevi 390048 → 52160. PC yazıcısının gerçek gövdesini de içeren iz ile 100000/100000 eşit. İlk günlük kaydını atlamak 8. adımda rc=11, ilk veriyi atlamak iz farkı verdi. Sabit 512 bayt kopya denemesi bayt_ekle maliyetini bayt_kopya8 içine taşıdı, kazanç göstermediği için çıkarıldı. Seçici test_tumu seçti.

3. 11.07–11.10. Bağ nesli ve ilk küme anahtarlı eski zincir, tek plan içinde en çok 2048 konum. ARM rastgele yazmada fsy_zincir 542976 → 195968 komut. Konum kapısında nesil, ilk küme, devam konumu, en büyük küme ve başa dönüş bozmaları sırasıyla 18, 16, 4, 4, 7 verdi. 100000 işlemde PC günlük izi, FAT planı ve disk aynı. Seçici test_tumu seçti.

4–5. Konak karşılaştırması her sürüm için 10 × 10000 işlemdir. 1, 3, 4, 4b, 5 sürümlerinin son imajları ve planları tabanla aynı. 3'ten itibaren ayrıca PC günlük gövdesi ve aygıt çağrıları karşılaştırıldı. AHCI, NVMe ve USB için ayrı QMP pencereleri ile 1 MiB içeriği doğrulandı.

Ek havuz 2. 11.10–11.12. Sektör ekleme, aşama geçişi ve kopya kuyruğu ölçüldü. 128 baytlık grup ve ARM plan öneki ile 16.574 M komut. Dalga 209 izi, 128 işlem ve 100000 işlem eşliği geçti. Normal yardımcıyı çıplak çağrıdan kullanmak E013 verdi, mevcut kopyalama işlevini doğrudan çağırdım. Seçici test_tumu seçti.

Ek havuz 3. 11.12–11.14. Üzerine kopyada hizalı tur ve ARM önbellek taşımasında tamamlanan öneki atlama kaldı. ARM blok okuma denemesinde dağılımlar örtüştü, çıkardım. Taban ile 16/16 sayaç kümesi aynı. 7. imajda ARM 16.268 M, AHCI 39.256 M, NVMe 45.634 M, USB 100.542 M. 100000 işlemde konak planı, iz ve imaj eşit. QEMU'da eski çekirdek beş dilimin her birinde bağımsız model ve fsck denetimini geçti.

C229-001. İlk köprü koşusunda utf8_test.kem kod 139 ile düştü. Taban bayt.kem ile aynı sonuç, küçük örnekte yerel işlevin üç parametresine karşı iki argüman. Sürücüde özel çıplak yardımcı ve genel normal sarmalayıcı ile çağrı üç argüman oldu. 11.16–11.20. ARM açılışı, utf8_test, köprü kartı ve 323 test geçti. Sekizinci sürümün konak izleri ve diskleri 100000/100000 eşit. ARM, AHCI, NVMe ve USB'de dört yükün bütün QMP farkları aynı. Seçici yine test_tumu seçti.

Kapanış 1. 11.19–11.22. calistir_yazma209 (32 işlem, 672 adım, 192 boşaltma ve 128 model işlemi), calistir_oshiz220, calistir_onbellek197, calistir_x86_bozuk_dosya ve dalga43-kilit geçti. İki kopyanın son 32 baytını yanlış yerden almak 9 ve 7, önbellekte sonraki aşamayı atlamak 27 verdi.

6. 11.22–11.29. x86 kabuk tahliye 150 tekrarda +0 bayt, ARM 120 × 10 komutta ikinci yarı +0 bayt ve tahliyesiz denetim beklenen panikle durdu. calistir_yazma229 15,69 saniyede 41 kırmızı denetimle geçti. Yanlış ARM öneki için ayrı derlenen çekirdekte altı yerine üç boşaltma yakalandı. Kapının geçici kopyası taban imajını 6.803.792 > 6.450.000 ile, değiştirilmiş ilk iz özetini iz hatasıyla reddetti. calistir_dizin212 iki mimaride geçti. Seçici 230 hedefe G6 ve SSH kapılarını da kattığından test_secili koşturulmadı.

Ek doğrulama. 11.28. ARM KVM'de üçüncü turun beş diliminde 100000 işlem, beş cmp, Python modeli, bağımsız FAT ve fsck geçti. Son sürücüler ve tabanla üçer ölçümde tüm 16 yük/aygıt çiftinde G/Ç aynı. Rapor aracının ilk çağrısında Python ayrılmış ad hatası çıktı. Parametreyi düzelttim ve kaydedilmiş ham pencerelerden yeniden ürettim.

Kapanış 2. 11.30. calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam ve calistir_tarif_tasinabilir geçti. Raporun 32 toplamı ve ilk on listelerinin 320 hücresi ham dökümden ayrıca doğrulandı. calistir_belge_baglari ilk denemede dalganın kendi dosyalarını envanterde reddetti. Araç yalnız kök ve belgeler/ altındaki Markdown belgelerini sayıyor. Bu alanlarda yeni belge yok. codex229_belgeler.tsv bu nedenle 209 ve 212 gibi yalnız başlık içerir.

### Dalga 229 dosyaları

- `docs/drivers/codex229_bulgular.md` — Dört yük, dört aygıt, üçer tekrar, eşlik ve kalan maliyet
- `docs/drivers/codex229_komut.tsv` — Ortanca penceredeki tüm işlevler, bekleme dahil
- `docs/drivers/codex229_ilk10.tsv` — Her aygıt ve yükte ilk on işlevin iki sıralaması
- `docs/drivers/codex229_yamalar/C229-001.md` — Eksik bölge parametresi, IR kanıtı ve yama önerisi
- `docs/drivers/codex229_yamalar/c229_001.kem.in` — Seçmeli içe alma ve yerel adaş örneği
- `docs/drivers/codex229_yamalar/C229-002.md` — Dalga 137 kılavuz denetimi, küçük örnek ve yama önerisi
- `otomasyon/chatgpt/codex229_ilerleme.md` — Deneyler ve kapı sonuçları

Kapanış 3. 11.31–11.36. Belge kapısı geçti. Sabotaj envanterinin ön denetimi Dalga 12'nin ayna bozması için beklenen döngüyü bulamadı. Sektör başına gruplamayı tutup iki FAT kopyasını döngüyle işledim. Eski tek ayna bozması artık iz farkı veriyor. Bu sırada sekizinci sürümün tekrarını 40000 işlem eşliğinden sonra durdurup son sürüme geçtim. c389ff696 sürücülerinde 100000 konak karşılaştırması ve ARM açılışı geçti. Kısa kapı 14,74 saniye ve 42 bozma. yazma209, oshiz220, dizin212, onbellek197, x86_bozuk_dosya ve köprü kartı ile 323 test yine geçti.

Son ölçüm. 11.38. ARM üçer, PC yedişer tekrar. NVMe taşımada ilk üç tekrarda %4,74, yedi tekrarda %5,69 artış. Ekran ve sürücü maliyetleri raporda ayrı gösterildi. Tüm G/Ç farkları aynı. ARM rastgele 21.666.268 → 16.431.261 komut. Seçici 230 hedefle G6 ve SSH'yi yine içeriyor.

Kapanış 4. 11.39–11.41. Harita araçları ve sabotaj envanteri bir kez çalıştırıldı. Yalnız yüzey haritası ve sabotaj tablosu değişti. calistir_sabotaj158 (1059 kayıt, 332 çözülemedi, 0 hata), calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam, calistir_uretilenler, calistir_belge_baglari ve calistir_tarif_tasinabilir geçti. Yeni dört dolaylı kaynak değiştirme satırını araç aday olarak kaydetti. Bozmalar ayrıca kapıda ve ayrı ARM imajında çalıştı.

lint kod 2. kilavuz137_belge, İşleyici eksik Sol/Sağ. Taban denetleyicisi ve git show e8e6b8111 ile okunan girdilerde aynı hata var. test/kullanici ile tests/drivers/kilavuz137 değiştirilmedi. Tanı için make -j1 -f Makefile -f tests/drivers/Makefile.drivers -o kilavuz137_belge lint geçti. Bu sonuç tam lint başarısı sayılmadı.

Son eşlik. 11.36–11.47. Son sürümle uzun ARM KVM deneyini beş bağımsız dilimde tamamladım. 13.962 oluşturma, 13.502 ekleme, 24.732 konumlu yazma, 13.702 silme, 2.384 taşıma, 18.144 okuma ve 13.574 kesme. Beş kullanıcı ELF'i ve toplam 340.871.680 baytlık beş GPT imajı tabanla cmp üzerinden eşit. Her dilimde model, FAT okuyucusu ve fsck.fat -n geçti. Dalga 209'un gerçek izi yine 672 adım, 192 boşaltma.

11.47–11.48. make -j1 -f tests/drivers/Makefile.drivers calistir_yazma229 bağımsız çağrısı ARM derlemesi dahil 42 saniye, kapı 15,22 saniye, 42 bozma. Yeniden üretilen ARM imajı uzun deneydeki imajla eşit. dalga43-kilit ve calistir_bm_x86_kabuk_tahliye son tekrarda geçti. 150 turda süreç büyümesi 0 bayt, kabuk 2.394.448 → 2.394.448 bayt.

11.50. calistir_arm_kabuk_tahliye son tekrarda geçti. 120 tur × 10 komutta ikinci yarıda 0 bayt büyüme, 19 tahliye ve tahliyesiz çekirdekte beklenen duruş doğrulandı. Görevdeki 18 kapının 17'si ve ek köprü yeşil. Tek kırmızı C229-002. Görev commit'ine göre 27 dosyanın tamamı kapsam içinde, görev dosyası değişmedi. Tam, geniş ve dayanıklılık takımı çalıştırılmadı. Teslim için birleştirme, push veya PR yapılmadı.
