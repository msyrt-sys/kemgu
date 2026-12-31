# Dalga 235 · yerel koşum

Başlangıç 30.12.2026 14.30 TRT. Taban 95ceb2c6f, üst dal 10cf87887.
Son paralel koşum kuralı geçerli. Her bölümde seçiciyi çalıştırmadan önce
`python3 -B tools/kapi/kapi_secici.py --taban 95ceb2c6f` ile hedefleri sorguladım.
`selfhost/*` tam takımı seçtiği için yalnız bölüm kapıları çalıştırıldı.

- [x] 1 · 14.33 · G423-sonuc dışındaki 12 önerinin tanıkları ve 32 yakın ret.
  G414 için 1667 KABUL. 417d ve 421b için yamadan önceki beklenti T001,
  520m taban ret listesinde yok. İlk ölçümde yamalı beklentileri kullandım,
  221 koşucusunun taban ayrımını uygulayarak yeniden doğruladım.
  427p eski ikiliyle ileti sınamasında kırmızı, yeniyle yeşil. Geçerli deyim LLVM üretti.
  Diğer değişikliklerin izin incelemesi [221 notunda](../../docs/drivers/codex235_yamalar/221.md).
- [x] 2 · 14.34 · Seçim tam takım. Dört sözlük çiftinin ilk kodu L013,
  P013, P001, P071. İlk üçünde önceki ikili yeni ileti koşulunu kaçırdı.
  Dört düzeltme de LLVM üretti. T040 tekrarı C235-013.
- [x] 3 · 14.35 · Seçim tam takım. 8 çift geçti. Önceki ikili döngü
  ve modül adını kaçırdı. İç kapanışa dış döngü önerisini taşıyan ilk
  deneme elendi. Yerel kır adı kabul, kır() ve gövde dışı kır için normal T002.
  P046 yeterliydi. C234-004 kitaplık, C234-005 ölçüm aracı kapsamı dışında.
- [x] 4 · 14.36 · Seçim tam takım. 20 başlangıç hatası ve düzeltmesi,
  önceki bölümde eksik kalan 4 ileti kırmızıdan yeşile döndü. Boş else
  gövdesi yapı değeri olarak okunduğu için ilk deneme sessiz kaldı.
  Belirteç dökümünde P101 son kapanışta. Var olan else önerisi kullanıldı.
- [x] 5 · 14.40 · Seçim tam takım. Eski ve yeni kurucu IR'ından
  llc -O2 ile üretilen ARM64 gövdelerinde komut farkı dört girişte
  −2, −2, −2, −3. Aynı ikiliyle üç ölçüm birebir. İlk sayaçta uzun
  bloklar ADD sınırına takıldı, 4095'te ayırıp yeniden kurdum.
  Konak ve iki çıplak hedefin her birinde 727 aynı IR ve 52 aynı ret.
- [x] 6 · 14.41 · 20 + 9 çift, üç kip. Geçici derleyicide 12 ileti
  bozuldu, 14 tanık ileti nedeniyle kırmızı. Süre 3,0 sn. Test
  kopyasının konak dosya yolu düzeltildikten sonra gerçek bozma çalıştı.
  235 tarifi konak şemsiyesine bağlı. Seçim tam takım.
- [x] Ek tur 2 · 14.42 · Eşleş, ham metin ve else için üçer komşu.
  İlk turda her grupta 1/3 örnek bütün gerekli ipuçlarını verdi.
  Kapanıştan sonra fazla noktalı virgül belirtildi. Bitişik karelerde
  yinelenen insan iletileri çıkarıldı. Atama ve else if tanındı.
  Aynı ölçüm artık 3/3, 3/3, 3/3. Seçim tam takım.
- [x] Ek tur 3 · 14.43 · Üç ailede dokuz sınama. Birden fazla hatada
  sonraki bağımsız ileti, ayrı kareler ve ayrı ham metinler korundu.
  Atama ve yerel bildirim içeren else sonrası P001 yankısı kaldı.
  20 + 12 çift, dört tekrar dizisi. 14 ileti ve bir tekrar bozması,
  18 tanık kırmızı. Seçim tam takım.
- [x] Altın çıktı incelemesi · 14.50 · İlk çalıştırmada beş insan çıktısı
  değişti. Önceki ayrıştırma hatası yüzünden bloktan düşen ver için
  yanlış yönlendirmeyi önledim. Üye yokluğu ile yeniden aktarma
  döngüsünü ayırdım. Uzun modül yolunda 105 bayt tavanı adı düşürürse
  kısa iletiye dönülüyor. Geçici sınamada üç yeni bozma eklendi.
  İlk bozma iletisi diğer işaretleri de siliyordu. Bayt sayısı ve
  yalnız ilk satırdaki ad denetlenerek yeniden koşuldu. 18 bozma,
  21 tanık. Aynı kurucu IR'ıyla ARM64 sayımı yenilendi.

