" Depo kökünde vim -Nu NONE -i NONE -n -es -S tests/editor/vim_dene.vim
set encoding=utf-8
set runtimepath^=tools/editor/vim
filetype on
syntax on
edit tests/editor/ornekler/sinir.kem
call assert_equal('kemgu', &filetype)
call assert_equal('kemguBlock', synIDattr(synID(1, match(getline(1), 'hâlâ')+1, 1), 'name'))
call assert_equal('kemguString', synIDattr(synID(4, match(getline(4), '//')+1, 1), 'name'))
call setline(1, 'işlev işlevim tam64 1_000')
syntax sync fromstart
call assert_equal('kemguKeyword', synIDattr(synID(1, 1, 1), 'name'))
call assert_equal('', synIDattr(synID(1, 8, 1), 'name'))
call assert_equal('kemguType', synIDattr(synID(1, 17, 1), 'name'))
call assert_equal('kemguNumber', synIDattr(synID(1, 23, 1), 'name'))
if !empty(v:errors)
  for hata in v:errors
    echomsg hata
  endfor
  cquit
endif
qa!
