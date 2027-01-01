# KEMGU ile ilk düzenleme

Linux dil arşivini açıp sağlama listesini denetle. Kurulum kılavuzundaki
varsayılan hedefe kur ve ilk.kem örneğini çalışma dizinine kopyala.
Aşağıdaki komutları o dizinde çalıştır. İlk komut tip denetimini geçmeli,
ikinci komut 42 yazmalı.

```shell
"$HOME/.local/kemgu/kemgu" --check ilk.kem
"$HOME/.local/kemgu/kemgu" calistir ilk.kem
```

## VS Code 1.74 ve sonrası

1. Uzantılar görünümünün üç noktalı menüsünden **Install from VSIX…**
   seçeneğini aç. Açtığın dil arşivinin editor dizininden **kemgu.vsix**
   dosyasını seç. Daha önce geliştirme kopyasını kurduysan onu devre dışı bırak.
2. Güvendiğin bir klasörde ilk.kem dosyasını aç. Sağ altta dil olarak
   KEMGU görünmeli. Uzantı varsayılan olarak `~/.local/kemgu/kemgu`
   başlatıcısını kullanır. Farklı bir hedef seçtiysen kullanıcı ayarlarında
   `kemgu.serverPath` değerine kurulu başlatıcının tam yolunu yaz ve
   pencereyi yeniden yükle. Bu alana seçenek veya kabuk komutu ekleme.
3. Örnekte bir değişkenin kullanıldığı yerde adını boz. Sorunlar panelinde
   tanıyı görüp geri al. Tanının altında bir bildirim bağlantısı varsa
   beklenen tipin yazıldığı yere gitmek için bağlantıya tıkla.
4. Komut paletinden **KEMGU: Bu dosyayı denetle** veya **KEMGU: Bu dosyayı
   çalıştır** seç. Komut dosyayı kaydeder ve görev terminalinde çalışır.
   Çalıştırma için clang ve lld gerekir. Yalnızca güvendiğin kodu çalıştır.

Güvenilmeyen çalışma alanında istemci başlamaz. Sunucu beklenmedik biçimde
kapanırsa uzantı oturum başına iki kez yeniden dener. Başlatılamazsa yolu
ve çalıştırma iznini denetle.

Komşu modülde bir işlevin adını değiştir. Modülü doğrudan veya dolaylı
kullanan açık dosyaların tanıları **kaydetmeden** Sorunlar panelinde
güncellenir. Adı geri alınca bu hatalar temizlenir. Sunucu açık metni
kullanır. Modülü kapatınca diskteki sürüme döner. Kaydederken uzantı diğer
dosyaları açık tutar. Sunucu kaydetme bildirimini destekliyorsa yalnız
kaydedilen dosyayı bildirir ve sunucu isterse metni de gönderir.

Uzantı eski sürüme, kapalı dosyaya veya tanımadığı bir adrese gelen
tanıyı göstermez. VS Code silme olayı bildirirse açık dosyanın tanılarını
kaldırır. Dosyayı yeniden kaydeder veya açarsan izlemeye devam eder.
Dışarıdan değiştirilen kapalı dosyaları izlemez. Yalnız artımlı değişiklik
desteği bildiren eski sunucularda düzenlemeye devam edebilirsin. Sunucu
komşu tanılarını yayımlamıyorsa tüketici dosyayı yeniden açarak denetle.

### Hızlı düzeltme ve gezinme

1. Bir işlev gövdesine `yazdir_tma(42);` yaz. Altı çizili adın üzerinde
   **Ctrl+.** tuşlarına bas ve `yazdir_tam` önerisini seç. Derleyici tek
   bir ad önermiyorsa uzantı yazım düzeltmesi sunmaz.
2. Aynı gövdede henüz tanımlamadığın bir adla `sayı = 42;` yaz.
   **Ctrl+.** ile değişkeni bildir. Sonuç `değişken sayı = 42;` olur.
   Bu işlem, tek satırdaki yalın atamanın ilk değerini korur.
3. Kurulum paketindeki sunucu ve VSIX ile komşu modülü ve onu kullanan
   dosyaları aç. Çağrı üzerinde **F12** ile tanıma git, **Shift+F12** ile
   başvuruları listele. **F2** ile adı değiştirirken düzenlemeleri önizle.
   Sorgu sürerken başka bir belgeyi değiştirirsen sorguyu yinele.

Örneğin yan.kem içinde `genel işlev ölç() -> tam32 { ver 7; }` olsun.
Ana dosyada `kullan yan;` ile `yan::ölç()` çağrısını veya tek satırda
`kullan yan::{ölç};` ile `ölç()` çağrısını dene. Seçmeli aktarım desteği
aynı dizindeki açık dosyalarda, aynı satırda bildirilen genel işlevleri
kapsar. Takma adları, çok satırlı aktarımları ve kapalı dosyaları ayrıca
kontrol et. Yeni ad tüketici dosyada zaten geçiyorsa uzantı çakışma
olasılığı nedeniyle işlemi durdurabilir.

## Başka düzenleyiciler

Sunucu standart girdi ve çıktı üzerinden LSP konuşur. Aşağıdaki örneklerde
istemci, kurulu başlatıcıyı tek bir `--lsp` argümanıyla açar. Sunucu
tanıları kendisi gönderir. Sütunlar UTF-16 birimleridir.

### Vim ve vim-lsp (denenmedi)

vim-lsp kuruluysa aşağıdaki satırları vimrc dosyana ekle.

```vim
augroup kemgu
  autocmd!
  autocmd BufRead,BufNewFile *.kem setfiletype kemgu
  autocmd User lsp_setup call lsp#register_server({
        \ 'name': 'kemgu',
        \ 'cmd': {info -> [expand('~/.local/kemgu/kemgu'), '--lsp']},
        \ 'allowlist': ['kemgu']})
augroup END
```

### Emacs ve Eglot (denenmedi)

Emacs 29 veya sonrasında başlangıç dosyasında basit bir kip tanımla.

```elisp
(require 'eglot)
(define-derived-mode kemgu-mode prog-mode "KEMGU")
(add-to-list 'auto-mode-alist '("\\.kem\\'" . kemgu-mode))
(add-to-list 'eglot-server-programs
             `(kemgu-mode . (,(expand-file-name "~/.local/kemgu/kemgu") "--lsp")))
(add-hook 'kemgu-mode-hook #'eglot-ensure)
```

### Helix (denenmedi)

Kurulum hedefi olan `~/.local/kemgu` dizini Helix'in PATH değişkeninde
bulunsun. Kullanıcı languages.toml dosyana şu bölümleri ekle.

```toml
[language-server.kemgu]
command = "kemgu"
args = ["--lsp"]

[[language]]
name = "kemgu"
scope = "source.kemgu"
file-types = ["kem"]
roots = [".git"]
comment-token = "//"
language-servers = ["kemgu"]
```

VS Code'un grafik arayüzünde kurulum denenmedi. Paket içeriği, istemcinin
düzenleyici çağrıları ve gerçek dil sunucusu ile iletişimi otomatik sınandı.
Diğer düzenleyiciler için sunucu komutları denendi, eklentiler çalıştırılmadı.
