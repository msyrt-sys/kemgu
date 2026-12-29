# Dalga 170 · H1.6

Taban 216591b38, codex/dalga170. 29 Aralık, başlangıç 16.49 (TSİ).
Yalnız yerel, -j1 veya -j2, en çok iki QEMU. Paralel koşum eki uyarınca
takımlar entegrasyona bırakıldı. Seçici yalnız listeleme kipinde denetlendi.
İlk envanter dosyası için bile tek seçim yasaklı tam takımdı.

1. Taban ARM açılışı ve SUREC_TEKRAR=1 ile x86 arka + iş denetimi
   geçti. TCG öncelik dilimleri 100/100 ve 40/160. Envanterde 509
   kayıt var. Saat okumaları başlangıç ve raporlamayı da içeriyor.
2. PID ile sonlandırılan hesaplar sürekli. Doğal dönüş ve süre ölçümü
   aynı kaldı. Öncelik işi aynı işlemciye bağlanıyor. 16.58 itibarıyla
   iki hızda arka + iş, V1 (birer tur), ps/top ve ARM103 geçti.
   Normal TCG'de 100/100 ve 40/160 dağılımı korundu.
3. 17.08. ARM boşta uyku (TCG/GIC2, GIC3 ve KVM), x86 parola,
   altı yuva, kısa dayanım ve iki mimaride kabuk 102 iki hızda geçti.
   Parola kilidi 3000 konuk tiki. Yuva denetimine altı uyuyan PID koşulu
   eklendi, yeniden sınanacak. İki hız normal QEMU ve 20 ms'de 14 ms
   çalışabilen QEMU. İlk 1 milyonluk SMP yoklaması 4 vCPU'da 0,883
   Jain verdi. 0,95 eşiği korunarak yeniden ölçülecek.
4. 17.12. SMP 1/4 vCPU iki hızda geçti. Dört işlemcide 0,9993
   ve 0,9959 Jain, en yüklü vCPU işi 3,805 ve 3,902 kat azaldı.
   32 doğal dönüşlü klavye, x86 izleme (34 ve 100), ARM 103 ve
   104 iki hızda geçti. Görev 43 yavaş kapanışta seri satırı
   bölündü, yeniden sınanıyor. Ağaçta yetim PID kabuk beklemesinden
   önce toplanıyor. D-1128 ile karşılaştırma sürüyor.
5–6. Hız kuralı Dalga 167 ile çalışıyor. 761 Python dosyası temiz,
   doğrudan komutlar ve öncelik çifti için olumlu/olumsuz örnekler geçti.
   QEMU çalışmadan dönen komut deney başarısı sayılmıyor.
8. 17.13. build/kemgu --check ile yetki, yuk, ic_yuk, sinir, temkin
   retleri ve olumlu ikizleri doğrulandı. G006 kap adı Depo ve S ile
   ölçüldü. Tanı TSV değişiminden önce üretim (65/65), lint, 167,
   kayıt, kapsam, bütçe, bağlar, belge154 ve taşınabilir tarifler geçti.
   Dizin türevi yalnız build/d170/tani-dizini.md altında oluşturuldu.
- 17.23. Her iki mimaride ağ 109 (e1000e ve VirtIO, birer tur) ve
  ömür 140 kısa iki hızda geçti. PID yuvaları 1/4 vCPU iki hızda
  doğrulandı. Ağaçta yaprak/yetim/canlı süreleri normal hızda
  872200/930741/896056 µs, yavaşta 1281692/1299623/1285672 µs.
  Görev 43 kapanışı iki hızda temiz, masa 117 iki hızda geçti.
  20 ms dönemli TSC deneyi bir kez 1,398 çıktı. Dönem 17, pay 12 ms
  iken bağımsız öncelik kapısı 0,997 ve 3,990 TSC oranıyla geçti.
  İki kesilmiş oturumun tamamlanmayan çalışmaları yeniden başlatıldı.
