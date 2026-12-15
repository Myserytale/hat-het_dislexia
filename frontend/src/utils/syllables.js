// Romanian syllabification heuristic for the syllable-highlighting reading aid.
// ponytail: rule-based (consonant-cluster rules from the DOOM norms), not dictionary-based: vowel
// groups stay together, so hiatus words like "poezie" split as "poe-zie". Good enough for a
// colour reading aid; swap for a hyphenation dictionary if exact splits are needed.
const VOWELS = new Set('aăâeiîouyAĂÂEIÎOUY'.split(''));
// consonant + l/r clusters and ch/gh that start a syllable together
const ONSET_PAIRS = new Set(['bl', 'br', 'cl', 'cr', 'dr', 'fl', 'fr', 'gl', 'gr', 'hl', 'hr', 'pl', 'pr', 'tr', 'vl', 'vr', 'ch', 'gh']);
// 3-consonant clusters split after the second consonant (sculp-tor, punc-te, func-ți-e)
const SPLIT_AFTER_SECOND = new Set(['lpt', 'mpt', 'nct', 'ncț', 'ndv', 'rct', 'rtf', 'stm']);

const isVowel = (word, i) => {
  if (!VOWELS.has(word[i])) return false;
  // word-final "i" after a consonant is not syllabic (pomi, lupi, câini)
  const ch = word[i].toLowerCase();
  if (ch === 'i' && i === word.length - 1 && i > 0 && !VOWELS.has(word[i - 1])) return false;
  return true;
};

export function syllabify(word) {
  if (!word || word.length < 3 || !/\p{L}/u.test(word)) return [word];
  const nuclei = []; // [start, end) of each vowel group
  for (let i = 0; i < word.length; i++) {
    if (isVowel(word, i)) {
      const start = i;
      while (i + 1 < word.length && isVowel(word, i + 1)) i++;
      nuclei.push([start, i + 1]);
    }
  }
  if (nuclei.length < 2) return [word];

  const cuts = [];
  for (let k = 0; k < nuclei.length - 1; k++) {
    const from = nuclei[k][1];
    const to = nuclei[k + 1][0];
    const cluster = word.slice(from, to).toLowerCase();
    const n = cluster.length;
    if (!/^\p{L}*$/u.test(cluster)) return [word]; // hyphens, apostrophes: leave as is
    let cut;
    if (n <= 1) cut = from; // V-CV
    else if (n === 2) cut = ONSET_PAIRS.has(cluster) ? from : from + 1; // VC-CV, but V-CLV
    else if (SPLIT_AFTER_SECOND.has(cluster.slice(0, 3))) cut = from + 2;
    else cut = ONSET_PAIRS.has(cluster.slice(-2)) && n >= 3 ? to - 2 : from + 1; // VC-CCV
    cuts.push(cut);
  }
  const parts = [];
  let prev = 0;
  for (const c of cuts) {
    if (c > prev) parts.push(word.slice(prev, c));
    prev = c;
  }
  parts.push(word.slice(prev));
  return parts;
}
