# CODEX GÖREVİ 50 — Masaüstü hedefi 13. adım: yük taraması bulguları, ağ ayarları, kullanıcılar ve M900 ağ kartı

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef bir x86_64
UEFI mini PC'de (Lenovo ThinkCentre M900 Tiny) günlük kullanılabilir masaüstü. Dalga 49 güç kesintisi dayanıklılığını,
otomatik fsck'yi ve sistem uygulamalarını kurdu; yük tarama harness'ını (`tests/qemu/dalga48_yuk.py tara`) 171 kapıya
genişletti ama tam taramayı koşmadı. Claude taramayı ayrı bir çalışma ağacında kapı başına 3 turla koşturuyor; ilk
bulgular aşağıda (A bölümü). Bu dalga: (1) bu bulguların kökleri, (2) ağ ayarları, (3) yerel kullanıcılar ve dosya
izinleri, (4) M900'ün gerçek ağ kartı (I219-LM) için hazırlık. **Önce var olanı ölç:** her bölümde mevcut kodu bul,
ne yaptığını ölç, üstüne kur — yeniden yazma.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-49 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex50_bulgular.md`'ye **C50-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex50_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-49 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex50_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga50_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga50`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Yük taraması bulguları — ÖNCE BU
Claude'un taraması (CPU 18-19'a sabitli, 2 TCG yük konuğu, kapı başına 3 tur; kayıt `/home/msyrt/ky49_tarama.log`,
tur dizinleri `/home/msyrt/Desktop/ky49/build/dalga49/yuk/tara-*/` — salt okunur, bu dizinlere YAZMA). Tarama sürüyor;
dalga sırasında bu dosyaya yeni satırlar eklenebilir, A bölümünü bitirirken son durumu yeniden oku.
Kural: süre sınırını yükseltmek, yeniden deneme eklemek ya da kapıyı takımdan çıkarmak ÇÖZÜM DEĞİLDİR.
1. **`calistir_bm_x86_ag_arac` — 1/3 bağlantı sıfırlaması.** `agakim uret | nc -z 30000 10.0.2.2 <port> | agakim al`
   boru hattında `nc: aktarim -104` (ECONNRESET), ardından `HATA boru asamasi cikis 3`. Yavaşlık zaman aşımı üretirdi;
   sıfırlama ise konuk TCP'sinin ya da konak dinleyicisinin yük altında yanlış davrandığını gösteriyor. Yük harness'ıyla
   yeniden üret (en az 30 tur), paket kaydı al (QEMU `filter-dump`, build/ altına), kimin RST gönderdiğini bul, kökü
   düzelt. Dalga 47-48'in HTTP kapanış bulgusuyla (C47-003, PS/2 yoklama açlığı) ilişkisini ölç. Kabul: 0/50.
