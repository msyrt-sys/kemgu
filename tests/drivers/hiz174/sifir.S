// 16 MiB kimlik eşlemesi, iki bekçi ve kirli 3594 sayfa.
// Python: (0x55000000-0x54200000)//4096+10
.text
.code16
bas:
  cli
  cld
  xor %ax,%ax
  mov %ax,%ds
  mov %ax,%es
  in $0x92,%al
  or $2,%al
  out %al,$0x92
  mov $0x1000,%di
  xor %eax,%eax
  mov $3072,%cx
  rep stosl
  movl $0x2003,0x1000
  movl $0x3003,0x2000
  mov $0x3000,%di
  mov $0x83,%eax
  mov $8,%cx
1: stosl
  add $4,%di
  add $0x200000,%eax
  loop 1b
  lgdtl %cs:(gdtr-bas)
  mov $0x20,%eax
  mov %eax,%cr4
  mov $0x1000,%eax
  mov %eax,%cr3
  mov $0xc0000080,%ecx
  rdmsr
  or $256,%eax
  wrmsr
  mov %cr0,%eax
  or $0x80000001,%eax
  mov %eax,%cr0
  ljmpl $8,$uzun
gdt:
  .quad 0,0x00af9a000000ffff,0x00cf92000000ffff
gdtr:
  .short 23
  .long gdt
.code64
uzun:
  mov $16,%ax
  mov %ax,%ds
  mov %ax,%ss
  mov %ax,%es
  mov $0x80000,%rsp
  mov $0x10fff8,%edi
  mov $-1,%rax
  mov $(3594*512+2),%ecx
  rep stosq
  mov $0x110000,%edi
  mov $3594,%esi
  xor %r10,%r10
  call kxs_bellek_sifirla
  mov %r10d,%eax
  mov $4,%ecx
2: out %al,$0xe9
  shr $8,%eax
  loop 2b
  mov $0x110000,%edi
  cmpq $-1,-8(%rdi)
  jne hata
  mov $(3594*512),%ecx
  xor %eax,%eax
  repe scasq
  jne hata
  cmpq $-1,(%rdi)
  jne hata
  mov $1,%al
  jmp bitir
hata:
  mov $2,%al
bitir:
  out %al,$0xf4
  hlt
.section .reset,"ax"
.code16
  ljmp $0xf000,$0
  .fill 11,1,0
