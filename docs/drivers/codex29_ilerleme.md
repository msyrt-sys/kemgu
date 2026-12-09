# Dalga 29 ilerlemesi

## 1. IPv6 çerçeve ve komşu keşfi

- IPv6 Ethernet ayrıştırma, EUI-64 bağlantı-yerel adres, Neighbor Solicitation
  ve Neighbor Advertisement eklendi. x86 e1000 alıcısı IPv6 çoklu gönderim
  çerçevelerini kabul eder ve hedefi yazılımda denetler.
- C ve self-host konuklarının pcap kayıtlarında dört NS ve iki NA sayıldı.
  Yanlış hedef ve atlama sınırı reddedildi. DAD için NA, tüm düğümlere
  Solicited biti kapalı olarak gönderildi.
- NDP atlama sınırı denetimi kaldırılınca iki QEMU derlemesi de fazladan NA
  gönderdi ve kâhin DAD yanıtı denetiminde kırmızıya döndü. Kaynak geri alındı.

## 2. ping6 ve ICMPv6 Echo

- `ping6 <IPv6-adresi>` bağlantı-yerel eşi önce NDP ile çözer. Sıkıştırılmış
  ve büyük harfli IPv6 adreslerini ayrıştırır, sonucu kanonik biçimde yazar.
- İki QEMU konuğunda pcap, eşin Echo istek ve yanıtını ve tek sayıda bayt
  taşıyan konuk Echo yanıtının sağlamasını doğruladı. Yanlış Echo kimliği
  zaman aşımı verdi.
- Kimlik karşılaştırması çıkarıldığında iki QEMU konuğu yanlış yanıtı
  kabul etti. İki kapı da kırmızıya döndü. Kaynak geri alındı.
