# Dalga 74 bulguları

## Ortak koşucu

20.12 13.36–14.50 arasında beşinci grubun sırada kalma süresi 74 dakikayı geçti. Yük başlamadı. Dört hedef dizinini de tabandaki içerikle build/ altında ayırdım. Böylece son grubun sonucu sonraki onarımlardan etkilenmez. Diğer oturumun kilidi korunuyor.

## Kâhin zamanlaması

- ARM'de CNTVCT örneği seri ve QMP'de aynıydı. İkinci örnek penceresinin duvar süresi VM duraklamasını da kapsıyordu. İki gerçek sınır aşımı ve ayrıca kontrollü 210 ms duraklama bunu ayırdı. Zamanlayıcı kesmesinin kendisi gecikirse konuk da bant dışına çıkabilir. Bu durum hâlâ kırmızı.
- Paket hatasında beklenen çıktı `HATA bilinmeyen komut` satırında bitiyordu. Gerçek seri dosyasında devamı `KABUK_HAZIR` ve `Sistem kapatılıyor.` idi. QEMU S5 kodu sıfırdı. Okuma yarışını kapanıştan önce tam komut yanıtını bekleyerek giderdim.

## G50 için LOOP önerisi

Kâhin sayımı hatalıydı. Pcap zaten QEMU kapanışından sonra okunuyordu. Bir örnekte 1.658.835 ofsetli 1.460 bayt önceki iki paketin parçalarını yeniden gönderdi. Başlangıç sıra numarası yeni olduğu için eski kâhin 136 yerine 135 saydı. Başka bir kayıtta ısınma FIN'i iki kez gönderildi (135/134). En yüksek sıra numarası da yeterli değil. 2.084.906 ofsetli ilk gönderim, 2.083.446 ofsetli ilk gönderimden önce kaydedildi. Konukta ag_tcp_tekrar yalnız başarılı gönderimde, TcpBag.yeniden farkı kadar artıyor. İki akışın ayrı byte kapsamı, tekrar SYN/FIN ve tam eşitlik bu üç durumu ayırıyor. Kayıp enjeksiyonu yakalamadan sonra, sıfır pencere yoklaması bu eşte yok.

## G56 için LOOP önerisi

Özgün “Tüketilen tuş d” bu tabanda yeniden görülmedi. `59bd4f55` zaten HID seçiminin kapanmasını ve PS/2 halka adresini bekliyor. Üç dış zaman aşımında (240 sn, rc 124) ayrı derleyici günlüklerinin altısında da USB_CIK başlangıç adımı yok. Beşinde kullanıcı ELF hazırlığı, birinde UEFI imajı son kayıttı. Bu durum G56 kanıtı sayılmaz. Soğuk kopyada aynı derleyici çıktısına eşzamanlı bağlamadan kaynaklanan 8 hazırlık hatası da ölçüm dışında ayrıca saklandı. Önce ortak araçları kurup QEMU kapılarını sonra başlatmak gerekiyor. G56 açık izlenmeli, yeni tanılarda QMP, konuk seçimi, halka ve donanim ayrı izlenebilir. Konuk USB sürücüsü ve kabuk döngüsü değişmedi.

## ARM aşırı abonelik

20.12 17.34 kilitli `paralel` örneğinde `calistir_arm_smp_asiri` 9/20. turda `ARM KILIT ZAMAN HATA` verdi. CPU 8 ve 9 üzerinde sekiz KVM vCPU, 12,062 sn, 14.460/16.384 yazım, sayaç 14.460, fark 0. Üç çekirdek bitmişti, diğer beşi 1663 veya 1664 işteydi. Konuğun 12 saniyelik canlılık sınırı aşıldı. Çekişme kararı yalnız konak bekleme hatasını tanıyor. Bu ölçümde veri kaybı veya G26'nın fazla parçası görülmedi. İlerleme yavaşlığıyla kalıcı durmayı ayırmak için bilet sahibinin ilerlemesi ve vCPU bekleme süresi birlikte izlenmeli. Kısmi sonuç başarı sayılmadı.

Ardından yapay yüksüz tek kapıda 86 / 69 / 69 saniyede üç kez rc 0. KVM'de 60/60 tam sonuç ve sıfır kayıp. Aşırı abonelikteki 12 sn sınırını ve karar kuralını değiştirmedim.
