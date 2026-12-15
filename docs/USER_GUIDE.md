# Ghid de utilizare – Hát-Hét Dislexia

*(English summary at the end.)*

## 👧 Pentru elevi

### Pregătește-te (o singură dată)
1. Deschide aplicația și alege din bara de accesibilitate:
   - **Fontul** care ți se pare cel mai ușor de citit (OpenDyslexic, Lexend, Atkinson);
   - **Mărimea literelor** și **spațierea**;
   - **Culoarea fundalului** (tema pastel care te obosește cel mai puțin);
   - **Rigla de citire**, dacă îți sar rândurile.
2. Setările se salvează singure.

### Modul Învățare 📘
1. Alege o lecție. Poți căuta (și fără diacritice: „silaba” găsește „silabă”) sau filtra după categorie.
2. Citește **un fragment odată**. Apasă 🔊 ca să-l asculți.
3. Răspunde la quiz-ul mic. Dacă greșești, primești un indiciu și mai încerci.
4. Uită-te la **harta mentală** de la final: culorile leagă ideile.
5. Ai o întrebare? Deschide **Lumi**. Lumi te ajută cu întrebări, nu îți dă răspunsul gata făcut.

### Modul Examen 🎓
1. Alege o simulare și scrie-ți numele.
2. Confirmă timpul: 120 de minute + timpul suplimentar (până la 60 de minute).
3. Folosește 🔊 pentru text și pentru fiecare cerință. Rigla și fonturile rămân disponibile.
4. Lumi **nu** este disponibil în timpul examenului – exact ca la examenul adevărat.
5. Răspunsurile se salvează automat. Dacă pagina se închide, poți continua.
6. La final vezi nota, fiecare greșeală explicată și butoane către lecțiile pe care să le repeți.

### Sfaturi
- La compunere: **Introducere – Cuprins – Încheiere**, cu un rând liber între ele, minimum 150 de cuvinte.
- Nu te grăbi: ai timp suplimentar. Respiră și citește cerința de două ori.

## 👪 Pentru părinți
- Copilul poate lucra singur; aplicația nu cere date personale în afara unui nume afișat.
- După fiecare simulare, raportul arată **ce** a greșit copilul și **ce lecție** să repete.
  Puteți tipări raportul din pagina de rezultate.
- În istoricul simulărilor vedeți evoluția scorului de la o încercare la alta.
- Nota la compunere este o **estimare**; pentru o corectare exactă discutați cu profesorul.

## 👩‍🏫 Pentru profesori / profesori de sprijin
- Structura simulărilor urmează modelul MEC (I-A 30p, I-B 30p, II 30p, 10p oficiu).
- Fiecare item este legat de o lecție (`related_lesson_id`); recomandările sunt generate automat.
- Rezultatele păstrează condițiile de lucru (durată, adaptări folosite).
- Puteți adăuga conținut în `backend/app/seed_curriculum.py`; la repornire, lecțiile și simulările
  noi apar automat (seed idempotent), fără să se piardă rezultatele elevilor.
- API-ul complet este documentat la `http://localhost:8000/docs`.
- Detalii pedagogice și CES: [`PEDAGOGY_AND_CES_COMPLIANCE.md`](PEDAGOGY_AND_CES_COMPLIANCE.md).

## English summary
Hát-Hét Dislexia helps Romanian 8th-graders with dyslexia prepare for the National Evaluation.
**Learning mode**: short lesson chunks with audio, quizzes with hints, mind maps and the Socratic
assistant Lumi. **Exam mode**: 3 official-style simulations with CES accommodations (extra time,
audio, fonts, reading ruler), no AI help, automatic grading, explained mistakes and recommended
lessons. Parents and teachers can review, print and track results over time.
