# Codex Dalga 53 ilerleme kaydı

## 1. ARM64 SMP bilet devri

Spark'ta aynı iki CPU'ya sekiz KVM vCPU sabitlendi. Dokuz bağımsız
ARM kapısı eşzamanlı çalışırken başlangıçtaki C imajı 30/30 geçti.
CPU 12 ve 13 üzerindeki iki sürekli TCG yük konuğuyla üç çift turda
C imajı iki kez süre sınırına ulaştı. Self-host imajı üç turu da
tamamladı. İlk C düşüşünde sayaç 13.668'e kadar ilerledi ve yerel
yazım toplamı da 13.668 oldu.

Kilit devri yakınsa yalnız sıradaki vCPU en çok 16 edinme okuması
yapıyor. Sonraki biletler ve uzayan devirler mevcut WFE yolunu
kullanıyor. Deneyde BSP işçi tamamlanmasını beklerken periyodik
zamanlayıcıyla uyanıyor. Böylece diğer vCPU'ların her bilet devrinde
gönderdiği olay BSP'yi yeniden zamanlanabilir yapmıyor.

Spark'taki KVM matrisi, sayaç eşitliğini ve hem yükteki bilet izini
hem de ters CPU sırasıyla kuyruğa giren FIFO evresini denetledi.
Son kaynakla aynı eşzamanlı yükte C ve self-host ayrı ayrı 30/30
geçti. `calistir_arm_smp_asiri`, `calistir_arm_smp_kilit` ve
`calistir_arm_smp_saglamlik` geçti. WFI değişikliğinden önceki
16 okuma adayı iki sürekli yük konuğuyla üç çift turu tamamladı.
Bu üç turda en yavaş konuk 11,995 sn sürdü.
Bilet izine bir ekleyen mutasyon iki derleyicinin de imajında
`Bilet sırası bozuldu` ile reddedildi. Ham kayıtlar
`build/dalga53/01/` ve `build/dalga48/yuk/arm-bkkbyl98/` altında.

## 2. x86 SMP yük ölçümlerinde doğruluk ve ilerleme

Dalga 49'un üçer x86 kaydı süre sınırıyla bitti. Kilit kayıtlarında
sunulan bilet son sayaçtan üç ilerideydi. Bellek kayıtları son
işaretin gelmediğini gösteriyordu. Bu yüzden yeni kâhin, aşırı
abonelikte süre dolarsa QMP ile makineyi durdurup bilet denklemini,
işçilerin durumunu, çerçeve izinin tamamlanmış ön ekini ve yakın
zamandaki ilerlemeyi denetliyor. Bu örnekler tarama raporunda
`sure-siniri` olarak görünüyor.

Normal takımda x86 kilit, çerçeve ve tek vCPU kaynak kapıları iki
derleyicide geçti. Dört işçinin her biri 10.000 çerçeve verdi ve
iade etti. Sekiz vCPU matrisinde iki imaj da 8.000.000 edinim ve
8.000.003 sunulan bilet gösterdi. İki CPU tam yükte, 15 saniyelik
tanı koşusunda kilit kâhini her iki imajda geçerli bir ön ek
doğruladı. Normal tarifte 480 ve 150 saniyelik sınırlar kullanılıyor.

Kısmi bilet denkleminde kayıp ve çerçeve izinde çift sahip olumsuz
örnekleri reddedildi. Bu denetimleri kaldıran iki Python mutasyonu
iki ayrı test hatası verdi. Ham kayıtlar `build/dalga53/02/` altında.
