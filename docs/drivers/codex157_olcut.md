# Tek açılışta G6 ölçümleri

Kaynak [1.0 ölçütleri](../../tools/kabul/olcut.tsv). Görevin saydığı 11 kimlik için
12 gözlem vardır. H5.3 iki ayrı açılış yolunu ister. İki oturumun günlükleri
birleştirilmez. Her satır için imaj damgası ve hatasız tek açılış aranır.

| Madde | Geçmek için gereken kanıt | Sessiz koşu ve insan işi |
|---|---|---|
| H5.1 | EFI girişinden sonra AG IMZA OK ve KABUK_HAZIR | PXE ile sessiz |
| H5.2 | USB'den başlatıldığının gözlemi, yerel EFI devri ve kabuk | USB'yi takıp ayrı açılış yap, diskin listelenmesi yetmez |
| H5.3 PXE | H5.1 ve MASAUSTU HAZIR GxY | Sessiz, tek başına kısmi |
| H5.3 USB | H5.2 ve MASAUSTU HAZIR GxY | Ayrı açılış, iki yol aynı sürümde incelenir |
| H5.4 | Ağ RAM diskinde yazıp geri okuma ve ayrılmış bölümde başarılı boşaltma | İmajın /ev kökü salt okunur. Bölüm seçimi ve yazma izni olmadan eksik kalır |
| H5.6 | Çekirdek girişinde ve M120 sonunda iç disk ve USB yazma istekleri 0, her ara turda da 0 | Sessiz. İlk örnekten önce firmware ölçülmez |
| H5.7 | Seçili I219, DHCP 3, sıfır olmayan IPv4 ve bağlı hat | Sessiz. QEMU e1000e yalnız prova |
| H5.8 | TCP yankısı birebir, SSH sunucusu ve Spark Gizli Hat uçtan uca çalışır | Sessiz TCP, diğer iki hizmet için ayrı yetkili oturum gerekir |
| H5.9 | Fiziksel USB klavyeden ığüşöç ve fare hareketi ekranda doğrulanır | İkisini de gözlemle, betikli giriş sayılmaz |
| H6.1 | Hazır boyutu ve M120 turundaki 21 GOP bölge karması kâhinle aynı | Sessiz |
| H6.2 | Aynı turun açma, odak, taşıma, döşeme, kapama dahil tüm adımları sıralı | Sessiz, betikli fare ve kısayollar |
| H6.5 | En az 480 dakika, ilerleyen turlar, çökme yok, canlı heap ve boş sayfa sınır içinde | Sessiz, 5 dakika yalnız prova |

H5.5 ve H6.3 kullanıcı kararıdır. H5.10 ayrı 24 saatlik ağ deneyidir.
H5.11 ve H6.4 otomatik ölçülür. Bu araç bunlar için fiziksel sonuç üretmez.
