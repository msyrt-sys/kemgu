# İmzalı sistem paketi

Sürüm 1 paket başlığı 128 bayttır. Çok baytlı tamsayılar little-endian
biçimindedir. Başlığın ardından sistem bölümü imajının tam baytları gelir.

| Ofset | Uzunluk | Alan |
| --- | --- | --- |
| 0 | 8 | `KEMUPD1` ve bir NUL baytı |
| 8 | 2 | Biçim sürümü `1` |
| 10 | 2 | ELF makine kodu, x86_64 için `62`, ARM64 için `183` |
| 12 | 4 | Ayrılmış alan, sıfır |
| 16 | 8 | Artan sistem sürümü |
| 24 | 8 | Bölüm imajının bayt sayısı |
| 32 | 32 | Bölüm imajının SHA-256 özeti |
| 64 | 64 | İlk 64 bayt üzerinde Ed25519 imzası |

Bölüm imajı en çok `16 MiB − 4 KiB` olabilir. Kurulum ortamının ESP'sindeki
`/KEMGU/YAYINCI.PUB` dosyası yayıncının ham 32 baytlık Ed25519 açık
anahtarını taşır. Güncelleme güveni, kurulum ortamına bu anahtarın
yerleştirilmesiyle başlar. Paketlemede özel anahtar yalnız imzalama aracına
verilir.

```sh
python3 tools/codex/dalga41_paket.py anahtar build/test.key build/test.pub
python3 tools/codex/dalga41_paket.py imzala build/test.key x86_64 2 build/sistem.img build/sistem.guncel
```

## A/B açılış kaydı

B bölümünün ilk sektöründe `KEMAB41`, sürüm, ELF uzunluğu, kalan
deneme sayısı ve durum bulunur. CRC32 sektörün son dört baytında durur.
ELF, bölümün sekizinci sektöründen başlar. Güncelleme üç deneme ile
durum `1` olarak yayımlanır. UEFI her denemeyi başlatmadan önce sayacı
azaltır ve sektörün disk aktarımını tamamlar. Kabuk açılışı tamamlanırsa
çekirdek kaydı durum `2` olarak saklar. Bu sürüm sonraki açılışlarda
sayaç tüketmez. Denemeler tükenirse UEFI durum `3` yazar ve A'nın ham
sistem bölümünü yükler. Bu durumda ancak daha yeni bir imaj B'ye yazılabilir.
