# Dalga 30 bulguları

## Ölçüm ortamı

- Etkin çalışma ağacı `kc30`, başlangıç commit'i `de4d9efd`.
- C ve self-host ikilileri yerel Makefile hedefleriyle hazırlandı.
  Dil kartı doğrulaması iki derleyicide geçti.
- Ağ kapıları yerel UNIX soketleri veya yalnız loopback arayüzü açık
  ağ ad alanları kullandı. Test günlükleri `build/` altında tutuldu.

### DHCP çapraz kâhini

- `DALGA30_DNSMASQ=1` ile C ve self-host turlarının her birinde ayrı ve
  yetkisiz kullanıcı/ağ ad alanı açıldı. Yalnız o alandaki QEMU TAP
  arayüzüne bağlanan dnsmasq aynı OFFER ve ACK adres/maske alanlarını üretti.
- Arayüz envanteri `ip -j link show` ile alındı. `/sys/class/net` bu
  makinede üst ağ ad alanının görünümünü taşıdığı için güvenilir değildi.
