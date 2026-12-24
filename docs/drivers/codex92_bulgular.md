# 1.0 belgeleri için gözlemler

## C92-001 · Yardım ile küçük USB imajının içeriği

Linux ARM64 üzerinde `make kurulum_imajlari` ile üretilen x86_64 USB
imajında masaüstünü kapatıp seri kabukta denedim.

```text
> yardim wc
wc [-lwc] satır, kelime veya bayt sayar.
> mkdir /ram/deney
> cd /ram/deney
> yaz a elma
> wc -l a
HATA bilinmeyen komut
```

Yardım tüm programları
kapsıyor. Küçük imaj yalnız sınırlı sayıda çalıştırılabilir dosya
içeriyor. ARM64 imajında `echo elma | wc -w` sonucu `1`.
İmaj içerikleri değişmedi. Bu farkı kılavuzda belirttim.

## Doğrulama sınırları

- Linux x86_64 ve Windows için paket isimleri ve komut blokları
  incelendi. Yerel konak Linux ARM64. VS Code arayüzü açılmadı.
- Sanal açılışta grafik aygıtları etkin. Pencereyi konakta göstermeden
  seri çıktı, ekran özeti ve kapanış olayı denetlendi.
- Başka makineye, fiziksel diske ve kurulum ağına erişilmedi.
  Paket kurulumu ve gerçek bilgisayar tarifi çalıştırılmadı.
- Derleyici kusuru gözlenmedi. Derleyici ve işletim sistemi kodu değişmedi.

## 1.0 sonrası

Yeni özellik önerisi yok.
