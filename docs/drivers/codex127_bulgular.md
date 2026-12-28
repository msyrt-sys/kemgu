# Dalga 127 · İlk kullanım

Düzenleyici ilk kayıtta var olan bir dosyayı kesebiliyor, başarısız kayıtta yeni yolu bağlı tutabiliyordu.
Esc ile oturumdan çıkmak başka bir penceredeki kaydedilmemiş belgeyi de kaybettirebiliyordu.
Bir saatlik oturumda boş bellek değişmedi, çizim medyanı %51,53 arttı.

## H6 · İlk kullanımdaki sorunlar

| Kimlik | Kullanıcı etkisi | Onarım ve sınama |
|---|---|---|
| C127-001 | İlk kayıt aynı adlı dosyayı kesebiliyordu | Yalnız yeni hedef açan kip 35. Konak 1, iş 26 |
| C127-002 | Çakışma kodu anlaşılmıyordu | Kullanımdaki ad için Ctrl+Shift+S önerisi. Konak 2, iş 26 |
| C127-003 | Başarısız farklı kayıttan sonra Ctrl+S yanlış yola gidebilirdi | Hata durumunda önceki yolu koru. Konak 3 |
| C127-004 | Salt okunur hedefte yalnız hata kodu görünüyordu | Yazılabilir bir adla kaydetme önerisi. Konak 4, iş 25 |
| C127-005 | Boş ad sessizce geçiliyordu | Adın eksik olduğunu ve yeniden deneme tuşlarını göster. Konak 5 |
| C127-006 | Boş arama, eşleşme yok sanılıyordu | Boş sorguyu ayrı bildir. Konak 6 |
| C127-007 | Değiştirme seçiminde geçersiz yanıt aynı soruya dönüyordu | 1 veya 2 beklendiğini belirt. Konak 7 |
| C127-008 | Esc kayıtsız belgeyi kapatıyordu | Küçültülmüş veya farklı masadaki belgeyi de öne getir, onay iste. Konak 8, işler 09 ve 30 |
| C127-009 | Var olan belgeyi farklı adla kaydetmek için ikinci bir pencereye kopyalamak gerekiyordu | Ctrl+Shift+S. Konak 9, iş 08 |
| C127-010 | Kayıt hatasıyla taslağın durumu belirsizdi | Farklı kayıt başarısızsa önceki dosyanın üzerine yazabilecek Ctrl+S yerine Ctrl+Shift+S önerilir. Konak 10, iş 21 |
| C127-011 | İsimsiz belgede kaydetme tuşu görünmüyordu | Durum çubuğunda Ctrl+S |
| C127-012 | Seçimsiz F5, F6 ve Delete sessizdi | Önce bir satır seçme uyarısı |
| C127-013 | F6 ile yeniden adlandırma ve F5 ile kopyalama gizliydi | Dosyalar alt satırında işlem adları |
| C127-014 | Uzun hedefin sonu görünmüyordu | Etiket genişliğini karakterle ölç ve son bölümü göster |
| C127-015 | Program bulunamayınca açma hatasından ayırt edilmiyordu | Bulunamayan program için yol denetimi önerisi |
| C127-017 | Menüdeki Kapat, Esc denetimini atlıyordu | İki çıkış yolu aynı onayı ister. Konak 16, iş 30 |

## H6 · Açık ölçüm bulguları

**C127-016** · ARM64 KVM'de kullanıcı masaüstü ELF'i MASA_PROFIL açıkken
girişten hemen sonra 139 ile sonlanıyor. Aynı diskte normal ELF ve
profil kapalı M127 ELF'i açıldı. Kullanıcı sayacı okuması olası neden.
Kesin neden belirlenmedi. Çekirdek ve derleyici değiştirilmedi.

**C127-018** · x86_64 TCG, tohum 127, aynı konukta 54 tur. İlk ve
son 13 turun çizim medyanları 15934813 ve 24146705 TSC tıkı. %25
sınırı aşıldı. TSC konak beklemelerini de içerebilir. Bu koşumla
paylaşımlı makine yükü ve uygulama maliyeti birbirinden ayrılamadı.
Her tur sonunda 39706 boş çerçeve vardı. Ayrıntılar
[tur tablosunda](codex127_ilerleme.md).

## H8 · Kanıt sınırları

Kılavuzun Günlük uygulamalar bölümündeki 01–30 adımları kapının girdisidir.
Kullanıcı belgeleri is, foto ve yeni dizinleri üzerinden izlenir. Deneme
ELF'i yalnız iki hedefte açma çağrısı yerine dolu disk ve salt okunur
hatası üretir. Bu deneyler FAT sürücüsünün hata üretimini ölçmez.
Ekranın saat ve imleç gibi değişken bölgeleri karma dışında kalır.

## 1.0 sonrası

Bu dalgada H6 ve H8 dışında bir çalışma önerilmedi.
