# Dalga 236 ilerlemesi

30 Aralık 2026 TSİ. Taban 10cf87887, görev 3f2ab6808. Paralel koşum
eki gereği seçici önce çalıştırmadan sorgulanır. Tam, geniş ve dayanıklılık
takımları yok. Elle koşulan programlar sinirli.sh altında.

- 14.34 · 1. Hazırlık 24 sn, ilk VirtIO ölçümü 32 sn, ikisi de rc=0.
  16 MiB/yön, 1000 kısa bağ, 0 kayıp, dört bildirim bozması reddedildi.
  LLVM ve llvm-objdump dökümü x86_64'te 20, ARM64'te 24 işlev gösterdi.
  İlk ARM denemesi yalnız x86 simgesi aradığı için durdu. İki giriş adıyla
  denetlendi. Seçici 3f2ab6808 için test_tumu önerdi, çalıştırılmadı.
- 14.38 · 2. Yerinde soket alanları ve salt okuma. x86 dökümünde 20 → 8
  işlev. VirtIO 4,0070 / 7,0870 komut/bayt, kısa 55157, 30 sn, rc=0.
  E1000 kayıp, tekrar, sırasızlık ve 50000 sağlama örneği 9 sn, rc=0.
  Oku gövdesi 0, yanlış sahip 30, hatada erken yazma 32, sarma 33,
  tüketim 34, pencere 35. İlk test adres dönüşümü E002 verdi, geçerli
  gösterici dönüşümüyle yeniden derlendi. Seçici test_tumu, koşulmadı.
- 14.41 · 3. Kurulum, yankı, kapatma 16 ayrı üçlüde sırasıyla 59151,
  40665, 8206 → 37833, 16743, 6932 komut (iki kez 6 sn). 1000 kısa
  bağda yön başına 30907, ag_tcp_adim 5,89 milyon (32 sn). Zamanlayıcı
  bozmaları 42–49, aygıt reddi 51, uygulama 52, sayaç 55 (2 sn, rc=0).
  İlk derleme T002 verdi, koşullu blokla düzeltildi. Seçici test_tumu.
- 14.43 · 4. QEMU E1000, 1/8/32 açık bağ, her düzeyde 256 ayrı yankı.
  Toplanan TCP simgeleri 8649/21902/78981 → 6590/6599/6590 komut.
  Her düzeyde QMP sayımı, sıra ve içerik geçti, sonunda 0 açık yuva.
  İlk derlemede sola kaydırmanın tipi açık yazıldı. Kova çakışması ve
  yüksek bit dahil 7, yeniden uyanma ve saat için 3 yeni bozma. Kayıp
  7 sn, çoklu 6 sn, 26 derlenmiş bozma 4 sn. Seçici test_tumu.
- 14.45 · 5. Üç taban ve üç ilk tur, VirtIO 16 MiB/yön + 1000 kısa
  istek (30–32 sn/koşum, rc=0, SHA-256 eşit, kayıp yok). Ortanca
  4,3798 / 7,2797 / 8929 / 61613 → 3,9990 / 7,0934 / 5976 / 29946.
  Linux imajı yok. Payda Dalga 213, yerel çekirdek verilirse araç aynı
  koşuda ölçüyor. Seçici test_tumu, çalıştırılmadı.
- 14.45 · 6. calistir_ag236 rc=0, 18,93 sn. Dört olumlu program, 26
  derlenmiş bozma ve 15 sayaç bozması. Aynı sayaç denetimi taban ELF'iyle
  rc=1, kısa 51933, 32 bağ 80813. Seçici test_tumu, çalıştırılmadı.
- 14.47 · Ek 2. 16 MiB gönderme 7,0934 → 5,8133. Dolu TX halkasında
  sk_veri 6882054 → 34528, ag_kopya_topla alışta 11801834 → 10767509,
  gönderimde ag_tcp_paket 1393436 → 886578. ag_tcp_girdi adres okuması
  %1,94 kaldığı için geri alındı. Çoklu 6 sn, VirtIO 30 sn. Harita kaydı
  ve kapsam geçti, 214 hedef seçildi, paralel ek gereği topluca koşulmadı.
