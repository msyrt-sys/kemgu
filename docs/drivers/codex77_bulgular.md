# Dalga 77 bulguları

## C77-001 · Dil özetinde eksik anahtar kelimeler

`CLAUDE.md` dil özetinde “41 Anahtar Kelime” yazıyor. C tablosunda
`grep -c '^    {"' src/anahtar_kelime.c` ile 46 kayıt sayılıyor.
UTF-8 kaçışlarını ve yan yana yazılmış C dizgilerini açıp listedeki
sözcüklerle karşılaştırınca `genel`, `küresel`, `satıriçi_asm`,
`çeşit` ve `çıplak` eksik. Özet ve hedef belgesi değiştirilmedi.

En küçük deneme için aşağıdaki satırı `build/sozcuk.kem` olarak kaydet.

```text
işlev main() -> tam32 { değişken genel: tam32 = 1; ver 0; }
```

| Komut | rc | Sırayla tanılar |
|---|---:|---|
| `build/kemgu --check build/sozcuk.kem` | 1 | P080, P081, P010, P082, P101, P010, P101 |
| `build/codegen --check build/sozcuk.kem` | 0 | P080, P081, P010, P082, P101, P010, P101 |

İlk tanı P080, ilk satırın 37. sütununda değişken adı bekliyor.
İki derleyici de bu kullanımı reddediyor. Fark belge ile kaynak arasında.

## 1.0 sonrası

Kurulum örneklerinin her konak işletim sisteminde etkileşimli
olarak tekrarlanması ayrı çalışma gerektirir. Bu koşum Linux ARM64
üzerindeydi. Windows paket listesi CI ile karşılaştırıldı.

## Önerilen LOOP metni

H8 için [kurulum](../../belgeler/KURULUM.md),
[dil kitabı](../../belgeler/kitap/01-baslangic.md) ve
[sürüm notları taslağı](../../belgeler/SURUM_NOTLARI_1.0.md)
eklendi. `calistir_kitap` iki derleyiciyle örnekleri ve tanı dizinini,
`calistir_kurulum` paketleri, `calistir_kurulum_qemu` ARM64 kabuğunu,
x86 USB ve PXE masaüstünü sınar. BELGE15 yardım listesi farklarını
iki yönde bildirir. Fiziksel kurulumun kabulü ayrı değerlendirilir.

## Kapsam notu

Ek havuzdaki kök `README.md`, dalganın KAPSAM listesinde yok.
Mevcut Windows odaklı bölümde Linux desteği gelecek iş olarak
görünüyor. Yeni paket, komut ve belge bağlantıları için ayrı bir
[yama](KEMGU-README.patch) hazırlandı. İzlenen README değiştirilmedi.
