SECTIONS {
  . = 0xf0000;
  .text : { *(.text*) }
  .reset 0xffff0 : { *(.reset) }
  /DISCARD/ : { *(.eh_frame*) *(.note*) *(.comment*) }
}
