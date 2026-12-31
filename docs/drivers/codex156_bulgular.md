# Dalga 156 · 1.0 kanıt envanteri

29 Aralık 2026, taban 40901f73. [Hedef](../../belgeler/KEMGU_1.0_Hedefi.md)
ile [ölçütler](../../tools/kabul/olcut.tsv) karşılaştırıldı. Dalga 155'in
kayıtlı raporunda 58 maddenin 15'inde kapı alanı boştu. Aşağıdaki
kısa kapı adları `calistir_` önekiyle okunur.

| Madde | Onaylanan sınama | Önceki boşluk | Kullanılabilecek kanıt |
|---|---|---|---|
| H0.1 | Kabuk LLVM CPU süresi C'yi aşmaz. | Süre tohuma göreydi. | derleme_olcum, C-son için aynı girdi ve işlemci |
| H0.2 | LLVM tepe RSS en çok C'nin 1,25 katıdır. | Mutlak KiB tavanı oran vermiyordu. | derleme_olcum ve C-son RSS |
| H0.3 | Denetim CPU süresi Spark'ta C'yi, paylaşılan koşucuda 1,25 katını aşmaz. | Tohumun iki tavanı başka. | derleme_olcum ve o türün C-son süresi |
| H0.4 | Denetim RSS en çok C'nin 1,25 katıdır. | Tohum C yerine geçemez. | derleme_olcum ve C-son RSS |
| H0.6 | Dört oranın her aşımı kapıyı düşürür. | Yalnız tohum ve ölçek zorlanıyor. | derleme_olcum, dört sınırın ayrı bozumu |
| H1.6 | Tüm takımlar tek derleyiciyle ve G6 ile geçer. | Tek bir komut bunu göstermiyor. | Make grafı, takım günlükleri ve aynı sürümün fiziksel kaydı |
| H1.11 | Son C kaynağı c-kahin-son etiketinde kalır. | Yerel etiket yayın kanıtı sayılmaz. | Yayın sorumlusunun etiket ve hedef commit kaydı |
| H1.12 | Kabuk LLVM süresi C-son'un iki katını aşmaz. | Tohum oranından çıkarılamaz. | H0.1'in ham ölçümü, ayrı eşik |
| H1.14 | Windows ve Linux tohumdan kurulur ve CI geçer. | Yerel prova iki CI işi yerine geçemez. | Aynı commit için iki CI işinin kimliği ve sonucu |
| H2.3 | Kaynak uyumu kesinleşir ve açık kararlar 1.0'dan ayrılır. | Örnekler dil sahibinin onayını ölçmüyor. | dil_tanimi, uyumluluk metinleri, karar tablosu ve açık G kayıtları |
| H3.2 | Her garantinin karşı örneği, sabotajı ve geçerli komşusu vardır. | Toplam program sayısı bağları göstermiyor. | Dil kuralı, garanti ve inceleme satırları, satır başına bozma |
| H3.3 | Açık sessiz yanlış kalmaz. | Tek korpusun sıfırı öteki kayıtları kapsamıyor. | garanti, inceleme ve LOOP'un yalnız Sırada bölümü |
| H4.4 | Hız ilkesi D-780 ile uyumludur. | Bellek ölçümü ilkenin metnini sınamıyor. | CLAUDE.md Hız maddesinde bölge, tahliye ve iki hedefin varsayılanları |
| H5.11 | Her main birleşmesi otomatik G6 kapısından geçer. | Sanal açılış ve tek elle deney diziyi kanıtlamaz. | Birleşme aralığı ve her birleşmenin otomatik fiziksel koşu satırı |
| H8.3 | G6 kılavuzunun PXE ve USB yolları günceldir. | Sanal kurulum fiziksel adımları doğrulamaz. | Aynı kılavuz ve imajla iki fiziksel açılış kaydı |

## H0 ve H1.12 · C kaydının yeniden üretimi

D-1018 (`cfd5ba1f`, 23 Aralık) LLVM ve denetim için 0,63 ve 0,81
süre, 1,04 ve 0,74 bellek oranlarını veriyor. Bu dört oranın ham
paydaları kayıtlı değil. D-986'nın 106,6 ve 93,5 MB değerleri başka
girdiden. Etiketteki esikler.json tavanları ölçüm yerine kullanılmadı.

C'nin son sürümünü (`c-kahin-son^{commit}`, a37898d5) bir kereliğine
build altında arşivden açtım. Etiketteki kemgu_o2 tarifiyle aynı 22
çeviri birimi, GCC 13.3.0, -std=c11 -O2. İlk 30.594 satırlık kabukta
güncel derleyici üç ithal modülde 11 T022 verdi. Arşivle çalışma
ağacını karıştırmak ayrıca T046 üretti. Güncel kabukta C, P122 verdi.
İki tarafın da kabul ettiği 24616868 sürümünde (değişebilir başvuru
düzeltmesi) arşiv girdisi ve tüm ithaller yalıtıldı. İki kipte iki
derleyici de 0 döndü. LLVM çıktıları sırasıyla 12.772.403 ve 12.517.923
bayt. Eşit çıktı iddiası yok.

