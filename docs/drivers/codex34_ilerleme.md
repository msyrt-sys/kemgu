# Dalga 34 ilerleme kaydı

Dal `codex/dalga34`, görev başlangıcı `a1b6665a`. QEMU kâhinleri
kendilerine ait çalışma dizinleri ve yerel ağ uçları kullanır.

## 1. HTTP istemcisinde gzip ve parçalı aktarım

- `indir` gzip ister ve hem sabit uzunluklu hem parçalı gzip gövdesini
  açar. Gzip CRC ve boyut doğrulaması hedef yazılmadan tamamlanır.
  Sıkıştırılmış ve açılmış gövdeler için 2 MiB ayrı sınır kullanılır.
- Python HTTP kâhini 760 baytlık gzip gövdesinden iki yolla aynı
  84.929 baytın FAT32'ye yazıldığını doğruladı. Bozuk CRC mevcut
  dosyayı korudu. Desteklenmeyen kod bir dosya oluşturmadı.
- İki derleyicide hedefli QEMU ve HTTP regresyon kapısı geçti.
  Regresyon 8 MiB parçalı aktarımı, bağlantı kullanımını ve
  zaman aşımını da doğruladı. Kayıtlar `build/d34-1-qemu.log` ve
  `build/d34-1-qemu-tam.log`.
- Gzip dalı devre dışı bırakıldığında iki konuk da 84.929 yerine
  760 bayt bildirdi ve kâhin kırmızıya döndü. Kaynak geri alındı.
  Kayıt `build/d34-1-sabotaj.log`.
- ChatGPT köprüsü 208/208 ve T045 990 dosyada sıfır ihlal. Sürücü lint
  geçti. Kayıtlar `build/d34-1-kapilar.log` ve `build/d34-1-lint.log`.
