# Dalga 279 ilerleme

31 Aralık 2026, TSİ. Başlangıç 02.38, h0/k121 e27680137, görev b35c7efb5.
Tek QEMU, make -j1, /home/msyrt/sinirli.sh. Seçimi her bölümde önce
python3 -B tools/kapi/kapi_secici.py --taban h0/k121 ile incele.
Yalnız dar seçimde make test_secili TABAN=h0/k121 çalıştır.
Paralel koşum eki gereği üç takım da çalıştırılmadı.

- 1 · 02.41 · calistir_kem_os_arm geçti. TCG iki ilk kare ve ilk olay
  geçti. 34 pencere, 33.674.044 ve 51.825.747 etkin komut. Değişmemiş
  calistir_acilis223 ARM64 çekirdek boyunda kırmızı (2261160 > 2250000).
  İlk seçimde yeni TSV eşlenmediğinden tam takım engellendi.
  TSV tesliminden sonra harita eklendi. test_secili TABAN=h0/k121
  tekrarında 5 hedef geçti (278 sn, 0 atlama).
- 2 · 02.46 · x86_64 TCG bekleme öncesi son blok örneklemesi, gerçek
  ilk kare ve iki bağlı aygıt geçti. 570 bd_sur_sinirli, 25 bd_baglanti_bekle
  geçişi. Kesme dönüşü çağrı sayılmaz. Zorunlu gecikmeler korundu.
  Seçili 5 hedef geçti (137 sn, 0 atlama).
- 3 · 02.49 · TCG ayrıntılı iki izde plan ve sürücü girişleri, ilk kare
  ve ilk olay geçti. NVMe ve AHCI USB penceresinde. Ağ ile ses ilk
  olay sonrasında QMP ile doğrulandı.
