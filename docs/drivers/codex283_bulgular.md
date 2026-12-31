# Dalga 283 · Birikmiş sistem bulguları

## 1. Taban

Görev 067dc70f5, ebeveyn f577e24ab. 216–281 aralığında bulunan
63 bulgu belgesinden işletim sistemiyle ilgili kayıtlar ayrıldı.
224, 225 ve 272 için bu adda dosya yok. Sürüm geçmişindeki sınama
sonuçlarıyla bu dalda yeniden ölçülenler aşağıda ayrıdır.

| Kaynak | Bugünkü dayanak | Karar |
|---|---|---|
| C278-003 | ARM64 virtio klavyede Shift+PrintScreen iki kayıp üretti. avk_tus 99'u reddediyor. | [C283-001](codex283_yamalar/C283-001.md), Claude |
| C281 | fat32_sektor ve fat32_sektor_yaz içinde 128 sektör. 2.000 iki yuvalı ad için 251 gerekli. | Okuma, yazma ve uzatma birlikte |
| C268 | belge_veri_oku boy, tarih ve saati karşılaştırıyor. Aynı damgadaki farklı baytlar denetlenmiyor. | Önizleme ve tam okuma |
| C271-003 | Araçlar -105 için 20 kez bekliyor. İstemci yönlendirme zincirini baştan alabiliyor. | Tekrarın yerini ölç |
| C271-002, C268-001, Dalga 273 | 1 MiB üstü okumada olağan imleç var. Yazma akışı ve kopyalama ayrı. | Çekirdek akışı Claude |
| C259-003 | Dalga 262, 130 seri örnekte ortak satır düzenlemeyi doğrulamış. | Kapanmış |
| C259-004 | ARM64 av_yon_asama ayrı çekirdek yolu. | Araç seçimi ve hata yönlendirmesi Claude |
| C270, C274 | Kişisel ölçek kaydı var. Eski yazıcının yorumları koruma garantisi yok. | Ortak ayar uyumu ayrı iş |
| C248-001, C254-001, C261, C278-001/002, C281-001/002/003 | Önceki dalgalarda uygulanmış düzeltmeler | Mevcut masaüstü kapıları |
| Dalga 258 | ext2 indeksli dizin yazma ve üçlü dolaylı erişim | Ayrı tasarım gerekir |
| Dalga 229, 238, 247 | Üretim blok birleştirmesi ve akış maliyeti | Ortak çekirdek yolu kapsam dışı |
| C216-002/003, C235 | Sahiplik, kanal ve bölge ömrü | Claude |
| Dalga 227, 230, 236 | Kripto ve bağlantı tablosunun çekirdek yerleşimi | Claude |
| Dalga 241, 253 | Ayırıcıda saklanan blok, CR3 ve sayfa tablosu | Claude. 241'de ölçüm beklentisi zaten düzeltilmiş |
| C230-001 | Konuk derleyicisinin eski ELF yerleşim tanısı | Claude, bu koşumda sınanmadı |
