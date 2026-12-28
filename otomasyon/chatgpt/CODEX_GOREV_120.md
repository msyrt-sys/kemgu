# CODEX GÖREVİ 120 — G6 masaüstü kabul kapısı fiziksel koşuya hazır olsun, geniş taramanın kalan yarısı ayıklansın, belgeler bugünü anlatsın

**1.0 ölçütü: H6 (masaüstü, G6), H5 (günlük kullanım), H1 (kapılar), H8 (belgeler)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex120_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga120` dalının ilk commit'i (`codex/dalga116`: entegre/113 + dalga 116). Teslimden önce `git merge entegre/113` ve `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. **G6'ya, AMT'ye, PXE sunucusuna, 10.57.0.0/24'e BAĞLANMA:** fiziksel koşuyu Claude yapar, sen yalnız QEMU'da provasını hazırlarsın.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ; birkaç saat boyunca Claude tam takım koşacak:** `MemAvailable` 10 GB altındaysa QEMU ya da derleme BAŞLATMA, bekle. En çok 1 QEMU, `make` en çok -j2. Tam takım KOŞMA. Önce A ve C'nin okuma/yazma ağırlıklı kısımlarını yap.
**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C120-xxx** kaydı olur.
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `test/kullanici/**`, `test/ornekler/kem_os*`, `drivers/**`, `runtime/` içinde KEMGU-OS çekirdek ve mimari dosyaları (yasaklar dışında), `tools/kosucu/**`, `tools/kapi/**`, `test/kapi_haritasi.d/120-*.tsv`, `tests/drivers/mk/120-*.mk`, `docs/drivers/codex120_*`, `belgeler/kitap/**`, `belgeler/KEMGU_OS_*`, `belgeler/Surum_Notlari_1.0.md`, `belgeler/KEMGU_1.0_Hedefi.md` (YALNIZ "Bugün" satırları ve durum tablosu; ölçüt metni değişmez), `otomasyon/chatgpt/**`, üretilen haritalar.

## A. G6 masaüstü kabulü (H6)
Ölçüt: masaüstü gerçek ekranda açılır; `MASAUSTU HAZIR <G>x<Y>` ve çizilen bölgelerin karmaları seri konsola yazılır; kapı onları aynı kurallarla üretilen beklenen değerlerle karşılaştırır. Bugün G6 kapısı yalnız metin kabuğunu ölçüyor.
1. Envanter: masaüstünün seri iletileri, var olan karma üretimi, `tools/kosucu/` içindeki G6 kabul betikleri. Eksiği yaz.
2. Kabul imajı kipi: açılışta masaüstüne geçer, betikli girdiyi (klavye ve fare olayları **çekirdek içi girdi kuyruğuna**, fiziksel USB gerektirmeden) uygular; altı uygulamayı açar, asıl işini yapar, kapatır; pencere aç/kapat/taşı/döşe/odak. Her adımda bölge karmasını ve adım adını tek satır seri çıktıya yazar. Bu kip ürün imajında kapalıdır, yalnız kabul imajında derlenir. İç diske ve USB belleğe yazma YOK: yazma yalnız RAM diskine; yazan aygıt çağrısı sıfır olduğunu sayaçla göster.
3. Beklenen karmalar üründen değil betiğin kendi çiziminden gelsin ve **çözünürlükten bağımsız** üretilebilsin (G6 ekranının çözünürlüğü önceden bilinmiyor: 1920x1080, 2560x1440, 1024x768 ve 800x600'de sına; satır adımı genişlikten büyük ve BGR/RGB iki biçim). Kâhin: seri günlük dosyasını okuyan tek komut (`tools/kosucu/masa120.py günlük.txt`), QEMU ve gerçek makine günlüğünü aynı biçimde değerlendirir.
4. Seri çıktı gerçek makinede satır kaybedebilir ve yavaştır (115200): her satır sıra numarası ve sağlama taşısın; kâhin kayıp satırı "ölçülmedi", yanlış karmayı "kırmızı" saysın, ikisini karıştırmasın.
5. PXE + RAM diskiyle OVMF q35'te baştan sona prova (e1000e, xhci, tek ve 6 çekirdek). Kalıcı kapı `calistir_masa_kabul120`, 4 dakika altında; karmayı, pencere sırasını ve Türkçe harfi bozan üç sabotajla kırmızı. Sekiz saatlik kip aynı betiğin döngüsü olsun (bellek sayaçlarıyla), burada yalnız 10 dakika koştur.
6. Claude'un G6'da koşacağı adımları tek sayfada yaz: `docs/drivers/codex120_g6_kosu.md` (imajı kuran komut, beklenen süre, kâhin komutu, hangi satır ne demek).
## B. Geniş taramanın kalanı (H1)
7. `/home/msyrt/Desktop/kc114/build/g116/sonuc.tsv` (servis `kemgu-genis116`, senin değil; yalnız OKU) dalga 116'nın 213 satırından sonra büyümeyi sürdürüyor. Yeni kırmızıları dalga 116'nın sınıflarıyla ayıkla: ürün kusuru kapsamındaysa onar, bayat beklentiyse gerekçesiyle düzelt, ortamsa kâhini sağlamlaştır. `docs/drivers/codex120_genis.tsv` 318 satırın tamamı.
8. Dalga 116'nın `codex116_yinelenen.md` önerilerinden kanıtlı olanları uygula: aynı iddiayı iki kez koşan hedefler bir kez koşsun. Hiçbir iddia kaybolmasın; önce/sonra iddia listesi ve kazanılan süre.
## C. Belgeler bugünü anlatsın (H8)
9. `belgeler/Surum_Notlari_1.0.md`: "Bilinen sınırlar" içindeki her satırı bugünkü ürünle yeniden sına; artık doğru olmayanı kaldır (örneğin C110-001 D-1242 ile onarıldı), eksik olanı ekle. `belgeler/KEMGU_1.0_Hedefi.md`: H2, H5, H6, H7, H8 "Bugün" satırları ve durum tablosu eski; ölçülebilir kanıtla (kapı adı) güncelle, abartma.
10. Kullanıcı kılavuzunu hiç bilmeyen biri gibi baştan izle: kurulum, ilk açılış, dosya, ağ, masaüstü, kapatma. Takıldığın her adımı düzelt. Her komut örneği bir kapıda gerçekten koşuyor mu, listele.
## D. Teslim
11. Dokunduğun her kapı artı `calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi lint` yeşil; `tools/kosucu/bellek.tsv` güncel. `docs/drivers/codex120_ilerleme.md`, `docs/drivers/codex120_bulgular.md` (en üstte üç cümle); taslak PR.
