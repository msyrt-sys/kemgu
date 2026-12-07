# Dalga 23 · bulgular

## Bölüm 1

- İlk taramanın ikinci açılış süresi turunda dış `timeout` 154 sn'de
  rc=124 verdi. İç kâhinin günlüğü self-host medyanını
  host 955,9 ms, konuk 771,0 ms ve 6 başka QEMU olarak kaydetti.
  Mevcut 900 ms eşiğini aşan bu çekişmeli ölçüm, 1.200 sn'ye kadar
  sakin ortam beklemesine girdi. Dış zaman sınırı karar verilmeden
  koşumu kesti. Bu tur kapının kendi kırmızı kararı olarak sayılmaz.
- Üçüncü turda aynı sarmalayıcı yine 154 sn'de rc=124 verdi.
  Self-host örneği host 954,3 ms, konuk 778,7 ms ve 7 başka QEMU.
- Tekrarlanabilir tarama aracı `tests/drivers/dalga23_yuk.py`,
  her açılış örneğini 18 işçiyle başlatır. Mevcut kâhinin sakin
  ortam bekleme olayı gelirse işçileri durdurur. Kâhinin karar
  eşiği kaynakta 900 ms ve aynen uygulanır.
- Sarmalayıcı fikstürü üç başarılı çıkış ile üç olaylı rc=7 çıkışını
  doğru kaydetti. Toplam rc=1, olaylı koşumların tamamında
  `sakin_tekrar=1`. Bu yalnız sarmalayıcının çıkış kodu ve olay
  kaydını doğrular. Dört saniyelik bu deneme IPv4 parça taramasıyla
  çakıştığı için o kapının ölçümleri ayrık koşumda tekrar alınacak.
- Olayı yoksayma sabotajı geçici kaynak kopyasına uygulandı
  (`grep -Fc` sonucu 1). Sağlam sürümün fikstürü rc=0, sabotaj rc=1.
  İlk self-host satırında beklenen `sakin_tekrar=1` yerine
  `sakin_tekrar=0` geldi. İki fikstür koşumunda CPU yükü sıfırlandı
  ve üretilen derleme nesnesi bulunmuyor.

### İlk yük taraması

Yük altında 72 tur yapıldı. 70 kapı kararı başarılı, iki dış zaman
sınırı sonucu ayrı gösteriliyor. ARM günlüklerindeki 30 atlama satırı
üst bellek alt senaryosuna ait. KVM zaman ve SMP kapıları çalıştı.

| Kapı | Tur | Kırmızı | Dış sınır | Atlama satırı | Sn |
|---| ---: | ---: | ---: | ---: | ---: |
| `calistir_x86_usb_cikar_tak` | 3 | 0 | 0 | 0 | 50.0–65.3 |
| `calistir_bm_x86_smp_saglamlik` | 3 | 0 | 0 | 0 | 40.2–73.9 |
| `calistir_bm_x86_acilis_suresi` | 3 | 0 | 2 | 0 | 97.2–154.0 |
| `calistir_bm_x86_ag_l3` | 3 | 0 | 0 | 0 | 111.0–123.8 |
| `calistir_bm_x86_smp_tik` | 3 | 0 | 0 | 0 | 52.7–58.7 |
| `calistir_x86_usb_matris` | 3 | 0 | 0 | 0 | 74.7–75.9 |
| `calistir_bm_x86_smp_surec_boru` | 3 | 0 | 0 | 0 | 73.5–78.7 |
| `calistir_bm_x86_tcp_verim_self_olcekli` | 3 | 0 | 0 | 0 | 109.9–116.2 |
| `calistir_bm_x86_program15` | 3 | 0 | 0 | 0 | 62.1–69.5 |
| `calistir_bm_x86_usb_hub` | 3 | 0 | 0 | 0 | 76.2–80.0 |
| `calistir_x86_rtc_fat` | 3 | 0 | 0 | 0 | 30.8–34.2 |
| `calistir_x86_usb_cok_uc` | 3 | 0 | 0 | 0 | 32.4–39.3 |
| `calistir_bm_x86_smp_tlb` | 3 | 0 | 0 | 0 | 101.7–112.1 |
| `calistir_bm_x86_ntp` | 3 | 0 | 0 | 0 | 19.3–22.8 |
| `calistir_bm_x86_usb` | 3 | 0 | 0 | 0 | 12.1–13.9 |
| `calistir_arm_zaman_orani` | 3 | 0 | 0 | 15 | 23.6–29.1 |
| `calistir_bm_x86_guc` | 3 | 0 | 0 | 0 | 58.3–64.5 |
| `calistir_bm_x86_smp_ap` | 3 | 0 | 0 | 0 | 58.0–59.1 |
| `calistir_bm_x86_usb_ag` | 3 | 0 | 0 | 0 | 183.9–202.7 |
| `calistir_bm_x86_tcp_kayip` | 3 | 0 | 0 | 0 | 292.2–315.2 |
| `calistir_arm_smp_saglamlik` | 3 | 0 | 0 | 15 | 27.1–31.2 |
| `calistir_bm_x86_ag_parca` | 3 | 0 | 0 | 0 | 24.5–25.2 |
| `calistir_bm_x86_tcp_temel` | 3 | 0 | 0 | 0 | 66.3–68.5 |
| `calistir_bm_x86_nic_matris` | 3 | 0 | 0 | 0 | 162.7–163.4 |

### Ayrık tekrar

| Kapı | Önce kırmızı | Önce dış sınır | Sonra kırmızı | Sonra dış sınır |
|---|---:|---:|---:|---:|
| Açılış süresi | 0/3 | 2/3 | 0/3 | 0/3 |
| IPv4 parça | 0/3 | 0/3 | 0/3 | 0/3 |

Açılış turu, C ve self-host için ardışık iki kâhin koşumu içeriyor.
Ayrık ortamda altı ilk örneğin tamamı 900 ms altında kaldı.

| Derleyici | Tur | Host medyanı (ms) | Konuk medyanı (ms) |
|---|---:|---:|---:|
| `kemgu` | 1 | 610.3 | 549.1 |
| `kemgu` | 2 | 616.5 | 554.8 |
| `kemgu` | 3 | 597.6 | 534.7 |
| `codegen` | 1 | 776.1 | 669.5 |
| `codegen` | 2 | 844.7 | 704.4 |
| `codegen` | 3 | 774.1 | 677.4 |

IPv4 parça ayrık süreleri 24.42, 24.63, 24.43 sn.
Kontrollü SIGTERM denemesinde sarmalayıcı rc=130 döndürdü
ve çalışan yapay kapı süreci kapandı.
