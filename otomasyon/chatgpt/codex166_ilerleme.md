# Dalga 166 · H6.2 ve H6.4

29 Aralık 2026, başlangıç 11.49 TSİ. Taban `0f17d52e8`. Yerel `codex/dalga166` dalı, tek QEMU, make -j1. Son paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

1. 11.52 · 51 yolun dört sütununu ve işlev adlarını kaynakla karşılaştırdım. Taban kontrolü `dalga48-duzenle-kapanis` 77,705 sn, rc 0. Pencere, güç onayı, iptal ve FAT içeriği geçti. Seçici önizlemesi `python3 -B tools/kapi/kapi_secici.py --taban 0f17d52e8` tam takımı seçti. Bu durumda `make test_secili` başlatılmadı.
2. 11.55 · Altı farkı ve beklenen ayrımları `docs/drivers/codex166_bulgular.md` içinde sınıflandırdım. Seçici yine tam takım döndürdü. QEMU dosyadan açılan örnekte iki satırı ve FAT kaydını doğruladı, aynı şablon (184,160) hücresinde kırmızı verdi.
4. 12.05 · Düzeltmelerden önceki QEMU kanıtı. `tests/qemu/yol166.py` taban kaynağını kullandı. Dosyadan açma, Esc, ana listede kısayol, eski dizin girdisi ve doğrudan açma geçti. Şablon, terminal, seri kabuk, yeniden başlatma, Ağ sekmesi, son dosya, yazma hatası ve bırakma karşı örneklerinin sekizi de rc 1 verdi. İlk klavye denemesindeki renk hatası IPUCU ile düzeltildi ve iki yol baştan ölçüldü. Yeniden başlatmada QMP bağlantısı koptu, seri günlükte `cikis=0` ve `GUC YENIDENBASLAT FADT` görüldü. Seçici tam takım önerdi.
3. 12.08 · `belge_duzenle_ac`, `belge_yeni` ve kirli belge denetimi ortak. Şablon, terminal çıkışı, klavye, yeniden başlatma, eksik dosya ve dolu disk ikilileri 12 ayrı QEMU açılışında geçti. İlk veri yazımında -28 deneyinde eski içerik tabanda boş, şimdi `koru`. Kurtarılan kopya `korux`. Yeni sayfa açmadan kısayollar ve kullanıcı kılavuzu güncellendi. Seçici tam takımı önerdi.
5. 12.09 · `make -j1 calistir_yol166` rc 0, 1,613 sn. 26 çağrı ve atama grubunun denetimi ile gerçek KEMGU belge, araç, pencere ve geçmiş işlevleri konakta çalıştı. Yalnız konak kapısı tam takıma bağlı. `make -j1 calistir_yol166_qemu` ayrı QEMU hedefi. Seçici tam takımı önerdi.
6. 12.15 · Dokuz çiftin ayrı ayrı koşumu 326,590 sn. Hepsinin dönüş kodu 0. Ek gerçek FAT alanı denemesi 38,488 sn. Kök dizin sınırı nedeniyle dolgu ayarlar klasöründe. Kapanış günlüğünün de yer bulamadığı seri uyarı bire bir denetleniyor. Seçici tam takımı önerdi. Hızlı konak kapısı dışında kalan 20 açılışlık QEMU deneyi, kapı kayıt ve bellek denetimlerinden sonra uzun x86 sınıfında yer aldı. Bellek sınırı bir konuk ve 256 MiB. Bu hedef tek başına çalıştırılıyor.

