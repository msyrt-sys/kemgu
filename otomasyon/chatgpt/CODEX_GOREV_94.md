# CODEX GÖREVİ 94 — KEMGU ile gerçek programlar: dili kullanarak sınama

**1.0 ölçütü: H2 ve H8** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex94_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir program 60 dakikada bitmezse o anki hâlini çalışır bir alt kümeye indirip geç.

**DALGA TABANI:** `origin/entegre/86-90` (86–92 ve derleyicinin son onarımları içinde). Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `runtime/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`, `tools/altin/`, `tools/derleme/`,
`tools/tohum/`, `belgeler/dil/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `stdlib/`.
Derleyici ya da stdlib kusurunu DÜZELTME ve sessizce etrafından dolaşma: **C94-xxx** kaydı (en küçük örnek, beklenen, gelen, dil tanımındaki kural), sonra programda dolaş
ve dolaştığın yeri kayda bağla.

**KAPSAM:** `test/ornekler/programlar/**` (yeni), `tests/programlar/**` (yeni), `belgeler/kitap/**`, `tests/drivers/mk/94-*.mk`, `docs/drivers/codex94_*`,
`test/kapi_haritasi.d/**`, `tools/{kapi,belge}/**`, `otomasyon/chatgpt/**`, üretilen haritalar.

## Neden
Av turları küçük örneklerle yapıldı. Gerçek boyda bir programda özellikler birlikte ve doğal biçimde kullanılır; hem kalan kusurlar hem de dilin zorluk çıkardığı yerler
orada görünür. Dil 1.0'da donacak: rahatsız eden yeri şimdi bilmek gerekiyor.

## A. Programlar
1. Her biri 400–1500 satır, birkaç modüle bölünmüş, okunur ve Türkçe adlı. Dilin DOĞAL yazımı: generic, çeşit + `eşleş`, özellik, kapanış, `sonuç` ile hata taşıma,
   `tekkez` kaynak, `görev`/`kanal` gerçekten işe yaradığı yerde. "Derleyici sorun çıkarmasın" diye sade yazma.
   1) JSON ayrıştırıcı, biçimleyici ve sorgulayıcı  2) Markdown'dan HTML'ye çevirici  3) düzenli ifade motoru  4) metin tabanlı hesap tablosu (formül, bağımlılık sırası,
   döngü tanısı)  5) sıkıştırma aracı (LZ + Huffman, açma dâhil)  6) küçük bir betik dilinin yorumlayıcısı  7) dosyada kalıcı anahtar-değer deposu (günlüklü, yarım kayıttan
   toparlanan)  8) satranç: kural denetimi, perft, basit arama  9) çok görevli ışın izleyici (PPM)  10) satır farkı ve birleştirme aracı  11) 127.0.0.1'de HTTP dosya
   sunucusu ve istemcisi  12) zamanlayıcı benzetimi (öncelikli kuyruk, tohumlu rastgelelik, istatistik).
## B. Doğruluk
2. Her programın bağımsız kâhini var: Python karşılığı, yayımlanmış değer (perft sayıları, CommonMark örnekleri) ya da gidiş-dönüş özelliği. En az 200 tohumlu girdi.
3. Her program üç kipte: düz, `--tahliye`, `KEMGU_TAHLIYE_ESIK=0`; ayrıca ASan. Çıktılar aynı.
4. Uzun koşu: yorumlayıcı, depo ve sunucu `--tahliye` ile 10 dakika; tepe bellek sabit kalır (sayıyla).
## C. Dil günlüğü
5. `docs/drivers/codex94_dil.md`: yazarken takıldığın her yer. Ne yazmak istedin, ne yazmak zorunda kaldın, kaç kez. Üç sınıf: kusur (C94) · belgenin eksik anlattığı ·
   tasarım zorluğu. Sıklığa göre sıralı; en çok görülen on tanesi için dil tanımını bozmayan en küçük iyileştirme önerisi. Övgü ve genel görüş yazma.
6. Tanı kalitesi: karşılaştığın yanıltıcı ya da yetersiz her derleyici iletisi (girdi, gelen ileti, beklenen ileti).
## D. Başarım
7. Beş hesap ağırlıklı program için aynı algoritmanın C karşılığı (`-O2`); süre ve bellek oranı. 1,5 kattan yavaş olanda sıcak yeri `perf` ile bul, KEMGU tarafındaki nedeni yaz.
## E. Kapı ve kitap
8. `calistir_programlar`: hepsi derlenir ve kısa kâhin koşar, 3 dakikanın altında. Geçişli iki sabotaj: programda ve kâhinde birer hata → kırmızı.
9. Kitaba "Okunacak programlar" bölümü: her program için bir paragraf, hangi dersin karşılığı olduğu, nasıl çalıştırılacağı.
## F. Teslim
10. `docs/drivers/codex94_ilerleme.md`, `docs/drivers/codex94_bulgular.md`; draft PR.

## Ek havuz (yalnız 1–9 bittiyse)
1. Programların 4'ü `kullan` ile birbirinin modülünü kullansın. 2. Üç program daha: takvim, metin tabanlı oyun, assembler + sanal makine.
