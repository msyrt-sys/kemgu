# Dalga 20 ilerleme kaydı

Başlangıç commit’i `65cef3c0` (D-817). Çalışma dalı `codex/arm-fs-dalga20`.

## Bölüm 1 — Taban

ARM 17/18 çağıranları ve kapıları kaydedildi. KVM MCS serbest 19/20, sabit 5/20, kvm rc=0 26 dk 10 sn, tcg rc=0 24 dk 30 sn. QMP sayaçları, her CPU’nun PC’si ve kuyruk düğümleri bulgularda. Ölçüm bölümünde sabotaj istenmedi. Ortak kapılar rc=0. Süre 52 dakika.

## Bölüm 2 — MCS onarımı

Güçlü CAS, olayla devir ve çekirdek başına süre aşımı tanısı. KVM ve TCG ile 100 serbest + 100 sabitlenmiş açılış, toplam 400/400. Ortak ve yerel sayaçlar QMP/seri eşleşti. Edinme bariyeri deneyi 0/100 eksik sonuç verdi. Süre aşımı bildirimi kaldırılınca tanı kâhini kırmızı. Bölüm kapıları rc=0. Süre 4 dakika.
