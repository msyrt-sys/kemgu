# Dalga 161 · dış kabul kanıtlarının sınırları

- H1.11 için yerel `c-kahin-son` açıklamalı etikettir. Nesnesi
  `b9f6936fb`, hedef commit’i `a37898d54`. İki kimliği karşılaştırmak
  doğru bir yayını reddeder. Araç önce nesneyi, sonra arşiv hedefini denetler.
- GitHub Actions ve etiket dosyalarını yayın sorumlusu sağlar. SHA-256
  girdiyi tanımlar. Çevrimdışı araç dosyanın gerçekten sunucudan geldiğini
  doğrulayamaz. G6 özetindeki rc=0 yalnızca fiziksel parçayı belgeler.
  H1.6 için ayrı takım günlüğündeki bütün kapılar ve tek derleyici
  doğrulaması da gerekir.
- G157'de tanınmayan UART satırları ilk denemede ayrıştırıcıya boş değer
  olarak ulaştı. Artık özgün satır konumları korunuyor. Sanal makine izi
  veya yazdırılmış kabuk komutu açılış sayılmıyor. USB yönteminin ve
  kılavuzun izlendiğinin teyidi operatöre ait.
- Yerel origin/main bu koşum sırasında ilerledi. H5.11 eksiklerini
  `durum.py --json` içinde `eksik_birlesmeler` alanından oku. D-984
  onayını içermeyen geçmiş yeterli sayılmaz. Ardışık birleşme sayısı
  belirlenmedi.
- Kılavuzdaki ekleme komutları geçici bir Git geçmişi ve sentetik
  dosyalarla denendi. Gerçek CI, yayın veya fiziksel kabul sonucu
  çıkarılmadı. Derleyici kusuru gözlenmedi.
- Bütçe kapısında 58 koşucu sınamasının 57'si geçti. Kalan
  `kurulum_test.py` içindeki `test_shellcheck` sınaması konakta
  ShellCheck bulunmadığı için atlandı. Ağdan paket indirilmedi.
  Yeni kabul kapısı ve seçili koşumda atlama yok.
