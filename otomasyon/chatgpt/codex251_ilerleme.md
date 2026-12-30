# Dalga 251 · yerel koşum

Taban dc1336e62, ebeveyni h0/k120 (973a9b0c1). Tek QEMU, make -j1 veya
-j2, üretilen programlar sinirli.sh içinde. Paralel koşum ekine uyarak
seçicinin önerisini önce `python3 -B tools/kapi/kapi_secici.py --taban dc1336e62`
ile denetledim. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

- [x] 1 · 19.18–19.25. ARM64 TCG, KEMGU 24 pencere, Linux 5 × 24.
  Her açılışta iki imaj fsck temiz. İlk FAT fikstüründe mkfs hizalamasını
  BPB'den okudum. DTB ile çakışan imajı taşıdım. Uzun adların geçici
  dizileri 16 MiB yığına sığmadı, ölçüm konuğunda 48 MiB kullandım.
  ext2 5000 yazma ve silme doğrudan blok sınırı verdi. Listeye girdi
  eklemeyen sürücü bozması HATA251 ext liste. Seçici test_tumu önerdi.
- [x] 2 · 19.25–19.26. Aynı ilk fikstürde ext2 D1 açma 37.929 → 35.003,
  FAT32 D5000 silme 50.369.878 → 35.828.862. Göreli ve mutlak bağ, üst
  dizin, nokta, ELOOP ve yazılan bayt denetimleri eklendi. 24 pencere ve
  iki fsck geçti. boz251 0–3 üç bulunamadi, bir bozuk zincir verdi.
  Seçici test_tumu önerdi.
- [x] 3 · 19.26–19.28. Dolu bitmap baytlarını geçmek ext2 D1 oluşturmayı
  1.260.273 → 984.789 komuta indirdi. FAT32 D1 oluşturmada tekil bayt
  sınaması 3.374.248, sıfır grubunu karşılaştırma 704.752. İlk FSInfo
  denetimi D100'ün 302/304 dolu yuvasını hesaba katmıyordu. Üç yuvalı
  yeni adın dizin uzatması ve silmeden sonra kalan kümesi de denetleniyor.
  İki fsck, 24 pencere, boz251 4–6 ilk bos, FSInfo, FSInfo. Seçici test_tumu.
- [x] 4 · 19.28–19.29. ASCII ext2 adları, D5000 liste 33.738.997 →
  6.507.152 komut. Kısa FAT adayını büyük harfe çevrilmiş yeni metin
  ayırmadan karşılaştırma, D5000 oluşturma 53.318.825 → 35.695.658.
  24 pencere, iki fsck ve boz251 7–9 bozuk UTF8, cakisma, katlama.
  Seçici test_tumu önerdi.
- [x] 5 · 19.29–19.38. İz konuğunda 48 MiB yetmedi. 336 MiB yığınla
  50 ayrı tohum × 1000 adım geçti. Her dilimde üç imaj ve ham iz cmp
  eşit, altı fsck temiz. ext2 212.330 yazma ve 77.662 boşaltma,
  FAT sektör 137.887 yazma ve 84.092 boşaltma. Tekrar oynatma geçti.
  Bağımsız modelle 100 adım (38 oluştur, 40 oku, 22 sil) ve iki sürümde
  24 pencere, karma FAT ve seyrek önek geçti. Seçici test_tumu önerdi.
- [x] 6 · 19.38–19.39. calistir_fs251 6,77 sn geçti. 19 bozma
  reddedildi. ext2 D1 açma tavanını geçici olarak 1 yapınca make
  beklenen 23.608 komutta kırmızıya döndü. Seçici test_tumu önerdi.
  Son fikstürle beş Linux tekrarı ve on fsck geçti. İlk turun en yüksek
  üç oranı FAT D1 silme 13,48, ext2 D100 silme 11,62 ve oluşturma 10,93.
- [x] Ek 2 · 19.39–19.40. ext2 blok ve FAT dizin kopyası toplu,
  seyrek son sıfır. ext2 D100 oluşturma 1.108.694 → 487.032, silme
  838.178 → 216.467. FAT D1 silme 609.377 → 577.691, 2048 baytlık
  FSInfo grubu ile 510.621. 5 bozma (5,6,10–12), iki fsck ve
  calistir_fs251 6,80 sn geçti. Seçici test_tumu önerdi.
