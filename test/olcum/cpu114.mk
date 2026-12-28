# Ek makefile. Yalnız adı verilen kapıları çalıştıran ölçümde kullanılır.
calistir_%: private SHELL := $(abspath test/olcum/cpu114.py)
calistir_%: private .SHELLFLAGS = $@ -c
