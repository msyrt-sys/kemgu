# Dalga 144 · İlerleme

Taban `7dbc0432`, dal `codex/dalga144`. Yerel çalışma 29 Aralık 2026, TSİ 02.47. Tam takım, geniş sürücü takımı ve dayanıklılık şemsiyesi paralel koşum kuralı gereği çağrılmadı. İmajlar bu ağacın `build/` dizininde, HTTP uçları 127.0.0.1 üzerinde.

## A1 · Ölçüm

- İlk ARM çekirdeği 42 denetimi geçti. Dalga 140'ın eski menü deneyi `Terminal` hücresini (8,576) konumunda bekledi ve zaman aşımına uğradı. Masaüstü işlerini geçici ELF'e ekledim. Masaüstü pencere ve görev çubuğunu çizdikten sonra başlar. Kod yalnız `build/` kopyasında değişir.
- VARSAYIM — Bir ısınmadan sonra her yükü ayrı saydım. İndirme işi gövdeyle birlikte gerçek HTTP yanıtını doğrular. Kayıt, her seferinde değişen 4.096 baytın dosyaya yazılması, eşitleme ve geri okunmasıdır. Terminal pencereyi açar, kapatır ve oturum bölgesini bırakır. Bekleme `sis_uyu(1)` çağrısıdır. Beşinci yükte masaüstü bir `indir.elf` çocuğu başlatır, kendisi başka bir dosyaya kayıt yapar, çocuğun çıkışını toplar.
- Dalga 140'ın `iz.py` sayacı x86_64 tanı imajındadır. İki mimaride de `omur105.kos` ve `omur112.goruntu` kullanıldı. Dört vCPU QMP ile doğrulandı. Duruş noktaları 0, 25, 50, 75, 100, 200, 300, 400 ve 500. Sıfırıncı örnek iki kez aynı gelmeli. FAT ve son indirme ayrıca konakta doğrulanır.
- `make -j2 calistir_chatgpt_kopru` geçti, dil kartı ve 322 test, atlama yok. `python3 -B tools/kapi/kapi_secici.py --taban 7dbc0432` yeni yolları henüz tanımadığı için `test_tumu` seçti. Bu yüzden A'da `make test_secili` çalıştırılmadı.
- 03.02 · İki uzun taban koşumu geçti (`build/arm0.log`, `build/x0.log`). On seri × 500 iş, iki kez 1.002 gerçek HTTP isteği. Yalnız x86_64 birleşik yükünün eğimi sıfırdan farklı. Sıfır eğim denetimini bu seri üzerinde denedim, beklenen kırmızıyı aldım.

## B2 · İstek ömrü

- 03.05 · x86_64 ELF yüklemesinde küçük parça okumalarını büyük parçanın kullandığı kısa bölgeye aldım. Her istek kendi 512 baytını sektörler arasında kullanıyor. Kopya ve hata metni bölge kapanmadan çıkıyor. ARM64 yolları sabit kaldı.
- X86 yürütücüsünde boş yanıtın yazılabilir verisi yok. Derlenmiş çekirdekte yerel `gc_bos` için sekiz çağrı, başlık ayıran modül sürümü için sıfır çağrı var. Ayrı konak deneyi boy 0, değer 0 ve başarı bayrağını doğruladı. Saf sürücü ve qtest API'si değişmedi.
- Dalga 140 ekran deneyi için yalnız geçici sarmalda menü hücresi (20,455) ve tıklaması (45,463) güncellendi. Üç taban işinde tur kullanımı 137.336 → 151.400 → 164.888 bayttı. Aynı yerde onarımla ilk kullanımdaki iş adı kopyası dışında yeni istek yok. İki açılışta da terminal, betik, dosya içeriği, kapanış ve kaynak denetimleri geçti.
