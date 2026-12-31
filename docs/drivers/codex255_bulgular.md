40.000 satırda kurulu sunucunun tamamlaması 15,180 → 0,937 ms, tanıma gitmesi 15,572 → 0,149 ms.
Açış 58,777 → 68,185 ms. Tek tuş tanısında ölçülebilir kazanç yok.
Açık belgeler için imza yardımı, yerel tamamlama, kapsam duyarlı başvurular ve adlandırma eklendi.
5.750 dosyada ikinci biçim ve IR karşılaştırmalarında fark yok. 2.294 ret IR üretmedi.
20.000 rastgele düzenleme geçti. Yerleşik sunucuda gölgelenme kusuru C255-001 olarak ayrıldı.

# Dalga 255 · H6 ölçümü

## Ölçüm düzeni

Linux aarch64, paylaşımlı makine, taskset -c 8. Aynı arşivdeki bin/kemgu
ve kemgu başlatıcısı, aynı kaynak ve aynı istemci. Başlatma yanıtından sonra
beş açış ve aralarda kapatma yapıldı. Her açışta bir x harfi y yapılıyor,
T002 bekleniyor, x geri konuyor ve boş yayın bekleniyor. İki durumda da
tamamlama listesinde hesap0 ve tam tanım aralığı denetleniyor. Her 50 satır
ayrı bir işlev. Gövdeler atama, aritmetik ve çağrı içeriyor. Zaman, gönderimden
yanıtın JSON çözümlemesinin bitişine kadar. Hücrelerde en az / ortanca ms var.

| Satır | Sunucu | Açış | Tuş → tanı | Tamamlama | Tanıma git |
|---:|---|---:|---:|---:|---:|
| 100 | Yerleşik | 0,174 / 0,191 | 0,138 / 0,144 | 0,062 / 0,066 | 0,053 / 0,056 |
| 100 | Kurulu | 0,235 / 0,366 | 0,181 / 0,266 | 0,126 / 0,147 | 0,093 / 0,103 |
| 1.000 | Yerleşik | 1,443 / 1,457 | 1,073 / 1,084 | 0,360 / 0,369 | 0,361 / 0,367 |
| 1.000 | Kurulu | 1,722 / 1,763 | 1,120 / 1,175 | 0,158 / 0,191 | 0,095 / 0,102 |
| 40.000 | Yerleşik | 58,777 / 59,331 | 43,003 / 43,499 | 15,180 / 15,851 | 15,572 / 16,089 |
| 40.000 | Kurulu | 68,185 / 69,547 | 43,116 / 45,767 | 0,937 / 1,222 | 0,149 / 0,282 |

İkinci süreç ve dizinin bir maliyeti var. Kısa belgelerde dört ölçüm de
geriledi. Büyük belgede iki sorgudaki düşüş açılış maliyetini ilk sorgu
çiftinde karşılıyor. Tanı için yerleşik denetleyici yine her sürümü inceliyor.
Yüzde 3 altındaki farklar kazanç sayılmadı.

## Ek turlar

Üç tekrarın en düşük süreleri, ms. İlk ek ölçümde en pahalı işlemler uzun
gövdede adlandırma ve başvurular ile büyük belge açışıydı. İkinci turdan
sonra aynı sorguların çok işlevli biçimi daha yavaş kaldı.

| Örnek | İlk katman | İkinci | Üçüncü | Son paket |
|---|---:|---:|---:|---:|
| 1.002 yerel konum, başvuru | 1050,255 | 4,137 | 4,190 | 3,969 |
| 1.002 yerel konum, adlandırma | 2052,538 | 4,263 | 4,268 | 4,135 |
| 800 işlev, başvuru | 133,805 | 48,069 | 17,256 | 18,565 |
| 800 işlev, adlandırma | 176,400 | 47,946 | 17,065 | 18,132 |
| 40.000 satır, açış | 74,728 | 69,748 | 69,975 | 68,185 |

