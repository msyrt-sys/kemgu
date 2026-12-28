# Dalga 134 ilerlemesi

28 Aralık 2026, İstanbul. Başlangıç 22.23, taban `feb93dd5`, dal `codex/dalga134`.
Linux aarch64, Clang 18.1.3. Hazır konak derleyicisini kullandım. `make -j2 -o selfhost/konak.kem`
var olan konak tanımını yeniden üretmez. Her derleme grubu öncesi kullanılabilir belleği kontrol ettim.

- A1 · 22.26 · 53 program ve dört metin sorusunun 12 yanıtı yazılı.
  Taban dilkural129 geçti (315 cümle, 179 örnek, 51,45 sn). C129-002 mevcut bekleyen kayıt.
- A2 · 22.29 · 41 program üç kipte (123 yürütme), 16 kaynak reddi.
  38 soruya 30 cümle. Dil tanımı 40 kural, 117 doğrulama, 137 çift, 278 hüküm.
  Köprü kart + 322 test geçti. Atlama yok.
- Kapı seçimi · `python3 -B tools/kapi/kapi_secici.py --taban feb93dd5` ile seçim önizlenir.
  Yeni test dizini için seçim tam takıma düşüyor. Belge seçimi de QEMU kullanan
  `calistir_bm_x86_belge15` hedefini içeriyor. Bu yüzden paralel koşum ekine göre
  doğrudan bölüm ve teslim kapılarını çalıştırdım. Tam takım ve QEMU çalıştırmadım.
- A3 · Beş kararı ve C134-001 ile C134-002'yi ayrı kaydettim.
- B4 · 22.32 · 55 ek soru ve dokuz karşı örnek. 57 kabul × 3 kip, yedi ret.
  B44 için eksik matematik kitaplığı bağını düzelttim. Dil tanımı tekrar geçti.
  İlk kitap çağrısı üretim önkoşulunda iki bayat harita bildirdi. Harita yenilemeyi
  kapanışa bıraktım ve örnek denetleyicisini doğrudan çalıştırdım.
- B5 · 22.33 · Doğrudan kitap denetimi 108 koşum, 32 ret, 0 parça.
  Beş ders ile yerleşik anlam tablosunda altı satır güncellendi.
- C6 · 22.35 · 42 yeni cümlenin her birine en az bir program bağlandı.
  Envanterdeki `check,dump` satırları için 134 kapısı hem ön yüz sonuçlarını
  hem çalışabilen programların üç kipteki sonuçlarını sınar. Önceki 315 kaydın
  numaraları ve içerikleri korunur. Üretilmiş envanter son commit'e ayrıldı.
- C7 · 22.36 · `make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_dilkural129`
  iki dalgayı birlikte çalıştırır. Yeni genel kapı yok. 134 önce programları ayrı
  geçici dizinlerde derler. LLVM işlevlerine ASan özniteliği eklenir, C çalışma
  zamanı ASan ve UBSan ile ayrıca derlenir. Retler LLVM üretiminden önceki
  denetimlere ait olduğundan onlar için yürütülebilir dosya beklenmez.
