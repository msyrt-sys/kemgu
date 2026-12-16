# Dalga 51 performans ölçümleri

Ölçümler Spark üzerinde QEMU TCG ile alındı. `kemgu` C bootstrap,
`codegen` self-host derleyicisidir.

## ESP yuva seçimiyle açılış

Her hücre QEMU başlatmadan seri `KABUK_HAZIR` işaretine kadar üç soğuk
OVMF açılışının medyanıdır. İmajlar aynı çekirdeği taşır. ESP seçimi
etkinken UEFI izinde B doğrulanır. Süre firmware'i içerir.

| Derleyici | Başlangıç ELF'i (ms) | ESP yuvası B (ms) | B − başlangıç (ms) |
| --- | ---: | ---: | ---: |
| `kemgu` | 3.976,72 | 3.725,05 | −251,67 |
| `codegen` | 3.926,60 | 4.046,67 | +120,07 |

Üç örnekte farkın yönü derleyiciye göre değişti. Bu koşu, yuva seçiminin
süre etkisini firmware ve konak dalgalanmasından ayıracak büyüklükte değildi.

## Boşta masaüstü

| Mimari / derleyici | Başlangıç konak CPU | Yeni konak CPU | Ölçüm |
| --- | ---: | ---: | --- |
| x86_64 / `kemgu` | %3,374 | %3,210 | 60 sn, 4 vCPU, PS/2 |
| x86_64 / `codegen` | %3,621 | %3,259 | 60 sn, 4 vCPU, PS/2 |
| ARM64 / `kemgu` | %100,26 | %2,05 | 8 sn, 1 vCPU, RAMFB |
| ARM64 / `codegen` | %100,50 | %1,45 | 8 sn, 1 vCPU, RAMFB |

Yüzdeler tek bir konak CPU'sının süresine göredir. x86_64 tablosu girdi
yoklaması değişikliğinin ölçümüdür. Ayrı bir ölçümde AP kesmeleri
yaklaşık 100 Hz'den 25 Hz'ye inerken BSP yaklaşık 100 Hz'de kaldı.

## Paralel iş ve arka plan yükü

| Derleyici | Dört parçalı asal eleği, 1 vCPU | 4 vCPU | Hızlanma | Konuk kare medyanı, boş → yüklü |
| --- | ---: | ---: | ---: | ---: |
| `kemgu` | 1,027 sn | 0,561 sn | 1,83× | 7,527 → 14,752 ms |
| `codegen` | 1,098 sn | 0,517 sn | 2,12× | 7,861 → 15,137 ms |

Elek sonucu her koşuda 2.063.689 asaldır. Kare deneyi üç ayrı AP'ye
sabitlenmiş işler sürerken altı fare sürüklemesini ölçer. Konuk süresi,
masaüstü TSC profilinden alınır. Fare olayından QMP'deki ilk eşleşen
piksele kadar medyan C'de 24,612 → 34,238 ms, self-host'ta
24,395 → 32,315 ms oldu.

[Ham kayıt yolları ve ölçüm kapıları](codex51_ilerleme.md)
