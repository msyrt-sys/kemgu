# Dalga 64 bulguları

- **C64-001 · Kapı sırası.** GNU Make 4.3 hazır kardeşleri dağıtırken biten önkoşullara geç dönebiliyor. Zaman çizelgesi ve küçük tekrar üretimi [profilde](codex64_profil.md). Sıralama amaçlı boş tarifler gerçek kapıların başarı durumlarını birbirine bağlamıyor.
- **C64-002 · ELF isabeti.** Sıralı komut satırında doğrudan verilen hedef, `test_tumu` hedefinin yerel değişkenini miras almıyor. Ortamı yerel ölçüm sürecinde de kurunca aynı ELF tekrarları içerik anahtarıyla eşleşti. İki derleyici birbirinden ayrı doğrulandı.
- **C64-003 · İlk koşu.** Dalga 63’e göre ara takımın kapı toplamı düştü, son kalan ARM ağ kapısı duvar süresini yükseltti. Soğuk başlangıç tahmini üç tam koşu medyanıyla yenilendi. Değişiklik bütçeleri ve test eşiklerini etkilemiyor.
- **C64-004 · Sayfa hesabı.** TCG’de QMP ve UEFI eşitliği doğrulandı. x86 KVM kaydı henüz yok. 53.138 değerini üreten konağın haritası olmadan farkın kaynağını kesinleştiremiyoruz. [Denetim adımları](codex64_kvm.md).
- **C64-005 · Ölçüm sınırları.** Örneklemeli CPU toplamı kısa süreçleri kaçırabilir. Aynı anda çalışan süreçlerin duvar süreleri örtüşür. Disk sayaçları süreç ağacının yazımıdır, dosya yoluna özgü değildir. Farklı yük, derleme ve önbellek durumları nedeniyle iki takım arasındaki farkı tek değişikliğe atfetmiyoruz.

Derleyici kusuruna rastlanmadı. Dalga görevinin kapsam dışı bıraktığı eski donanım hedeflerini içeren genel `test-drivers` yerine `test-dalga64`, ilgili QEMU kapıları, seçici ve iki ölçümlü takım kullanıldı.
