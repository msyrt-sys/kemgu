# CODEX GÖREVİ 97 — Belgede yazan her şey gerçekten böyle mi?

**1.0 ölçütü: H8, H6 ve H5** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex97_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 60 dakikada bitmezse o anki sonucu yaz, sonrakine geç.

**DALGA TABANI:** `origin/entegre/86-90`. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `runtime/`, `stdlib/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`, `tools/altin/`, `tools/derleme/`, `tools/tohum/`,
`tests/birim96/`, `test/birim_korpus/`, `belgeler/dil/`, `belgeler/kitap/04-bellek.md`, `belgeler/kitap/16-programlar.md`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Derleyici kusurunu DÜZELTME: **C97-xxx** kaydı.

**KAPSAM:** `belgeler/**` (yukarıdakiler dışında), `README.md`, `test/ornekler/**` (yalnız ileti ve yardım metni ile küçük davranış düzeltmesi), `drivers/kabuk/**`, `test/kullanici/**`,
`tests/drivers/mk/97-*.mk`, `tests/belge97/**` (yeni), `tests/qemu/**`, `docs/drivers/codex97_*`, `test/kapi_haritasi.d/**`, `tools/{kapi,belge}/**`, `otomasyon/chatgpt/**`, üretilen haritalar.
Dalga 93 `yardim` metninin imaja göre süzülmesini ve masaüstü kaydırmasını değiştiriyor: o kodu DEĞİŞTİRME.

Dalga 85 belgeleri ve kapılarını kurdu (`tests/drivers/mk/85-belge.mk`). Önce onu oku; burada onun ölçmediğini bul ve ölç.

## A. Kullanıcı kılavuzu (`belgeler/KEMGU_OS_Kullanici_Kilavuzu.md`)
1. İddia envanteri: kılavuzdaki her komut, tuş, menü adı, ileti, dosya yolu ve davranış cümlesi bir satır; yanında onu ölçen kapı ya da "ölçülmüyor".
2. Ölçülmeyen her iddiayı QEMU'da (metin kabuğu ve masaüstü, x86_64; destekleniyorsa ARM64) dene. Ayrışan belgeyi düzelt; belgenin doğru, programın yanlış olduğu yerde programı düzelt.
3. Kabuktaki her komut kılavuzda var mı, kılavuzdaki her komut kabukta var mı: iki yönlü kapı. Seçenekler için de aynısı.
4. Yeni kullanıcı gözüyle yedi görev: ilk açılış, dosya oluşturup düzenleme ve saklama, pencere düzenleme, ağ ayarı ve sayfa okuma, program yazıp derleyip çalıştırma,
   sorun olunca kayıt alma, kapatma. Her görev yalnız kılavuzda yazan adımlarla betikli koşulur. Takılınan her adım kılavuzun eksiğidir.
## B. Program yazma ve sistem belgeleri
5. `KEMGU_OS_Program_Yazma.md`, `KEMGU_OS_Syscall_ABI.md`, `KEMGU_OS_Ag.md`, `KEMGU_OS_Klavye_Duzeni.md`, `KEMGU_OS_USB_Olaylari.md`: aynı iddia envanteri ve deneme. ABI tablosunun her satırı
   (numara, ad, girdiler, dönüş, hata) çekirdek kaynağından üretilen tabloyla karşılaştırılır.
6. `belgeler/stdlib` ve kitabın 1–15. dersleri: örneklerin yanındaki düz yazı iddiaları (çıktı, tanı kodu, "derlenmez", "panikler") ölçülür.
## C. Kurulum ve sürüm
7. `KEMGU_Kurulum.md`, `KURULUM.md`, `BASLAMAK.md`, `README.md`: yinelenen ve çelişen yerleri tek kaynağa indir. Temiz bir klasörde yalnız yazan komutlarla kurulum ve "ilk program" koşulur.
8. `Surum_Notlari_1.0.md`: her madde bir kapıya ya da PR'a bağlanır; kanıtsız madde çıkarılır. Bilinen sınırlar bölümü `docs/drivers/*_bulgular.md` ve `belgeler/dil` açık kayıtlarından
   derlenir (yalnız kullanıcıyı etkileyenler).
## D. İletiler
9. Kabuk, masaüstü ve kullanıcı programlarındaki bütün hata iletileri: envanter; "ne oldu, ne yapmalı" demeyen en kötü 60 iletiyi düzelt. Türkçe harfler tam, terimler kılavuzla aynı.
## E. Teslim
10. Kapılar geçişli sabotajla sınanır (belgeden bir komut sil, bir iletiyi değiştir, bir ABI numarasını kaydır → kırmızı). Çalışma süresi 3 dakikanın altında olanlar `test_tumu`ya bağlanır.
11. `docs/drivers/codex97_ilerleme.md`, `docs/drivers/codex97_bulgular.md`; draft PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. Kılavuza masaüstünün altı uygulaması için betikle üretilen, depoda küçük tutulan ekran görüntüleri; kapı görüntünün güncelliğini denetler. 2. `belgeler/arsiv` dışındaki her belgenin son
   doğrulama durumu: güncel / tarihî / silinmeli önerisi (silme).
