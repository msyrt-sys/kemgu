# Linux'ta MAKEFILES ile yükle. Boş hedefli $(shell ...) çağrılarını sayma.
# GNU time satırı: derinlik, hedef, duvar, kullanıcı, sistem, çıkış.
SHELL = $(if $@,/usr/bin/time,/bin/sh)
.SHELLFLAGS = $(if $@,-a -o $(Z267) -f '$(MAKELEVEL) $@ %e %U %S %x' /bin/sh) -c
