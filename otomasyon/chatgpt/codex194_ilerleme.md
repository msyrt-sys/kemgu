# Dalga 194 çalışması

29 Aralık 2026, TSİ. Dal `codex/dalga194`, taban `h0/vektor` (`5155b7c4d`),
görev `8f1ff9642`. Başlangıç 23.39. Paralel koşum eki geçerli.
`python3 -B tools/kapi/kapi_secici.py --dosya selfhost/codegen.kem`
tek hedef olarak `test_tumu` seçti. Bu nedenle bölümlerde kapıları doğrudan
çalıştırdım. Tam takım, geniş takım ve dayanıklılık takımı çalıştırılmadı.

## 1. Yerleşikler

23.46. Tabanın reddettiği üç dönüşüm (E002) ve yedi çağrı (T002) artık
iki kipte de geçiyor. Mevcut iki indirgeme de geçti. Eski kurucu ile
üretilen IR'ı önce -O0 bağladım. Taban ile kullanıcı işlevleri, yerel
kapanışlar (yedişer ad), Dalga 191 örneği ve özdeş vektör dönüşümünü
karşılaştırdım. 16 programda kabul, tanı ve LLVM çıktısı birebir aynı.
Yeni korpus örneğinin çıkışı hem tip kapılı hem `--tip-atla` ile 42.
