import { test } from 'node:test';
import assert from 'node:assert/strict';
import { syllabify } from '../src/utils/syllables.js';

const cases = {
  casă: 'ca-să', copil: 'co-pil', portar: 'por-tar', fereastră: 'fe-reas-tră', acru: 'a-cru',
  soare: 'soa-re', calculator: 'cal-cu-la-tor', sculptor: 'sculp-tor', pomi: 'pomi',
  ochelari: 'o-che-lari', Substantivul: 'Sub-stan-ti-vul', pădurea: 'pă-du-rea',
  'într-o': 'într-o', mare: 'ma-re', a: 'a', '': '',
};

for (const [word, expected] of Object.entries(cases)) {
  test(`syllabify(${JSON.stringify(word)}) = ${expected}`, () => {
    assert.equal(syllabify(word).join('-'), expected);
  });
}

test('syllables always rebuild the original word', () => {
  for (const w of ['Lizuca', 'cățelușul', 'Patrocle', 'mândru', 'urechile', 'foșnet', 'iarbă', 'dumbrava']) {
    assert.equal(syllabify(w).join(''), w);
  }
});
