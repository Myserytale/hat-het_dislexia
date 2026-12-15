# Plan de testare QA — Hát-Hét Dislexia

| | |
|---|---|
| **Versiune** | 1.1 (issue #6) |
| **Domeniu** | Backend FastAPI, frontend React, flux complet, accesibilitate WCAG 2.1 |
| **Documente legate** | [Cerințe & RTM](REQUIREMENTS_AND_RTM.md) · [Pedagogie & CES](PEDAGOGY_AND_CES_COMPLIANCE.md) · [ER](ER_DIAGRAM.md) |

## 1. Cum se rulează

| Nivel | Comandă | Ce rulează |
|---|---|---|
| Backend (unit + API) | `cd backend && pytest` | Rulează pe un SQLite temporar (`tempfile`), deci fișierul `hat_het_dislexia.db` nu este atins. AI-ul real este oprit (`AI_ENABLED=false`). |
| Backend pe PostgreSQL | `TEST_DATABASE_URL=postgresql+psycopg://user:pass@host:5432/db pytest` | Aceeași suită, cu migrările Alembic pe PostgreSQL. ⚠️ Baza indicată este **golită** la pornire, deci folosește doar o bază de unică folosință. |
| Frontend (unit + componente) | `cd frontend && npm test` | Vitest + React Testing Library (jsdom). `fetch` este simulat pe rute (`src/__tests__/setup.js`). |
| E2E + audit WCAG | `npm run e2e` (opțional `BASE_URL=…`, `CHROME_PATH=…`) | Rulează `playwright-core` cu Chrome-ul instalat local, fără să descarce browsere, plus `axe-core` pe 5 teme × 4 ecrane. Aplicația trebuie să ruleze (backend :8000 + `npm run dev`, sau imaginea Docker). |

## 2. Rezumatul acoperirii (rulare la 15.12.2026)

| Suită | Teste | Rezultat |
|---|---:|---|
| Backend `pytest` (SQLite temporar) | 1227 | ✅ toate trec, 0 xfail |
| Backend `pytest` pe PostgreSQL 16 (`TEST_DATABASE_URL`) | 1227 | ✅ toate trec |
| Frontend `npm test` (Vitest) | 66 | ✅ toate trec |
| E2E smoke (7 pași) + axe (20 combinații temă × ecran) | 27 | ✅ toate trec |

Testele backend, pe module:

| Zonă | Fișiere | Teste |
|---|---|---:|
| Generatoare AI (schemă, quiz, rezumat, simplificare) | `test_ai_schema_generator`, `test_ai_quiz_generator`, `test_ai_summary_generator`, `test_ai_text_simplifier` | 517 |
| Tutorele Lumi: guardrails, bază de cunoștințe, context, endpoint-uri | `test_ai_guardrails`, `test_ai_knowledge_base`, `test_ai_context_manager`, `test_ai_endpoints`, `test_ai_tutor` | 334 |
| Furnizori LLM (Groq/OpenAI/Gemini simulați), timeout → fallback, izolare CES | `test_ai_llm_client`, `test_ai_lumi_issue2` | 100 |
| Notare examen (barem, ex officio, compunere, răspuns scurt) | `test_exam_scoring` | 51 |
| Securitate examen și adaptări CES | `test_exam_security_and_accommodations` | 23 |
| Elevi, progres, istoric | `test_students_progress_history` | 38 |
| Preferințe | `test_preferences` | 35 |
| Integritatea conținutului (3 simulări, 10 lecții) | `test_content_integrity` | 36 |
| Accesibilitate statică (JSX/CSS) | `test_wcag_accessibility` | 53 |
| Regresii BUG-001…008 | `test_known_issues` | 28 |
| Bază de date (migrări, seed idempotent, FK) | `test_database`, `test_api` | 12 |

## 3. Catalogul cazurilor de test

| ID | Caz de test | Tip | Implementare | Status |
|---|---|---|---|---|
| TC-01 | `GET /api/exams/{id}` nu expune `correct_answer`, `accepted_answers` sau `essay_keywords` (toate cele 3 simulări) | Securitate | `test_exam_security_and_accommodations.py::test_no_simulation_leaks_*` | ✅ |
| TC-02 | ID-uri de întrebare necunoscute → 400; exam inexistent → 404; corp invalid → 422 | API | `test_exam_scoring.py`, `test_api.py` | ✅ |
| TC-03 | Lucrare goală = 10 p ex officio; lucrare perfectă = 100 p; scorul este limitat la 100 | Notare | `test_exam_scoring.py` | ✅ |
| TC-04 | Grilă: literă, opțiune exactă sau text fără literă; litera corectă cu text greșit este respinsă | Notare | `test_exam_scoring.py`, `test_known_issues.py::BUG_002*` | ✅ |
| TC-05 | Răspuns scurt: tolerant la diacritice, majuscule, punctuație și o greșeală de tastare (Damerau ≤ 1, de la 6 litere) | Notare | `test_students_progress_history.py`, `test_exam_scoring.py` | ✅ |
| TC-06 | Compunere: praguri de lungime (10/11/79/80/149/150 cuvinte), anti-umplutură repetitivă, temă respectată | Notare | `test_exam_scoring.py` | ✅ |
| TC-07 | Istoric: filtrare după elev / simulare, statistici (cel mai bun scor, medie, evoluție), redeschiderea unui raport | API | `test_students_progress_history.py` | ✅ |
| TC-08 | Progres lecții: validarea pașilor, 404 pentru lecție necunoscută, recomandări după ultimul rezultat | API | `test_students_progress_history.py` | ✅ |
| TC-09 | Preferințe pe elev (`X-Student-Id`), limite de validare (font 14–32, timp suplimentar ≤ 60), cereri paralele | API | `test_preferences.py`, `test_students_progress_history.py` | ✅ |
| TC-10 | Lumi refuză „dă-mi răspunsul” și variantele fără diacritice sau cu spațiere diferită | AI | `test_ai_guardrails.py`, `test_known_issues.py::BUG_004` | ✅ |
| TC-11 | Lumi este blocat în contextul `exam` (403) | AI / CES | `test_ai_lumi_issue2.py` | ✅ |
| TC-12 | OpenAI și Gemini simulați (`httpx.MockTransport`); la timeout sau eroare răspunde motorul euristic | AI | `test_ai_lumi_issue2.py`, `test_ai_llm_client.py` | ✅ |
| TC-13 | Coach-ul de compunere funcționează după trimitere și nu rescrie textul elevului | AI | `test_ai_lumi_issue2.py` | ✅ |
| TC-14 | Migrările Alembic, seed-ul idempotent, cheile străine (SQLite + PostgreSQL) | DB | `test_database.py` + rularea cu `TEST_DATABASE_URL` | ✅ |
| TC-15 | Contextul de accesibilitate se încarcă din `GET /api/preferences`, aplică tema și fontul, trimite modificările printr-un singur PUT (debounce) cu `X-Student-Id` | Componentă | `Accessibility.test.jsx` | ✅ |
| TC-16 | Bara de accesibilitate: temă, spațiere, riglă, controale etichetate; timpul CES este blocat în examen; funcționează și offline | Componentă | `Accessibility.test.jsx` | ✅ |
| TC-17 | Lecție: navigare între pași și salvarea progresului (`PUT /api/progress`) | Componentă | `LearningMode.test.jsx` | ✅ |
| TC-18 | Quiz: după prima greșeală apare indiciul, iar răspunsul se arată abia după a doua | Componentă | `LearningMode.test.jsx` | ✅ |
| TC-19 | Căutarea lecțiilor prin API; schema afișează etichete (nu id-uri) și detaliile nodului | Componentă | `LearningMode.test.jsx` | ✅ |
| TC-20 | Examen: formatare timer, număr de cuvinte identic cu backend-ul, câmp pentru răspuns scurt, navigator | Componentă | `ExamMode.test.jsx` | ✅ |
| TC-21 | Examen: salvare automată în `localStorage` și reluare după reîncărcare | Componentă | `ExamMode.test.jsx` | ✅ |
| TC-22 | Examen: dialog de confirmare în aplicație, trimiterea duratei și a adaptărilor, ștergerea ciornei, trimitere automată la 00:00:00, reîncercare la eroare de rețea | Componentă | `ExamMode.test.jsx` | ✅ |
| TC-23 | Rezultate: punctaj, greșeli, audio, redirecționare spre lecția recomandată, istoric, stare goală | Componentă | `ResultsPage.test.jsx` | ✅ |
| TC-24 | Contrast WCAG AA pentru toate perechile text/fundal din cele 5 teme | Accesibilitate | `tests/contrast.test.js` | ✅ |
| TC-25 | Silabisire românească (diftongi, hiat, grupuri consonantice) | Unit | `tests/syllables.test.js` | ✅ |
| TC-26 | Flux E2E: Acasă → preferințe → lecție + Lumi (cu `context_id`) → examen fără AI → trimitere → rezultate → lecție recomandată | E2E | `e2e/smoke.mjs` | ✅ |
| TC-27 | axe-core WCAG 2.1 A/AA fără încălcări `serious`/`critical` pe 5 teme × 4 ecrane | E2E / A11y | `e2e/smoke.mjs` | ✅ |
| TC-28 | Fără erori în consolă și fără `alert()`/`confirm()` native în fluxul complet | E2E | `e2e/smoke.mjs` | ✅ |
| TC-29 | Rute `/api/*` necunoscute → 404 (nu `index.html`), fără path traversal în fallback-ul SPA | Securitate | `test_exam_security_and_accommodations.py` | ✅ |
| TC-30 | Navigare doar cu tastatura (vezi §4.3) | Manual | listă de verificare | ✅ |

## 4. Auditul de accesibilitate WCAG 2.1

### 4.1 Matricea de contrast (calculată din `dyslexia.css`, verificată automat de TC-24)

| Pereche (text / fundal) | pastel-cream | pastel-mint | pastel-peach | pastel-sky | pastel-dark |
|---|---|---|---|---|---|
| `--text-main` / `--bg-card` | 12.4 AAA | 12.7 AAA | 13.5 AAA | 14.6 AAA | 11.9 AAA |
| `--text-muted` / `--bg-primary` | 5.5 AA | 6.8 AA | 7.2 AAA | 7.0 AAA | 6.6 AA |
| `--text-muted` / `--primary-accent-light` | 4.8 AA | 6.5 AA | 6.7 AA | 6.6 AA | 5.0 AA |
| `--on-accent` / `--primary-accent` | 5.2 AA | 5.0 AA | 5.2 AA | 5.9 AA | 7.0 AAA |
| `--success-text` / `--success-bg` | 8.3 AAA | 8.3 AAA | 8.3 AAA | 8.3 AAA | 9.5 AAA |
| `--danger-text` / `--danger-bg` | 8.2 AAA | 8.2 AAA | 8.2 AAA | 8.2 AAA | 10.2 AAA |
| `--warning-text` / `--warning-bg` | 7.8 AAA | 7.8 AAA | 7.8 AAA | 7.8 AAA | 10.7 AAA |

### 4.2 axe-core (WCAG 2.1 A + AA)

Rezultatul pe fiecare temă și ecran (Acasă, Învățare, Examen, Rezultate): **0 încălcări serious/critical**, pe toate cele 20 de combinații.

**Deviere asumată, AAA 1.4.6 (contrast extins 7:1).** Textul principal, mesajele de stare și răspunsurile corecte/greșite ating AAA. Textul secundar (`--text-muted`) și butoanele de accent rămân la nivelul AA (4.8–6.8:1). Motivul este pedagogic: pentru cititorii cu dislexie se recomandă fundaluri pastel cu strălucire redusă și evitarea contrastului maxim negru pe alb (British Dyslexia Association, *Dyslexia Style Guide*). Elevul care are nevoie de contrast mai mare poate alege tema `pastel-dark`, care atinge AAA și pentru butoane.

### 4.3 Verificare manuală: tastatură și cititor de ecran

| Verificare | Rezultat |
|---|---|
| Primul `Tab` duce la linkul „Sari la conținut”, care mută focusul pe `<main>` | ✅ |
| Contur de focus vizibil (`:focus-visible`, 3 px) pe toate controalele, în toate temele | ✅ |
| Repere: `header`, `nav` („Navigare principală”, cu `aria-current="page"`), `main`, `footer`, regiunea „Setări de accesibilitate” | ✅ |
| Examen: navigatorul de întrebări are etichete de tipul „Întrebarea 3, ai răspuns”, iar timerul are `role="timer"` | ✅ |
| Dialogul de trimitere (`<dialog>` nativ): focusul rămâne în dialog și se închide cu `Esc` | ✅ |
| Lumi: conversația are `role="log"` + `aria-live`, iar câmpul de text are etichetă | ✅ |
| Ținte de atingere ≥ 48 px (butoane, opțiuni, navigator); fără scroll orizontal la 375 px | ✅ |
| Rigla de citire urmărește și focusul de la tastatură (`focusin`) și atingerea (`touchmove`) | ✅ |

## 5. Jurnalul defectelor

| ID | Defect | Severitate | Remediat în | Test de regresie |
|---|---|---|---|---|
| BUG-001 | Punctajul maxim nu ajungea la 100 (barem 6p/20p) | Mare | #7 | `test_known_issues::BUG_001*` |
| BUG-002 | O grilă era acceptată pe baza literei, chiar și cu text greșit | Mare | #1 | `BUG_002*` |
| BUG-003 | Preferințe fără limite (font, temă, viteza TTS, timp suplimentar) | Medie | #1 | `BUG_003*` |
| BUG-004 | Guardrail-ul Lumi putea fi ocolit fără diacritice | Mare | #2 | `BUG_004` |
| BUG-005 | Detectarea temei depindea de diacritice | Medie | #2 | `BUG_005` |
| BUG-006 | „caz” se potrivea în interiorul altor cuvinte („ocazie”) | Mică | #2 | `BUG_006` |
| BUG-007 | Cuvinte-cheie evidențiate care lipseau din text | Mică | #7 | `BUG_007` |
| BUG-008 | Nume de elev nelimitat; ID-uri de întrebare necunoscute ignorate | Medie | #1 | `BUG_008*` |
| BUG-009 | Controale de formular fără nume accesibil | Mare (A11y) | #3, #4 | `test_wcag_accessibility::test_BUG_009_*` |
| A11Y-010 | Textul alb pe accent avea sub 4.5:1 (cream 3.7, sky 4.1, dark 2.5) | Mare (A11y) | #4 | TC-24 |
| A11Y-011 | Butonul-logo și A−/A+ aveau `aria-label` fără textul vizibil (WCAG 2.5.3) | Medie | #6 | TC-27 |
| A11Y-012 | Cardurile de lecție (`role="button"`) conțineau alt buton (nested-interactive) | Medie | #6 | TC-27, `test_wcag_accessibility` |
| A11Y-013 | Butonul primar pierdea contrast la hover (`opacity`) | Mică | #6 | TC-27 |
| A11Y-014 | Textul secundar pe opțiunea selectată din tema dark avea 4.0:1 | Medie | #6 | TC-24, TC-27 |
| QA-015 | Verificarea fiecărei întrebări în examen crea câte un rezultat salvat în istoric | Mare | #4 | TC-22 |
| QA-016 | Rutele `/api/*` necunoscute întorceau `index.html` (200) când exista `dist/` | Medie | #3 | TC-29 |
| QA-017 | Primele cereri paralele ale unui elev nou puteau eșua (unique constraint) | Medie | #3 | TC-09 |

Defecte deschise: **niciunul**.

## 6. Criterii de lansare (sign-off)

- [x] Backend: toate testele trec pe SQLite temporar și pe PostgreSQL.
- [x] Frontend: `npm test` și `npm run build` trec.
- [x] E2E: fluxul complet trece, fără erori în consolă.
- [x] WCAG 2.1 AA: 0 încălcări serious/critical pe 5 teme; contrastul este verificat automat; tastatura a fost verificată manual.
- [x] Nicio scurgere de răspunsuri corecte în API-ul de examen.
- [ ] De făcut înainte de fiecare sesiune de examen reală: verificarea ordinului ministerial al anului în curs (vezi [Pedagogie & CES](PEDAGOGY_AND_CES_COMPLIANCE.md)).
