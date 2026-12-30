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

4. 2 vCPU, 16+16 ısınma ve 2000 tur. QMP boş/canlı/tepe ARM
   3584/1523952/1876080, PC 44400/1738448/1980480 sabit. İlk PC
   ölçümünde ikinci kabuk çağrısında tepe +65584, canlı farkı sıfırdı.
   İki eş uzunlukta ısınma komutundan sonra tepe de birebir aynı.
   Her toplamada ABI sayacı sabit. Seçici test_tumu verdi. 9,52 sn.

5. Yerel Linux imajları, 256 MiB, bir vCPU, üç açılış. İlk ARM64
   KVM denemesi 48.816/76.734 ns. RAM eşitlenince 46.658/75.228 ns.
   İki PC konuğunda aynı 207 sayacı 64.101/312.908 komut. KEMGU'nun
   ikinci sayacı 64.100. x86 KVM konak ARM64 olduğu için koşulmadı.
   Seçici test_tumu verdi. calistir_kesme203, calistir_cekirdek200,
   calistir_hizos186 ve calistir_onbellek197 seri geçti, atlama yok.