- 14.54 · Ek 3. Adresleri ilerleten sağlama döngüsü pahalılaştı,
  birleştirilmiş IPv4 çözümünün kazancı %3'ü bulmadı. İkisini çıkardım.
  IPv4 yazımında iki simgenin toplamı 5998794 → 4501974. Son üç ölçüm
  97 sn, ortanca 3,9340 / 5,7406 / 5888 / 30152, 0 düşen. Kurulum,
  yankı ve kapatma 37199 / 15683 / 6936 (7 sn). İlk genişletilmiş kapıda
  testin soket hata kodu ve UDP port türleri T020/T001 verdi. Düzeltilince
  6 olumlu ve 34 bozma beklenen kodlarla geçti (7 sn). Kısa kapının komut
  sınırlarını son ölçümlere göre daralttım. ARM64 imajı 26 sn, rc=0.

## Kapanış · 14.58 TSİ

[Bulgu ve tekrar komutları](../../docs/drivers/codex236_bulgular.md).
Süreler make çağrısı için saniye. Sürücü hedefleri
`make -j1 -f Makefile -f tests/drivers/Makefile.drivers` ile çalıştı.
ARM imajı üretildikten sonra onu kullanan kapılara `D84_ARM_HAZIR=1`
verildi. Aktarım 213’te yalnız bu çalışma ağacında x86 QEMU çağrıları
kilitle sıraya alındı. Aynı anda en çok iki QEMU kullanıldı.

| Kapı | rc | sn |
|---|---:|---:|
| calistir_ag236, sıcak | 0 | 21 |
| calistir_ag236, boş önbellekler | 0 | 46 |
| calistir_ag230 | 0 | 7 |
| calistir_ag227 | 0 | 13 |
| calistir_aktarim213 | 0 | 20 |
| calistir_ag104 | 0 | 43 |
| calistir_ag105 | 0 | 37 |
| calistir_ag199 | 0 | 19 |
| calistir_kem_os_arm_ag | 0 | 285 |
| calistir_arm_oturum104 | 0 | 61 |
| calistir_sabotaj158 | 0 | 3 |
| calistir_kapi_kayit | 0 | 4 |
| calistir_kapi178 | 0 | 3 |
| calistir_kapi_kapsam | 0 | 1 |
| calistir_uretilenler | 0 | 5 |
| calistir_belge_baglari | 0 | 1 |
| calistir_tarif_tasinabilir | 0 | 0 |
| lint | 0 | 9 |
| calistir_chatgpt_kopru | 0 | 72 |
| calistir_kapi_secici | 0 | 11 |

Yeni kapı kendi sayacıyla 19,46 ve 44,92 sn. 6 olumlu, 34 derlenmiş
bozma ve 15 sayaç bozması. Taban imajını son sınırlarla tekrar denedim,
14 sn, beklenen rc=1. Kısa 54862, 32 bağda 80863 komut. Köprü kart ve
323 testi geçti. 213 kayıp, bozuk sağlama, yinelenen ve sırasız kesitleri
sınadı. 105 iki mimaride 16 açık akış gördü. ARM64 DHCP, ARP, ping, TCP
1 MiB ve HTTP geçti. Dalga 56’nın 123 örneği de geçti. C230-001 bu
tabanda tekrarlanmadı. Kapı atlaması veya yeni C236 kusuru görülmedi.

Haritaya giren dosyalar commit edildikten sonra 1188 canlı satır,
1043 kapı ve 631 çağrı doğrulandı. Seçici son durumda 214 hedef verdi.
Paralel ek uyarınca `test_secili` toplu çalıştırılmadı. Tam, geniş ve
dayanıklılık takımı koşulmadı. Teslim takımı entegrasyonda.

`python3 -B -X utf8 tools/sabotaj/denetle.py --yaz` 3 sn, rc=0.
Envanter değişmedi. 1076 kayıt, 349 statik olarak çözülemeyen aday,
sıfır hata. Geniş takım kaydı olmadığından yaşı ve kaynak farkı bilinmiyor.
`make -j1 uretilenler_yenile` 5 sn, rc=0. Tek değişiklik yüzey haritasında
464 → 465. 65 dosya güncel. Lint uyarısız. Görev dosyası korunarak yalnız
yerel commit atıldı.
