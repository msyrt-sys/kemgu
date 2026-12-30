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
