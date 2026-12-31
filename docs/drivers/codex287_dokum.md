# Tarama döngüsünün makine kodu

Clang 18.1.3, `-O2 -S`, Linux. Taban 5864f59f7. Girdi
[tarama.kem.in](../../tests/hiz172/tarama.kem.in) ve arkasına eklenen
[ana.kem.in](../../tests/hiz172/ana.kem.in). C sütunu
[tarama.c](../../tests/hiz172/tarama.c) için DENETLE kapalı. Her iki
programda da işlev main içine gömüldü. Tablolar iç döngünün bütün
komutlarını gösteriyor. Etiketler kısaltıldı, bloklar yürütme
sırasında. Dallanma olmayan blok sonunda sıradaki fiziksel bloğa geçilir.

## x86_64

| İşlem | KEMGU | C |
|---|---|---|
| Başlangıç | x=esi, toplam=r13, j=edx, boy=eax | x=r11d, toplam=r14, j=r8, kalan çift uzunluk=r10 |
| Okuma izni | H: cmpl %edx,%eax · jbe S | yok |
| Adres ve yük | movl %edx,%edi · movzbl (%r12,%rdi),%edi | H: movsbl 16(%rsp,%r8),%r15d |
| Virgül | cmpb $44,%dil · je V · jmp R | cmpl $44,%r15d · jne R |
| Sınır dışı | S: xorl %edi,%edi | yok |
| Rakam | R: movsbl %dil,%edi · leal (%rsi,%rsi,4),%esi · leal (%rdi,%rsi,2),%esi · addl $-48,%esi · jmp A | R: leal (%r11,%r11,4),%r11d · leal (%r15,%r11,2),%r11d · addl $-48,%r11d |
| Ayırıcı | V: movslq %esi,%rsi · addq %rsi,%r13 · xorl %esi,%esi | movslq %r11d,%r11 · addq %r11,%r14 · xorl %r11d,%r11d · jmp H2 |
| İkinci bayt | yok | H2: movsbl 17(%rsp,%r8),%r15d · cmpl $44,%r15d · je V2 |
| İkinci rakam | yok | leal (%r11,%r11,4),%r11d · leal (%r15,%r11,2),%r11d · addl $-48,%r11d · jmp A |
| İkinci ayırıcı | yok | V2: movslq %r11d,%r11 · addq %r11,%r14 · xorl %r11d,%r11d |
| Tur sonu | A: incl %edx · cmpl %edx,%eax · je dış | A: addq $2,%r8 · addq $-2,%r10 · je tek |

İlk cmpl/jbe işaretsiz aralık sorusudur. İşaretli j < boy tek başına
negatif j'yi dışlamaz. movl yüksek yarıyı sıfırlar. movzbl ile alınan
bayt, sıfır koluyla birleştikten sonra rakam yolunda movsbl ile işaret
kazanır. C'de işaretli char tek yükle genişler. İki lea sırayla 5x ve
10x+b hesaplar. movslq toplamaya geçmeden önce x'i genişletir. xor
yeni sayıyı sıfırlar. jmp'ler sıfır kolunu veya öteki işlemi atlar.
C iki baytı paylaşılan bir sayaçla işler. Kalan tek baytta testb/je,
movslq, addq, cmpb, cmoveq ve jmp var. Son rakam toplamı etkilemez.
İki rakamda C 16, KEMGU 30 komut yürütür. Virgülde KEMGU 12 komut.

## ARM64

| İşlem | KEMGU | C |
|---|---|---|
| Okuma izni | H: cmp w0,w11 · b.ls S | yok |
| Yük | ldrb w13,[x22,w11,uxtw] | H: ldrb w15,[x14],#1 |
| Karar | cmp w13,#44 · b.eq V · b R | madd w16,w13,w11,w15 · add x17,x1,w13,sxtw · cmp w15,#44 |
| Sınır dışı | S: mov w13,wzr | yok |
| Rakam | R: mul w12,w12,w10 · add w12,w12,w13,sxtb · sub w12,w12,#48 · b A | sub w13,w16,#48 |
| Ayırıcı | V: add x23,x23,w12,sxtw · mov w12,wzr | csel x1,x1,x17,ne · csel w13,w13,wzr,ne |
| Tur sonu | A: add w11,w11,#1 · cmp w0,w11 · b.eq dış | subs x12,x12,#1 · b.ne H |

uxtw adresi oluşturur. sxtb işaretli tam8 değeri toplarken genişletir.
ARM64 Linux C char işaretsiz olduğu için madd çarpma ve toplamayı
birleştirir. Bu fark ASCII girdide sonucu değiştirmez. sxtw her iki
tarafta da sayıyı 64 bite genişletir. C iki sonucu da hesaplar, iki
csel ile toplamı ve yeni sayıyı seçer. Yük adresi kendisi ilerler,
subs kalan uzunluğu azaltırken bayrakları kurar. KEMGU rakamda 13,
virgülde 10, C her ikisinde 9 komut yürütür. İlk ve son tur çevresindeki
kurulum bu sayılara dahil değil.

Dış döngüde iki dil de (i+t)%7 için işaretli sabit çarpan, kaydırma ve
düzeltme kullanır. C adresi ve kalan uzunluğu iç döngü önünde genişletir.
KEMGU metni bölgeye kurar, boyu bir kez ölçer, negatif boyu tuzağa
gönderir. C snprintf ile yığın tamponuna yazar. Bunlar bayt başına
ödenen farklar değildir. x86 sonuçları makine koduna aittir.