İkinci turda aynı gövdeyi her başvuruda yeniden çözmek yerine kapsamlar tek
geçişte izlendi. Üst adlar değişene kadar saklanıyor. İlk açış artık değişiklik
dilimi ayırmıyor. Üçüncü turda aranan adı içermeyen tamamlanmış ifadelerin
yalnız son ayıracı okunuyor. Kapsam, bildirim ve çok satırlı ifade sınırları
korunuyor. Açılışta diziyi önceden ayırma deneyi 6,551 → 6,663 ms verdi,
değişiklik tutulmadı.

## Çalışma sınırları

- Kurulum paketinin kemgu --lsp komutu ve onun VSIX'i birlikte kullanılır.
  Depodaki bağımsız VSIX ve build/kemgu eski davranışta kalır. Ayrı süreç
  tanı, bağımlı yayınlar, hover, belge simgeleri ve anlamsal belirteçleri üretir.
- Satır sonu durumu iç içe yorumları, ham metni, süslü ayraç derinliğini ve
  bekleyen bildirimi taşır. Düzenlenen dilimden sonra eski durumla buluşunca
  tarama durur. 40.000 satırda olağan tek satır değişikliği iki satır taradı.
  Kapanmayan yorum gibi bir değişiklik dosya sonuna yayılabilir.
- Başvurular açık belgeleri kapsar. Aynı dizindeki açık modüle kullan ile
  bağlanan nitelikli adlar, üst düzey bildirimler, parametreler ve blok içi
  adlar sınandı. Kapalı dosyalar taranmıyor. Çözüm sözcükseldir. Türden
  yöntem seçme, karmaşık desen bağları ve bütün modül yolları için semantik
  eşlik garantisi yok. Yerel ad değişiminde aynı gövdede kullanılan yeni ad
  ihtiyatla reddedilir. Yamayı uygulamadan önce kapsamı inceleyin.
- [C255-001 için örnek ve yama önerisi](codex255_yamalar/C255-001.md).
  Paket bu örnekte doğru iki aralığı seçiyor. Derleyiciye dokunulmadı.

## Biçim ve bozuk girdi

Paketin kullandığı tools/arac222/bicim.py değiştirilmeden iki ayrı ağaçta
denendi. İzlenen bütün .kem dosyaları aynı göreli adla kopyalandı. İkinci
ağaçta bağımlılıklar dahil 2.262 dosya değişti. İkinci biçimleme her dosyada
bayt bayt aynı. --llvm çıkış kodu ve standart çıktısı bütün dosyalarda aynı.
3.456 başarı için IR eşliği var. 2.294 ret için yalnız ret durumu ve standart
çıktı sınandı. Konuma bağlı standart hata karşılaştırılmadı. Bu tarama kısa
kapıdan ayrı 88,21 saniye sürdü.

255 tohumuyla tek oturumda 19.746 tanılı sürüm, toplam 20.000 düzenleme,
4.000 ek sorgu ve 206 tam metin karşılaştırması geçti. Her adımda artımlı
dizin taze dizinle karşılaştırıldı. Son geçerli sürümün tanısı ve tanımı
doğrulandı. VSIX deneyi paketlenmiş JavaScript istemcisini Node ile ve
düzenleyici API'sinin sınama karşılığıyla çalıştırır.

## Tekrarlama

```bash
make -j2 -f Makefile -f tests/drivers/mk/255-lsp.mk calistir_lsp255
/home/msyrt/sinirli.sh python3 -B tests/lsp255/bicim_eslik.py --depo
/home/msyrt/sinirli.sh taskset -c 8 env PYTHONPATH=tests/lsp255 python3 -B - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
from paket import kur
from olc import olc
from ek_olc import olc as ek
with TemporaryDirectory(dir="build") as td:
    giris = kur(Path(td).resolve())
    for yol in (giris.parent / "bin/kemgu", giris):
        for n in (100, 1000, 40000):
            olc([yol, "--lsp"], n, 5)
    ek([giris, "--lsp"])
PY
```