[Ham kayıt](../../test/olcum/c_son.json) üç turun her birinde yedi CPU µs ve
tepe KiB çiftini tutar. Tarihî katsayılarla çarpma yok. Yeniden ölçüm
için yalnız yerel arşivdeki a37898d5 src dosyalarını geçici dizine
aç, `gcc -w -std=c11 -O2 -o kemgu_o2 src/*.c` ile orada derle.
`test/olcum/c_son.py` içindeki hazirla ile ayrı bir geçici dizine
30.605 satırlık girdiyi kur. olc işlevine arşiv ikilisinin mutlak
yolunu, bu dizini, aynı türden çekirdeği (ölçümde 5), sırasıyla llvm
ve check ver. İşlemci süresi kullanıcı ve çekirdek toplamının en
küçüğü, RSS tepelerin en büyüğü. İlk iki turda C alt süreleri
1.490.655 ve 601.260 µs idi. Yük değiştiğinde üçüncü tur da alındı.
Kayıtlı 21 ölçümde C paydaları LLVM için 885.073 µs ve 109.648 KiB,
denetimde 368.191 µs ve 96.288 KiB. Güncel derleyicide kip başına
yedi örnek alınır. Bu seçim süre karşılaştırmasında C'ye daha çok
deneme verir.

Olağan derleme_olcum yalnız güncel KEMGU ikilisini aynı donmuş girdide
ölçer. Paylaşılan GitHub koşucusunun kendi C ölçümü yok. Tür eşleşmezse
veya yerel geçmişte girdi yoksa oran verilmez. Güncel kabuk için var
olan tohum, ölçek ve mutlak tavan sınamaları sürer. Yük ve frekans
değişikliği işlemci süresine de etki edebilir.

## H2–H4 · Kaynak ile hüküm arasındaki bağ

366 cümlenin kimliği ve karması dilkural129 envanterinden, olumlu ve
olumsuz örneklerin varlığı dil tanımı okuyucusundan gelir.
[Dokuz bağ](../../tools/kabul/dil_kaniti.py) inceleme programını
ve hükmünü, sekizinde ayrıca garanti ihlalinin adını ve tanısını
gösterir. Sınır ihlalinin kanıtı dizi indisinde çalışma zamanı
paniğidir. Sabotajlar gözlenen hükmün bozulmasını taklit eder.
Derleyici kaynağında mutasyon yapılmadı. Bunlar birer tanık, tüm
programlar için ispat değildir.

- Söz hâlâ taslak. Karakter, tanı ve panik tablosu öneri içeriyor.
  G62 ve G375 dil kararı bekliyor.
- Yalnız yapılandırılmış görev kayıtları okunur. Günlükte de açık
  kayıt var. G367'nin ikinci satırı D-1288 ile kapalı. G358'in
  kalan özellik sınırları, G386'nın kaynaksız modülde veri yarışı,
  G396'nın ayrı dosyaları birleştirmesi ve G399'un aralık dışı
  sayıyı kabulü açık. C129-002, G396'nın cümle tanığıdır.
  591 inceleme programının 26 açık satırı kabul bekliyor.
  Bunların hepsini sessiz yanlış saymak yanlış retleri de katardı.
- H4.4 yalnız Hız paragrafını okur. Konakta varsayılan tahliye ve
  yalın hedefte açıkça istenmesi de aranır. Bu, hizmet belleğinin
  24 saatlik eğilimine ilişkin bir sonuç vermez.

## H2.2 · 41 ve 46

Beş sözcük **genel, küresel, satıriçi_asm, çeşit, çıplak**.
D-492'nin 09053f02 sürümündeki C tablosu zaten 46 girdi taşıyordu.
Eski anahtar_kelime_kapisi.sh yalnız adı ve ardından boşlukları
olan C yorumlarını saydığı için açıklama içeren bu beş satır kaçtı.
Bunlar sonradan eklenmiş beş dil özelliği değildir. Yeniden üretim
için depo kökünde şu kod çalışır.

```python
import re, subprocess, sys
sys.path.insert(0, "tools/belge")
from dil_uret import anahtarlar
c = subprocess.check_output(["git", "show", "09053f02:src/anahtar_kelime.c"]).decode()
eski = set(re.findall(r"/\* (\w+) +\*/", c))
tum = set(re.findall(r"TOK_\w+\s*\},\s*/\* (\w+)", c))
simdi = {ad for ad, _ in anahtarlar()}
print(len(eski), len(tum), len(simdi), sorted(simdi-eski), tum == simdi)
```

Gramerde bulunma sınaması ve sayım ayrıdır. Hedefteki 41 korunur.
Sahibinin kararını ne 41 ne 46 yazan günlük kapatabilir.

## Sonuçlar ve sınırlar

Yerel derleme kapısında son C karşılaştırması aşağıda. Bu deney
kayıtlı takımın 766ed454 günlüğüne karıştırılmadı.

| Madde | KEMGU | C-son | Oran |
|---|---:|---:|---:|
| H0.1 ve H1.12, LLVM CPU µs | 495739 | 885073 | 0,56011 |
| H0.2, LLVM RSS KiB | 109152 | 109648 | 0,99548 |
| H0.3, denetim CPU µs | 290903 | 368191 | 0,79009 |
| H0.4, denetim RSS KiB | 98272 | 96288 | 1,02060 |

H0.6 için dört aşım ayrı ayrı hata listesine giriyor. İlk iki
denemede önceki iş birimi tavanı aşıldı. Ölçümler dal tabanındaki
sabit_hatalari ile güncel kabukta tekrarlandı. LLVM 2,611, denetim
1,444 ile geçti. Son derleme_olcum koşusunda da 2,389 ve 1,444 ile
geçti. Ortak yük altındaki farklı sonuçlar tek koşumu genellemenin
riskini gösteriyor. Eski tavan ve kontrol karması değiştirilmedi.

Sentetik takımda otomatik kapanışlar H0.1–6, H1.1–2, H1.12–13 ve
H8.8. H1.6'nın fiziksel ayağı ayrıca yalnız test belleğinde verildi.
Gerçek fiziksel veya CI kaydı eklenmedi. H1.11'de yerel etiket mevcut.
Yayın durumunu gözlemlemedim. Yeni C156 derleyici kusuru saptamadım.
