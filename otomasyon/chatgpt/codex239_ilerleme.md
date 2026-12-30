# Dalga 239 · ilerleme

Taban `h0/k119-onar` (10cf87887), görev bb0597e4a. Konak aarch64.
Paralel ek gereği tam, geniş ve dayanıklılık takımları çalıştırılmadı.
Başlangıç 14.31 TSİ. Ölçümler yalnız bu ağacın build dizininde.

1. 40 DT kuralı, 397 eski kimlik korundu, 103 alt başlık cümlesi eklendi.
   `python3 -B tests/uygunluk239/madde.py` 500 madde saydı. Numarayı
   yineleme, iki numarayı takas ve alt başlığa cümle ekleme reddedildi.
   Seçili koşum (`make -j1 test_secili TABAN=h0/k119-onar`) 285 sn,
   rc=2, atlama 0. BELGE15 8 kaynak / 178 komut, dil tanımı 153,
   korpus 173 çift geçti. Konak şemsiyesi HIZ175'te durdu.
   `python3 -B tests/hiz175/kapi.py --taban h0/k119-onar tablo` ve aynı
   komutun tabansız biçimi rc=1. İkisinde de tablo_bul 204/420/856,
   tablo_koy 1427/5651/14103, tablo_sil 202/418/853, ilk ölçümde
   bölme sayacı 0, istenen 1. Çıktı özeti her iki koşumda cb620345…abb28.
2. 14.38 · 500 madde, 290 kabul, 236 ret. Ön yüz kapısı 2,46 sn.
   Kabulü silme, yerine ret koyma ve L013 → L012 yanlış kodu üçü de
   kırmızı. On çoklu tanıda ikinci kod da sınanıyor. Aralık, işaret ve
   tamsayı ayrımı ayrıca --token ile denetlendi.
   Seçili koşum 143 sn, rc=2, atlama 0. Aynı üç HIZ175 sayacı.
3. 14.41 · 288 yürütme, 18 SIGABRT, iki tip parçası. Belge
   çıktılarını ayrıca Python kâhiniyle sınadım. Çıkış 7 → 0, maske
   10 → 11, kayıp panik iletisi, boşaltılmış dosyada kayıp baytlar
   ve bozuk belge çıktısı kırmızı. Aynı 288 yürütmede panik nesnesini
   her program için yeniden derlemek 28,48 sn, koşum başına bir kez
   derlemek 18,34 sn sürdü. 287 gereksiz C derlemesi kaldırıldı.
4. 14.42 · Kapı 19,70 sn. Sonuç TSV'si yeniden okundu. 500 madde
   için iki yönün tamamı, 929 kabul bağı ve 738 ret bağı var. Eksik
   ölçüm ve LLVM tanısında sütun 3 → 4 kırmızı. Tanı kodları yanında
   satır ve sütunlar da dökümle karşılaştırılıyor. LLVM'nin aynı konumu
   yeniden yazabildiği görüldü. Ayrı konumlar ve ilk görülme sırası
   korunuyor, --check ve --checkdump için tekrarlar da zorunlu.
5. 14.43 · C239-001, iki modülde özdeş içerik ile yalnız LF
   farkının --check, --checkdump ve --llvm sonuçları. Önceki
   C129-002 ile aynı sınıf. 21,03 sn, ayrışmayla 1668 bağ.
   İki girdiye aynı hükmü vermek veya ilgisiz bir ret kodu üretmek
   kırmızı. Bölüm 3 seçili koşumu 137 sn, rc=2, atlama 0, HIZ175.
6. 14.44 · `make -j1 -f Makefile -f tests/drivers/mk/239-uygunluk.mk calistir_uygunluk239`
   17,72 sn, 8 bozma testi, 0 atlama. Süre sınırı 60 sn. Geçici
   tablodan DT-TIP-007.37 satırının tümünü çıkardığımda gerçek koşucu
   “Madde ile örnek farklı ['DT-TIP-007.37']” ile rc=1 verdi.

## Ek turlar

Açık ölçütü cümlenin adını verdiği tanı kodunun aynı satırdaki ret
örneklerinde bulunmaması. İlk turda 9 kuralda 12 eksik bağ görüldü.

- İkinci tur 14.45 · DT-TIP-008, DT-MOD-002 ve DT-YER-003 ikişer
  açıkla ilk üçteydi. Alan ve döngü, gizli çeşit ve iç modül, tutamaç
  dönüşümü ve eşitliği için altı çift eklendi. Açık 12 → 6,
  296 kabul, 242 ret, 294 yürütme, 19,23 sn, 0 atlama.
- Üçüncü tur 14.46 · Kalan altı kuralın her birinde bir eksik vardı.
  Belge sırasıyla SOZ-003, TIP-003, TIP-005 ve eşit durumdaki TIP-010,
  TIP-013, BEL-004 tamamlandı. İlk L014 örneği ilgili ikinci cümleye
  de bağlandı, beş yeni çift eklendi. Kapanış için aynı işlevin iç
  bloğu çerçeve ömrünü aşmıyor. Ayırt edici girdide çağıranın dizisine
  yazan ayrı işlev kullanıldı. 109 cümle, 123 açık kod bağı, 64 farklı
  kod, eksik 0. Dokuz maddede birer kod bağını silme kırmızı.
  301 kabul, 247 ret, 299 yürütme, 17,81 sn, 0 atlama.

