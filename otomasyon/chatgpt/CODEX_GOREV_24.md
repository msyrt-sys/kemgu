# CODEX GÖREVİ 24 — Uzun dalga: ölçüm kararlılığı · süreç ve bellek yalıtımı · ağ olgunluğu · USB/depolama · ARM paritesi · açılış

Dalga 1'in kuralları geçerlidir (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5; yeniden oku). Ayrıca:
- Dalga 6'nın QEMU kâhin kuralı (`CODEX_GOREV_6.md` §0): sahte model kanıt değildir; kanıt QEMU'nun bağımsız
  uygulamasından, Linux araçlarından (`fsck.fat`, `mtools`, `curl`, `python3`) ya da gerçek donanım kaydından gelir.
- Dalga 18'in test altyapısı kuralları (`test/calisma_dizini.sh`, `test/kapi_butce.tsv`, kapı haritaları, kapı kaydı).
- **D7c2 (D-926): yapı alanları artık VARSAYILAN GİZLİ.** Başka bir dosya-modülünden erişeceğin alanı tanımında
  `genel` yap; aksi hâlde T045 hatası. `calistir_u045_tavan` kapsam içinde T045 sayar (taban boş).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tüm testler
yalnız bu makinedeki QEMU sanal makinelerinde ve 127.0.0.1 üzerinde koşar; hiçbir dış sisteme yönelmez. Dayanıklılık
testleri kendi kodumuzun hatalı ya da sınır girdilerde doğru davrandığını ölçer.

Bu koşum **insansızdır** (`codex exec`): soru sorma, onay bekleme, durma.

## ⏱ Çalışma biçimi — ÇOK UZUN (24-48 saat normal)
- **Yirmi dört bölüm; sırayla, hepsi zorunlu.** Bölüm bitince rapor yazıp bekleme; hemen sonrakine geç.
- 60 dakika ilerleme yoksa `otomasyon/chatgpt/codex24_bulgular.md`'ye yaz (ne denendi, ne ölçüldü), yapılabileni kapılı
  bırak, sonraki bölüme geç.
- Her bölümün sonunda: (1) kapılar + sabotajlar, (2) ayrı commit (`SURUCU(codex)` / `ALTYAPI(codex)` /
  `KABUK(codex): Dalga 24 bölüm N — ...`), (3) `otomasyon/chatgpt/codex24_ilerleme.md`'ye kısa not.
- **Her 6 bölümde bir (6, 12, 18, 24) ara tam takım:** önce `ls -d build/*.?????? build/kemgu-py.*` artıklarını sil,
  sonra `make -k -j10 --output-sync=target test_tumu_olcum`. Kırmızıda kökü bul; "yük altında aralıklı" diyorsan kapıyı
  TEK BAŞINA en az 3 kez koş ve sonuçları yaz.
- Her sabotajı gerçekten uygula, çıktısını yaz (`grep -c` ile uygulandığını doğrula; sonra ilgili `.o`/ikili `rm -f`).
- Her yeni özellik: POZİTİF şekil + NEGATİF şekil + sabotaj. İki derleyici (C `build/kemgu`, self `build/codegen`) aynı sonucu
  vermeli.
