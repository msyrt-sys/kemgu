# Dalga 256 yerel koşumu

30.12.2026, başlangıç 20.50 TRT. codex/dalga256, görev b123fbe9f, üstü h0/k120 (808494326).
Ağ ve tam takım yok. Derleyici ve üretilen programlar sinirli.sh altında, yapım en çok iki iş.
Seçiciyi her bölümde önce --taban b123fbe9f ile sorguluyorum. Tam takım seçilirse paralel koşum eki gereği yalnız kendi kapılarım çalışıyor.

- [x] 1 · 20.53 · Altı dizin tek tabloda. 221 tanıkları ve tohum 1667, 252 ve 234 denetimi, 237 IR, 255 yeniden adlandırma ölçüldü. Hız185 metin ve sıralama, Onarım241 hedef listesi, Belge154 ve Hedef131 iki hedef geçti. İlk log yönlendirmesinde boşluklu dosya adları yüzünden başlamayan üç komut ayrı dosyalarla tekrarlandı.
  Bölüm 1 seçili koşumu geçti. Belge kapısı 9/9, x86 Belge15 8 kaynak ve 178 komut, atlama yok.
- [x] 2 · 21.03 · Seçim test_tumu. Taban beş çiftte kırmızı. Eski kurucuyla kurulan aday üç kipte geçti. İlk T020 denemesi skaler uyuşmazlık yolunda sessizdi, kurucu tanısını ekleyen t020_ekle yoluna taşındı. Beş derlenebilir bozma beş ayrı tanıkta kırmızı. C256-005 ve 006 öneri olarak kaldı.
- [x] 3 · 21.03 · Seçim test_tumu. Kılavuzdan çıkan on ret programında ipucu 7/10 → 10/10. Eski ikili 3, 4, 5. bölümlerde kırmızı. On onarım ayrı ayrı denetlendi ve IR üretti. Gerçek okur deneyi yapılmadı.
- [x] 4 · 21.04 · Seçim test_tumu. Üç kipte 20 ret, 20 kabul, 25 → 22 tanı, en çok iki. İki tanılı iki girdide hem ilk belirteç hem eksik blok sonu doğrulandı. Çağrı onarımının ilk denemesi tek argümanlı yazdırma işlevine iki değer veriyordu, iki parametreli yerel işlevle düzeltildi.
- [x] 5 · 21.05 · Seçim test_tumu. İlk aday 67 sn, izlenen 5763 dosyada tabanla aynı 3477 kabul ve 2286 ret. 29 dosyada insan çıktısı farklı. Son aday için eslik.py kabul edilenlerin LLVM çıktısını da karşılaştırıyor.
- [x] 6 · 21.05 · Seçim test_tumu. 60 sn tarifinin Python koşucusu adayda geçti. Beş bozma ayrı ayrı yakalandı. Derleyici ikilisi ve çalışma zamanı nesnesi yapım önkoşulu. Harita denetimi dosyalar kaydedildikten sonra.
- [x] Ek tur 2 · 21.06 · Üç yeni komşu ilk adayda 0/3. Sonuç yerine değer, yöntem çağrısında eksik alan, bildirimle başlayan hatalı dal 3/3 oldu. Sekiz çift ve sekiz bozma, kılavuz ve yarımlar geçti. Seçim test_tumu. Harita kaydından sonra kayıt, kapsam ve taşınabilir tarif yeşil.
- [x] Ek tur 3 · 21.07 · İkinci adayda hata kurucusu, yapı deseni ve döngülü ikinci dal 0/3. Üçüncüde 3/3 ve 11 bozma kırmızı. Aynı 10 ders ve 20 yarım program yeşil. Seçim test_tumu.

## Teslim incelemesi

