# Kripto modüllerini okumak

İşlevlerin girişleri, hata koşulları ve testleri için [sözleşme tablosunu](README.md)
aç. Sayfada örneğin `hkdf_sha256_cikar` adını ara. İşlevin hangi türleri
aldığını ve hangi deneye bağlandığını aynı satırda görebilirsin.

- [Anahtar yaşam süresi](../../stdlib/kripto/anahtar.kem) için
  [tek kullanımlık değerler](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-bel-002) kuralına bak.
- [Karma](../../stdlib/kripto/karma.kem), [HKDF](../../stdlib/kripto/hkdf_sha256.kem)
  ve [BLAKE3](../../stdlib/kripto/blake3.kem) ayrı kaynak dosyalarındadır.
- [Rastgele veri](../../stdlib/kripto/rastgele.kem) ve
  [şifreleme](../../stdlib/kripto/sifre.kem) için kullanacağın işlevin önkoşullarını oku.

[Derleyicinin sabit süre denetimi](../dil/KEMGU_Dil_Tanimi_1.0.md#dt-es-002)
kaynak koduna uygulanır. Bundan belirli bir işlemcide ölçülmüş süre veya
üretim ortamı için güvenlik güvencesi çıkarılamaz.

[Önceki metni arşivde oku](../arsiv/kripto.md).
