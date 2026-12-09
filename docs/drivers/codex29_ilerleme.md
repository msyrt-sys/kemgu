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

## 3. SLAAC ve ag adres

- Yerel Router Advertisement içindeki özerk /64 ön ek ve MAC'ten türetilen
  arayüz tanıtıcısı küresel adresi oluşturur. Adres, DAD geçene kadar
  kullanılmaz. `ag adres` IPv4, bağlantı-yerel IPv6 ve hazır SLAAC adresini
  gösterir.
- İki QEMU konuğunda /63 ilanı reddedildi, çakışan adres kaldırıldı ve
  sonraki geçerli /64 adresi Echo isteğine yanıt verdi.
- /64 denetimi çıkarıldığında iki konuğun pcap kaydında /63 adresi için
  DAD görüldü. İki kapı da kırmızıya döndü. Kaynak geri alındı.
