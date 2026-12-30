# Dalga 262 · Seri kabukta satır düzenleme
İlk 15 tuş dizisinde ARM64 5/15'ten 15/15'e çıktı. x86_64 15/15 kaldı.
Son ölçümde aynı 130 seri senaryo ve 11 hücre denetimi iki mimaride de doğru.
64 kayıtlık geçmiş, Ctrl+R, Tab ve kod noktasıyla silme ortak kodda.
İlk turun en çok yankı üreten üç işinde iki konuğun toplamı 153.417 bayttan 17.906 bayta indi.

## Önce ve sonra

[İlk karşılaştırma](../../otomasyon/chatgpt/codex262_ilerleme.md) ve
[Dalga 259'daki örnekler](codex259_yamalar/C259-003.md) temel alındı.
İstemler farklı. ARM64 seri istemi `kemgu> `, PC seri hazır işareti
`KABUK_HAZIR` ve varsayılan düzenleme istemi `> `. Konak, yankı ve
hazır işaretini ayırıp yanıtı LF dahil bayt bayt karşılaştırıyor.
İki konuk ayrıca beklenen yanıtla ayrı ayrı karşılaştırılıyor.

| Davranış | ARM64 tabanı | x86_64 tabanı | Son durum |
|---|---|---|---|
| Yukarı ve aşağı | `[A` ve `[B` komuta karışır | Var | Geçmiş ve yarım taslağa dönüş |
| Ctrl+R ve yinelenen Ctrl+R | Arama yok | Var | Türkçe sorgu, önceki eş, eşleşme yok iletisi |
| geçmiş, gecmis ara, !2, !-1 | Yok | Var | 64 kayıt, hata ve başarı kodları, oturum değişiminde sıfırlama |
| Tab | Yok | Var | Komut, takma ad, işlev, baslat, yol ve Türkçe FAT adı |
| Sol, sağ, geri ve ileri sil | Bayt silme | Kod noktası | Kod noktasıyla silme ve ekleme |
| Uzun satır | Ham yankı | Tek fiziksel satır silinir | Yeniden çizimde önceki satırlar temizlenir |
| Girdi sınırı | 4095 bayt | 1024 kod noktası, fazlası yok sayılır | 1024 kod noktası, taşan komut yürütülmez |

[Seri olayları ve geçmiş](../../drivers/seri/kabuk.kem) mevcut
SatirDuzenleyici'yi kullanıyor. Ardışık aynı komutlar tek kayıt.
Geçmiş sorguları ve geçersiz numaralar kayıt düşürmüyor. PC'nin
oturumsuz kapanışta disk geçmişi saklama davranışı korundu.
ARM64'e disk geçmişi eklenmedi.

[Tamamlama](../../drivers/seri/tamamla.kem) tek eşte bileşeni değiştirip
sağdaki argümanları korur. Birden çok eşte yalnız ortak öneki ekler.
Aday listesi ayrı satırda başlar. Dizinlerin sonuna eğik çizgi gelir. İki mimarinin bağları ve kurulu
programları farklı olabilir. ARM64 baslat adaylarını /ev/bin'den okur.
Dosya sistemi izinleri ve ad karşılaştırma kuralları değişmedi.

[Terminal](../../drivers/seri/ekran.kem) 80 sütun varsayar.
`ayarla COLUMNS=32` sonraki komutlarda 32 sütun kullanır. 16–1000
dışında ve geçersiz değerlerde 80'e döner. UART uçtan genişlik
öğrenmiyor. İmleç kod noktasıyla, terminal konumu hücreyle ilerler.
Temel birleşen işaretler ve yaygın çift hücreli karakterler hesaba
katılır. Bütün Unicode dizilerinde, özellikle birleşik emojilerde,
her terminalle aynı genişlik garanti edilmez.

## Ek turlar

Ölçü, Enter yanıtından önce iki seri uçtan konakta alınan yankı
baytları. Aynı 10 düzenleme işinde iki mimarinin toplamına göre
ilk üçü seçildi. İkinci turdan sonra sıralamaya giren silme de
gösteriliyor. İlk ölçüm fa2a2e9fb, ikinci 11cc406a0, üçüncü b32ac317d.
Sayılar süre veya çekirdeğin çalıştırdığı komut sayısı değildir.

| İş | ARM64 ilk | 2. tur | 3. tur | x86_64 ilk | 2. tur | 3. tur |
|---|---:|---:|---:|---:|---:|---:|
| Geniş satırda araya ekleme | 33197 | 1142 | 1142 | 61857 | 30237 | 7309 |
| Satır başına dönme | 2882 | 740 | 740 | 33335 | 31223 | 6907 |
| Dar satırda Ctrl+K | 8408 | 434 | 434 | 13738 | 6014 | 1374 |
| İlk üç toplam | 44487 | 2316 | 2316 | 108930 | 67474 | 15590 |
| Sarmadan geri silme | 2995 | 2995 | 554 | 18325 | 18325 | 4103 |

İkinci turda yalnız imleci taşıyan tuşlar metni yeniden yazmıyor.
Üçüncü turda sarılmış satırın sonundaki ekleme ve tek hücrelik
silme tüm satırı göndermiyor. İlk üç işte toplam düşüş %88,33.
ARM64'te bu üç işin üçüncü turunda ek kazanç yok. PC'de kısa satırlar
mevcut seri istemcilerinin beklediği tam tuş yankısını koruyor.

## Tekrar ve kapsam

Depo kökünde üretim çekirdeklerini hazırlayıp ortak KEMGU testini ve
dört konuğu tek 60 saniyelik sınırda çalıştırmak için

```sh
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_seri262
```

Çekirdeklerin sıfırdan derlenmesi ve ARM açılış testleri bu sürenin
dışında. [Koşucu](../../tests/seri262/seri.py) TCG ve tek vCPU kullanır.
Her konuğun yeni FAT imajı ve soketi build altında. Aynı anda tek
QEMU çalışır. [Hücre denetimi](../../tests/seri262/terminal.py) canlı
seri çıktıyı işler. [Konak testi](../../tests/seri262/ortak_test.kem.in)
ortak öneki, kapasite reddini ve sütun ayarını denetler.
[Üreteç](../../tests/seri262/ortak.py) beklenen önekleri Python ile
hesaplar. Test kaynağı koşuma özel build dizininde oluşur.

Her mimaride ayrı bir açılışta iki hesap kullanılır. Çıkış ve giriş
arasında geçmiş taşınmaz. PC parola alanı için QEMU klavyesi, ARM64
için PL011 kullanılır. İki tarafta komutlar seri girişten gelir.
Klavye düzeni, grafik terminal, fiziksel kart ve farklı UART hızları
ölçülmedi. Alt kabukların veya başka parola okuyucularının satır
düzenleyicileri değiştirilmedi.

[PL011](codex262_yamalar/C262-001.md), [sarma](codex262_yamalar/C262-002.md), [kapasite](codex262_yamalar/C262-003.md) ile
[aday listesi](codex262_yamalar/C262-004.md) için en küçük girdiler ve
uygulanan düzeltmeler kayıtlı. Derleyici kusuru saptanmadı. Dalga
259'daki yerleşik araç, hata akışı ve grep harf eşleme farkları
bu çalışmanın dışında.
