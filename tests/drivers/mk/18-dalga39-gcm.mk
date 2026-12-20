
.PHONY: dalga39-derleyiciler dalga39-gcm
test-drivers: dalga39-gcm

dalga39-derleyiciler:
	+$(MAKE) -f Makefile $(KEMGU) build/codegen$(EXE) $(RT)
