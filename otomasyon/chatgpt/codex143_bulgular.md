# Dalga 143 · H8 · yayımdan önce

## Sahibinin kararları

- **Lisans dosyası.** Kökte dağıtım lisansı bulunmadığı için kod, belgeler, yazı tipleri ve gömülü malzemenin haklarını doğrulayıp onaylanan lisans metnini iki paketin de içerik listesine ekleyin.
- **Sürüm adı.** Yerel prova için kullanılan `1.0.0-aday1` adını ve ilk kararlı sürümün üç parçalı numarasını kesinleştirip tanıtım metinlerini aynı adla güncelleyin.
- **İmza.** Yayın anahtarının sorumlusunu ve doğrulama yolunu belirleyip iki arşivin dış özet listesini imzalayın.
- **Barındırma.** Her sürüm için değişmez bir indirme konumu seçip arşivleri, imzalı listeyi ve sürüm notlarını birlikte saklayın.
- **1.0 kabulü.** [Hedefteki](../../belgeler/KEMGU_1.0_Hedefi.md) H2 sözcük sayımı, H3 açık örneği, H4–H6 donanım kabulü, ayrılmış bölüm, uygulama listesi ve H7 kart seçimi sonuçlanana dek taslak durumunu koruyun.

## Belge karşılaştırması

[Uyumluluk taslağı](../../belgeler/surum/1.0.md) ile [sürüm notları](../../belgeler/Surum_Notlari_1.0.md) karşılaştırıldığında, yerel adayın adı yalnız sürüm notlarında belirtiliyor. Hedefin durum tablosunu esas aldım. H2'de ölçütte 41, dizinde 46 sözcük var. H3'te 346 örnekten birinin sonucu açık. QEMU ölçümleri fiziksel 24 saatlik hizmet, sekiz saatlik masaüstü ve ARM64 kart kabulünün yerine geçmiyor.

[İlk gün](../../belgeler/kullanici/ilk_gun.md) masaüstünü kendisi başlatan bir USB imajı kullanıyor. [Teknik başvuruda](../../belgeler/KEMGU_OS_Kullanici_Kilavuzu.md) RAMFB ve kurulu ELF gereken ARM64 masaüstü, hizmet PXE'si ve küçük USB ayrı. Adayın iki imajı ağsız seri kabukla sınırlı. Kaynak kurulumunun küçük USB'sinde `wc` yok, ARM64 kılavuzunda çalışıyor. Uyumluluk taslağındaki “yardım alınır” ifadesi küçük USB'deki `yardim wc` için yanıltıcı. `tests/qemu/kurulum77.py` burada `HATA bu imajda yok` bekliyor. Taslak dosyası dalga kapsamı dışında kaldı.

## Provanın sınırları

Linux aarch64 üzerinde yerel araç sürümleriyle ölçüldü. x86_64 bir QEMU konuğudur. x86_64 Linux konak paketi ve Windows kurulumu bu koşumda denenmedi. Prova Linux Landlock dosya erişim denetimini (REFER desteğiyle) ve iki QEMU'nun kurulu olmasını gerektirir. Kurucu kullanıcı yetkisiyle çalışır. Bozuk özetleri reddeder. Arşivin özgünlüğü için ayrı bir imza gerekir.

Gömülü yardımın sanal ağ örneği, yalnız geçici yapım kopyasında TEST-NET-1 adresleriyle aynı bayt boyunda değiştirildi. Tarama dosya adlarını ve açık içerikleri, nesneleri, diskleri ve ASCII karakterli UTF-16LE dizgileri kapsar. Kapı iki kurulum arasındaki bağ değişiminde bir G/Ç hatası oluşturur. Elektrik kesintisi veya fiziksel disk dayanıklılığı ölçülmedi.

Derleyici kaynağı değişmedi. Yeni derleyici kusuru gözlenmedi. [Öneri](../../docs/drivers/codex143_oneri/surum.patch) aday numarasını örnek olarak sabitler. Uygulanmadan önce numara yayın süreciyle eşleştirilmeli.

## C143-001 · Kılavuz 137 eski pencere yerleşimini bekliyor

`make -j1 -f Makefile -f tests/drivers/mk/137-kilavuz.mk calistir_kilavuz137` iki kez aynı hücrede durdu. 14 sayfa ve 12 belge sabotajı geçti. Önbelleksiz ve isabetli iki denemede de ilk pencere için 55 saniyelik duvar sınırı doldu. İkinci seri kaydında `KABUK_HAZIR`, `MASAUSTU HAZIR 1280x800` ve `EKRAN OZET baslik 96 64 160 24` var.

`tests/drivers/kilavuz137/oturum.py:48` başlığı (72,68) konumunda, #326fb2 zemininde arıyor. Tam 1280×800 QMP karesindeki 80×16 piksellik “Terminal 1” gliflerini `tests/qemu/psf_kahin.py` ile bütün konumlarda karşılaştırdım. Bu zeminle eşleşme yok. #2a6099 ile (104,72) başlığı ve (80,784) görev çubuğu birebir eşleşti. `test/kullanici/masaustu.kem` içindeki `masa_ilk_alan_hesapla` ilk pencereyi (96,64) konumuna koyuyor. `term_govde` yazıyı her iki yönde 8 piksel içeriden çiziyor. `tests/qemu/oturum104.py` de (104,72) kullanıyor.

Kapı, palet ve masaüstü kaynakları tabanla aynı. Kapsam dışında oldukları için değiştirmedim. Kılavuz sahibi, güncel yerleşimle bütün adımların konum ve renklerini doğrulamalı. İlk hücreden sonraki adımlar bu koşumda ölçülemedi.

## C143-002 · Temiz kurulumun ARM64 grafik adımı eski konumu bekliyor

`make -j1 calistir_kurulum` temiz yerel klonda derleyiciyi tohumdan üretti. Derleyici paketteki ikiliyle bayt bayt aynıydı. 42 ve 21, dil sunucusu, ARM açılışları, sanal USB ve PXE hazırlığı geçti. ARM64 seri uçta notu yazma, üzerine yazmayı reddetme, yönlendirmeyle değiştirme ve geri okuma sonuçları doğruydu.

`tools/kapi/sanal.py:128` 60 saniye (72,68) konumunu bekledi. Kaydedilen 1280×800 ARM64 QMP karesinde de “Terminal 1” #2a6099 zemininde (104,72) ve görev çubuğunda (80,784) konumlarında birebir bulundu. Aynı glif taraması C143-001 ile tutarlı. ARM karesinin SHA-256 değeri `ce00bb5e30ee194014fbfb589e56c58f8bcfb57eff93042c302d02f85c79c3ef`.

`tools/kapi/sanal.py` kapsam dışında ve tabanla aynı. ARM denetimi için güncel `tests/qemu/oturum104.py` yerleşimini esas alıp grafik çıkışını ve ardından x86_64 grafik oturumunu yeniden ölçmek gerekiyor. Bunlar bu kapıda tamamlanmadı. `python3 -B -X utf8 tools/belge/paketler.py` ayrı çalıştırıldığında geçti.
