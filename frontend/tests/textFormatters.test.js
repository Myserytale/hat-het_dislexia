/**
 * Teste unitare (QA) pentru `src/utils/textFormatters.js`.
 *
 * Folosesc runner-ul NATIV Node (`node:test`), deci nu adaugă nicio dependență în proiect.
 * Rulare:   cd frontend && node --test
 */
import { test, describe } from 'node:test';
import assert from 'node:assert/strict';

import {
  expandNounCases,
  formatDifficultyLabel,
  buildSpeechText,
} from '../src/utils/textFormatters.js';

describe('expandNounCases', () => {
  test('expandează lista completă de cazuri', () => {
    assert.equal(
      expandNounCases('Cazuri: N, Ac, G, D, V'),
      'Cazuri: Nominativ, Acuzativ, Genitiv, Dativ, Vocativ'
    );
  });

  test('expandează lista completă și cu spații neregulate', () => {
    assert.equal(
      expandNounCases('N,Ac , G,D ,V'),
      'Nominativ, Acuzativ, Genitiv, Dativ, Vocativ'
    );
  });

  test('transformă „Nominativ (N)” în „Cazul Nominativ”', () => {
    assert.equal(expandNounCases('Nominativ (N)'), 'Cazul Nominativ');
    assert.equal(expandNounCases('Acuzativ (Ac)'), 'Cazul Acuzativ');
    assert.equal(expandNounCases('Genitiv (G)'), 'Cazul Genitiv');
    assert.equal(expandNounCases('Dativ (D)'), 'Cazul Dativ');
    assert.equal(expandNounCases('Vocativ (V)'), 'Cazul Vocativ');
  });

  test('expandează perechea G / D și N - Ac', () => {
    assert.equal(expandNounCases('G / D'), 'Genitiv / Dativ');
    assert.equal(expandNounCases('G-D'), 'Genitiv / Dativ');
    assert.equal(expandNounCases('N - Ac'), 'Nominativ - Acuzativ');
  });

  test('expandează atribuirile cu săgeată sau egal', () => {
    assert.equal(expandNounCases('Cine face acțiunea? -> N'), 'Cine face acțiunea? -> Nominativ');
    assert.equal(expandNounCases('Pe cine? ➡️ Ac'), 'Pe cine? ➡️ Acuzativ');
    assert.equal(expandNounCases('Al cui? = G'), 'Al cui? = Genitiv');
    assert.equal(expandNounCases('Cui? => D'), 'Cui? => Dativ');
  });

  test('expandează prescurtările izolate dintre paranteze', () => {
    assert.equal(expandNounCases('casa (G)'), 'casa (Genitiv)');
    assert.equal(expandNounCases('copilul ( Ac )'), 'copilul (Acuzativ)');
  });

  test('înlocuiește „(Ex:” cu „(Exemplu:”', () => {
    assert.equal(expandNounCases('hiat (Ex: a-ur)'), 'hiat (Exemplu: a-ur)');
    assert.equal(expandNounCases('hiat (ex: a-ur)'), 'hiat (exemplu: a-ur)');
  });

  test('expandează „V | V” în „Vocală | Vocală”', () => {
    assert.equal(expandNounCases('V | V'), 'Vocală | Vocală');
  });

  test('nu modifică text obișnuit și cuvinte care conțin literele', () => {
    const plain = 'Nicu are o carte de Dan și Vera.';
    assert.equal(expandNounCases(plain), plain);
    assert.equal(expandNounCases('Dativ și Genitiv'), 'Dativ și Genitiv');
  });

  test('nu transformă litere izolate fără context de caz', () => {
    assert.equal(expandNounCases('Vitamina D este utilă'), 'Vitamina D este utilă');
  });

  test('este idempotentă (a doua aplicare nu schimbă rezultatul)', () => {
    const once = expandNounCases('N, Ac, G, D, V și Nominativ (N), casa (G)');
    assert.equal(expandNounCases(once), once);
  });

  test('gestionează valori non-string fără a arunca excepții', () => {
    assert.equal(expandNounCases(''), '');
    assert.equal(expandNounCases(null), null);
    assert.equal(expandNounCases(undefined), undefined);
    assert.equal(expandNounCases(42), 42);
  });

  test('păstrează diacriticele și emoji-urile', () => {
    assert.equal(expandNounCases('Ștefan ✨ (G)'), 'Ștefan ✨ (Genitiv)');
  });
});

describe('formatDifficultyLabel', () => {
  test('înlocuiește „EN” cu „Evaluarea Națională”', () => {
    assert.equal(formatDifficultyLabel('Examen EN'), 'Examen Evaluarea Națională');
  });

  test('nu modifică „EN” din interiorul altor cuvinte', () => {
    assert.equal(formatDifficultyLabel('RENT'), 'RENT');
    assert.equal(formatDifficultyLabel('Standard'), 'Standard');
  });

  test('returnează neschimbate valorile invalide', () => {
    assert.equal(formatDifficultyLabel(undefined), undefined);
    assert.equal(formatDifficultyLabel(null), null);
    assert.equal(formatDifficultyLabel(''), '');
    assert.equal(formatDifficultyLabel(7), 7);
  });
});

describe('buildSpeechText (pregătire pentru TTS)', () => {
  test('elimină săgețile și bulinele care ar fi citite ciudat', () => {
    const out = buildSpeechText('• Pe cine? ➡️ Ac');
    assert.ok(!/[•➡→|]/u.test(out), out);
    assert.match(out, /Acuzativ/);
  });

  test('colapsează spațiile multiple și taie marginile', () => {
    assert.equal(buildSpeechText('   a    b \n\n c  '), 'a b c');
  });

  test('expandează prescurtările cazurilor înainte de citire', () => {
    assert.match(buildSpeechText('Cazuri: N, Ac, G, D, V'), /Nominativ, Acuzativ, Genitiv, Dativ, Vocativ/);
  });

  test('returnează șir gol pentru input invalid', () => {
    assert.equal(buildSpeechText(null), '');
    assert.equal(buildSpeechText(undefined), '');
    assert.equal(buildSpeechText(123), '');
    assert.equal(buildSpeechText(''), '');
  });

  test('nu produce virgule duble consecutive pentru un text curat', () => {
    const out = buildSpeechText('Hiat -> două vocale în silabe diferite');
    assert.ok(!out.includes(',,'));
  });

  test('textul rezultat nu conține caractere de control sau tab-uri', () => {
    assert.ok(!/[\t\r\n]/.test(buildSpeechText('a\tb\r\nc')));
  });
});
