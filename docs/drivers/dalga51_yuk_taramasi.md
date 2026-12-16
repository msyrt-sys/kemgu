# Dalga 49 yük taramasının Dalga 51 ara durumu

16 Aralık 2026 saat 19.28 TRT itibarıyla Claude'un
`/home/msyrt/ky49_tarama.log` dosyasında 139 planlı kapının 21'i için kayıt
vardı. 20 kapı üç turu bitirmişti. Son tamamlanan tur,
`calistir_bm_x86_dosyalar` kapısının ilk turuydu ve 40 QEMU başlatmasıyla
çıkış 0 verdi. Toplam 61 tur görüldü. Tarama CPU 18–19 üzerinde iki yük
konuğuyla koşuyor. Kaynak günlük salt okunur incelendi.

| Sınıf | Kapı ve eski çıkışlar | Dalga 50 ile doğrulanan kök |
| --- | --- | --- |
| Doğruluk | ARM fd ve x86 araç/boru, görülen son üçer turda 0 | Eski kopyadaki ABI 60 `surec_listesi` çağrısı belge ve dağıtıcıda farklı sayıda argüman gösteriyordu. Ortak denetim düzeltildi. |
| Doğruluk | x86 ağ aracı, görülen son üç turda 0 | FIN sonrası pencere ilanı ile TIME_WAIT sırasında gelen RST uygulamaya hatalı taşınıyordu. Ayrıca bir kâhin tamamlanmamış seri satırını okuyordu. |
| İlerleme | ARM SMP PPI `2/2/2` | İki konak CPU'sında sekiz vCPU ile iki yük konuğunun yarışması PPI sıklığını bant dışına düşürebiliyor. Konuk ve konak zamanları ayrı ölçülüyor. |
| İlerleme | ARM SMP aşırı abonelik `2/2/2`, bilet kilidi `0/2/0` | Aşırı abonelikte kilit sahibinin yeniden koşması gecikebiliyor. Dalga 50'nin QMP kanıtında yerel ve ortak sayaçlar eşitti, kayıp sıfırdı. |
| İlerleme | ARM SMP paralel asal `2/2/2` | Doğru parçalar birleştirildiği halde yarışan vCPU'lar hızlanma eşiğini aşamayabiliyor. |
| Başarım | x86 açılış süresi `2/2/2` | İki CPU'ya sıkıştırılan ölçümlerde konak medyanı 650 ms bütçesini aştı. Güncel tarama konak ve konuk medyanlarını ayrı kaydediyor. |

Bu satırlar eski koşucunun kayıtlarını gösterir. Dalga 51'in ikinci
yerel tam takımında listelenen kapılar geçti. Güncel yük denemesi
ve kalan ölçüm sapmaları 15. bölümde ele alınır.

22.06 TRT'de 96 tur ve üç turu bitiren 32 kapı kayda geçmişti. Son tur
`calistir_bm_x86_ekran_fare_bolum_self_ps2` için 15 QEMU ile çıkış 0
verdi. Kırmızı turlar yukarıdaki ARM SMP ve x86 açılış kapılarıyla
sınırlıydı. 139 kapılık tarama sürüyordu.

[Köklerin QMP ve pcap kanıtı](codex50_bulgular.md)