## Teslim kanıtı

Kurulum yerel kurucuyla, ağ kullanmadan yapıldı. Son aday önce
`build/` altında üretildi. Aynı kaynaktan kök tarifle üretilen
`build/codegen.ll` ile adayın kurucu IR'ı `cmp` ile eşleştirildi.
Aynı Clang -O2 ve LTO tarifiyle bağlanan ikili kuruldu. Kendi
programlarım ve kapılar `/home/msyrt/sinirli.sh` kapsamındaydı.
GNU make en çok iki iş kullandı. Altın sonuçların x86 QEMU çağrıları
yerel kilitle seri çalıştı. Tam, geniş ve dayanıklılık takımları koşulmadı.

- G221 için 47 program, 1667 ve 32 ret taban kaydıyla aynı. G423-sonuc
  dışındaki 12 yama için ayrı ayrı uygulanabilirlik denetimi de geçti.
- `python3 -IB -X utf8 tests/belge220/tani.py` 235 çift, üç kip ve
  ARM64 nesneleriyle geçti. Yeni envanterin yalnız başlığı var.
  İlk sürümde sözlüğü ikinci kez listelemek bağ kapısında reddedildi.
  Sözlük zaten 220'de kayıtlı, iç notlar envanter kapsamı dışında.
- `calistir_kusur235` 3 sn. `calistir_codegen_bootstrap` 372213 IR
  satırı ve 754 dosya, 624 hatalı. `calistir_altin_cikti` 4632 satırda
  sıfır fark. Yalnız dört T002 insan çıktısı araçla yenilendi.
- `calistir_belge154` kırmızı. 95ceb2c6f arşivinde taban ikilisiyle
  aynı yedi bildirim ölçüldü. Ayrı çalıştırılan
  `python3 -B -X utf8 tests/belge154/sabotaj.py` 26 bozmayı yakaladı.
  [C235-015](../../docs/drivers/codex235_yamalar/154.md) kapsam dışında.
- `tests/kusur235/karsilastir.py` her hedefte normal kipte 727 kabul,
  52 ret, ayrıca tip geçişi olmadan 569 kabul ve 10 ret. Eski ve yeni
  ikilinin çıktıları aynı. Komut farkı son ölçümde −2, −2, −2 ve −5.
  Artış yok, %3 altında hızlanma sayılmadı.
- `calistir_altin_sonuc` 4089 satır ve 12 bozma, `calistir_dil_tanimi`
  40 kural ve 153 doğrulama, `calistir_lsp168` 20000 adım,
  `calistir_chatgpt_kopru` kart ve 323 test geçti.
- `calistir_sabotaj158` 1079 kayıt ve 0 hata. 352 dolaylı işlem
  çözümlenemedi. Bunların üçü bu kapının dinamik değiştirmeleridir.
  Çalıştırmada her bozma yerinin tek olduğu denetlendi. Geniş takım
  kaydı olmadığı uyarısı var. Kullanıcı talimatıyla geniş takım koşulmadı.
- `calistir_kapi_kayit`, `calistir_kapi178`, `calistir_kapi_kapsam`,
  `calistir_uretilenler`, `calistir_belge_baglari`,
  `calistir_tarif_tasinabilir` ve `lint` geçti. 65 türev güncel.
  Altın çıktı, sabotaj envanteri ve yüzey haritası araçlarıyla yenilendi.
  İlk geçişteki belge envanteri ve bayat türev hataları giderildi.
- 14.55 TRT · Son 16 kapıda 15 başarılı, yalnız C235-015 kırmızı.
  Atlama izi yok. Aşağıdaki süreler saniye cinsinden. Sürücü
  hedeflerinde `make -j2 -f Makefile -f tests/drivers/Makefile.drivers`,
  yeni kapıda yalnız 235 ek tarifi, diğerlerinde `make -j2` kullanıldı.

```text
calistir_kusur235 rc=0 3s atlama=0
calistir_codegen_bootstrap rc=0 7s atlama=0
calistir_altin_cikti rc=0 2s atlama=0
calistir_altin_sonuc rc=0 66s atlama=0
calistir_dil_tanimi rc=0 6s atlama=0
calistir_lsp168 rc=0 1s atlama=0
calistir_chatgpt_kopru rc=0 43s atlama=0
calistir_belge154 rc=2 4s atlama=0
calistir_sabotaj158 rc=0 2s atlama=0
calistir_kapi_kayit rc=0 2s atlama=0
calistir_kapi178 rc=0 3s atlama=0
calistir_kapi_kapsam rc=0 1s atlama=0
calistir_uretilenler rc=0 4s atlama=0
calistir_belge_baglari rc=0 1s atlama=0
calistir_tarif_tasinabilir rc=0 0s atlama=0
lint rc=0 6s atlama=0
```
