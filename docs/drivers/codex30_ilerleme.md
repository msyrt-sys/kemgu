# Dalga 30 ilerlemesi

## 1. DHCP sunucusu

- `ag dhcp sunucu <ilk-ip> <saniye>` statik IPv4 arayüzünde 16 adreslik
  havuz açar. Sunucu teklif, kira, yenileme ve bırakmayı işler. Havuzun
  alt ağda kalması, yayın adresini ve sunucuyu içermemesi denetlenir.
- `dhcp_sunucu_test.kem` kesik seçenekleri, yabancı sunucu kimliğini,
  adres çakışmasını ve kira bitiminde havuzun yeniden kullanımını sınadı.
- C ve self-host QEMU turları ayrı UNIX Ethernet hatlarında iki KEMGU
  konuğuyla DORA ve tekil adresli yenilemeyi doğruladı. Bağımsız Python
  istemcisi OFFER, NAK ve ACK alanlarını doğruladı.
- Tekil DHCPREQUEST kabulü kapatılınca iki QEMU kapısı üçüncü pakette
  ACK yerine NAK gördü ve kırmızıya döndü. Kaynak geri alındı.