Bölüm 4 seçili koşumu 143 sn, rc=2, atlama 0, HIZ175. Bölüm 5 ve
6 için seçili koşumlar 6 ve 9 sn, rc=2, atlama 0. Yeni mk eklendiği
için KAPI_YUZEY_HARITASI güncel değil. Paralel koşum ekine göre en
son yenilenecek. Kayıt, kapsam ve tarif denetimi 4 sn, rc=0.
- Kapsam denetimi 14.50 · Yalnız tip parçası olan MOD-002.10 ve
  BEL-002.13'e yürütülen çift de eklendi. Altı kaynak numarası ve
  tip eşleşmesi, 46 anahtarın dökümü, işlev parametre sırası, kullanılmayan
  yük ve sayısal sınırlar eklendi. Geçerli başka numarayla açıkça
  yazılmış kaynak tipi uyuşmazsa T001, sabit olmayan numara CP004.
  Bozma sonucu tek yürütmeyi kaldırmak ve bir belge örneğini sahipsiz
  bırakmak kırmızı. 500 maddede 318 kabul ve 264 ret, 316 yürütme,
  18 beklenen panik, 11 bozma testi, 23,97 sn. Yeni 111 örneğin ve
  belgedeki 153 örneğin tamamı en az bir maddeye bağlı.

İlk kapanış denetiminde belge154 için örnekler dizin kaydı ve
`--dosya`, sabotaj158 için bayat envanter görüldü. Üç belgenin taban
içeriği bellekte okunarak belge154'ün aynı yedi hatası doğrulandı.
`tests/belge154/sabotaj.py` ayrı koşuldu, rc=0. Kapi178 10 test ve
4 bozma, dil tanımı ve belge bağları geçti.

## Teslim ölçümleri

- 14.51 · `tools/sabotaj/denetle.py --yaz` yalnız bu dalgadan altı
  aday ekledi. Dördü tanı biçimi, ad ve çıktı metni dönüşümleri.
  İkisi ret örneği üretimi. Araç dolaylı çağrılarda adet doğrulayamıyor.
  `make -j1 uretilenler_yenile` 65 türevden yalnız kapı yüzeyini
  değiştirdi. Sayı 464 → 465. Üretilenler denetiminde 0 bayat dosya.
- 14.52 · Kapanışta uygunluk kapısı 22,16 sn. İki bağımsız TSV
  özeti bayt bayt aynı. 1733 ayrı bağ ve 583 özet satırı. 297 çıkış 0,
  bir çıkış 7, 18 SIGABRT. Tanımın ilk 73632 baytı tabanla aynı.
  `calistir_dil_tanimi` 40 kural, 153 doğrulama, 173 ret/kabul
  çifti ve modüllerle 350 hüküm. `calistir_kapi_kayit` 1188 canlı
  satır, 1043 farklı kapı. `calistir_kapi178` 10 test ve 4 bozma.
  `calistir_kapi_kapsam` 631/631. `calistir_tarif_tasinabilir`
  206 dosya. `calistir_sabotaj158` 23 test, 1082 kayıt, 355
  çözülemeyen kayıt, 0 hata. Geniş takımın ölçüm kaydı bulunmadığından
  yerleşim ve yaş doğrulanmadı. Bu takımı başlatmadım.
- `make -j1 -f tests/drivers/Makefile.drivers lint` 10 sn, rc=0.
  İlk kapanışta belge envanterine mükerrer satır koyduğum için
  belge bağları ve seçici durdu. Envanter yalnız kök ve belgeler
  altındaki yeni Markdown dosyalarını kabul ediyor. Tanım zaten
  codex85'te kayıtlı. Bu nedenle codex239_belgeler.tsv, 171'deki
  gibi yalnız başlık içeriyor. Düzeltmeden sonra 160 belge,
  58 tarihsel/dış ad ve 40 kısa ad geçti.
- `calistir_belge154` doğrudan tekrar 5 sn, rc=2. Yalnız
  C239-003'teki yedi taban hatası kaldı. C239-002 için üç ayrı
  ölçümde de bölme sayaçları tabanda ve çalışma dalında 0/0/1.
  Bu iki bulgu derleyici ayrışmalarından ayrı tutuldu.
- 14.56 · Yenilemeden sonra `make -j1 test_secili TABAN=h0/k119-onar`
  224 sn, rc=2, atlama 0. QEMU BELGE15 8 kaynak ve 178 komut,
  `calistir_chatgpt_kopru` dil kartı + 323 sürücü testi geçti. Ek
  dalga99 biçim testiyle 325 CHATGPT_DOGRULA OK satırı sayıldı.
  Belgeler, dil tanımı, kapı kaydı, seçici, sabotaj158 ve senaryo167
  sonrasında konak şemsiyesi yine yalnız HIZ175'te durdu. Dolayısıyla
  uygunluk kapısı ayrıca doğrudan ölçüldü.
- 14.57 · Görev commit'ine göre 22 yol izinli. Dal değişmedi,
  tam takım, geniş takım, dayanıklılık takımı, push ve PR yok.
