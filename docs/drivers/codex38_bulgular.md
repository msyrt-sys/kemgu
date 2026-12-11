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

## C38-003 — Zaman eşiği envanteri

- x86 açılış kâhini: beş turun konak ve konuk medyanı ayrı ayrı 650 ms altında
  olmalı. Çekişmeli aşımda sessiz tekrar kuralı korunuyor.
- x86 SMP tık kâhini: 150 BSP tıkını en çok 15 sn gözler ve çekirdekler arası
  yüzde 20 farkı denetler. Seri açılış süresi 30 sn.
- ARM CNTV: 50 tık, 5 sn gözlem, seri/QMP ve duvar/QMP ayrı ayrı 75–125 Hz.
  ARM asal sayımında KVM dört süreç hızlanma eşiği 1,50.
- USB çıkar/tak sınırları ve TCP kayıp duraklaması G56/G50 kapsamında ayrıca
  ele alınır. x86 KVM ölçümü alınana dek mevcut eşikler iki kipte geçerlidir.
