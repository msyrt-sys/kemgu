// İlk kaynak taslağı. Öncelikler selfhost/codegen.kem (ikili_onc) ile aynı sıradadır.
const soz = require('../kemgu_sozcukler.json');
const ad = tur => {
  const kayit = Object.entries(soz.anahtar).find(([, t]) => t === tur);
  if (!kayit) throw new Error(tur);
  return kayit[0];
};
const liste = k => seq(k, repeat(seq(',', k)));
const ikili = [
  [ad('VEYA')], [ad('VE')], ['|'], ['^'], ['&'], ['==', '!='],
  ['<', '>', '<=', '>='], ['<<', '>>'], ['+', '-'], ['*', '/', '%']
];

module.exports = grammar({
  name: 'kemgu',
  word: $ => $.tanimlayici,
  extras: $ => [/[ \t\r\n]/, $.satir_yorumu, $.blok_yorumu],
  rules: {
    kaynak: $ => repeat($._ust),
    _ust: $ => seq(repeat(choice('genel', 'dışa', 'çıplak', 'gerçekzamanlı')),
                   choice($.islev, $.yapi, $.cesit, $.sabit, $.modul, $.kullan)),
    modul: $ => seq('modül', field('ad', $.tanimlayici), '{', repeat($._ust), '}'),
    kullan: $ => seq('kullan', $.yol, optional(seq('olarak', $.tanimlayici)), ';'),
    sabit: $ => seq(choice('sabit', 'küresel'), $.parametre, '=', $._ifade, ';'),
    islev: $ => seq(ad('ISLEV'), field('ad', $.tanimlayici), optional($.tip_listesi),
                    '(', optional(liste($.parametre)), ')', optional(seq('->', field('donus', $.tip))),
                    field('govde', $.blok)),
    parametre: $ => seq(field('ad', $.tanimlayici), ':', field('tur', $.tip)),
    yapi: $ => seq('yapı', optional('tekkez'), field('ad', $.tanimlayici),
                   optional($.tip_listesi), '{', repeat($.alan), '}'),
    alan: $ => seq(optional('genel'), $.parametre, ';'),
    cesit: $ => seq('çeşit', field('ad', $.tanimlayici), optional($.tip_listesi),
                    '{', liste($.varyant), optional(','), '}'),
    varyant: $ => seq($.tanimlayici, optional(seq('(', liste($.tip), ')'))),
    tip_listesi: $ => seq('<', liste($.tip), '>'),
    tip: $ => choice(seq(choice($.yol, ...soz.tipler), optional($.tip_listesi)),
                     seq(choice('*', seq('&', optional('değişken'))), $.tip)),
    blok: $ => seq('{', repeat($._deyim), '}'),
    _deyim: $ => choice($.degisken, $.atama, $.ver, $.eger, $.dongu, $.esles,
                       seq('güvensiz', $.blok), seq($._ifade, ';')),
    degisken: $ => seq('değişken', field('ad', $.tanimlayici), optional(seq(':', $.tip)),
                       '=', field('deger', $._ifade), ';'),
    atama: $ => seq($._ifade, choice('=', '+=', '-=', '*=', '/=', '%='), $._ifade, ';'),
    ver: $ => seq('ver', optional($._ifade), ';'),
    eger: $ => seq('eğer', $._ifade, $.blok, optional(seq('değilse', choice($.eger, $.blok)))),
    dongu: $ => seq(choice('iken', seq('için', $.tanimlayici, ':')), $._ifade, $.blok),
    esles: $ => seq('eşleş', $._ifade, '{', repeat($.kol), '}'),
    kol: $ => seq(field('desen', $._ifade), '=>', $.blok),
    _ifade: $ => choice($.yol, $.sayi, $.metin, $.ham_metin, $.karakter, $.sabit_deger,
                       $.cagri, $.erisim, $.ikili, $.onek, $.donusum, seq('(', $._ifade, ')')),
    yol: $ => seq($.tanimlayici, repeat(seq('::', $.tanimlayici))),
    cagri: $ => prec.left(12, seq(field('hedef', $._ifade), optional(seq('::<', liste($.tip), '>')),
                                   '(', optional(liste($._ifade)), ')')),
    erisim: $ => prec.left(12, seq($._ifade, choice(seq('.', $.tanimlayici),
                                                    seq('[', $._ifade, ']')))),
    donusum: $ => prec.left(12, seq($._ifade, 'olarak', $.tip)),
    onek: $ => prec.right(11, seq(choice('değil', '-', '~', '&', '*'), $._ifade)),
    ikili: $ => choice(...ikili.map((ops, i) => prec.left(i + 1,
      seq(field('sol', $._ifade), field('islec', choice(...ops)), field('sag', $._ifade))))),
    tanimlayici: _ => /[A-Za-z_ÇĞİÖŞÜçğıöşü][A-Za-z_ÇĞİÖŞÜçğıöşü0-9]*/,
    sabit_deger: _ => choice('doğru', 'yanlış', 'hiç', 'boş'),
    sayi: _ => token(choice(/0[xX]_*[a-fA-F0-9][a-fA-F0-9_]*/, /0[bB]_*[01][01_]*/, /0[oO]_*[0-7][0-7_]*/,
                           /[0-9][0-9_]*(\.[0-9_]+)?([eE][+-]?_*[0-9][0-9_]*)?/)),
    metin: _ => /"([^"\\\n]|\\.)*"/,
    ham_metin: _ => token(choice(/r"[^"]*"/, /r#"([^"]|"[^#])*"#/)),
    karakter: _ => /'([^'\\\n]|\\)'/,
    satir_yorumu: _ => /\/\/[^\n]*/,
    blok_yorumu: _ => /\/\*[^*]*\*+([^/*][^*]*\*+)*\//,
  }
});
