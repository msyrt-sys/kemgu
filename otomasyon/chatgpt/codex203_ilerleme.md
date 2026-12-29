# Dalga 203 ilerleme

Yerel dal `codex/dalga203`, görev commit'i `57b20decd` (ebeveyn `882bc6ba1`). Saatler TSİ.
Paralel koşum ekine göre tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. 02.34 – 02.37. ARM64 RX/RT, BSP yönlendirmesi, geri okuma ve geri dönüş.
   QMP ile KVM GICv3 ve TCG GICv2/v3 INTID 33. Tabanın 200 kapısı her iki mimaride yeşil.
   Tabanın `smp105.py:50` ve `ag105.py:81` denetimleri kırmızı.
2. 02.34 – 02.37. `calistir_arm_kesme111` erken girdi, 1 ve 4 vCPU, ham kip, 143,
   dolu halka ve 20.000 bayt geçti. `make -j1 test_secili TABAN=57b20decd`
   blok, boşta uyku ve seri sınamalarından sonra yine `smp105.py:50` satırında durdu.
3. 02.35 – 02.39. PC, TCG, 1 vCPU, USB klavye. 100 tıkta 100 seri okumasından
   101 tıkta 0'a. xHCI iki kez de sıfır. QMP vektör 78 artışı ve USB tuşları geçti.
   İkinci seçili koşum (hazır ARM imajı) yine tabandaki smp105 satırında durdu.
4. 02.40 – 02.43. Tek aday, FD vekili, uç başına bekleme ve PID. İki defa
   11 tur, ilkinde PID 50,85 → 61,94 ns. İkinci seride kısa PID yolu
   52,72 → 48,09 ns. Boru 2.151,5 ns, UDP 892 ns. ARM açılış kapısı geçti.
5. 02.43. Boşta KVM tek çekirdekte 100 tık, 100 WFI dönüşü. PL011 200 → 0.
   32 komutun tamamı yankılandı. Taban ve yeni PC ile ayrı aygıt izleri de geçti.
6. Ölçümde tek yönlü TCG bellek kancası ilk başta tabanı da sıfır gösterdi.
   İki yönü kaydedip yazmaları eleyince boruda 192 ve çiftte 128 okuma tekrar
   görüldü. Yeni imajda 12 pencere sıfır, pencere dışı okuma pozitif.
