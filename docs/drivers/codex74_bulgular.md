# Dalga 74 bulguları

## Ortak koşucu

20.12 13.36–14.50 arasında beşinci grubun sırada kalma süresi 74 dakikayı geçti. Yük başlamadı. Dört hedef dizinini de tabandaki içerikle build/ altında ayırdım. Böylece son grubun sonucu sonraki onarımlardan etkilenmez. Diğer oturumun kilidi korunuyor.

## Kâhin zamanlaması

- ARM'de CNTVCT örneği seri ve QMP'de aynıydı. İkinci örnek penceresinin duvar süresi VM duraklamasını da kapsıyordu. İki gerçek sınır aşımı ve ayrıca kontrollü 210 ms duraklama bunu ayırdı. Zamanlayıcı kesmesinin kendisi gecikirse konuk da bant dışına çıkabilir. Bu durum hâlâ kırmızı.
- Paket hatasında beklenen çıktı `HATA bilinmeyen komut` satırında bitiyordu. Gerçek seri dosyasında devamı `KABUK_HAZIR` ve `Sistem kapatılıyor.` idi. QEMU S5 kodu sıfırdı. Okuma yarışını kapanıştan önce tam komut yanıtını bekleyerek giderdim.