- **Bölüm 24 bitince durma:** "Ek havuz"a devam et.
- Draft PR'ı yalnız en sonda aç: `gh pr create --draft --base main`. **Auto-merge açma, `gh pr ready` yapma**, zorla gönderme.
- İstem dili notu: işlemleri nesnel adlarıyla yaz ("geçersiz girdi matrisi", "sanal makineyi sonlandır", "bozuk çerçeve
  gönder"); kodun ve testin amacı yalnız kendi sistemimizin doğruluğudur.

**Kapsam DIŞI:** derleyici (`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`) — kusur bulursan
`codex24_bulgular.md`'ye **C24-xxx** (en küçük tekrar üretimi + C/self çıktısı) yaz ve etrafından dolan; derleyici
fikstürleri (`test/moduller/`, `test/cg_korpus/`, `test/check_korpus/`, `test/parse_korpus/`, `test/lex_korpus/`);
`LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`; `donanim/tani` dalı; fiziksel makine, root/sudo, iç diske yazma; dış ağ.

---

## 0. Başlangıç durumu (kendin doğrula)
- Dalga 23 (26 bölüm + ek 1-4) ve D-926 bu dalın tabanında. Tam takım ~19 dk, 240 kapı.
- Bilinen aralıklı kapı (LOOP G50): `calistir_bm_x86_tcp_kayip` yük altında konuk yeniden iletim sayısı 132, pcap 131.
- Dalga 23 Bölüm 2 takım süresi hedefi (≤16 dk) tutmadı: ~17 dk 20 sn.
- Dalga 23 ek havuz 5 (açılış süresi) yapılmadı.

## A. Ölçüm kararlılığı
### Bölüm 1 — G50: `tcp_kayip` konuk/pcap yeniden iletim sayısı
Kâhinin sayımı neden ±1 kayabiliyor? (Son paket uçuşta mı, pcap kapanmadan mı sayılıyor?) Olaya bağla; iddiayı
gevşetme. Yük altında 10 koşum önce/sonra.
### Bölüm 2 — Yük altında tam tarama (Dalga 23 Bölüm 1'in tekrarı, yeni kapılarla)
Dalga 23'te eklenen tüm QEMU kapılarını yük altında 3'er kez koş; aralıklıları kökünden onar.
### Bölüm 3 — Takım süresi ≤ 16 dk
Önce/sonra 3'er ölçüm; doğruluk iddiası gevşetilmez.

## B. Süreç ve bellek yalıtımı
### Bölüm 4 — Geçersiz bellek erişimi yapan kullanıcı süreci
Kullanıcı programı çekirdek adresine, eşlenmemiş adrese, salt-okunur sayfaya yazmaya çalışır: süreç sonlanır, kabuk
anlamlı mesaj basar, çekirdek ve diğer süreçler çalışmaya devam eder. x86 ve ARM.
### Bölüm 5 — Sistem çağrısı argüman doğrulaması
Her sistem çağrısı için geçersiz girdi matrisi (boş/çekirdek/eşlenmemiş işaretçi, aşırı uzunluk, negatif boy):
hata kodu döner, çekirdek kararlı kalır. Tablo + kapı.
### Bölüm 6 — Kaynak sınırları
Süreç başına açık dosya, bellek ve süreç sayısı sınırı; aşılınca anlamlı hata. Sızıntı yok (açılış/kapanış döngüsünde
heap ve çerçeve sayısı sabit).
### Bölüm 7 — Ctrl+C ve süreç ağacı
Ön plandaki boru hattında Ctrl+C tüm hattı sonlandırır; arka plan işleri etkilenmez; yetim süreç kalmaz.

## C. Ağ olgunluğu
### Bölüm 8 — Birden çok eşzamanlı TCP bağlantısı
Kabuktan aynı anda 8 bağlantı (yerel eşlere); adil ilerleme, doğru kapanış, tablo boşalır.
### Bölüm 9 — DHCP kira yenileme ve ağ kopması
Kısa kira süresiyle yenileme; bağlantı kopup gelince adres yeniden alınır. Konaktaki Python DHCP eşi ya da slirp.
### Bölüm 10 — HTTP/1.1 kalıcı bağlantı
`indir` ve `sunucu http` için keep-alive; aynı bağlantıda birden çok istek; zaman aşımı.
### Bölüm 11 — Bozuk çerçeve dayanıklılığı
Konaktan bozuk Ethernet/IPv4/TCP/UDP çerçeveleri gönderen deterministik üreteç (tohumlu, kayıtlı); çekirdek düşmez,
sayaçlar artar, geçerli trafik sürer.

## D. Depolama ve USB
### Bölüm 12 — USB depolama yazma başarımı ve doğruluğu
64 MiB yazma/okuma süresi (önce/sonra), SHA-256. Toplu aktarım boyutunu ölç, iyileştir.
### Bölüm 13 — USB seri (CDC-ACM) sürücüsü
QEMU `usb-serial` ile; kabukta `seri` komutu; iki yönlü veri, kâhin konakta.
### Bölüm 14 — FAT32 bütünlük denetleyicisi
Kabukta `fsck` (salt okuma + onarım seçeneği): kayıp küme zinciri, çapraz bağlı küme, boy uyuşmazlığı. Kâhin:
`fsck.fat` ile aynı bulgular.
### Bölüm 15 — Disk dolu ve kota
Disk dolarken yazma anlamlı hatayla durur; dosya sistemi tutarlı kalır.

## E. Kabuk ve araçlar
### Bölüm 16 — Kabuk betiklerinde koşul ve döngü
`eğer`/`iken` benzeri minimal yapılar, betik argümanları (`$1`), çıkış kodu.
### Bölüm 17 — `duzenle`: kopyala/yapıştır, çoklu tampon
### Bölüm 18 — `top`/`ps` iyileştirmesi
Süreç başına CPU payı, bellek, durum; QMP ile doğrulanan sayılar.

## F. ARM paritesi
### Bölüm 19 — Dalga 23 kabuk/araç özelliklerinin ARM'da envanteri (Bölüm 21-22'nin devamı)
### Bölüm 20 — Eksikleri ortak kodla ARM'a taşı; ARM QEMU (KVM) kapıları

## G. Açılış
### Bölüm 21 — Açılış süresi
`calistir_bm_x86_acilis_suresi` self-host medyanını düşür (sınır 650 ms); profil + önce/sonra.

## H. Teslim
### Bölüm 22 — Kullanıcı kılavuzu güncellemesi (her örnek bir kapıda koşulur)
### Bölüm 23 — Sabotaj envanteri
### Bölüm 24 — İki ardışık tam takım + yük taraması; `codex24_ilerleme.md`, `codex24_bulgular.md`; draft PR.

## Ek havuz (24 bölüm bitince sırayla)
1. Ağ: IPv4 yönlendirme tablosu (birden çok arayüz) ve `rota` komutu.
2. Kabuk: dosya adı joker genişletme (`*.txt`).
3. Ekran: Türkçe klavye düzeninde tüm özel tuşlar (AltGr) kâhini.
4. USB: hub arkasında sıcak takma/çıkarma.
5. Bellek: kullanıcı süreci yığın taşması koruması (koruma sayfası).
