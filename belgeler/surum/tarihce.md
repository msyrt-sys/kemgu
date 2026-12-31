# Tarihî metinler ve güncel karşılıkları

Bu dizindeki eski metinler tasarım gerekçelerini ve deneme koşullarını
korur. Bugün program yazarken [dil tanımını](../dil/KEMGU_Dil_Tanimi_1.0.md)
ve [kurulumu](../kurulum/README.md) kullan.

| Tarihî metin | Bugün nereden başlamalı? |
|---|---|
| [Sözcükler](../KEMGU_Lexer_Spesifikasyonu.md) ve [dilbilgisi](../KEMGU_Grammar_EBNF.md) | [Sözcük yapısı](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-soz-001) |
| [Lineer tipler](../KEMGU_Linear_Types_Spec_V1.md), [yetki](../KEMGU_Capability_Spec_V1.md) ve [vektörler](../KEMGU_SIMD_Spec_V1.md) | [Türler](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-tip-001) ve [kaynak kullanımı](../kitap/05-tekkez.md) |
| [Sabit süre](../KEMGU_Sabitsure_Spec_V1.md) ve [gerçek zaman](../KEMGU_Realtime_Spec_V1.md) | [Sabit süre](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-es-002) ve [gerçek zaman](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-es-003) |
| [Önceki başlangıç](../arsiv/BASLAMAK.md), [mimari](../arsiv/MIMARI.md) ve [hazırlık değerlendirmesi](../arsiv/KEMGU-OS-readiness.md) | [İlk program](../../README.md) ve [sürüm taslağı](1.0.md) |
| [Sürücü günlüğü](../arsiv/D-086_Driver_Entegrasyon_Gunlugu.md) ve [önceki karşılaştırma](../arsiv/D3_Selfhost_Parite_Denetimi.md) | [Sanal açılış](../kurulum/qemu.md) ve [derleme](../kurulum/README.md) |
| [İspat genişletme planı](../arsiv/KEMGU_DRF_Genisletme_Plan.md) ve [onarım planı](../KEMGU_Mekanize_Onarim_Plan.md) | [Bellek modeli](../KEMGU_Bellek_Modeli.md) ve [sürüm hedefi](../KEMGU_1.0_Hedefi.md) |
| [Dil rehberi](../arsiv/KILAVUZ.md) ve [kripto taslağı](../arsiv/kripto.md) | [Kitap](../kitap/01-baslangic.md) ve [kütüphane sözleşmeleri](../stdlib/README.md) |
| [Bölge analizi](../arsiv/F4.2b_Direktif.md) ve [varyant üretimi](../arsiv/TaggedUnion_Codegen_Direktif.md) | [Derleyici mimarisi](../MIMARI.md) |
| [Eski hedefler](../arsiv/KEMGU_Direktif_Ek_v1.1.md) ve [literatür notu](../arsiv/KEMGU-novelty-pozisyon.md) | [Kabul ölçütleri](../KEMGU_1.0_Hedefi.md) ve [bellek modeli](../KEMGU_Bellek_Modeli.md) |

Eski tasarımlarda anılan C derleyicisi kaldırıldı. Önceki kaynak
dosyalarını arıyorsan `c-kahin-son` etiketine bak. Bugünkü derleyici
[kendi dilindeki kaynaktan](../../selfhost/codegen.kem) kurulur.

[Ayrık derleme](../KEMGU_Ayrik_Derleme_Tasarimi.md),
[uzun ömürlü bellek](../KEMGU_E4k_Uzun_Omur_Tasarimi.md) ve
[kanal ömrü](../Kanal_Omru_Arastirma_Notu.md) metinlerindeki ölçümler
tasarımın yazıldığı tarihe aittir. Geçici çıktılar ve eski dosya
adları [ad listesinde](../../tools/belge/kisa_adlar.tsv) açıklanır.
