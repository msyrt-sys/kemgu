# Dalga 198 ilerleme kaydı

Yerel dal `codex/dalga198`, görev `fa9dc0082`, kitaplık tabanı `6e264a93f`.
Başlangıç 30 Aralık 2026 01.00 +03. En çok iki make işi, ligde 2 GiB adres alanı.
Tam, geniş, dayanıklılık ve QEMU koşulmadı. Entegrasyon Claude'da.

## 1. Lig

- 417 genel işlev, kurulmayan 13 şablon girişi ve iç bayt sayacı ayrı sayıldı.
  195 genel işlev ve sayaç için toplam 586 boy karşılaştırması geçti.
  Tohum ve üretici okumasında sözleşme 4096 baytta biter.
- İlk çift ölçümde 8 KiB tabanının son sırası düz desen derleme,
  liste birleştirme ve seçimlik metin. Değişiklik öncesinde de aynı
  gövdenin süreleri farklılaşabiliyor. Süre eşik olarak kullanılmıyor.
- C sayımındaki işaret genişletme hatasını karşılaştırma yakaladı
  (−32336 yerine 432). Düzeltilip yeniden koşuldu.
- `python3 -B tools/kapi/kapi_secici.py --taban 6e264a93f` önizlemesi
  QEMU kullanan `calistir_bm_x86_belge15` seçti. Bu yüzden `test_secili`
  çalıştırılmadı. Kitaplık değişince aynı önizleme `test_tumu` seçiyor.

## 2. En gerideki işler ve ek havuz

- 01.00–01.30 · Düz desen derleme, iki parçalı birleştirme, boşluk
  sınaması, eşit genişlikte yerine koyma, tek bayt arama, yakalama,
  sayılı aralık ve sözcük aktarımı ayrı değişikliklerle ölçüldü.
  8 KiB'de liste 38,09×, bul_tum 17,48×, aralik_adim 16,56×,
  degistir 12,54×, derle 6,44×. Son tablo taban sırasındaki 20 işin
  12'si iyileşti. İlk ölçümde 20. olan çekirdek şifreleme de 1,41×.
- Kazanmayan Ed25519 kapasite, geri çağrı ve dörderli döngü denemeleri
  geri döndü. say_tam ilk tekil koşumda 1,20× verdi. Üç tam lig
  ölçümünde 1,00× olduğundan değişiklik geri alındı. Son toplama
  taşmasını önleyen aralik_adim düzeltmesi ile 175'in ek hatası kalktı.
- Ek havuzda iki eşlem silme işi, karma, iki varyans ve iki standart
  sapma, sağ ve sol kırpma, iki ASCII denetimi hızlandı. Sıfır
  dizisinde iki başarısız denemeden sonra dört sözcüklü doldurma
  8 KiB'de 2,15× verdi.
- Son ligde 64 bayt için 107/196, orta boyda 100/196, 1 MiB için
  105/194 ölçüm C hızının %80'ine ulaştı. Toplam 280 → 312/586.
  Üç süreç 19. çekirdekte. Tüm boyları geçen 84 iş var.
  C kâhinleri belirtilen girdilerle sınırlı. Tüm hata uzayında
  bağımsız C eşliği iddia edilmiyor.

## 3. Derleyici ve çalışma zamanı

- 01.27–01.29 · C198-001 kapalı işlevin dolaylı çağrısı,
  C198-002 kısa kesitte tam uzunluk araması, C198-003 kapasiteli
  dizi başına iki çağrı. Üç yama için git apply --check geçti.
  Uygulama yok. Geçici LLVM örneğinde çağrıyı içe almak 8 KiB'de
  2945 → 1772 ns verdi. Diğer iki öneri için işlem sınırı hesaplandı.

## 4. Dalga 195 devamı

- JSON yazma ve okuma için iki maske değişikliği ile hazır dizi
  sayacında iki farklı blok denemesi kazandırmadı, geri alındı.
  Sabit sınıfta geçiş tablosu ve gecikmeli Pike ayırımı kaldı.
  8 KiB'de arama 1,21×. Üç işte de C'nin %80'i açık.
