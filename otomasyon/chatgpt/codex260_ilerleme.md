# Dalga 260 · Çalışma günlüğü

30 Aralık 2026, ARM64 Linux, başlangıç 20.50 TSİ. Görev e85821019, üstü h0/k120 (808494326).
Paralel koşum eki geçerli. Her bölümde seçicinin hedeflerini önce çalıştırmadan inceledim.

## 1 · Sayım

45 modülde 451 işlev, 12 yapı ve 1 çeşit. 49 kaynak tarandı. 464 adın sözleşmesi var.
372 adın hemen üstündeki satır sözcük içeren bir yorum, 92'sinde bu ölçüt sağlanmıyor.
Bu sayı yorumların doğruluğunu ölçmüyor. Kaynakta beklenen çıktılı başvuru programı yok.
42 ad salt başvuruya ayrılan kripto ağacında. 37 diğer modülün LLVM çıktısını kaydettim.
Bildirim listesini boşaltınca sözleşme denetimi kırmızı. Mevcut stdlib.py 464 bildirim, testsiz 0.
`make -j1 test_secili TABAN=e85821019` kitap kapısından geçti (156 koşum, 72 ret).

## 2 · Belge yorumları

21.06 TSİ. 37 modülün sonuna 422 açıklama ve 46 program eklendi. Her adın
parametre adları ve tipleri doğrudan bildiriminden alınacak. 410 işlev çağrısı
ve 12 tip var. İmza, anlam ve hata girdisini aynı ada bağlıyorum.
Tabandaki her kaynak yeni dosyanın tam öneki, eklenen dolu satırların tümü
`///` ile başlıyor. 37/37 değişen modülün `--llvm` çıktısı bayt bayt aynı.
Eski sözleşme aracı hâlâ 464/464. Seçici yalnız `test_tumu` istediği için
`make test_secili` çalıştırılmadı. Aynı ön denetim sonraki bölümlerde de geçerli.

## 3 · Çalıştırma

21.08 TSİ. `/home/msyrt/sinirli.sh python3 -B tests/basvuru260/kapi.py` 7,38 sn.
37 IR, 46 ayrı tip denetimi, LLVM üretimi, bağlama ve koşum geçti.
45 programın standart çıktısı, boş hata akışı ve çıkış 0, birinin SIGABRT
ve iki hata satırı doğrulandı. Ağ için yerel TCP sunucusu X alıp Y döndü.
Her ikili kendi geçici dizininde çalıştı. `boz.py` 10 kırmızı verdi.
Bir çağrıyı doğru sabitine çevirip yorumda bırakmak çıktıyı değiştirmedi,
ama ad kapsamı bunu reddetti. Seçim yalnız tam takım, çalıştırılmadı.

## 4 · Üretici

21.10 TSİ. `python3 -B tools/belge/sayfa260.py --yaz` ile 45 HTML bölümü,
çevrimdışı dizin ve 45 modüllük TSV üretildi. Adlar, imzalar ve modül
yolları kaynaktan geliyor. Kripto için salt okunur sözleşme tablosu kullanıldı.
HTML seçimi ortak Markdown dizinine yeni kayıt gerektirmiyor. Arama için
ağ bağlantısı veya üçüncü taraf paket gerekmiyor. JavaScript kapalıyken
listeler açık kalıyor. 3316 bağ ve 92 program/çıktı bloğu geçti. Ek beş
bozma yakalandı. Seçim yalnız tam takım, çalıştırılmadı.

## 5 · Küçük örnekler

21.11 TSİ. Üç bulgu için dört bağımsız ikili derlendi. C260-001
aynı (0, 0) girdisiyle SIGABRT ve 0, C260-002 eksik, C260-003
geçerli ve farklı çıktılarını verdi. Öneriler yalnız belgede.
Seçim yalnız tam takım, çalıştırılmadı.

## 6 · Kapı ve ilk tur

21.12 TSİ. Harita ve dosyalar commit edildikten sonra
`make -j2 -k --output-sync=target -f Makefile -f tests/drivers/Makefile.drivers`
ile başvuru (7,80 sn), kayıt (1319 canlı satır, 1064 farklı kapı),
Kapı178 (10 test ve 4 bozma), kapsam (631/631) ve taşınabilirlik
(227 dosya) geçti. Seçici tam takıma döndü, çalıştırılmadı.
`/home/msyrt/sinirli.sh python3 -B tests/basvuru260/turlar.py` altı
modülde 12 geçici kaynak değişikliğinden 3’ünü ayırdı. bit, dizi ve
zaman sıfır, arama, metin ve sayisal birer değişikliği yakaladı.

## Ek tur 2

21.13 TSİ. İlk sıralamanın son üç modülüne birer program eklendi.
Negatif bit sayımı ile sıfırın genişliği, kesitin iki ucunun kırpılması
ve yüzyıl başı istisnaları altı ilave değişikliği ayırdı. Sonuç 9/12.
Başvuru 49 program ve 3324 bağla 8,34 sn. Seçim yalnız tam takım.