| Karşılaştırma | Süre (sn) | Ekran ve disk sonucu |
|---|---:|---|
| Dosya ve şablon | 64,251 | Numara payı ve ikinci satır yerinde, UTF-8 şablon aynı |
| Esc ve Terminal | 30,893 | H ile dönüş, aynı `son.txt` ve CRC doğrulanmış aynı `masa.dat` |
| Ayarlar ana liste ve Ağ | 27,254 | Çubuk ve ayar satırı US, aynı `sistem.cfg` |
| Esc ve yeniden başlatma | 32,478 | Onay, H, kayıt ve aynı oturum |
| Eski dizin girdisi ve son dosyalar | 27,997 | Belge açılamadı, taşınan dosya sağlam |
| İlk yazıda -28 | 61,008 | Ctrl+S ile Kaydet aynı hatayı verdi, özgün dosya ve kurtarma kopyası doğrulandı |
| Dosyalar ve sürükleyip bırakma | 27,460 | Tercih korundu, eski arama metni yeni dosya adına karışmadı |
| 4 MiB + 1 bayt | 30,529 | İki yolda da Belge çok büyük, özgün baytlar aynı |
| Esc ve seri kabuk | 24,658 | H ile dönüş, kaydetme ve USB FAT içeriği aynı |
| Yetersiz boş küme | 38,488 | İki yolda yer açma önerisi, kirli tampon ve 16 KiB özgün içerik korundu |

Üretilen kısayol sayfası taban sürümüne döndürüldü. Açıklamalar `belgeler/kullanici/README.md` içinde. Yeni kılavuz sayfası yok.

7. 12.17 · `python3 -B tests/yol166/denetle.py && python3 -B tests/yol166/boz.py` 8,122 sn, rc 0. Sağlam kaynakta 35 grup ve konak durumu geçti. Bozmalar ayrı geçici kopyalarda tekil değişiklikler. Yedi ayrı alt süreçte hem rc 1 hem beklenen metin zorunlu. Seçici tam takım önerdi.

