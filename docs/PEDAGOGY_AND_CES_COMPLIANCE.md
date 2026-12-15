# Fundamente pedagogice și conformitate CES

Acest document explică **de ce** aplicația arată și funcționează așa cum funcționează și cum
respectă adaptările permise elevilor cu cerințe educaționale speciale (CES) la Evaluarea Națională
(EN) pentru clasa a VIII-a, Limba și literatura română.

> ⚠️ Metodologia EN și procedura pentru candidații cu CES se aprobă anual prin ordin al ministrului
> educației. Tabelul de mai jos reflectă adaptările uzuale din metodologie; **verificați ordinul în
> vigoare pentru anul școlar curent** înainte de a folosi aplicația ca referință oficială.

## 1. Principii pedagogice aplicate în conținut

| Principiu | Ce înseamnă | Unde se vede în aplicație |
| --- | --- | --- |
| **Orton-Gillingham** (instruire explicită, multisenzorială, secvențială) | Un singur concept pe pas, regulă explicită + truc de verificare, văz + auz + acțiune | Fiecare lecție are 3–4 fragmente (`chunks`) numerotate; fiecare fragment are un „truc” (ex: „Numără cuvântul!”, „Pune întrebarea Ce face?”), text audio și quiz |
| **Teoria încărcării cognitive** (Sweller) | Memoria de lucru este limitată; reducem informația inutilă | Fragmente ≤ 600 de caractere (verificat automat), un quiz scurt după fiecare fragment, fără reclame/animații inutile, răspunsurile Lumi au maximum 2 propoziții la rând |
| **Teoria dublului codaj** (Paivio) | Informația verbală + imaginea se rețin mai bine împreună | `visual_clue` (emoji/simboluri) pe fiecare fragment, hartă mentală colorată (`visual_scheme`) pentru fiecare lecție, culori constante (ex: Masculin 🔵, Feminin 🌸, Neutru 🟢) |
| **Evaluare formativă** | Feedback imediat, fără penalizare | `quick_quiz` cu indiciu (`hint`) cald și explicație; după simulare: greșeli explicate + lecții recomandate |
| **Învățare socratică** | Elevul descoperă răspunsul singur | Asistentul Lumi refuză rezolvările directe și răspunde cu întrebări ghidate |
| **Accesibilitate vizuală** (sindrom Meares-Irlen, dislexie) | Contrast moderat, fundal pastel, spațiere mare | 5 teme pastelate, fonturi Lexend / Atkinson Hyperlegible / OpenDyslexic, spațiere între litere și rânduri reglabilă, riglă de citire |

### Programa acoperită (EN clasa a VIII-a)

| # | Lecție | Categorie | Subiect EN |
| --- | --- | --- | --- |
| 1 | Substantivul: gen, număr, cazuri | Morfologie | I-B |
| 2 | Fonetica: diftong, triftong, hiat | Fonetică | I-B |
| 3 | Figuri de stil: epitet, metaforă, personificare | Literatură | I-A |
| 4 | Textul narativ și compunerea | Redactare | II |
| 5 | Verbul: moduri, timpuri, predicat | Morfologie | I-B |
| 6 | Adjectivul și gradele de comparație | Morfologie | I-B |
| 7 | Pronumele: personal, reflexiv, posesiv, demonstrativ | Morfologie | I-B |
| 8 | Sintaxa propoziției | Sintaxă | I-B |
| 9 | Ortografie și punctuație (cratima, virgula) | Ortografie | I-B |
| 10 | Textul nonliterar și argumentativ | Lectură | I-A, II |

Simulările (3 modele) respectă structura MEC: **Subiectul I A (30p) + Subiectul I B (30p) +
Subiectul II (30p) + 10p din oficiu = 100p**. Fiecare item are `related_lesson_id`, astfel încât
o greșeală trimite elevul direct la lecția potrivită. Testul automat
`test_every_simulation_sums_to_90_points_per_mec_structure` verifică baremul.

## 2. Adaptări CES la Evaluarea Națională

| Adaptare | Implementare în modul Examen | Ce **nu** permite aplicația |
| --- | --- | --- |
| Timp suplimentar (de regulă până la +60 min față de 120 min) | Cronometru de 120 + `extra_time_minutes` (0–60, validat de server); auto-salvare; trimitere automată la final | Mai mult de 60 de minute (server: 422) |
| Citirea subiectelor (în sală: de către un profesor) | Butoane audio (Web Speech API, `ro-RO`) pentru text și pentru fiecare cerință | — |
| Font mărit / adaptat | Mărime font, OpenDyslexic / Lexend / Atkinson, spațiere, teme | — |
| Riglă de citire / materiale de urmărire a rândului | Rigla de citire activă (mouse, touch, tastatură) | — |
| **Fără indicii, fără asistență de conținut** | Lumi este ascuns în modul examen **și** blocat de server (`context_type == "exam"` → 403) | Indicii, explicații, rezolvări, ghid de compunere |
| Răspunsurile corecte nu sunt vizibile înainte de predare | `GET /api/exams/{id}` nu trimite `correct_answer`, `accepted_answers`, `essay_keywords` | — |

Adaptările folosite efectiv sunt salvate în rezultat (`accommodations_used`, `duration_seconds`),
pentru ca părintele/profesorul să vadă în ce condiții s-a obținut scorul.

**Diferență față de examenul real:** aplicația este un instrument de pregătire. Nota obținută la
compunere este estimativă (barem euristic: lungime, structură, varietate, temă) și nu înlocuiește
corectarea unui profesor. Feedbackul de la Lumi pentru compunere este disponibil numai **după**
predarea simulării (`POST /api/ai/essay-feedback`).

## 3. Metodologie de validare pedagogică și KPI

### Plan de validare
1. **Pilot** cu 8–15 elevi cu dislexie (acord parental), 4 săptămâni, 2–3 sesiuni pe săptămână.
2. **Măsurătoare inițială:** simularea Model 1 (scor, durată, adaptări folosite).
3. **Intervenție:** elevul parcurge lecțiile recomandate (progres salvat prin `/api/progress`).
4. **Măsurătoare finală:** simularea Model 2 sau 3 (structură identică, text diferit).
5. **Chestionar scurt de anxietate la citire** (5 itemi, scală Likert 1–5, cu pictograme) înainte și după.
6. Interviu scurt cu profesorul de sprijin / logopedul.

### Indicatori (KPI)

| KPI | Cum se măsoară | Țintă pilot |
| --- | --- | --- |
| Rata de finalizare a simulării | rezultate salvate / simulări începute | ≥ 80% |
| Câștig de scor după lecțiile recomandate | `stats.improvement` din `GET /api/exams/results` | ≥ +10 puncte |
| Lecții recomandate parcurse | `recommended_completed / recommended_lessons` din `GET /api/progress` | ≥ 60% |
| Utilizarea adaptărilor | `accommodations_used` (audio, timp, riglă) | descriptiv |
| Anxietate la citire | scor chestionar pre/post | scădere ≥ 1 punct (medie) |
| Satisfacție (elev) | „Mi-a fost ușor să citesc lecțiile” (1–5) | ≥ 4 |

Datele se analizează agregat și anonimizat; aplicația nu cere date personale în afara unui nume
afișat ales de elev.
