# Yük altında H5 kapıları

`python3 -B tools/kapi/sure_envanteri.py > build/sureler78.tsv` sabit
beklemeleri kapı ve kaynak dosyasına göre listeler. Tüketici grafiği
geçişli ithalatları da içerir. Örneğin bir yardımcıyı içe alan
her kapı o yardımcının bütün sürelerini kullanmayabilir. Değişkenle
verilen süreler ile KEMGU içindeki sınırlar bu statik listede yok.

| Kapı | Ölçü ve değişmeyen eşik | Yükte karar | Her koşuda aranan |
|---|---|---|---|
| calistir_arm_smp_paralel | KVM 1/4 vCPU, N=4, üçer medyan oranı >1,50 | çevredeki CPU ölçümlerinde ≥%25 meşgul ise ölçülemedi | 16 hücre, PID, elek parçaları ve toplam |
| calistir_bm_x86_acilis_suresi | EFI devri → istem, beşli host ve TSC medyanları <650 ms (TCG) | komşu QEMU veya CPU yükü varsa iki medyan raporlanır | yedi artan damga, tek istem, S5 |
| calistir_dalga27_acilis (sürücü alt takımı) | konuk TSC medyanı <420 ms | çekişmede aynı ayrı kayıt | EFI ve kabuk damgaları, S5 |
| calistir_arm_smp | 75–125 Hz | TCG çok çekirdekte bant dışı ise yükte sanal saatle tek tekrar, öteki hücrelerde çekişmeli ihlal ayrı kaydedilir | DTB, seri, QMP, 50 yeni PPI |
| calistir_arm_zaman_orani | 75–125 Hz | konuk CNTV ve komut saati | sayaç farkı, frekans ve kesme sayısı |
| calistir_arm_smp_kilit, calistir_arm_smp_asiri | konukta 12 sn, QMP'de 20 sn ilerlemesizlik | bilet sayacı artınca yenilenir, toplam 80 sn | her CPU 2048, FIFO, seri ve yerel yazım eşitliği |
| calistir_bm_x86_boru | kabuk cevabı 15 sn | tek vCPU'da Linux utime+stime, seri ilerledikçe yenile, duvar üst sınırı 60 sn | komut çıktısı, FAT dosyaları, öteki disklerin özeti |
| calistir_bm_x86_smp_paralel | başlangıç 30 sn ve sonuç 120 sn | duvar süresi tanısal | sekiz dilim ve çıkış kodu |
| dalga48_yuk | tarama kipi | ham ölçüm, takım sayacını etkilemez | kâhin ilerleme satırları |

QEMU saati durdurulabilir. Bu yüzden ilerlemeli beklemede ayrıca
duvar saati tavanı var. TCG açılış TSC'si konak zamanına bağlıdır.
Sessizlik arayan işlev tekrarları önce takım bütçesinden pay ayırır.
Bir pay en çok 12 saniye ve son örnek için 3 saniyedir. Ölçüm
kapıları sessizlik kuyruğuna girmez. Eski 600/1200/1800 saniyelik ayrı
beklemeler yerine takımda toplam 300 saniye ayrılabilir.

Ölçümlü takımda liste `build/kosucu/olcum/olcum.tsv`, düz takımda
`build/sure78/<koşum>/olcum.tsv`. Aynı takımın ikinci özeti geçmişi
değiştirmez. Bir kapının iki derleyicisinden biri ölçülemezse tek
eksik sayılır. Yalnız gözlenen kapılar güncellenir. Beşinci ardışık
eksikte takım kırmızıdır. Geçmiş
`${XDG_STATE_HOME:-$HOME/.local/state}/kemgu/sure-<konak>.json`
dosyasındadır. Tekil tekrar geçmişi sıfırlamaz.