## Ek tur 3

21.14 TSİ. Yeniden sıralamada birer değişiklik yakalayan arama, metin
ve sayisal seçildi. Olmayan hedef, boş metin ve boş dizinin ortalaması
ile sonuç 12/12. Aynı son kaynak üzerinden turlar 3, 9, 12. Başvuru
52 program, 3334 bağ, 15 bozma ve 37 IR ile 8,47 sn. Seçim yalnız tam takım.

## Envanter denetimi

İlk kapanışta belge bağları, HTML kayıtlarını ortak Markdown şemasında
reddetti. Bu envanter tam olarak kökteki ve belgeler altındaki Markdown
dosyalarını kapsıyor. Dalga 246’daki gibi codex260_belgeler.tsv yalnız
başlıktan oluşuyor. Örnek, imza ve sayfa bağlantılarını 464 satırlık
codex260_adlar.tsv dosyasına ayırdım. Yeniden koşumda belge bağları
(163 belge), Belge154 (421 örnek, 169 ret, 176 imza) ve Başvuru260
geçti. İlk koşumda Kit246 ile stdlib tip, davranış ve 37/37 içe
aktarma denetimleri de geçti. Üç ortak türev yenileme bekliyor.

## Çalışan çağrıların doğrulanması

21.17 TSİ. Her örneğin ikinci koşumunda geçici modül kopyasına işlev
giriş izi eklendi. Boş metin örneğinde değer kolundaki uzunluk çağrısı
çalışmıyordu. İlk programda zaten doğrulanan bu çağrıyı boş metin
örneğinden çıkardım. Aynı değişikliği geri koymak 16. kırmızıyı verdi.
52 program, 410 ayrı işlevin girişi, 3332 bağ ve 37 IR denetimi 14,92 sn.
Seçim yalnız tam takım. Arama betiğinde 509 satırdan “dizi ilk” 2,
“her_iki_var” 1 ve bilinmeyen ad 0 sonuç verdi (Node, örnek DOM).

## Kapanış

Kök makefile ile sürücü alt makefile’ını birlikte okudum.
`/home/msyrt/sinirli.sh make -j2 -k --output-sync=target -f Makefile -f tests/drivers/Makefile.drivers`
sonuna aşağıdaki 13 hedefi ekledim. 21.17.46 TSİ başlangıç.
`build/d260/kapanis.log` yerel koşum günlüğüdür.

| Hedef | Sonuç |
|---|---|
| calistir_basvuru260 | 12,33 sn, 52 program, 410 işlev, 37 IR, 3332 bağ ve 16 bozma |
| calistir_belge154 | 421 örnek, 169 ret, 176 imza |
| calistir_kit246 | 16,08 sn, 35 köken, 90 ölçüm, üç kez 100128 tur, 20 bozma |
| calistir_altin_cikti | 4632 satır, 0 fark |
| calistir_sabotaj158 | 23 test, 1164 kayıt, 435 çözülemedi, 0 hata |
| calistir_kapi_kayit | 1319 canlı satır, 1064 farklı kapı |
| calistir_kapi178 | 10 test, 4 bozma |
| calistir_kapi_kapsam | 631 çağrı kalıbı, 631 giriş |
| calistir_uretilenler | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 163 belge, 58 tarihsel/dış ad, 40 kısa ad |
| calistir_tarif_tasinabilir | 227 dosya |
| lint | Git boşluk ve sürücü envanter denetimleri geçti |
| calistir_chatgpt_kopru | Kart ve 323 test geçti |

Üç ortak tablo yalnız kapanışta 3dcce2ed0 içinde yenilendi.
`make -j2 uretilenler_yenile` yalnız kapı sayısını 485’ten 486’ya çıkardı.
`python3 -B tools/sabotaj/denetle.py --yaz` beş dolaylı adayı ekledi.
`python3 -B tools/altin/cikti.py --derleyici build/codegen --isci 2 --yenile`
ile 144 kaynak özeti ve tabanda eksik bir bağımlılık satırı değişti.
37 sözcük çıktısında yalnız DOSYA_SONU konumu farklı. AST, arayüz,
tanı, çıkış kodu ve kitaplık IR’si aynı. Beş yeni Sabotaj158 adayı
çözülemeyen 435 kayda dahil. Geniş koşum kaydı bulunmadığından
yerleşim, yaş ve kaynak farkı doğrulanmadı.

21.19.20 TSİ bitiş, make çıkışı 0. Atlanan kapı işareti yok. Yaklaşık
29 dakika. Son seçici de yalnız tam takımı istedi. Tam, geniş ve
dayanıklılık takımları çalıştırılmadı. Birleştirme, rebase, push ve
PR yapılmadı. [Bulgular](../../docs/drivers/codex260_bulgular.md)
ve [ad envanteri](../../docs/drivers/codex260_adlar.tsv).
