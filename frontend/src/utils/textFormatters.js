/**
 * Utilitare de formatare pentru o citire cât mai clară (prietenoasă cu dislexia).
 * Transformă prescurtările cazurilor substantivului în denumiri complete,
 * fără a afecta backend-ul sau baza de date.
 */

const CASE_FULL_NAMES = {
  N: 'Nominativ',
  Ac: 'Acuzativ',
  G: 'Genitiv',
  D: 'Dativ',
  V: 'Vocativ',
};

/**
 * Înlocuiește prescurtările cazurilor substantivului (N, Ac, G, D, V)
 * cu numele lor complete în română, păstrând intact restul textului.
 */
export function expandNounCases(text) {
  if (!text || typeof text !== 'string') return text;

  let result = text;

  // 1. Forme explicite cu prescurtare în paranteză: "Nominativ (N)" -> "Cazul Nominativ"
  result = result
    .replace(/\bNominativ\s*\(\s*N\s*\)/g, 'Cazul Nominativ')
    .replace(/\bAcuzativ\s*\(\s*Ac\s*\)/g, 'Cazul Acuzativ')
    .replace(/\bGenitiv\s*\(\s*G\s*\)/g, 'Cazul Genitiv')
    .replace(/\bDativ\s*\(\s*D\s*\)/g, 'Cazul Dativ')
    .replace(/\bVocativ\s*\(\s*V\s*\)/g, 'Cazul Vocativ');

  // 2. Liste complete sau parțiale de prescurtări: "N, Ac, G, D, V" sau "G / D"
  result = result
    .replace(/\bN\s*,\s*Ac\s*,\s*G\s*,\s*D\s*,\s*V\b/g, 'Nominativ, Acuzativ, Genitiv, Dativ, Vocativ')
    .replace(/\bN\s*-\s*Ac\b/g, 'Nominativ - Acuzativ')
    .replace(/\bG\s*[-/]\s*D\b/g, 'Genitiv / Dativ');

  // 3. Atribuiri cu săgeată sau egal: "-> N", "= N", "➡️ Ac"
  result = result.replace(
    /(=>|->|→|➡️|=)\s*\b(Ac|N|G|D|V)\b(?![.\w])/g,
    (_, operator, abbr) => `${operator} ${CASE_FULL_NAMES[abbr] || abbr}`
  );

  // 4. Prescurtări izolate între paranteze: "(N)", "(Ac)", "(G)", "(D)", "(V)"
  result = result.replace(
    /\(\s*(Ac|N|G|D|V)\s*\)/g,
    (_, abbr) => `(${CASE_FULL_NAMES[abbr] || abbr})`
  );

  // 5. Alte prescurtări frecvente în lecții care îngreunează decodarea
  result = result
    .replace(/\(\s*Ex\s*:/g, '(Exemplu:')
    .replace(/\(\s*ex\s*:/g, '(exemplu:')
    .replace(/\bV\s*\|\s*V\b/g, 'Vocală | Vocală');

  return result;
}

/**
 * Formatează eticheta de dificultate pentru afișare clară (fără "EN").
 */
export function formatDifficultyLabel(difficulty) {
  if (!difficulty || typeof difficulty !== 'string') return difficulty;
  return difficulty.replace(/\bEN\b/g, 'Evaluarea Națională');
}

/**
 * Curăță simbolurile vizuale înainte de citirea prin sinteză vocală (TTS).
 */
export function buildSpeechText(text) {
  if (!text || typeof text !== 'string') return '';
  return expandNounCases(text)
    .replace(/(->|=>|→|➡️)/g, ', ')
    .replace(/[•|]/g, ', ')
    .replace(/\s+/g, ' ')
    .trim();
}
