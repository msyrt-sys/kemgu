# Dalga 179 ilerleme notu

Taban c33f5e2a8, yerel codex/dalga179 dalı. 29 Aralık 2026, 19.27 TSİ başlangıç. Paralel koşum eki gereği yalnız dar kapılar, tek işli make ve yerel QEMU. Tam takım entegrasyonda.

## 1. Masaüstü

- Taban calistir_hizos173 geçti (35 ölçüm, 8 olumsuz kontrol). calistir_hiz179 geçti (47 sn). Fare, sürükleme, tuş ve kaydırmada sırasıyla 28, 32736, 512 ve 17472 piksel. Dört RGB özeti aynı.
- 2048 olayda her piksel tam çizime eşit. Geçici kopyada karışık karenin karşılaştırmasını kaldırınca çıkış 12. Eski sunum piksel sınırını, taşımasız deneme gövde sınırını aştı.
- test_secili TABAN=c33f5e2a8 içinde calistir_arm_masa103, calistir_chatgpt_kopru ve calistir_kapi_kayit geçti. calistir_uretilenler eski KAPI_YUZEY_HARITASI.md yüzünden durdu. Üretilenler kapanışta tek seferde yenilenecek.

## 2. Süreç

- calistir_hiz179 geçti (54 sn). Sayfa sayısı 3594 → 2317, 32 süreçte 89.552.399 → 68.607.199 komut. PID 39 ve 40 aynı 17874944 fiziksel tabanını kullandı. Geçici çekirdekte son öbek sayfasının temizliğini kaldırınca ikinci PID 32 ile çıktı. Görev çubuğunu ekran karşılaştırmasıyla tutarlı biçimde ayrıca sayıyoruz.
- calistir_bm_x86_surec_abi ve hiz174_sifir_qemu geçti. calistir_hiz174 tabandaki FAT sayaç kancasının eski imzasında durdu. Kapsamdaki test düzeltmesi ayrı kayıtta.
- Seçici dar kapılar döndürdü. Paralel koşum eki gereği ortak denetimler tek sefer kapanışta.

## 3. Konsol

- calistir_hiz174 güncel imzayla geçti. calistir_hiz179 geçti (54 sn). Aynı yankı işinde ekran_kod 36.393.401 → 3.530.327 komut. Yeni sınırda önceki ölçüm kırmızı, yeni ölçüm yeşil.
- calistir_bm_x86_ekran beş açılışta 307200 pikseli doğruladı. Üç RAM örneği renk, kirli satır, adım dolgusu, kırpma ve boyalı boşlukta hücre çizimine eşit.

## 4a. x86 dilimi

- Derlenmiş BSP ve AP yollarında CR0/CR4 yazımı 4 → 0, FXSAVE ve FXRSTOR ikişerden birere indi. Eski çekirdek yeni makine kodu denetimini geçemedi. Aynı 17 dilimde 136378 → 136157 TCG komutu.
- calistir_hiz179 geçti. XMM15 uyku dönüşünde korundu, sonraki PID sıfır gördü. Bölüm 2 için calistir_bm_x86_surec de geçti.

## 4b. ARM boşta bekleme ve tablet

- 4 vCPU, 1 iş. Boş iki AP'nin kilit girişi 2032 ve 8864 → 0 ve 0. Eski sürüm sayaç sınırını geçemedi. Boş kontrolünden sonra, WFE öncesinde yayımlanan iş TCG ve KVM ile AP1'de tamamlandı, iki vekil işlem ve bütün çıkışlar görüldü.
- calistir_arm_smp_surec, calistir_arm_smp_paralel, calistir_arm_smp_saglamlik sıfırla döndü. Paralel hesap doğru, KVM hızlanma ölçümü yük nedeniyle OLCULEMEDI (CPU 0,96). Zaman eşiği değiştirilmedi.
- Tablet Dalga 176'da düzelmiş. Dört olay tek bildirim. Geçici kopyada olay başına ek zil, çıkış 65. Üründe ek değişiklik yok.
- İlk açılış sondası taşınan sunum çağrısına bağlandı. Sabotaj envanteri sona bırakıldı.

