# Dalga 202 ilerleme notu

Başlangıç 30 Aralık 01.58 TRT. Dal codex/dalga202, görev dca568407,
ebeveyn 98d247269. ARM64, en çok iki make işi. Her bölümde
`python3 -B tools/kapi/kapi_secici.py --taban dca568407` önizlemesi
kullanılıyor. Eşlenmeyen yollar test_tumu seçtiği için kullanıcı eki
gereğince test_secili yerine doğrudan kapılar çalıştırılıyor.

## 1. Kıyas

02.02 · Taban hiz175 (17 modül) ve hiz180 geçti. 26 iş × 3 boy × 3 süreçte
C, görev tabanı ve çalışma ağacı çıktı eşliği geçti. İlk C denemesinde
kod noktaları ve JSON'un yalnız skaler olması oranı şişirdi. ASCII hızlı
yolları eklendi. 8 KiB taban oranları %27,30 ve %48,41 oldu. Desen
komutlarını paketleyen ölçüm dizisine iki yanda da baştan yer ayrıldı.