- 21.12 · İlk normal yapımda Kusur256 3 sn, Kusur235 3 sn, Tanı136, Kılavuz252, iki kuşak ve altın sonuç geçti. İlkGün159 üç sınanmayan iletiyle kırmızı. Görev commit'inin kaynaklarıyla da doğrulandı. Altın çıktıda 37 insan ve bir bağımlılık farkı, Sabotaj158 envanteri ile kapı yüzeyi bayat. Belge bağları dört kapsam dışı envanter satırını reddetti.
- 21.14 · C256-007 için üç deyim iletisi doğrudan belirteçlerden seçiliyor. İlkGün159 örnekleri ve 235'in genişletilmiş gerçek ileti denetimi geçti. Bozuk ikili kapsam karşılaştırmasını da düşürdü. Seçim test_tumu. Envanter aracı yalnız kök ve belgeler altındaki Markdown dosyalarını saydığı için 256 listesi yalnız başlık içeriyor. Dalga belgeleri bulgularda bağlantılı.
- 21.16 · Son değişiklikle eski kurucudan çıkan adayda 5763 dosyanın tümü yeniden ölçüldü. 3470 IR birebir, 7 ortak üretim reddi, 2286 denetim reddi. 43 dosyada 59 ileti satırı dışında fark yok. İşlemci 6'ya sabitlenen koşumun raporu önceki turla aynı. Üç hedefte ayrı ayrı 727 IR ve 52 ret, tip denetimsiz ek korpusta 569 IR ve 10 ret eşit. 221 dizinindeki 13 yama git apply --check ile uygulanabiliyor.
- 21.18 · Son normal yapımda eski kurucu çıktısı geçici adayın IR'ı ile cmp eşit. İki kuşakta 373182 satır aynı. 754 dosyanın 624'ü hatalı, tüm dökümler eşit. İlkGün159 80 ret ve düzeltme, altı yayın testi, 500 değişiklik. Kılavuz252 10 çıktı, 10 ret, 12 uygulama, 32 girdi, 60 komut satırı reddi. Yerel TCP 12 aktarım. Kusur256 3 sn, 11 bozma ve 11 tanık.
- 21.22 · Köprü Tanı123, ilk yardım satırı konumu ayırdığı için t4_d1258_ref_bad örneğinde durdu. C256-009 düzeltmesinden sonra 57 örnek ve 591 inceleme dosyası geçti. Sırayı yeniden bozan ayrı geçici ikili üç tanıkta kırmızı, yardımsız kontrolde yeşil. Yerleşik LSP ile 11 tanığın tanı ve onarım yayınları aynı. Seçim test_tumu. Kurulum ve son eşlik yeniden başlatıldı.
- 21.26 · Konum düzeltmeli yapımda 373330 satır aynı, 754 dosyada dökümler aynı. 591 inceleme dosyası köprüden geçti. Geçici adayın üç eşlik raporu önceki turla aynı. Tüm kapılar son derleyiciyle yeniden çağrıldı.
- 21.30 · Teslim ikilisinin eşlik raporu geçici adayla aynı. Köprü dil kartını ve 323 testi geçti. Altın sonuçta 4089 satır doğrulandı. Altın çıktıda 4632 satır, sıfır fark. Yenilenen 37 ileti satırının ARM64 özetleri iki ikiliyle ayrı ayrı doğrulandı. Bir bağımlılık satırı C256-008'e ait. Gerekçeler [bulgularda](../../docs/drivers/codex256_bulgular.md).
- Sabotaj158 statik envanteri 1160 kayıt ve sıfır hata bildirdi. Araç 431 kaydı statik olarak çözemedi. Geniş koşum kaydı olmadığı için yerleşim doğrulanamadı. Paralel koşum eki uyarınca geniş, tam ve dayanıklılık takımları çalıştırılmadı. Bu dalganın 11 bozması kısa kapıda gerçekten çalıştı.
- Üç tablo kendi araçlarıyla kapanışta yenilendi. Kapı yüzeyinde 485 → 486, diğer takım sayıları aynı. Üretilen 65 dosya güncel. Taban farkındaki 18 yol kapsam içinde. Görev commit'i ve dal adı değişmedi.

## Son kapı sonuçları

İlk bölümde `make -j1 test_secili TABAN=b123fbe9f` çalıştı. Sonraki bölümlerde `python3 -B tools/kapi/kapi_secici.py --taban b123fbe9f` tam takımı seçtiği için bölüm kapıları doğrudan çağrıldı.

Son 17 hedef sırayla `make -j2` ile geçti. Kusur256, Kusur235, Tanı136, Kılavuz252 ve Kapı178 için `-f Makefile` ile birlikte sırasıyla `tests/drivers/mk/` altındaki 256-kusur.mk, 235-kusur.mk, 136-tani.mk, 252-kilavuz.mk ve 178-kapi.mk ikinci `-f` olarak kullanıldı. Lint komutu `make -j2 -f tests/drivers/Makefile.drivers lint` oldu. Süreler yüklü makinede duvar saati ölçümüdür.

```text
calistir_kusur256 rc=0 3s atlama=0
calistir_kusur235 rc=0 4s atlama=0
calistir_tani136 rc=0 0s atlama=0
calistir_ilkgun159 rc=0 1s atlama=0
calistir_codegen_bootstrap rc=0 11s atlama=0
calistir_kilavuz252 rc=0 2s atlama=0
calistir_chatgpt_kopru rc=0 60s atlama=0
calistir_altin_sonuc rc=0 58s atlama=0
calistir_kapi178 rc=0 2s atlama=0
calistir_tarif_tasinabilir rc=0 0s atlama=0
calistir_kapi_kapsam rc=0 1s atlama=0
calistir_kapi_kayit rc=0 3s atlama=0
calistir_altin_cikti rc=0 3s atlama=0
calistir_sabotaj158 rc=0 3s atlama=0
calistir_uretilenler rc=0 5s atlama=0
calistir_belge_baglari rc=0 1s atlama=0
lint rc=0 6s atlama=0
```