- [x] Ek 3 · 19.40–19.44. İkinci turun ilk üç oranı FAT D1 silme
  11,29, ext2 D5000 açma 7,00 ve D100 oluşturma 4,80. Tam FAT grubunu
  kopyasız denedim. ext2 aramasında her girdide metin karşılaştırması
  5.427.471, hedefi bir kez baytlara çevirme yaklaşık 4,02 milyon.
  Bitmap geçişinde eski bitler korunuyor. FAT uzun adında ikinci tarama
  kalktı. D5000 oluşturma tek başına bu adımla %4,34 daha ucuz.
  Aynı son ölçüm programıyla taban ve üç tur, 8 fsck, 17/17 sürücü
  bozması ve calistir_fs251 (21 bozma, 5,98 sn) geçti. Seçici test_tumu
  önerdi. calistir_aygit247 18 sn (103 bozma), calistir_kem_os_arm 24 sn.
- [x] 19.46. Harita satırlarının işaret ettiği dosyalar commit'lendikten
  sonra önizleme 220 hedef seçti. Paralel koşum kuralıyla bu geniş
  seçimi çalıştırmadım. calistir_kapi_kayit, calistir_kapi178,
  calistir_kapi_kapsam ve calistir_tarif_tasinabilir geçti.
  İlk belge denetiminde dalga raporlarını envantere fazla yazmıştım.
  Araç yalnız kök ve belgeler/ Markdown dosyalarını kapsıyor. Bunlara
  ekleme olmadığı için envanterde yalnız sütun başlıkları kaldı.
- [x] 19.44–19.50. f9872d63d ile son 50 × 1000 adım, tek QEMU.
  Her dilimde iki sürümün üç imajı ve yazma izi cmp eşit. 300 çıkış
  fsck temiz. Python modeli 13.094 oluşturma, 24.714 okuma, 12.192
  silme hesapladı. 50 dilimde de iki FAT ile debugfs ad ve içerikleri
  modele uydu. 945.652.504 bayt ham izde 212.330 + 137.887 yazma
  ve 77.662 + 84.092 boşaltma. Tekrar oynatma ve ilk turla her
  tohumun olay sayıları eşit. calistir_belge_baglari tekrar geçti.
- [x] 19.50–20.00. calistir_bm_x86_disk 393 sn, tek işçi. GPT, MBR,
  iki BOT, kesintiden sonra temiz açılış, 21 güç kesme ve üç aygıtta
  64 MiB yazma / tekrar okuma, SHA-256 ve fsck geçti. mdir kurulu
  olmadığı için LFN dış denetimi fsck.fat -nl ile yapıldı.
  calistir_bm_x86_kabuk_tahliye 148 sn, 150 tur, dört tahliye, kabuk
  2.197.696 → 2.197.696 bayt, süreç artışı 0. calistir_chatgpt_kopru
  kart ve 323 test 50 sn geçti. ARM kapısında RAM en çok 1 GiB
  olduğundan isteğe bağlı üst bellek adımı atlandı.
- [x] Kapanış · 20.00–20.01. python3 -B tools/sabotaj/denetle.py --yaz
  envanteri değiştirmedi. make -j1 uretilenler_yenile yalnız
  belgeler/KAPI_YUZEY_HARITASI.md dosyasını yeniledi. Üretilen dosya
  son ayrı commit'te. calistir_sabotaj158 2 sn, calistir_kapi_kayit
  2 sn, calistir_kapi178 3 sn, calistir_kapi_kapsam 1 sn,
  calistir_uretilenler 5 sn (65 güncel), calistir_belge_baglari 1 sn,
  calistir_tarif_tasinabilir 1 sn altı, lint 8 sn. Her biri exit 0.
  Sabotaj envanteri 1.139 kayıt, 410 statik olarak çözülemeyen aday,
  0 hata. Geniş takım kaydı olmadığı için yerleşim, yaş ve kaynak
  farkının doğrulanamadığı uyarısı var. Eksik adlı kapı yok.
  Son seçim 220 hedef. Teslim takımını entegrasyon koşacak.
  git diff --check dc1336e62 temiz, 27 dosya görev kapsamında.
  Derleyici kusuru gözlenmedi. Dal aynı, push, PR ve birleştirme yok.