2. **ARM SMP kapıları (`calistir_arm_smp`, `_smp_kilit`, `_smp_paralel`, `_smp_asiri`) — 3/3 düşüyor.** Claude'un
   okuması: doğruluk tutuyor (kilit sayacı = yerel yazım, kayıp 0), ilerleme tutmuyor (8 vCPU + 2 yük konuğu 2 host
   CPU'sunda → kilit tutan vCPU'nun durdurulması; çekirdek 0 bitiriyor, diğerleri ~%35'te kalıyor). Bu ölçümü doğrula.
   Doğruysa yük taramasında SMP kapıları için ölçütü ayır: doğruluk (kayıp=0, sayaç eşitliği) her koşulda zorunlu;
   ilerleme süresi yalnız normal koşulda kapı, aşırı abonelikte ayrı sütun olarak raporlanır. Normal takımdaki süre
   sınırları DEĞİŞMEZ. Doğru değilse (gerçek bir kilit kusuru varsa) kökü düzelt.
3. **`calistir_bm_x86_acilis_suresi` — 3/3 eşik aşımı.** Performans kapısı; iki CPU'ya sıkıştırılmış yükte beklenen.
   Harness'ta kapı sınıfına "başarım" ekle; tarama bu sınıfı süre ölçümü olarak raporlar, geçti/kaldı olarak değil.
4. **`calistir_arm_fd`** taramada düştü ama neden Dalga 49'un ara durumundaki ABI tablo uyumsuzluğuydu
   (`surec_listesi` 2/3 argüman, sonradan düzeltildi). Güncel main'de yükte 10 tur koşarak geçtiğini doğrula.
5. Taramanın kalanından gelecek yeni düşüşler için aynı yöntem; her kök ayrı commit + bulgu kaydı.

## B. Ağ ayarları
6. Ayarlar penceresine Ağ sekmesi: arayüz listesi, DHCP / statik IP (adres, ağ maskesi, ağ geçidi, DNS), uygula ve
   `AYAR.TXT`'ye kalıcılık; geçersiz girişte zarif hata. QEMU user-net'te DHCP, ikinci bir koşuda statik yapılandırma
   (QEMU `-netdev user,net=...` ile uyumlu adres) doğrulanır.
7. DNS çözücü: önbellek (TTL'e uyan), birden çok sunucu, zaman aşımı; yerel 127.0.0.1 test DNS sunucusuyla doğrulanır.
8. Görev çubuğunda ağ durumu simgesi (bağlı/bağlantısız/IP yok) ve `ag durum` kabuk komutu.

## C. Yerel kullanıcılar ve dosya izinleri
9. Dalga 49'un oturum ekranını ölç; birden çok yerel kullanıcı (ekle/sil/parola değiştir), her kullanıcının
   `/ev/<ad>` dizini, oturum açan kullanıcının süreçlerinin kullanıcı kimliği.
10. Basit dosya izinleri: sahip + okuma/yazma bitleri (sahip / diğerleri); başka kullanıcının dosyasına yazma reddedilir,
    dosya yöneticisi ve kabuk hatayı okunur gösterir. Yönetici kullanıcı kavramı (tek bit). POZİTİF ve NEGATİF şekil.
11. Kullanıcı değiştirme (oturumu kapatmadan kilit ekranından başka kullanıcıya geçme) — süreçler kullanıcıya bağlı kalır.

## D. M900 ağ kartı (I219-LM) hazırlığı
12. I219-LM (PCH ile tümleşik, Q170: PCI 8086:15B7) e1000e ailesindendir ama 82574'ten farklıdır (PHY erişimi,
    ULP/K1 ayarları, NVM erişimi). Mevcut e1000e sürücüsünü ölç ve farkları `belgeler/`e tablo olarak yaz (kaynak: Intel
    yayımlanmış veri sayfaları ve açık kaynak sürücü belgeleri — yalnız depoda ya da yerelde bulunanlarla; dış ağ yok).
13. Sürücü bağlama tablosuna I219 kimliklerini "deneysel" olarak ekle: farklı olan yolları (PHY sıfırlama, ULP çıkışı)
    yaz; QEMU'da I219 aygıtı olmadığı için bunlar QEMU'da çalıştırılamaz — her yolun birim düzeyinde (yazmaç dizisi
    üreten saf işlev + Python kâhin) testi olsun ve kılavuza "ilk açılışta ağ çalışmazsa" bölümü eklensin.

## E. Teslim
14. ARM64 paritesi: ağ ayarları ve kullanıcılar ARM64 QEMU'da da (uygulanabilen kısımlar).
15. Kılavuz: ağ ayarları, kullanıcılar/izinler, yük taraması sonuçları ve sınıf ayrımı.
16. Performans: izin denetiminin dosya işlemlerine etkisi ölçülüp yazılır.
17. İki ardışık yeşil tam takım; `codex50_ilerleme.md`, `codex50_bulgular.md`; draft PR.

## Ek havuz
1. Ağ ayarlarında bağlantı testi düğmesi (yerel ağ geçidine ping).
2. Kullanıcı başına masaüstü teması ve klavye düzeni.
3. Dosya yöneticisinde izinleri gösteren sütun.
