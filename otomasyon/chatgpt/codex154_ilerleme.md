# Dalga 154 · Belgeler (H8)

Taban `ab70cbbf`, dal `codex/dalga154`. Başlangıç 29 Aralık 2026 06.44 (+03).
Paralel koşum eki geçerli. Seçiciyi önce `python3 -B tools/kapi/kapi_secici.py --taban ab70cbbf`
ile okudum. Tam takım seçilirse `test_secili` de onu başlatacağından çalıştırmıyorum.

## A · Envanter ve ilk ölçüm (06.49)

- 128 Markdown, 6 ekran görüntüsü, 2 yük tablosu, 1 ham tanı kaydı ve kök README.
  Tarih ve kısa Git kimliği tabandaki son içerik değişikliğidir. Birleştirmeler
  ve toplu ad/bağ bakımı yerine içerik commit'i kullanıldı. Sınıf ilk incelemeye aittir.
- `python3 -B tools/belge/iddia154.py` konumu ve denetimi benzersiz bir
  `build/iddia154-*/iddialar.tsv` dosyasına yazdı. İlk tarama 1.464 yol, 590
  hedef geçişi, 427 bayrak, 1.115 tanı adayı, 15.395 sözcük eşleşmesi, 14.851
  sayı ve 1.134 komut adayı buldu. Düz yazıdaki eşleşmeler de adaydır.
- 809 kod bloğunda 214 kabul, beklenen 105 ret ve 490 uyuşmazlık.
  İlk ölçüm imza ve gövde parçalarını da tam program olarak denedi. Örneğin
  gövdesiz imzada P017, tek başına deyimde P001 geldi. Bunlar derleyici
  kusuru sayılmadı. Kılavuzdaki sekiz konuk programı gerçek çalışma zamanı
  girdileriyle geçti. Dil tanımında 48 kabul ve 69 ret (kod ve satır) geçti.
- Seçim `test_tumu` (envanter TSV dosyası eşlenmiyor). Bağımsız
  `make -j2 calistir_chatgpt_kopru` geçti, kart ve 322 test, 120,4 sn, atlama yok.

## B · Onarım (07.02)

- Beş okur grubu, kökten bağlantı, sekiz yeni arşiv metni. Eski yollar
  üzerindeki envanter ve kod bağımlılıkları için bkz. C154-003. Ham tanı
  kaydının içeriği korunur. Kılavuz ve kripto sayfasının eski sürümleri
  arşivdedir. Tek derleyici yolu, süreç ve PC matrisi, profil hedefi ve
  araştırma notlarındaki uygulama durumu güncellendi.
- Standart kütüphanede 176 imza bloğu kaynakla eşleşti, 176 örnek
  modül bağlamında geçti. Türsüz üç boş dizi T014 verdi, türleri yazıldı.
  Uygulama metni ile örnek ayrıldı. İmza blokları gövde gibi derlenmiyor.
- Seçim yine `test_tumu`. `calistir_anahtar_kelime_kapisi` 46 sözcükle,
  `calistir_belge_baglari` 148 belgeyle geçti. İlk taramada eski iki yolun
  etiketle birlikte yazılması önceki envanterle çelişti. Etiket ve yol
  ayrılınca geçti. `calistir_kitap` önkoşulu yüzey haritasını bayat buldu.
  Harita kapanışta yenilenecek. Aynı tarifin iki Python komutu doğrudan
  geçti (55 sn, 13 araç testi, 129 koşum, 36 ret, 0 parça, 141 açıklamalı
  kitaplık örneği). Tam takım başlatılmadı.

## C · Kalıcı denetim ve teslim (07.16)

- Seçici C bölümünde de `test_tumu` verdi. A, B, C için tam takım
  başlatılmadı. [C154-004](../../docs/drivers/codex154_bulgular.md#c154-004--seçim-ve-üretilen-harita)
  seçim gerekçesini açıklar. Görevde ayrı bir ek havuz belirtilmedi.
- Envanterin ilk 138 kaydına yeni dizinle sekiz arşiv kaydını ekledim.
  147 yolun tamamı Git listesiyle eşleşti. 107 güncel Markdown dosyasından
  biri dizinin kendisi, kalan 106 belge beş okur başlığına dağılıyor.
  31 tarihî yolun 12'si arşivde, altısı yönlendirme, 13'ü yerinde.
- `python3 -B tools/belge/iddia154.py` son raporu
  `build/iddia154-6b1yrzh0/iddialar.tsv` içinde. Güncel 25.894 ve tarihî
  9.955 aday ayrı sayıldı. Güncel tarafta 1.517 yol, 245 hedef, 369 bayrak,
  392 komut, 271 konuk komutu, 774 tanı, 11.819 anahtar sözcük eşleşmesi
  ve 9.864 sayı var. Güncel kayıtlarda `yok` sonucu sıfır.
  Sayıların ve statik komutların sınırları bulguların son bölümünde.
- `make -j2 -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154 calistir_belge_baglari`
  geçti. Son koşum bağ denetimi dahil 18,593 sn. Bağ kapısı bir kez çalıştı
  (148 belge). Yeni kapıda 362 kabul, 105 beklenen ret ve 176 imza geçti.
  Sağlam örnekler kabul edildi, 26 bozuk örnek beklenen gerekçeyle reddedildi.
  Şablonlar bellekte değiştirildi. İkili ve izlenen kaynaklar bozulmadı.
- `python3 -B tools/kapi/yuzey_haritasi.py --yaz` yalnız kapı sayısını
  değiştirdi. Bu tablo ayrı son commit'te. Ardından
  `make -j2 calistir_kitap calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler calistir_anahtar_kelime_kapisi`
  geçti (74,681 sn). Kitapta 13 araç testi, 129 koşum, 36 beklenen ret,
  0 parça, 141 açıklamalı kitaplık örneği var. 960 farklı kapı, 94 gerekçeli
  istisna, 631/631 çağrı kalıbı, 65 güncel ürün ve 46/46 sözcük doğrulandı.
- `make -j2 -f Makefile -f tests/drivers/Makefile.drivers lint` uyarısız
  geçti (38,979 sn). A bölümündeki köprü dahil tüm teslim günlüklerinde
  çıkış 0, atlama kaydı yok. Günlükler bu ağaçta `build/b154/` altında
  `gateC.log`, `teslim.log`, `lint.log`, `bridge.log` ve `raporC.log`.
- `git diff --check ab70cbbf` temiz. Taban farkı yalnız görev kapsamındaki
  yollarda. Korunan belgeler, görev dosyası, derleyici ve kök Makefile aynı.
  Ağ ve fiziksel donanım kullanılmadı. Yalnız yerel commit oluşturuldu.
