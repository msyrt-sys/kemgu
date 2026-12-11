# Codex Dalga 38 bulguları

## C38-001 — Karma mimari ve sabit CPU modelleri

ARM KVM yalnız doğal ARM konak ve erişilebilir `/dev/kvm` ile seçilir.
ARM GICv2 ve GICv3 TCG matrisleri ve sabit `cortex-a72` tarifleri mevcut
kapsamın parçasıdır. Qtest CPU yürütmez. x86 `max` CPU özellik matrisi TCG'ye
özgüdür ve TCG'de kalır. x86 SMP için TCG'nin `thread=multi` seçeneği korunur.

## C38-002 — Baseline çalışma dizini

İlk taban koşumu derin çalışma ağacında 108 baytlık QMP soket yoluyla
`sun_path` sınırına takıldı. Taban, aynı commit ile kısa bir geçici Git
çalışma ağacında yeniden başlatıldı.
