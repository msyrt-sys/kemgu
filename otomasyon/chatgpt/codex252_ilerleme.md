# Dalga 252 · Dil kılavuzu

30 Aralık 2026, ARM64 Linux, başlangıç 19.19 TSİ. İlk commit
`22f568a38`, ebeveyn `h0/k120` (`973a9b0c1`). Seçimde görev commit'i
taban alındı. Her seçimden önce liste denetlendi. Paylaşımlı koşumda
tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. **19.28 · Bölümler** — Çay ocağı örneğinde 10 program. Bellek
   sınırıyla `python3 -B tools/belge/ornek_denetle.py belgeler/kilavuz/README.md`
   10/10 çıktı. Kopyada üst sınırı dahil etmek 4 ve çıkış 0 yerine
   5 ve çıkış 1 verdi. `make -j2 test_secili TABAN=22f568a38` iki
   hedefle geçti. Belge 9/9, QEMU BELGE15 8 kaynak ve 178 komut.

2. **Sık hatalar** — On bölümde 10 ret, toplam 11 tanı başlığı.
   Modülde T041 ardından T002 geldi. Örnek denetimi 10 kabul ve
   10 ret verdi. Kopyada tırnakları kaldırınca T001 bekleyen kapı
   çıkış 0 gördü ve düştü. Aynı seçili iki kapı yine geçti.

3. **19.30 · Uygulamalar** — 12 bağımsız giriş ve ortak modül
   köprünün kart denetimine bağlandı. Her birinde bir kabul ve bir ret
   olmak üzere 24 satır karşılaştırması geçti. Dokuzuncu bölüm ile
   duyuru programı arasında yalnız 127.0.0.1 üzerinde 8 TCP aktarımı
   ve bir eksik dosya sınandı. VARSAYIM — Dalga 1 yetki kısıtı nedeniyle
   soketi Python açar. Bayt sayısını yazan ve doğrulayan kod KEMGU.

   Seçili koşum belge envanterinin eksik olduğunu gösterdi. Kayıttan
   sonra bağlantılar geçti. Üretilen yüzey haritası yeni dizini
   içermediğinden seçim orada durdu. Yenileme kapanışta.
4. **19.31 · Karşılıklar** — C, Rust ve Python için 5’er satır.
   Eksi üç bölü iki KEMGU’da −1, Python’da −2 ölçüldü. Seçim
   163 belgenin bağlarını ve 9/9 kolu geçti, aynı haritada durdu.
   Üçüncü bölümden itibaren seçim seri, `make -j1 test_secili TABAN=22f568a38`.
5. **19.31 · İletiler** — C252-001…003 için küçük örnekler, çıktılar
   ve yama önerileri. Üçü de tek tanıyla 1, düzeltmeleri 0 verdi.
   Seçimde 163 belge ve 9/9 geçti, yüzey haritası yenilemeyi bekliyor.
6. **19.32 · Kapı** — Doğrudan çağrı
   `make -j2 -f Makefile -f tests/drivers/mk/252-kilavuz.mk calistir_kilavuz252`.
   `/home/msyrt/sinirli.sh` altında 2,495 sn. Zaman sınırı 60 sn.
   Geçici kopyalarda sekiz bozma da kırmızı. Kalan yerine bölüm
   3/2 çıktısını 3/3 yaptı. İkinci tanıda teklif yerine fiyat,
   T009 yerine T008, yinelenen bölüm, yanlış kod etiketi, bir fazla
   bayt, 08.05 yerine 08.06 ve yanlış kaynak adı ayrı ayrı yakalandı.

   Harita satırları ilgili yollar commit edildikten sonra eklendi.
   Altıncı seçim de yüzey haritasında durdu.

### Ek havuz

VARSAYIM — Bir kılavuzun örneklerini sınama gücüyle ölçtüm.
İlk turda program başına üç derlenebilir bozma, tabloda 24 girdi ve
duyurunun dört ağ girdisi ile 26/36 yakalandı. Tepsi, kasa, fiş ve
mutfak birer bozma yakaladı. Eşitliği kılavuz sırasıyla çözdüm.
- **19.32 · Tur 2** — Tepsiye sıfır, kasaya satış ve sıfır,
  fişe iptal ve ilk numara eklendi. 29 girdi geçti. 32/36 yakalandı.
  Mutfak iki, pay ve teklif birer bozmayı kaçırdı.
