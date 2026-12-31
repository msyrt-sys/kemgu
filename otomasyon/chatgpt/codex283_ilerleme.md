# Dalga 283 · Yerel koşum

- 03.42 TSİ. codex/dalga283, 067dc70f5. Hazır araçlar, indirme yok.
  KEMGU_HIZLANDIRICI=tcg, KEMGU_208_IS=1, seri make, sinirli.sh.
- 1. 63 dosya tarandı. calistir_kem_os_arm geçti. Üretim ELF'i
  x86_64 1.573.520, ARM64 1.379.320 bayt. PC zaten 656 bayt taşmış.
  Klavye 278 kesitinin PrintScreen karşılığı iki kayıpla kırmızı.

- 1. `make -j1 test_secili TABAN=067dc70f5` ilk bölümde 332,43 sn,
  çıkış 0. calistir_belge_kapisi 9/9, calistir_bm_x86_belge15 sekiz
  kaynak ve 178 komut. Sonraki kaynaklar eklendiğinde kuru seçim
  test_tumu oldu. Haritayı kaynaklardan sonra denetledim. Ortak HTTP
  dosyasını da eşleyince 220 hedef çıktı. Bunlar arasında
  calistir_arm_surucu_ssh, calistir_x86_surucu_seri ve dayanıklılık
  hedefleri var. Paralel koşum eki gereği kalan bölümlerde yalnız
  belirtilen kapılar çağrıldı. Tam, geniş ve dayanıklılık takımları yok.
- 2. Sektör sınırını tek başına artırınca ARM64 iki kez belleği tüketti.
  Türkçe uzun ad aramasındaki geçici dizileri azalttım. Dalga 212'nin
  on dilimi, 100.000 dizin ve 400.000 arama geçti. Türkçe katlamayı
  bozunca ilk dilimde örnek 14 kod 4 ile durdu. fat32_sektor_test ve
  fat32_sektor_yaz_test için dogrula.sh iki CHATGPT_DOGRULA OK verdi.
  2, 8, 128 sektörlük kümelerde son geçerli ve ilk geçersiz uzatma
  sınandı. Üç bozma 11, 17 ve 16 kodlarını verdi.
- 2. Tam okumada 65.537 baytlık dosyanın başı, ortası ve sonu için
  0 → -116. 04.06'da eklenen gerçek yazma tanığı her iki konukta
  aynı damgada farkı yakaladı. İlk calistir_yol166 eksik yardımcı
  yüzünden T002 verdi. Önizleme karşılaştırması okuma katmanına
  alındı. Aynı test 35 grup ve dogrula.sh ile geçti. Derleyici
  kusuru görülmedi.
- 2. Sayfa alırken tek -105, iki konukta da gerçek GET ve çıkış 0.
  tests/kusur283/soket.py --boz ile ikisi de 1. Değişmeyen beş
  dosya kapalı FAT üzerinden doğrulandı. Çekirdek tahsisi değişmedi.
- 3. ARM64 ve x86_64 üzerinde 2.000 ve 2.046 ad, 257 sektörde ret,
  son dosyaya üç bayt, taşan eklemeye ret. Dosyalar ve zincirler
  konakta denetlendi. calistir_arac271 38,76 sn, 30/30 aynı çıktı
  ve kod, her konukta 19 dosya.
- 4. Açık işlerin boy sırası bulgular bölüm 4'te. Sahiplik, kripto,
  ayırıcı ve sayfa tabloları Claude'a bırakıldı. Kök veya belgeler/
  altında yeni sayfa yok. Belge envanterinde yalnız başlık var.
- 5. Nesne ve ELF ayrımı, 308 elenen simge ve en büyük on aday
  bulgular bölüm 5'te. Simge çiziminde 12.288 bayt açıldı. Ayrılan
  5.816 baytın 80'i kullanıldı. Son PC 1.561.312, ARM64 1.371.272.
- 6. 04.08'e dek calistir_chatgpt_kopru dil kartı ve 323 test,
  calistir_dosya281 58/58, calistir_masa248 1.000 aç-kapa ve
  27 bozma, calistir_masa254 42/42, calistir_klavye278 altı iş,
  calistir_x86_masa100 ve ek calistir_belge268 41 olay geçti.
  calistir_kem_os_arm GICv2 ve v3 geçti. RAM ≤ 1 GiB açılışlarında
  çekirdeğin kendi üst bellek alt deneyi atlandı.
- Ek 2 ve 3. TCG komut sayıları bulgular bölüm 6'da. Hizalı okuma
  ve doğrudan metin yükleme ölçüldü. Son iki ikili yükleme sonucu
  %3 eşiğinin içinde. Dört belge, dört ağ bozması, tek taraflı
  çıktı farkı, sınır + 1 ve eski imaj için boz.py 11 ret doğruladı.
