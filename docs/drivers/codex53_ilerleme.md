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