- **19.33 · Tur 3** — Mutfakta sıfır, tek kişi ve en düşük geçerli
  fiyat eklendi. 32 girdi, 36/36 yakalama, kapı 2,695 sn.
  Her tur için `python3 -B tests/kilavuz252/boz.py N`, N = 1, 2, 3.

### Girdi denetimi

Her programda eksik, boş, fazla argüman ile LF ve CR içeren iki
girdi denendi. İlk ölçümde 51/60 ret. Raf üç durumda 5 yazdı,
kuyruk, tabela ve duyuru iki satır ayıracını da kabul etti. Yeni
kapı ilk olarak kuyrukta beklenen 1 yerine 0 gördü. Ortak okuma
ve raf düzeltmesiyle 60/60 ret. Sabit dosyada boş yük, gömülü
sıfır, LF ve CR de reddedildi. Toplam 12 TCP aktarımı geçti.

### Kapanış denetimi

- Okunamayan dosyanın çıkışını 0 yapmak, boyut karşılaştırmasını
  kaldırmak, boş yükü ve CR'yi kabul etmek dört ayrı kırmızı verdi.
  Son kaynakla üç tur yeniden 26, 32 ve 36 verdi.
- Yüzey haritası için `make -j2 uretilenler_yenile`, envanter için
  `python3 -B tools/sabotaj/denetle.py --yaz` kullanıldı. Tek yüzey
  belgesi ve envanterde bir aday satırı değişti. Sabotaj158 aracı
  dinamik kopyadaki tekil değiştirmeyi kendi başına çözemiyor.
- `make -j2 -k --output-sync=target -f Makefile -f tests/drivers/Makefile.drivers`
  ile aşağıdaki 11 hedef birlikte geçti. Atlama işareti yok.
  Sabotaj158 geniş takım yerleşim kaydı bulunmadığını bildirdi.

| Hedef | Ölçüm |
|---|---|
| calistir_kilavuz252 | 10 kabul, 10 ret, 32 uygulama girdisi, 60 hatalı çağrı, 12 TCP ve eksik dosya |
| calistir_belge154 | 421 örnek, 169 ret, 176 imza |
| calistir_dil_tanimi | 40 kural, 153 doğrulama |
| calistir_sabotaj158 | 1140 kayıt, 411 çözülemedi, 0 hata |
| calistir_kapi_kayit | 1058 farklı kapı, 1278 canlı satır |
| calistir_kapi178 | 10 test, 4 bozma |
| calistir_kapi_kapsam | 631 çağrı kalıbı, 631 giriş |
| calistir_uretilenler | 65 güncel dosya |
| calistir_belge_baglari | 163 belge |
| calistir_tarif_tasinabilir | 221 dosya |
| lint | Geçti |

### Son seçim

19.35.59–19.50.06 TSİ, `make -j1 test_secili TABAN=22f568a38`,
dokuz hedef. İlk sekiz geçti. Belge bağları, belge kapısı, QEMU
BELGE15 (8 kaynak, 178 komut), ChatGPT köprüsü (kart + 323 test),
kayıt, seçici, sabotaj158 ve senaryo167 (374 betik, 228 senaryo).
Son hedef `calistir_surucu_konak`, Onarım241'de çıktı 2 ile durdu.
[Taban tekrarı ve yama önerisi](../../docs/drivers/codex252_yamalar/C252-004.md)
utf8_ic eksikliğini gösteriyor. Depodaki sınamaya dokunulmadı.
Konak şemsiyesinde bu adımdan sonraki hedefler için başarı iddiası
yok. Kılavuz kapısı doğrudan ayrıca geçti.

### Özet

Altı bölüm ve iki ek tur tamamlandı. 20 ders örneği, 32 uygulama
girdisi, 60 komut satırı reddi, 12 aktarım ve bir eksik dosya.
36 uygulama bozması ve 12 kapı bozması yakalandı. C252-001…003
iletidir, C252-004 tabanda kalan sınama sorunudur.
[Sonuçlar](../../docs/drivers/codex252_bulgular.md) ve
[envanter](../../docs/drivers/codex252_belgeler.tsv).
30 Aralık 19.51 TSİ, yaklaşık 32 dakika. Yalnız yerel commit.
