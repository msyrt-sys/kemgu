# Dalga 210 ilerleme

Başlangıç 30 Aralık 04.05 TSİ. h0/k118-onar c2c4ee981, görev 0e15387cd.
Seri çalışıyorum. Seçimin tam takıma genişlediği bölümlerde son ek gereği
yalnız ilgili kapılar çalıştırılır.

1. Taban derlemesi ve ARM kabuk kapısı geçti. İki TCG konuğunda 16 sınır,
   sekizer sıcak çocuk doğrulandı. x86-64 2.134.050, ARM64 439.127 komut.
   İlk eklenti çağrısında dosya adı QEMU seçeneği olarak yorumlandı,
   yol anahtarıyla düzeltildi. Seçici test_tumu verdi.

2. ARM64 kabuk ve TCG 223.821 komut. x86-64 ilk sürüm 105.820,
   calistir_ipc207 20 pencere, 2/4 vCPU, dört bozma, 45 sn, atlama yok.
   Sabit beş yaprağı da koruyunca x86-64 64.100. Her iki eşik geçildi.
   Seçici test_tumu verdi. PCID etkinliği kanıtlanmadı, CR3 sırası korundu.
   Önceki iki kaynak sınamasının çağrı kalıbı yeni imzalara uyarlandı.

3. İlk PC denemesinde açılış istemi sonuç sanıldı. Console ile açılışı
   bekleyince 6,18 sn içinde iki mimaride QMP 2 vCPU, 12 kirletme ve
   iki canlı PID doğrulandı. Ortak RX, ayrı 520/4610 RW sayfa, koruma,
   çekirdek erişimi ve derlenmiş TLB sırası geçti. Seçici test_tumu verdi.
