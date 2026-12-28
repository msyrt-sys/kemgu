N dizisiyle izlenen 4.852 KEMGU dosyasının iki kipte çıktısı tabanla aynı kaldı ve dört çekirdek ölçümünde süre, CPU ve tepe bellek ortancaları düştü.
B önerisi 400 ithalli zinciri 8 MiB yığında tamamladı ve ayrıştırma sayısını 80.601'den 401'e indirdi, ancak yükleyiciye hâlâ 80.200 kez giriliyor.
C önerisi sonlu çeşit zincirini kabul ediyor ve büyüyen örnekleme çevrimlerini iki kipte de T050 ile reddediyor.

# Dalga 126 bulguları

[Uygulama sırası ve tekrar komutları](codex126/SIRA.md) ·
[İlerleme ve kapı sonuçları](codex126_ilerleme.md)

## H0 · Derleyici hızı

[41 dönüşümlü çiftin ölçümleri](codex126/OLCUM.md) N dizisini kapsıyor.
ARM64 LLVM CPU ortancası 1004,205 ms'den 972,804 ms'ye indi.
En küçük farklar paylaşılan makinede anlamlı bir hızlanma kanıtlamıyor.

**C126-006** Modül gövdelerinin denetiminde aynı imzalar tekrar taşınıyor.
Ayrıştırıcı girişleri doğrusal olsa da 400 ithalde 80.200 ağaç açılıyor.
B'nin ölçülen en yüksek bellek oranı 1,128. Kabuk denetimi yavaşladı.
İki ayrı tipin aynı adı taşıması ikinci bir geçiş gerektiriyor.
[Modül tasarımı ve ölçümü](codex126/MODUL.md) bu yüzden ayrı tutuldu.

## H3 · Doğruluk

| Bulgu | İlk tanık veya ölçüm | Öneri durumu |
|---|---|---|
| C126-001 | 8 MiB yığında dosya zinciri, bu tabanda 361, kg99'da 390 ithal ile sinyal 11 | B126_02 ile 400 ithal iki kipte geçti |
| C126-002 | 20.000 iç içe blokta sinyal 11 | Açık, 12.000 geçti |
| C126-003 | 20.000 iç içe Dizi tipinde sinyal 11 | Açık, 12.000 geçti |
| C126-004 | 26 çeşit tanımında check kabul, LLVM ret | C126_01 ile 100 tanım geçti |
| C126-005 | G42 kodunu tanı dizini aracı okuyamıyor | D126_01 ve yenilenen kitap sayfası ayrı kopyada doğrulandı |
| C126-007 | 33 işlevli gerçekzamanlı çevrim RT003, 34 işlevli çevrim kabul | Açık, iç RT005 dışarı taşınmıyor |
| C126-008 | 9 yeniden yayımda kabul edilen iki örneğin LLVM çağrıları tanımsız | Açık, clang -c ikisini de reddetti |
| C126-009 | 17 yıldızlı yeniden yayımda T002 | Açık, ilk 16 geçiyor |

[Sayısal sınırlar ve tanıklar](codex126/SINIRLAR.md) ile
[taban kapıları](codex126/KAPILAR.md) ayrıntıları içeriyor.
Öneriler derleyici kaynaklarına uygulanmadı.
