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
