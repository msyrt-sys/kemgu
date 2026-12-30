# Dalga 223 ilerlemesi

Taban `h0/k118-onar` = `644a6c0e1`, görev `24457c38c`. Yerel dal `codex/dalga223`. Tek QEMU, en çok iki make işi. Tüm bölümlerde seçimi önce `python3 tools/kapi/kapi_secici.py --taban h0/k118-onar` ile kontrol ettim. Tam takımı seçtiğinde son paralel koşum kuralı gereği yürütmedim.

1. 09.29 · ARM64 ve x86_64, gerçek masaüstü, iki PSF denetimi, QMP heap ve boş çerçeve. ARM ana kapısı geçti. İlk ARM ölçümünde ortak olay işlevi çağrılmadı, iz sonu denetimi kırmızı oldu. Gerçek EL0 hizmet girişini kullanınca iki ölçüm de geçti. Seçici eşlenmemiş ölçüm dosyalarına tam takım istedi.

2. 09.31 · SuperSpeed devir adımı 37,142 → 7,038 ms, bekleme 2.016.864 → 380 komut. USB 2.0 ve karışık yapı geri dönüşü korundu. Port deneyi ve üç mevcut xHCI testi geçti. İlk geçici bozmada gc_bos ithali eksikti, onu saymadım. Derlenen üç bozma (karışık hat, PLS, PED maskesi) sırasıyla çıkış 4, 8, 7 ile kırmızı. Seçim tam takım. Köprü başlatıldı.

3. 09.34 · Yerel, bağımsız ESP oturumunda ilk olay isteğinden önce ag_kur ve ks_ses_kesfet çağrısı yok. PSF ve sonrasında QMP üzerinden e1000 + HDA bağlanması geçti. Eski sırayı bekleyen kâhin değişiklikte kırmızıydı. Tanı, yapılandırılmış kurulum ve betik bağımlılıkları eşzamanlı kalıyor. Seçici tam takım. Köprü kart + 323 geçti.

4. 09.39 · Küçük profil iki mimaride PSF ve ilk olaydan geçti. -Os çekirdek denemesi komutları artırdı, elendi. -O2 ve bölüm ayıklama ile x86_64 çekirdek 2.916.632 bayt. ARM çekirdek 2.092.912. EFI menüsünü ayırma x64 34.304 → 31.744, ARM EFI derlemesi 18.432 bayt. HDA tanı kapısı da geçti. Seçici tam takım.

5. 09.41 · --kayit ile iki gerçek konukta birer süre satırı, --ayrinti ve --simgeler geçti. Seçeneksiz biçimleyici sessiz. Taban x86_64 çekirdeğini yeni denetimle açınca ag_kur, ag_pci_kur, ks_ses_kesfet ve hda_kesfet erken görüldü ve ölçüm reddedildi. Seçici tam takım.

6. 09.41 · calistir_acilis223, hazır ARM ürünleriyle 9,502 saniyede geçti. 11 sınır aşımı ve iki kesik iz reddedildi. İlk kayıt denetiminde EFI satırı çift desen çıktı. Mevcut eşlemeyi koruyarak ek deseni dar bir jokerle düzelttim. Yeniden seçim tam takım.

Ek havuz 2a · x86_64 ELF planında 46.151.965 → 3.236.922 etkin komut. Ardından BOT okumasının hedef dizisinde kapasite ayrılınca kxs_hazirla 42.551.443 → 12.601.379. İki gerçek açılış, dört depo testi geçti.

Ek havuz 2b · ARM64 uzak FAT konumlarında her 64 kümede doğrulanmış imleç konumu alındı. av_elf_baslat 68.140.354 → 18.621.862 komut. calistir_kem_os_arm, calistir_hiz174 ve iki masaüstü geçti. Seçici tam takım.

Ek havuz 3 · FAT sektör sınırına hizalı ara plan 15.611.392 komut. USB 64 KiB paketle etkin plan 3.111.518, aktarım 8.409.864. Plan tek başına iyileşmedi, toplam maliyet düştü. Heap 32.832 bayt arttı. Parçalı, döngülü, kısa zincir deneyleri geçti. İlk ara planı dönen bozma çıkış 4 ile kırmızı. ARM ana kapısı ve iki QEMU masaüstü yeşil.

Kapanış · Tabanı son sayaçla yeniden açtım. Bekleme dışı komutlar ARM64 95.523.090 → 43.220.999, x86_64 140.044.652 → 60.315.469. Son küçük profil iki konukta geçti. Süre kaydını zorla açan ve zorla kapatan iki geçici bozma ayrı ayrı reddedildi.

- calistir_acilis223, calistir_kem_os_arm, calistir_acilis_karar, calistir_x86_bozuk_dosya yeşil. Sonuncuda 14 sağlam örnek, 56 ret ve sıfır kaynak farkı.
- calistir_surum143 yeşil. ARM64 ve x86_64 paketlerinden birer açılış, paket143 komutu ve kapanış doğrulandı. Kurtarma ve editör geçti.
- calistir_chatgpt_kopru son USB değişikliğinden sonra yeniden yeşil, kart ve 323 test.
- İlk harita turu calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam ve calistir_tarif_tasinabilir yeşil. Geniş koşum kaydı olmadığından yerleşim doğrulanamadı uyarısı var. calistir_sabotaj158 ile calistir_uretilenler beklenen iki bayat türevi bildirdi.
- Belge envanteri kök ve belgeler/ kapsamıyla sınırlı. Yeni yayın bu dizinlere girmediği için TSV yalnız başlık içeriyor. Ölçüm ve simge dökümleri bulgular dosyasından bağlı.

09.51 · Son calistir_acilis223 çağrısı ARM önkoşulunu yeniden üreterek 35,679 saniyede geçti. x86_64 ve kullanıcı ELF önbellekleri hazırdı. Son iki türevi sırasıyla python3 -B tools/sabotaj/denetle.py --yaz ve make -j1 uretilenler_yenile üretti. İlkinde tabandaki lig680 için iki satır numarası düzeldi, ikincisinde kapı sayısı 446 → 447 oldu.

Son denetim make -j1 -f Makefile -f tests/drivers/Makefile.drivers -k calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint çıkış 0. 963 sabotaj kaydı, statik çözümleme dışında 236 kayıt, 0 hata. 65 türev güncel. Tek uyarı sabotaj kapısının geniş koşum yerleşim kaydıyla ilgiliydi. Lint temiz.

Bütün seçimlerde tam takım çıktığından test_secili üzerinden tam, geniş veya dayanıklılık takımı başlatılmadı. Teslim takımını entegrasyon çalıştıracak. Görev commit'i, dal adı ve kapsam korundu. Derleyici kusuru gözlenmedi. Push, PR veya birleştirme yok.
