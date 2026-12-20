# Dalga 68 bulguları

## Kurulum ve doğrulama

- Boş imaja kurulum eskiden onaysız başlayabiliyordu. Boş diskte de
  açık onay aranıyor. Bağlı bir bölümü olan hedef silme kipinde de
  reddediliyor. Eski silme onayı örneğinde bağlanmayan GPT girdileri
  kullanıldı. Ayrı bir deney bağlı bölümü ve içeriğini koruyor.
- Kesinti deneyi yeni hedefte, geçici adın geri çevrilmesinden sonra
  ve GPT yayımından önce durur. Sektör yazımının ortasında gerçek güç
  kaybı denenmedi. İmza deneyi kurulum ortamının anahtarına dayanıyor.
  Anahtarın donanımda güvenilir biçimde saklanması bu ölçümün dışında.
- Dalga 46 onay kâhini, seri çıktıda yalnız KUR TAMAM görülünce beklenen
  metni alıyordu. Bazen sondaki KABUK_HAZIR henüz gelmemiş oluyordu.
  Tam yanıtı bekleyen biçim üç bağımsız tekrarda iki derleyicide de geçti.

## Çökme ve kaynaklar

- Mevcut panik yazıcısı önceden ayrılmış bitişik 4096 baytlık dosyayı
  USB veya AHCI ile yazıyor. Kâhin USB tanı ESP'si kullandı. NVMe
  açılışının ayrı sınanması, NVMe panik yazımı için kanıt sağlamıyor.
  QEMU blkdebug ile ilk sektöre yazma hatasında tek panik, değişmeyen
  dosya ve durmuş işlemci görüldü. Başarılı kayıtta tek uyarıdan sonra
  rapor ve son çökme satırı ikinci açılışta da okundu.
- Kabuk gözetçisi QMP kullanan bir konak aracıdır. Uzun ön plan
  komutuyla gerçek donmayı yalnız tur sayacından ayıramaz.
- İlk dayanıklılık deneyi kabuk hazır satırını görür görmez heap
  okuduğu için bazen geçici tahsisleri saydı. Durdurulan konukta HLT
  denetimi eklendi. Komut sınırlarında örneklenen tepe bellek değeri
  aradaki anlık tepeleri kapsamaz. Günlerce çalışma denenmedi.
- Tam dolu tanı ESP'sinde ilk deneyde kabuk açıldıktan sonra
  `HATA surec icin RAM yetmedi` görüldü. Her aşamada yeni FAT zinciri
  aramak yerine yazmadan önce kullanılabilir baytlar denetleniyor.
  FSInfo sayısı geçerliyse bu ipucu kullanılır. Aksi halde mevcut
  FAT sayımı çalışır. İmaj ve dosya sistemi bütünlüğü ayrıca ölçüldü.

## Ağ ve ölçüm

- Ara takım iki AG18 aktarımını da aynı noktada durdurdu. Statik
  e1000'in 450 ms kesintisini kalıcı sanıp oturumu kapatıyorduk.
  Bu yolda iki saniye süre tanınıyor. DHCP adres kaybı beklemez.
  Eski kısa kesinti deneyiyle yeni kalıcı kopma deneyi birlikte geçti.
- Ağ eşleri yerel ve geçicidir. Fiziksel bağlantı, dış sunucu, NTP
  veya gerçek disk kullanılmadı. Yeni bir C/self derleyici farkı
  görülmedi. Derleme belleği tavanları korunuyor.
- Sürücülerin toplu test-drivers hedefi, görevde açıkça dışlanan
  e1000e, igb, RTL8139 ve eski kimlik üreten kapıları da çağırıyor.
  Bunun yerine Dalga 68 hedefi ve ilgili kurulum kapıları çalıştırıldı.
