# Dalga 264 · HTML okuyucu

30 Aralık, 22.30 TRT. Görev 9d2e509a4, ebeveyn 520de9d51 (h0/k120).
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok.
Her bölümde test_secili seçicisi aynı tabanla çalıştırmadan sorgulandı.
Tam takım veya büyük şemsiyeler seçildiğinde yalnız izinli kapılar koşuldu.
ARM64 Linux, seri make ve tek QEMU. Mevcut araçlar kullanıldı, ağdan kurulum yok.

### 1. Örnek küme · 22.33

masa231_boy taban ARM64 1369160 ve PC 1556088 (45 sn). ARM çekirdeği geçti (37 sn). Linux HTMLParser, 46 kitaplık + 20 el sayfası, 31 ve 79 sütun. duzen.py 66/66. Geçici tabloda gazete adı değişince Beklenen düzen değişti ile ret.

Seçim: test_tumu

### 2. Metin düzeni · 22.35

Eski html_belge_oku yolunda 58 sayfa farklı, yeni yolda 66/66 doğru (1,9 sn). boz.py 7/7 ret (7,44 sn). Başlık 8→0, numara 50→49, hücre ayıracı 124→33, sekme 32→105, href yerine title, çapa 11→12, gizli form 65→103. masa231_boy ARM 1377104, PC 1560000.

Seçim: test_tumu