- 01.30 · calistir_hiz195 24 sn, 502500 girdi × 6 iş ve 20850
  ithalat sonucu geçti. calistir_hiz187 3 sn, calistir_hiz172 18 sn
  ve 22 iş geçti.

## 5. Eşlik ve kapanış

- 01.30 · python3 -B tests/lig198/eslik.py, 100000 tur, üç komut
  sınırı ve ayrı süreçlerde varyans taşması geçti. Bozuk UTF-8,
  boş, blok kenarları, negatif ve uç tamsayılar dahil.
- 01.40 · calistir_lig198 ilk 11 bozmayla 19 sn, son 19 bozmayla
  22 sn. 4096 tur, 29 dinamik komut tavanı, tablo ve 19 beklenen
  farklı çıktı geçti. Bozmalarda derleme hatası kabul edilmiyor.
- Kitaplık kapılarında calistir_stdlib_check, calistir_stdlib_ithal
  (30/30), calistir_ag_kosum (iki yerel istemci), calistir_kripto_kosum,
  calistir_std110, dosya119, regex-kahin ve 113-basarim.mk üzerinden
  doğrudan calistir_std113 geçti. Java varsayılan belleği 4 GiB adres
  sınırına sığmayınca 512 MiB yığın ve iki işlemciyle 26 sn'de geçti.
- calistir_hiz175 kırmızı. Taban ve burada aynı 15 ad var.
  ja_sayi, kuyruk_cikar, yigin_cek, gec_tekrar, kopyala, birlestir_iki,
  dilimle, tekrarla, aralik, son_n, hizli_sirala, rastgele_dizi,
  mat_olustur, mat_transpoze, tablo_bos_mu. calistir_hiz180 her iki
  sürümde 4, 6, 7, 15 için kırmızı. Bariyer denetimi yeşil.
  Karşılaştırma aynı derleyiciyle build altına çıkarılmış
  6e264a93f stdlib arşivinde yapıldı. Yeni erişim adlarını da sayan
  geçici tanı kopyasında 13 ve 1 hata kaldı.
- 01.41 · calistir_altin_cikti 4545 satırda sıfır fark. Araç 43 satırı
  tazeledi. Tabanın matris, sirali, tablo ve tc166_04 girdileri de
  bayattı. Bu kaynaklar değişmedi. calistir_altin_sonuc tam koşulmadı.
  tests/lig198/konak.py ile 4014 satır ölçüldü, dört x86 yürütme kaydı
  aynen korundu. İki kaynak karması dışında fark yok. Çekirdek bariyer
  sayıları 33/33, tc166_04 tanıları aynı.
- calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam,
  calistir_kapi_butcesi (bir atlama), calistir_uretilenler (65 dosya),
  calistir_belge_baglari, calistir_belge154, calistir_tarif_tasinabilir
  ve lint geçti. Envanter yalnız kök ve belgeler altındaki yeni Markdown
  dosyalarını kapsıyor. Bu dalga için yeni satır yok.
- calistir_sabotaj158 geçti. Üretilen envanterde 862 kayıt, 137
  statik olarak çözülemeyen aday var. Geniş koşum kaydı olmadığı
  uyarısı sürüyor. Kullanıcı eki uyarınca geniş takım çalıştırılmadı.
- Son seçici önizlemesi de test_tumu istiyor. test_secili yerine
  yukarıdaki doğrudan kapılar kullanıldı. Kapsam, imzalar ve yasak
  sözcüklerin eklenmediği doğrulandı. Görev commit'i değişmedi.
- Son kaynaklarla calistir_chatgpt_kopru kart ve 322 testte 56 sn'de,
  calistir_asan_matris 17/17 örnekte geçti. Sanitizer için gölge adres
  alanı genişletildi, RSS sınırı 2048 MiB olarak ayarlandı.
- 01.42 · Yenileme sonrasında konak alt kümesi tekrar koşuldu.
  4014 satırda fark yok, 16 çekirdek birimi derlendi. Dört yabancı
  yürütme satırının yeniden doğrulanması entegrasyona kaldı.
