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
