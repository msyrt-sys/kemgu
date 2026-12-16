# CODEX GÖREVİ 51 — Masaüstü hedefi 14. adım: ağdan güncelleme, boşta güç tüketimi, çok çekirdekli masaüstü

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef bir x86_64
UEFI mini PC'de (Lenovo ThinkCentre M900 Tiny, 4 çekirdekli i5-6500T) günlük kullanılabilir masaüstü. Dalga 50 TCP
kapanış kusurlarını (FIN sonrası pencere ilanı, TIME_WAIT RST) kapattı, ağ ayarlarını, yerel kullanıcıları ve I219-LM
hazırlığını kurdu. Bu dalga: (1) fiziksel makinede her yeni sürümü USB yeniden yazmadan denemeyi sağlayan ağdan
güncelleme ve geri dönüşlü çekirdek seçimi, (2) boşta güç tüketimi (mini PC sürekli açık kalacak), (3) var olan x86
SMP desteğinin masaüstünde gerçekten kullanılması. **Önce var olanı ölç:** `runtime/mimari/x86_64/kem_apic_hw.kem`'de
AP başlatma (INIT-SIPI) ve kabukta `smp_*` parçaları zaten var; bir bölüme başlamadan önce mevcut kodu bul, ne yaptığını
ölç, üstüne kur — yeniden yazma.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-50 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex51_bulgular.md`'ye **C51-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex51_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-50 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex51_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga51_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga51`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Ağdan güncelleme ve geri dönüşlü çekirdek — ÖNCE BU
1. **Çift çekirdek yuvası:** ESP'de `/EFI/KEMGU/` altında etkin ve yedek çekirdek (A/B). UEFI yükleyici `AYAR.TXT`'deki
   seçime göre açar; yeni yuva "deneme" olarak işaretlenir, masaüstüne ulaşan açılış onu "iyi" yapar, art arda iki
   başarısız açılış (Dalga 48'in aşama günlüğüyle) otomatik olarak eski yuvaya döner. QEMU'da: bozuk çekirdekle geri
   dönüş, iyi çekirdekle kalıcılaşma, iki derleyici.
2. **Güncelleme paketi ve bütünlük:** paket = çekirdek ELF + kullanıcı ELF'leri + sürüm + SHA-256 özet listesi; yükleyici
   indirilen her dosyanın özetini doğrular, uyuşmazlıkta hiçbir şeyi değiştirmez. Konakta paketi üreten araç
   (`tools/guncelleme/paketle.py`). (İmza doğrulaması isteğe bağlı: depoda `drivers/kripto/rsa_dogrula.kem` var — yerel
   test anahtarıyla, anahtar yalnız `build/` altında üretilir; anahtar dosyasını commit'leme.)
3. **Ağdan indirme:** masaüstünde "Güncelle" (Ayarlar) ve kabukta `guncelle <url>`; HTTP istemcisiyle indir, doğrula,
   deneme yuvasına yaz, yeniden başlatma öner. Yalnız 127.0.0.1 yerel test sunucusuna karşı test edilir. İndirme yarıda
   kesilirse (bağlantı kopması, dolu disk) etkin yuva bozulmaz.
4. Kılavuz: geliştirme makinesinde paket üretip `python3 -m http.server` ile yerel ağda sunma ve M900'de güncelleme.

## B. Boşta güç tüketimi
5. Boştaki masaüstünde konuk CPU'larının HLT'de beklediğini ölç: QEMU süreçlerinin konak CPU kullanımı (boşta masaüstü,
   60 sn) iki derleyicide yazılır. Yoklama döngüsü (PS/2, ağ, USB) yüzünden boşta dönen çekirdek varsa kesmeye ya da
   zamanlayıcıyla seyrek yoklamaya çevir; Dalga 48'in "PS/2 yoklaması TCP'yi aç bırakıyordu" bulgusunu bozmadan.
   Kabul: boşta masaüstünde konak CPU kullanımı ölçülür ve öncesine göre düşüş raporlanır; girdi gecikmesi gerilemez
   (Dalga 43'ün girdi gecikmesi ölçümüyle).
6. Boşta zamanlayıcı tiklerini seyreltme (tik yokken uyuma / tickless'e yakın): sonraki zamanlayıcı olayına kadar
   uyuma. Zaman doğruluğu (RTC/TSC) ve ses/ağ zamanlayıcıları gerilemez.
7. ACPI `_CST`/MWAIT ve P-state (ACPI `_PSS`) keşfi: tablolar okunur, donanım raporuna yazılır; QEMU'da yoksa zarif düşüş
   ve "yok" kaydı. MWAIT varsa boşta kullanımı ölçülür; yoksa HLT kalır.

## C. Çok çekirdekli masaüstü
8. Mevcut x86 SMP yolunu ölç: QEMU `-smp 4` ile kaç AP'nin çevrimiçi olduğu, işlerin nasıl dağıtıldığı. Süreçlerin
   (kullanıcı ELF'leri) uygun çekirdeklere dağıtılması; kilitlerin (çekirdek kuyrukları, bellek ayırıcı, dosya
   sistemi) çok çekirdekte doğruluğu — eşzamanlı yük altında stres testi, iki derleyici.
9. Görev yöneticisinde çekirdek başına kullanım; boşta çekirdeklerin HLT'de olduğu (B bölümüyle birlikte) ölçülür.
10. Paralel kazanç ölçümü: 4 çekirdekte paralelleşebilen bir iş (ör. büyük ZIP sıkıştırma ya da derleme benzeri iş)
    tek çekirdeğe göre süresiyle; masaüstü akıcılığı (kare süresi) arka plan işi varken ölçülür.

## D. Yük taraması kapanışı
11. Claude'un taraması (`/home/msyrt/ky49_tarama.log`, salt okunur) bittiyse sonuçlarını `docs/drivers/` altında özetle;
    Dalga 50'nin sınıf ayrımıyla (doğruluk / ilerleme / başarım) kalan her düşüşün kökü. Bitmediyse durumu yaz.

## E. Teslim
12. ARM64 paritesi: A/B çekirdek ve boşta WFI ARM64 QEMU'da da (uygulanabilen kısımlar).
13. Kılavuz: güncelleme, geri dönüş, güç ayarları, çok çekirdek.
14. Performans: açılış süresi (A/B seçimi), boşta konak CPU ve paralel kazanç tablosu.
15. Dalga 50'den kalan açık bulgular (`codex50_bulgular.md`) — kök bulunmamış olanlara bir tur daha.
16. M900 ilk açılış kontrol listesine güncelleme ve geri dönüş adımlarını ekle.
17. İki ardışık yeşil tam takım; `codex51_ilerleme.md`, `codex51_bulgular.md`; draft PR.

## Ek havuz
1. Güncelleme geçmişi penceresi (sürümler, tarih, sonuç).
2. Görev çubuğunda CPU kullanımı mini grafiği.
3. Güç düğmesi davranışı ayarı (kapat / uyku-ekran kapat / sor).
