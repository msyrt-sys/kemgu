# CODEX GÖREVİ 58 — Masaüstü hedefi 21. adım: Spark→G6 ağdan açılış ve uzaktan test döngüsü (QEMU), güvenli çerçeve tamponu ve `güvensiz` envanteri

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. HP EliteDesk 800 G6
Mini geldi; DGX Spark'ın boş kablolu portuna DOĞRUDAN kabloyla bağlanacak (izole iki makinelik ağ, Spark 10.57.0.1, G6 AMT
10.57.0.2). Amaç: Spark'ta imaj üret → G6'yı AMT ile yeniden başlat → G6 imajı Spark'tan AĞDAN açar → seri günlük AMT SOL ile
Spark'a gelir. Bu dalga döngünün YAZILIM tarafını QEMU'da kurar. Ayrıca okuyucu tarayıcı serisinin güvenlik ön şartı (T0):
kullanıcı uygulamaları piksel yazmak için `güvensiz` ham işaretçi kullanıyor (ölçüldü: test/kullanici 74 dosyanın 27'si;
goster.kem 8, masaustu.kem 93 blok) — tarayıcıda koordinatlar düşman sayfadan gelir, `güvensiz` içinde hesap hatası gerçek
bellek bozulması olur.

**SINIRLAR (KESİN):** Spark'ın gerçek ağ arayüzlerine, NetworkManager'a, dnsmasq/tftp/http hizmetlerine, sudo'ya, AMT
parolasına DOKUNMA. Gerçek ağda tarama YOK. Spark tarafı yapılandırma yalnız DEPODA şablon + belge olarak (uygulanmaz);
uygulamak kullanıcının işi. Tüm ağdan açılış sınaması QEMU kullanıcı ağı / yerel soketlerle. Derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c`) KAPSAM DIŞI.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-55 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex56_bulgular.md`'ye **C56-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex56_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-55 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex56_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga56`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Ağdan açılış (QEMU) — ÖNCE BU
1. KEMGU EFI yükleyicisinin çekirdeği/sistem imajını ESP yerine UEFI ağ protokolleriyle (PXE Base Code/TFTP ya da UEFI HTTP
   Boot) alabilmesi. Mevcut USB yolu DEĞİŞMEDEN kalır; ağ yolu ayrı açılış girdisi. İmaj bütünlüğü: Dalga 51 imzalı
   güncelleme anahtarıyla imza denetimi — imzasız/bozuk imaj AÇILMAZ, açık tanı (ağdan gelen kod güvenilmez girdidir).
2. QEMU kâhini: OVMF + `-netdev user,tftp=...,bootfile=...` (ya da yerel HTTP) ile ağdan açılış; kabuğa ulaşma, imza bozuk
   imajda red, sunucu yokken zaman aşımı ve USB'ye geri dönüş. İki derleyici.
3. Spark tarafı ŞABLONLARI (uygulanmaz): `belgeler/G6_Ag_Acilis.md` — yalnız `enP7s7`e bağlı dnsmasq (DHCP+TFTP) yapılandırma
   örneği, HTTP sunum dizini, güvenlik notları (yalnız doğrudan kablo, ev ağına AMT açma, parola dosyası izinleri).

## B. Uzaktan test döngüsü araçları
4. `tools/g6/` altında: AMT WS-Man güç denetimi istemcisi (açık/kapalı/yeniden başlat; parola DOSYA YOLUNDAN okunur, komut
   satırına/günlüğe yazılmaz), `amtterm` ile SOL günlüğünü zaman damgalı dosyaya alan sarmalayıcı, "imaj üret → yayımla →
   yeniden başlat → SOL'da `KEMGU ACILIS` ve kabuk istemi bekle → donanım raporunu al" betiği. Gerçek AMT YOK: sahte bir
   WS-Man/SOL sunucusuna (yerel soket) karşı birim kâhini; sahte sunucu, gerçek AMT yanıt biçimlerini belgeden örnekler.
5. KEMGU tarafı: açılış sonunda `donanim rapor` çıktısının seri konsola makine-okunur blok olarak da basılması
   (`rapor_oku.py` SOL günlüğünden de okuyabilsin).

## C. Güvenli çerçeve tamponu (tarayıcı T0)
6. Sınır denetimli çerçeve arayüzü: piksel, dikdörtgen doldurma, görüntü kopyalama/kırpma, metin glifi; `güvensiz` TEK küçük
   modülde (adres hesabı orada ve denetimli). Taşma/negatif koordinat/aşırı boyut → kırpma (panik değil), NEGATİF kâhinler.
7. `goster.kem` ve `masaustu.kem` (93 blok) bu arayüze taşınır; çıktı piksel piksel aynı (mevcut ekran görüntüsü kâhinleri
   + yeni reftest). Diğer uygulamalarda fırsat buldukça.
8. `güvensiz` ENVANTER KAPISI: kullanıcı uygulamalarında `güvensiz` blok sayısı dosya başına taban dosyasına kaydedilir;
   ARTIŞ kırmızı (azalış tabanı günceller). Önce/sonra tablo.

## D. Teslim
9. Dalga 57'den kalan açık bulgular + sabit nokta için bir sonraki ölçülü engel (yapılabiliyorsa birini kaldır).
10. Yük taraması: değişen kapı aileleri.
11. `belgeler/G6_Ag_Acilis.md` ve `belgeler/G6_Mini_Ilk_Acilis.md` güncel; kullanıcının yapacağı adımlar numaralı, sudo
    gerektirenler açıkça işaretli.
12. İki ardışık yeşil tam takım; `codex58_ilerleme.md`, `codex58_bulgular.md`; draft PR.

## Ek havuz
1. Ağdan açılışta imaj indirme süresi ve önbellek (aynı imaj ikinci kez indirilmez — özet ile).
2. SOL günlüğünden açılış aşama sürelerini çıkaran rapor.
3. Kalan `güvensiz` kullanıcı uygulamalarının çerçeve arayüzüne taşınması.
