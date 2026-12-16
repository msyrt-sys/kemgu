# CODEX GÖREVİ 49 — Masaüstü hedefi 12. adım: tüm QEMU kapılarında yük taraması, dosya sistemi dayanıklılığı, sistem uygulamaları

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef bir x86_64
UEFI mini PC'de (Lenovo ThinkCentre M900 Tiny) günlük kullanılabilir masaüstü. Dalga 48 aralıklı kapıların köklerini
(HTTP kapanışı, AC97/HDA kayıt, ARM SMP, kabuk eğimi), açılış dayanıklılığını, web görüntüleyiciyi ve düzenleyiciyi kurdu
ve `tests/qemu/dalga48_yuk.py` yük harness'ını yazdı. Bu dalga: (1) o harness'ı TÜM QEMU kapılarına uygulayıp gizli
aralıklı hataları takımı kırmadan önce bulmak, (2) dosya sistemlerinin güç kesintisine dayanıklılığı, (3) günlük
kullanımda eksik kalan sistem uygulamaları. **Önce var olanı ölç:** kabukta `fsck_*`, oturum (`oturum_*`) ve benzeri
parçalar zaten var; bir bölüme başlamadan önce mevcut kodu bul, ne yaptığını ölç, üstüne kur — yeniden yazma.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-48 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex49_bulgular.md`'ye **C49-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex49_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-48 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex49_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga49_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga49`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Tüm QEMU kapılarında yük taraması — ÖNCE BU
Kural: süre sınırını yükseltmek, yeniden deneme eklemek ya da kapıyı takımdan çıkarmak ÇÖZÜM DEĞİLDİR.
1. `tests/qemu/dalga48_yuk.py`'yi genelleştir: hedef listesi elle yazılmak yerine `tools/kapi/` haritalarından QEMU
   kullanan tüm kapılar (x86 + ARM64) okunur. Her kapı iki host CPU'suna sabitlenmiş sürekli yük altında en az 10 kez
   koşulur; sonuç tablosu (kapı, deneme, hata, en yavaş süre, süre sınırına oran) `docs/drivers/dalga49_olcumler/`'e CSV.
2. Süre sınırının %70'ini aşan ya da en az bir kez düşen her kapı için kök: konuk mu (ilerleme durması, kayıp kesme,
   yoklama döngüsünde açlık — Dalga 48'in PS/2 yoklaması bulgusu gibi) yoksa harness mı (konak tarafı zaman ölçümü,
   QEMU arka ucu). Her kök ayrı commit + bulgular kaydı.
3. Taramayı tekrar edilebilir bir hedef yap (`make -f tests/drivers/Makefile.drivers yuk-taramasi`), tam takıma
   BAĞLAMA (uzun sürer); kılavuza nasıl/ne zaman koşulacağını yaz.

## B. Dosya sistemi dayanıklılığı
4. Güç kesintisi benzetimi: FAT (ESP) ve KEMGU/ext2 yazma yollarında yazmanın ortasında QMP `quit` (rastgele ama
   tohumlu noktalarda, en az 50 nokta). Her kesintiden sonra konakta imaj okunur: dosya sistemi tutarlı mı, hangi
   dosyalar eski/yeni/yarım. Sonuç tablosu ve bulunan her tutarsızlığın kökü.
5. Yazma sırası: bulunan tutarsızlıkları kapatacak en küçük sözleşme (veri önce, meta veri sonra; FAT'ta iki FAT
   kopyasının sırası; dizin girdisinin en son güncellenmesi). Sözleşme `belgeler/`e; 4. bölüm tekrar koşulur.
6. Kirli kapanış sonrası açılış: Dalga 47'nin kirli kapanış kaydı görülürse mevcut `fsck_*` yolu açılışta otomatik
   koşar, onarılabileni onarır, onarılamayanı salt-okunur bağlama ile bildirir; masaüstünde bildirim.

## C. Sistem uygulamaları
7. Görev yöneticisi: çalışan süreçler (pid, ad, bellek bölgesi/blok sayısı, CPU payı), süreç sonlandırma (onaylı),
   çekirdek ve masaüstü bellek özetleri. Sonlandırılan sürecin kaynakları gerçekten geri veriliyor mu — ölç.
8. Çöp kutusu: dosya yöneticisinde silme çöpe taşır (`/ev/.cop/` + özgün yol kaydı), geri yükleme, çöpü boşaltma
   (onaylı, kalıcı silme); dolu diskte davranış.
9. Arşiv yöneticisi: mevcut `drivers/fs/zip.kem` üstüne pencere — zip içeriğini listeleme, seçili dosyaları çıkarma,
   bozuk arşivde zarif hata; tar (sıkıştırmasız) okuma. Konakta Python `zipfile`/`tarfile` ile üretilen arşivlerle
   bayt düzeyinde doğrulanır.
10. Dosya arama: dosya yöneticisinde ad ve içerik araması (Türkçe büyük/küçük harf kurallarıyla), büyük dizinde
    süre ölçümü.

## D. Ayarlar ve oturum
11. Birleşik Ayarlar penceresi: ekran (ölçek, tema), klavye düzeni, saat dilimi/NTP, ağ günlüğü, sürücü kara listesi,
    ekran koruyucu süresi — hepsi tek yerde, `AYAR.TXT` ile tutarlı; geçersiz değer girişinde zarif hata.
12. Oturum: mevcut `oturum_*` yolunu ölç; masaüstü için yerel kullanıcı oturum ekranı (ad + parola; parola konukta
    tuzlu özetle saklanır, düz metin asla diske yazılmaz), kilit ekranı (Super+L), yanlış parolada gecikme.

## E. Teslim
13. ARM64 paritesi: güç kesintisi benzetimi ve otomatik fsck ARM64 QEMU'da da (uygulanabilen kısımlar).
14. Kılavuz: yük taraması, çöp kutusu, arşiv, görev yöneticisi, ayarlar, oturum/kilit.
15. Performans: açılışa otomatik fsck'nin etkisi (temiz kapanışta ≤ %1, kirli kapanışta ölçülüp yazılır).
16. Dalga 48'den kalan açık bulgular (`codex48_bulgular.md`) — kök bulunmamış olanlara bir tur daha.
17. İki ardışık yeşil tam takım; `codex49_ilerleme.md`, `codex49_bulgular.md`; draft PR.

## Ek havuz
1. Görev yöneticisinde bellek eğimi grafiği (son 10 dakika).
2. Çöp kutusunda 30 günden eski öğeleri otomatik boşaltma (RTC'ye göre).
3. Arşiv yöneticisinde zip oluşturma (deflate yoksa yalnız "store").