| Bozma | Aranan ileti |
|---|---|
| Tercih alanını unut | Şablon pencere tercihini unuttu |
| -28 yerine başarı göster | Disk dolu iletisi |
| Kirli belgeyi temiz say | Onaysız kapanış |
| Bırakma çağrısını kaldır | Eksik veya ortak işlevi atlayan yol belge_duzenle_ac |
| Doğrudan boş belge açan yol ekle | Eksik veya ortak işlevi atlayan yol belge_bos |
| Terminalden doğrudan çık | Onaysız kapanış veya eksik çıkış yolu |
| Ortak kurucunun gövdesini kopyala | Eksik veya ortak işlevi atlayan yol MasaBelge { |

Ek denemeler · 12.21 · Seri kabuk ve Terminal farklı girişler olduğundan seri isteği ayrı satıra çıkardım. Son envanterde 52 yol, her birinde dört dolu sütun ve kaynakta bulunan işlev adları var. `make -j1 calistir_yol166_qemu` ilk on çifti 394,402 sn içinde tek tek çalıştırdı. Her birinde `YOL166 OK`, toplam rc 0. Sonradan aynı hedefe eklenen `kisalt` çifti `python3 -B tests/qemu/yol166.py kisalt` ile ayrı koştu, rc 0, 27,276 sn. Önce korux, sonra koru yazıldı. Ctrl+S ve araç çubuğu eski son baytı bırakmadı. Toplam 11 çift, 22 ayrı konuk. Diskler yalnız build/ altında, ağ aygıtı kapalı.

İlk yedi bölümün önizlemelerinde tam takım seçildi. Yeni QEMU dosyasının ek kuralı tek başına eşleşme sağlamıyordu. İlk kuralı doğrudan dosya eşlemesine dönüştürdüm. Son önizleme üretilenler öncesinde 15 kapı seçti. Kapı kayıt denetimi 976 ayrı kapı, bütçe denetimi 251 QEMU girdisi buldu.

8. 12.23 · Görev kapıları ve ek denetimler. Aşağıdaki süreler ayrı hedef koşumlarında duvar saatidir. `make -j1` kullanıldı. Belge154 için kökteki make hedefine `-f Makefile -f tests/drivers/mk/154-belge.mk`, eski masaüstü denemeleri için `-f Makefile -f tests/drivers/Makefile.drivers` eklendi.

| Hedef | rc | Süre (sn) |
|---|---:|---:|
| calistir_yol166 | 0 | 1,274 |
| calistir_yerlesim164 | 0 | 0,760 |
| calistir_sabotaj158 | 0 | 4,727 |
| calistir_kapi_kayit | 0 | 0,672 |
| calistir_kapi_kapsam | 0 | 2,883 |
| calistir_kapi_butcesi | 0 | 14,298 |
| calistir_uretilenler | 0 | 13,818 |
| calistir_belge_baglari | 0 | 2,235 |
| calistir_belge154 | 0 | 12,858 |
| lint | 0 | 7,641 |
| calistir_chatgpt_kopru | 0 | 194,445 |
| calistir_kapi_secici | 0 | 23,797 |
| calistir_kapi_yuzey | 0 | 13,494 |
| dalga48-duzenle-kapanis | 0 | 23,376 |
| dalga42-surukle | 0 | 18,893 |
| dalga52-son-dosyalar | 0 | 18,900 |
| dalga48-duzenle | 0 | 23,077 |

- Köprüde dil kartı ve 322 test geçti. Bütçe denetiminde 58 koşucu testinden biri ShellCheck bulunmadığı için atlandı. Ağdan kurulum yapılmadı.
- Başta eksik takım kaydı ve geçersiz uzun kapı adı düzeltildi. Belge154 doğrudan kök hedefi olmadığı için kendi make dosyasıyla koşuldu. Bayat çıktı bildiren kapılar üretimden sonra geçti.
- Sonda `python3 -B tools/sabotaj/denetle.py --yaz` ve `make -j1 uretilenler_yenile` birer kez çalıştı. 65 çıktı güncel. Üç değişen harita yüzey, sürücü kapıları ve bozma envanteri. Sabotaj158 toplam 813 kayıt, 89 çözülemeyen kalıp ve sıfır hata bildirdi. Üç yeni dolaylı değiştirme satırı bu 89 içinde. Tekillikleri çalışma sırasında sınandı.
- `git diff --check 0f17d52e8` temiz. 17 yol izinli, ortak 110 dosyasında tek ek satır. Görev dosyası, çekirdek, sürücüler ve derleyici kaynakları değişmedi.

### Seçili koşum ve kapsam dışı bulgu

Üretimden sonra önizlemede yalnız 17 `calistir_*` hedefi vardı. `make -j1 test_secili TABAN=0f17d52e8` 12.23–13.08 TSİ, 2745,037 sn, **rc 2**. ARM64 masaüstü beş temel senaryo ve 21 etkileşim, x86_64 kılavuzun 36 komutu, temiz yerel kurulum, 36 ekran sahnesi, 144 kare, iki ölçekte dört çözünürlükte klavye ve fare, sürüm 143 provası geçti. Kurulum denetimi iki yönetici komutunu ve gerçek USB adımını atladı.

`calistir_x86_surucu_seri → calistir_seri_qmp → calistir_girdi98` içinde ilk `didSave` sırasında `KeyError: 'id'` oluştu. [C166-007](../../docs/drivers/codex166_bulgular.md#c166-007--seçili-koşumda-lsp-istemcisinin-ileti-sırası) tek başına rc 1 ile yeniden üretildi. Bildirim ve 7 numaralı yanıt ayrı çerçevelerde doğrulandı. `python3 -B -X utf8 tests/lsp159/komsu.py build/kemgu` aynı ikiliyle 6/6, rc 0. İzin dışı test veya derleyici değişikliği yapılmadı. Seçili koşumun bu noktadan sonraki iki hedefi `calistir_yerlesim164` ve `calistir_yol166` ayrıca geçti. Tam, geniş ve dayanıklılık takımları başlatılmadı.

13.10 TSİ kapanışında `calistir_yerlesim164` 1,137 sn, `calistir_yol166` 1,326 sn, `calistir_belge_baglari` 2,475 sn, `calistir_uretilenler` 9,736 sn ile tekrar geçti. Üretilen 65 dosyada fark yok. Teslim yerel commitlerle sınırlı.
