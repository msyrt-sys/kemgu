# Dalga 24 ilerleme

Çalışma `codex/dalga24` dalında, `6fd7d8c3` görev commit'inin
üzerinde başladı.

## Bölüm 1 — G50

- Yük kayıtlarında eski pcap sayacı, yinelenen FIN'i ve önceki veri
  aralığının içinde başlayan yeniden iletimi kaçırdı. Yeni sayım gerçek
  QEMU kapanışı, bağlantı başına sıra alanı ve konuk sayacıyla tam
  eşitlik arıyor.
- Tam 4 MiB ısındırmalı kapı C ve self-host ile geçti. İlk FIN'in
  onaylanmadığı 64 KiB deneyinde iki derleyici de `5=5` verdi.
- FIN sayımını kaldıran değişiklik iki derleyicinin kaydını,
  yalnız başlangıç numarasını karşılaştıran değişiklik ise
  C'nin gerçek yük kaydını kırmızıya düşürdü.
- 18 CPU işçisi altında 10 taban turu tamamlandı. Eski sayaç
  20 derleyici kaydının altısında eksik saydı. Yeni sayaç aynı
  20 kaydın ve 10 bağımsız sonraki turdaki 20 kaydın tümünde eşleşti.
  Atlanan doğrulama yok.

## Bölüm 2 — Yük taraması

- Dalga 23 taramasına sekiz QEMU senaryosu eklendi. 32 kapı
  ve 99 kararın 96'sı ilk taramada geçti. Üç disk turunu
  RAM disk önkoşulunu kapsamayan dış süre sınırı durdurdu.
- Make bağımlılık ağacıyla dış süre hesabı düzeltildi. Disk
  kapısı, kesintisiz 18 CPU işçisi altında 527,60, 458,04
  ve 455,04 sn'de üç kez geçti.
- ARM'da aynı çekirdek ürünlerini kullanan üç kapı tek gruba
  alındı. ARM kabuk paritesi KVM'de iki derleyiciyle üçer kez
  geçti. DNS seçimi, disk önkoşul bütçesi ve ARM grup ayrımı
  sabotajları beklenen kırmızıyı verdi.
