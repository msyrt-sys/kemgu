# Codex Dalga 47 bulguları

## C47-001 — ARM64 SMP zaman aşımının kökü açık

Dalga 46 tam takımında `calistir_arm_smp_asiri` bir kez konuk zaman
aşımına ulaştı. Sayaç ve yerel toplam 13.738'de eşitti. Dalga 47,
Spark'ta iki host CPU'ya sabitlenmiş sekiz KVM vCPU ile üç yük dizisinde
0/30 hata ölçtü. CPU'lar %97,8–100 meşgulken en yavaş tur 11,466 sn sürdü.
Bu ölçüm yük altında ilerleme hızının değiştiğini gösteriyor. Eski hatanın
kökü, hata bu koşullarda yeniden görülmediği için açık. Konuk ve host
zaman sınırları aynı kaldı.

## C47-002 — Erken ESP kaydı ve genel init bekçisi

Çekirdek, ESP aygıtının başlatılması ve bağlanması tamamlanınca diske
yazabiliyor. Öncesindeki bir takılmada GOP ve seri konsol eldeki tanı
yolları. HDA'nın bekleme döngüleri güvenli biçimde sonlandırılabiliyor.
Senkron başlangıç çağrılarını herhangi bir talimatta kesip devam etmek,
devam eden DMA'yı ve kısmi sürücü durumunu geri alma sözleşmesi gerektiriyor.
Bu dalgada genel bekçi ve disk bağlanmadan önce ESP'ye yazım eksik.
