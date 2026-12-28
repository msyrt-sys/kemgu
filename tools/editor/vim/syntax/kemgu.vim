" vim_uret.py ile üretilir.
if exists("b:current_syntax")
  finish
endif
syntax case match
syntax keyword kemguConstant doğru hiç yanlış
syntax keyword kemguFunction değer hata tamam
syntax keyword kemguIdentifier kendin
syntax keyword kemguKeyword bölge delege değilse değişken dışa eğer eşleş genel geri_al gerçekzamanlı güvensiz iken imha için işlev kullan küresel modül sabit satıriçi_asm uygula ver yapı çeşit çıplak özellik
syntax keyword kemguOperator değil olarak ve veya
syntax keyword kemguType BariyerTutamacı Dizi DosyaTutamacı KilitTutamacı SemaforTutamacı SoketTutamacı bos boş dtam16 dtam32 dtam64 dtam8 görev kanal karakter kesirli32 kesirli64 mantıksal metin sabitsüre seçimlik sonuç tam16 tam32 tam64 tam8 tekkez vektör yetki
syntax match kemguNumber /\<\%(0[xX][0-9a-fA-F_]*\|0[bB][01_]*\|0[oO][0-7_]*\|[0-9][0-9_]*\%(\.\.\@![0-9_]*\)\?\%([eE][+-]\?[0-9_]*\)\?\)/
syntax region kemguString start=/"/ skip=/\\./ end=/"/ oneline
syntax region kemguString start=/\<r\z(#*\)"/ end=/"\z1/
syntax match kemguCharacter /'\%([^'\\]'\|\\''\@!\)/
syntax match kemguComment +//.*$+
syntax region kemguBlock start=+/\*+ end=+\*/+ contains=kemguBlock
highlight default link kemguBlock Comment
highlight default link kemguConstant Constant
highlight default link kemguFunction Function
highlight default link kemguIdentifier Identifier
highlight default link kemguKeyword Keyword
highlight default link kemguOperator Operator
highlight default link kemguType Type
highlight default link kemguNumber Number
highlight default link kemguString String
highlight default link kemguCharacter Character
highlight default link kemguComment Comment
let b:current_syntax = "kemgu"