- C170-001. ARM 1 vCPU'da 91 → 1 ve 94(0,p,80) → -22. İki hızda
  tekrarlandı. build/d170/duzelt kopyasında 94 iki hızda da 0 döndü.
- 17.29. C170-001 için geçici çekirdek düzeltmesiyle 1/4 vCPU ve
  iki hızda 39 kare, 156 bölge geçti. Eksik C0 kabul edilmiyor.
  VFS kilitleri ve boru ABI 1/4 vCPU iki hızda geçti.
- 17.33. Bozmalarda eski arka, V1, ps, iş, Ctrl+C, öncelik, kabuk
  102, ARM 103 ve 75, erken dönüş yüzünden reddedildi. Aynı ret
  SMP geç örneğinde, üç ağaç eşzamanlamasında, uyku, altı
  yuva, kilitle, izleme 34, masa 103, boşta 106 ve parola denemelerinde
  gözlendi. Tabanda bekle 8 toplanmış yetim için hatalı sonuç bekliyor.
  Ağda eski akış toparlanmayı gördü, kesinti anındaki bağımsız
  gözlemler 2 (hat açık), 0 tik ve yankı yok değerleriyle kırmızı.
  OLCU111 + 100 ms gecikmede iki mimaride 30 ms erken, olay koşulu
  iki hızda yeşil. Tekrarlanabilir arka deneyi için bulgular §7.
- 17.37. Kapı kaydı 980, kapsam 631/631, bütçe, taşınabilir tarifler
  144, belge bağları 150 ve ChatGPT kartı ile 322 sınama geçti.
  C169-007 için kural169 58 geçiş, 41 kitap örneği ve 45 ek ölçümle
  geçti. İki belge türevi DOKUNMA alanında kaldı. Çalışma ağacında
  calistir_belge154, calistir_uretilenler ve lint kırmızı. Lint'in
  bağımsız gövdesi yeşil. build/d170/kopya içinde iki türev yeniden
  üretilince aynı üç kapı ve 65/65 üretim denetimi geçti. Altı satır
  değişen yerel yama için git apply --check başarılı.
- 17.39. 530 satırlık ara envanter, 34 a, 43 b, 439 c ve 14 d.
  Yalnız ELF listesindeki omur86 adı çıkarıldı, girdisay 20 ölçümü
  eklendi. Dokuz taban kâhini QEMU'suz kuralla kırmızı. Ayrı PID
  değişkenleri ve çok satırlı ps için örnekler dahil dört test ve
  762 Python dosyası yeşil.
- 17.43. 4 vCPU arka senaryosu iki hızda geçti. 8042 olmadan
  USB kolunda özgün 15 toplamla 32 PID, heap +0 ve 44786 boş
  çerçeve doğrulandı (188,29 ve 279,35 s). Tek UDP beklemesi 1 ms
  olunca iş 3 ile çıktı. İki dinleyicinin sinyale kadar beklediği
  iş kâhini 47,45 ve 66,62 s ile iki hızda geçti. Son envanter
  173 dosyada 533 satır (36 a, 43 b, 439 c, 15 d). Taban satır
  numaraları, dolu alanlar ve yinelenen anahtarlar denetlendi.
- Kapanış. Senaryo 167 (374 betik, 228 senaryo), kayıt, kapsam,
  bütçe, bağlar, taşınabilir tarif ve köprü yeniden geçti.
  calistir_sabotaj158 819 kayıt, 95 çözülemeyen, 0 hata. Geniş takım
  yaş kaydı yok. Yeni dolaylı kayıt yuk170.py satır 43. Çağrı anında
  her parçanın bir kez geçtiği zorunlu. Tablo yalnız
  `python3 -B tools/sabotaj/denetle.py --yaz` ile yenilendi.
  Son seçim test_tumu olduğu için çalıştırılmadı. 216591b38'e göre
  44 dosya kapsam içinde, git diff --check temiz. Push ve PR yok.