## 5. ARM tek işlemci

- Tabanın 1 vCPU deneyi sayı 1, kayıt -22 ile kırmızı. Aynı deneme artık 1 ve 4 vCPU'da her iki kayıt boyu için 0 döndürüyor. Geçersiz sıra, kısa tampon, geçersiz adres ve sonda bekçileri doğrulandı.
- calistir_masa109 geçti (201 sn). Her iki topolojide 39 kare ve 156 bölge eşit. Uzun masa karşılaştırması kısa kapıya eklenmedi.

## Ek denetimler

- 2048 olayın türünü üretecin üst bitlerinden aldım, iki yönde kaydırmayı sınadım. Karşılaştırma tam çizimle aynı. Konsol birleştirmesini devre dışı bırakınca çıkış 8, hücreler yine aynı. 173 içindeki 8 olumsuz denetime 8 yeni kayıt eklendi.
- calistir_bm_x86_smp_surec ve calistir_hiz176 geçti. calistir_ilk108 ilk tekrarında önbellek isabeti 0 çıktı. İlk denemedeki değiştirilebilir başvuru T022 ile reddedildi. Salt okunur başvuru ve üç alanı geri koyma denemesi yükü 1.581.561 bayta çıkardı, kaldırdım. İlk sabit glif yolu sondalı 1.572.457 baytla geçti, fakat yeni güvensiz blok ekledi. Mevcut masa_fontu erişimiyle blok sayısı yeniden 84. Son yük 1.569.113, sondalı 1.569.625, tavan 1.572.864 bayt. calistir_ilk108 son koşumda da 20 örnekte 19 isabet gördü.
- calistir_arm_masa103 ve calistir_arm_yigin geçti. Masa109 karşılaştırması iki ayrı koşumda tam eşitlik verdi.

## Kapanış

- calistir_hiz179 ve calistir_hiz176 geçti. Hazır ARM ürünüyle 179 tek başına 64,85 sn. Son doğrudan make -j1 calistir_hiz179 koşumu 66,82 sn. Son calistir_masa109 koşumu 146,00 sn, 1 ve 4 vCPU için ayrı ayrı 39 kare ve 156 bölge eşit. Dört RGB özeti, 35 ölçüm, 16 olumsuz kayıt, 2048 olay, üç konsol örneği, tablet, ikinci PID, WFE ve iki işlemci topolojisi doğrulandı.
- calistir_kapi_kayit (988 kapı), calistir_kapi_kapsam, calistir_kapi_butcesi, calistir_kapi_secici, calistir_uretilenler (65 dosya), calistir_belge_baglari, calistir_tarif_tasinabilir, calistir_chatgpt_kopru (kart ve 322 test) ve lint geçti.
- calistir_sabotaj158 geçti (842 kayıt, 118 statik olarak çözülemeyen, 0 hata). Geniş takım ölçümü bu ağaçta yok. Araç önceki dalgalardan eksik kayıtları da envantere ekledi. Üretilen iki dosya ayrı son commit'te. Belge envanteri yalnız kök ve belgeler altındaki Markdown dosyalarını saydığı için bu dalganın TSV dosyasında yalnız başlık var.
- calistir_belge154 iki kez aynı örnekte kaldı. C179-001, dil tanımının 730. satırındaki T044 etiketi ile güncel T007 tanısı arasındaki fark. Üç satırlık örnek ve üç derleyici çıktısı bulgular belgesinde. Dil kaynağı ve belge kapsam dışı.
- Seçicinin toplu listesi yeniden çalıştırılmadı. Paralel ek uyarınca tam, geniş ve dayanıklılık takımları çalıştırılmadı. Ağ üzerinden teslim, dal değişimi ve birleştirme yapılmadı. Görev dosyasında ayrıca sıralanmış bir ek havuz yoktu.
- 29 Aralık 2026, 20.15 TSİ kapanış. Yaklaşık 48 dakika. Tabanla karşılaştırmada iki üretilen dosya dahil 26 yol görev kapsamında.
