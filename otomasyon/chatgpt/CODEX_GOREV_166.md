# CODEX GÖREVİ 166 — Aynı işin her yolu aynı sonucu versin: masaüstünde yol tutarlılığı

**1.0 ölçütü: H6** (H6.2 pencere yönetimi, H6.4 uygulama çizimleri).

**Neden:** Dalga 164'te dosyayı sürükleyip bırakınca açılan düzenleyicinin satır numaralarını kaybettiği görüldü (C164-002, düzeltildi). Menüden açınca sorun yoktu. Yani aynı işin bir yolu, ötekinin kurduğu durumun bir parçasını unutuyor. Bu sınıfı bilerek tara ve bulduklarını düzelt.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Çekirdek ve sürücülerde değişiklik yok; kusur oradaysa bulgu yaz. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga166` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU, tam, geniş ve dayanıklılık takımı yok.
**KAPSAM:** `test/kullanici/**`, `examples/**`, `tests/qemu/**`, `tests/yol166/**`, `tests/drivers/mk/166-*.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `tools/kosucu/bellek.tsv`, `docs/drivers/codex166*`, `belgeler/kullanici/**`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/166-*.tsv`, üretilen haritalar.

1. Envanter: masaüstündeki her iş için ona götüren yollar (menü, kısayol tuşu, araç çubuğu, çift tıklama, sürükle bırak, komut satırı, başlangıç ayarı, son dosyalar, oturum geri yükleme, yeni pencere). İşler: belge açma, kaydetme, farklı kaydetme, kapatma ve onay, pencere açma, taşıma, büyütme, döşeme, sekme, kopyala yapıştır, arama, silme ve geri alma, yeniden adlandırma, ayar değiştirme, oturumu kaydetme. Tablo: iş, yol, kaynakta hangi işlev, kurulan durum alanları.
2. Aynı işin iki yolunun kurduğu durumu karşılaştır; farklı alanları listele ve her fark için hüküm ver: bilinçli mi, kusur mu? Bilinçliyse kanıtı (kayıt ya da kılavuz cümlesi) göster.
3. Kusurları düzelt. Tercih: iki yol ortak bir işlevden geçsin, unutulan alanı ikinci yere kopyalama. Masaüstü davranışını kullanıcı kılavuzunun söylediğinden farklı yapma; kılavuz susuyorsa en az şaşırtanı seç ve kılavuza bir cümle ekle.
4. Her düzeltme için önce kırmızı olan sınama: iki yolla aynı işi yap, ekranı ve kaydedilen dosyayı karşılaştır. Ekran beklentisi `gorunum139` modelinden hesaplanır, kareden kopyalanmaz.
5. Bağımsız kısım QEMU'suz, konakta: durum makinesini çalıştırıp iki yolun durum alanlarını karşılaştıran hızlı kapı `calistir_yol166` (60 saniyeden az, `test_tumu`na bağlı); yeni bir yol eklenip ortak işlevden geçmezse kırmızı.
6. Başarısız yol: disk dolu, dosya yok, belge çok büyük, kaydedilmemiş değişiklik var. Her yolda aynı ileti ve hiçbirinde veri kaybı yok.
7. Bozma: unutulan alan, yanlış ileti, onaysız kapanış, eksik yol beklenen iletiyle kırmızı.
8. Yeni belge sayfası eklersen envanter satırını (`docs/drivers/codex166_belgeler.tsv`) da ekle; `belgeler/README.md` listesine yalnız `belgeler/` altındaki sayfalar girer. `codex166_ilerleme.md`, `docs/drivers/codex166_bulgular.md` (C166-xxx). `calistir_yol166 calistir_yerlesim164 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 lint` yeşil (`git fetch` yapma).
