# 🏛️ Arhitectura aplicației Hát-Hét Dislexia

Documentul descrie contextul sistemului, containerele, fluxurile principale, contractul REST, modul de livrare și ghidul pe roluri. Schema bazei de date este în [ER_DIAGRAM.md](ER_DIAGRAM.md), iar strategia de testare în [QA_TEST_PLAN.md](QA_TEST_PLAN.md).

---

## 1. Prezentare generală

Aplicația îi ajută pe elevii cu **dislexie și alte CES** să se pregătească pentru **Evaluarea Națională, clasa a VIII-a, la Limba și literatura română**. Are două moduri:

| Mod | Ce face | Sprijin |
|---|---|---|
| **Învățare** | Lecții împărțite în pași mici, quiz cu indiciu înainte de răspuns, scheme mentale interactive, progres salvat | Audio TTS, silabe colorate, riglă de citire, tutorele Lumi (socratic, legat de lecția deschisă) |
| **Examen** | Simulări după modelul MEC, cu barem (I-A 30 + I-B 30 + II 30 + 10 din oficiu) | Doar adaptările CES permise: timp suplimentar ≤ 60 min, audio, font și culori. Lumi este blocat (403). Salvare automată, nota și diagnosticul apar la final. |

---

## 2. C4 · Nivelul 1: Context

```mermaid
C4Context
  title Hát-Hét Dislexia — context
  Person(elev, "Elev cu dislexie / CES", "Învață și dă simulări de Evaluare Națională")
  Person(adult, "Părinte / profesor", "Vede istoricul și printează rapoartele")
  System(hh, "Hát-Hét Dislexia", "Aplicație web: lecții adaptate, simulări CES, tutor Lumi")
  System_Ext(llm, "Furnizor LLM (opțional)", "Groq / OpenAI / Gemini. Fără cheie se folosește motorul euristic offline.")
  System_Ext(tts, "Sinteza vocală a dispozitivului", "Web Speech API, voce ro-RO")
  System_Ext(fonts, "Google Fonts", "Lexend, Atkinson Hyperlegible. OpenDyslexic este inclus local.")

  Rel(elev, hh, "Folosește", "HTTPS")
  Rel(adult, hh, "Consultă rapoarte", "HTTPS")
  Rel(hh, llm, "Întrebări Lumi, sfaturi compunere", "HTTPS/JSON, timeout 20 s")
  Rel(hh, tts, "Citește textul", "în browser")
  Rel(hh, fonts, "Încarcă fonturi", "HTTPS")
```

## 3. C4 · Nivelul 2: Containere

```mermaid
C4Container
  title Hát-Hét Dislexia — containere
  Person(elev, "Elev")
  System_Boundary(sys, "Hát-Hét Dislexia") {
    Container(spa, "SPA", "React 18 + Vite", "Moduri Învățare/Examen, accesibilitate, ciornă examen în localStorage")
    Container(web, "frontend", "nginx-unprivileged :8080", "Servește SPA-ul, proxy /api și /health, antete de securitate")
    Container(api, "backend", "FastAPI + Uvicorn :8000", "Lecții, examene și notare, progres, preferințe, AI. Rulează migrările Alembic și seed-ul la pornire.")
    ContainerDb(db, "Bază de date", "SQLite (volum backend_data) sau PostgreSQL 16", "Lecții, examene, rezultate, progres, preferințe, elevi")
  }
  System_Ext(llm, "Furnizor LLM")

  Rel(elev, web, "HTTPS")
  Rel(web, spa, "Livrează")
  Rel(spa, web, "fetch /api/* cu antetul X-Student-Id", "JSON")
  Rel(web, api, "proxy_pass", "HTTP")
  Rel(api, db, "SQLAlchemy 2", "SQL")
  Rel(api, llm, "Opțional", "HTTPS")
```

**Componentele backend-ului**

| Strat | Module |
|---|---|
| API (`app/api/`) | `lessons`, `exams`, `preferences`, `progress`, `students`, `ai_assistant`; dependența `deps.get_student_id` validează `X-Student-Id` și creează profilul la prima cerere |
| Servicii (`app/services/`) | `exam_service` (barem, toleranță la răspunsurile scurte, rubrica compunerii, recomandări), `ai_tutor` (Lumi + guardrails), `ai/llm_client` (Groq SDK, adaptor OpenAI-compatibil pentru OpenAI/Gemini, fallback), `ai/essay_coach`, generatoare (quiz, schemă, rezumat, simplificare) |
| Date (`app/models`, `alembic/`) | Modele SQLAlchemy, migrări Alembic, `seed_data` + `seed_curriculum` (upsert idempotent) |
| Utilitare (`app/core/`) | `config` (pydantic-settings), `database` (engine, `run_migrations`), `text` (normalizare fără diacritice, distanța Damerau) |

---

## 4. Diagrame de secvență

### 4.1 Învățare + Lumi (socratic, legat de lecție)

```mermaid
sequenceDiagram
  autonumber
  actor E as Elev
  participant S as SPA (LearningMode)
  participant A as API
  participant T as AITutorService
  participant L as LLM (opțional)
  participant D as DB

  E->>S: Deschide lecția
  S->>A: GET /api/lessons/{id}
  A->>D: SELECT lesson
  A-->>S: pași + quiz + schemă
  E->>S: Răspunde greșit la quiz
  S-->>E: Indiciu (răspunsul apare abia după a 2-a greșeală)
  S->>A: PUT /api/progress/{id} (pași, scoruri quiz)
  E->>S: „Dă-mi răspunsul la exercițiul 3”
  S->>A: POST /api/ai/chat {context_type: lesson, context_id, history[-8:]}
  A->>T: answer(request, lesson)
  T->>T: guardrails (normalizare fără diacritice + regex)
  alt cerere de răspuns direct
    T-->>A: întrebare ghidată (fără soluție)
  else întrebare legitimă
    T->>L: prompt socratic + textul lecției
    alt LLM indisponibil / timeout / fără cheie
      T->>T: motor euristic: pasul relevant + „Încearcă singur: …”
    end
  end
  A-->>S: răspuns + pași + încurajare
  S-->>E: Bulă de chat + buton „Ascultă”
```

### 4.2 Examen CES → notare → recomandări

```mermaid
sequenceDiagram
  autonumber
  actor E as Elev
  participant S as SPA (ExamMode)
  participant LS as localStorage
  participant A as API
  participant X as ExamService
  participant D as DB

  S->>A: GET /api/exams
  E->>S: Alege simularea, numele, timpul CES (+0…60 min)
  S->>A: GET /api/exams/{id} (fără răspunsuri corecte, variante acceptate sau cuvinte-cheie)
  loop în timpul simulării
    E->>S: Răspunde / navighează
    S->>LS: ciornă {answers, poziție, timp rămas}
    Note over S: Memento-uri la 30 și 10 minute
  end
  alt elevul confirmă în dialog
    S->>A: POST /api/exams/submit {answers, duration_seconds, accommodations_used}
  else timpul expiră
    S->>A: POST /api/exams/submit (auto_submitted = true)
  end
  A->>X: evaluate_submission
  X->>X: grilă / răspuns scurt (Damerau ≤ 1) / rubrica compunerii + 10 p din oficiu
  X->>D: INSERT exam_results
  A-->>S: scor, greșeli + barem, lecții recomandate
  S->>LS: șterge ciorna
  S-->>E: Raport (audio, print) + „Deschide lecția”
  S->>A: GET /api/exams/results (istoric + evoluție)
  E->>S: Sfaturi pentru compunere
  S->>A: POST /api/ai/essay-feedback {result_id}
```

---

## 5. Contractul REST

Toate rutele `/api/*` folosesc antetul opțional `X-Student-Id` (`^[A-Za-z0-9_-]{1,64}$`, implicit `default`). Documentația interactivă OpenAPI este la `/docs`.

| Metodă | Rută | Descriere | Coduri |
|---|---|---|---|
| GET | `/health` | Stare, dialectul bazei de date, modul AI (`llm` / `heuristic`) | 200, 503 |
| POST | `/api/students` | Creează un profil de elev (id generat) | 201, 422 |
| GET | `/api/students/{id}` | Profilul elevului | 200, 404, 422 |
| GET | `/api/lessons` | Catalog; filtre `category`, `difficulty`, `tag`, `q` (căutare fără diacritice) | 200 |
| GET | `/api/lessons/{id}` | Lecția completă: pași, quiz, schemă | 200, 404 |
| GET | `/api/progress` | Progresul elevului, procentul și recomandările finalizate | 200 |
| PUT | `/api/progress/{lesson_id}` | Salvează pașii, scorurile quiz și finalizarea | 200, 404, 422 |
| GET / PUT | `/api/preferences` | Preferințele de accesibilitate ale elevului | 200, 422 |
| GET | `/api/exams` | Lista simulărilor (fără întrebări) | 200 |
| GET | `/api/exams/{id}` | Simularea fără răspunsuri, variante acceptate sau cuvinte-cheie | 200, 404 |
| POST | `/api/exams/submit` | Notează și salvează rezultatul | 200, 400 (întrebare necunoscută), 404, 422 |
| GET | `/api/exams/results` | Istoric + statistici; filtre `student_id`, `student_name`, `exam_id`, `limit` | 200, 422 |
| GET | `/api/exams/results/{id}` | Un raport salvat | 200, 404 |
| POST | `/api/ai/chat` | Lumi (socratic). Cu `context_type=exam` → 403 | 200, 403, 422 |
| POST | `/api/ai/essay-feedback` | Sfaturi pentru compunere, după trimitere | 200, 404, 422 |
| POST | `/api/ai/simplify`, `/summarize`, `/generate-quiz`, `/generate-schema` | Generatoare (necesită `AI_ENABLED=true` și o cheie) | 200, 400, 422, 503 |

---

## 6. Livrare

### 6.1 Local (docker compose)

```bash
cp .env.example .env                               # opțional: chei AI, porturi, CORS
docker compose up -d --build                       # SQLite în volumul backend_data → http://localhost:3000
docker compose --profile postgres up -d --build    # cu DATABASE_URL setat spre serviciul postgres
```

| Serviciu | Imagine | Rulează ca | Port | Persistență |
|---|---|---|---|---|
| `frontend` | `nginxinc/nginx-unprivileged:1.27-alpine` (multi-stage din `node:20-alpine`) | uid 101 | 3000 → 8080 | — |
| `backend` | `python:3.12-slim` | uid 10001 | 8000 | volumul `backend_data:/data` (SQLite) |
| `postgres` (profil) | `postgres:16-alpine` | — | doar în rețeaua internă | volumul `postgres_data` |

Healthcheck-uri: backend `GET /health`, frontend `GET /`, postgres `pg_isready`. Frontend-ul pornește abia după ce backend-ul e sănătos, iar backend-ul așteaptă PostgreSQL când profilul este activ.

### 6.2 Topologie în cloud

```mermaid
flowchart LR
  user([Browser elev]) -->|HTTPS| cdn[CDN / reverse proxy TLS<br/>ex. Cloudflare, Caddy]
  cdn --> fe[frontend<br/>nginx :8080<br/>N instanțe]
  fe -->|/api, /health| be[backend<br/>FastAPI :8000<br/>N instanțe, stateless]
  be --> pg[(PostgreSQL 16 gestionat<br/>backup zilnic, PITR)]
  be -. opțional .-> llm[[LLM API<br/>Groq / OpenAI / Gemini]]
  secrets[[Secret manager<br/>chei AI, DATABASE_URL]] -.-> be
```

- În producție se folosește PostgreSQL. SQLite e potrivit doar pentru o singură instanță.
- Backend-ul nu ține stare (sesiunile Lumi trimit `history` de la client), deci se poate scala orizontal. Migrările Alembic rulează idempotent la pornire. Cu mai multe instanțe, migrările trebuie rulate o singură dată (job `alembic upgrade head`) înainte de rollout.
- Pentru elevi minori, cheile AI rămân opționale: cu `AI_ENABLED=false`, niciun text nu părăsește serverul.
- Pe un domeniu public, `CORS_ORIGINS` trebuie restrâns la acel domeniu.

### 6.3 CI/CD (`.github/workflows/`)

| Workflow | Job | Verificări |
|---|---|---|
| `ci.yml` | `backend` | `ruff check`, `bandit -r app -ll`, `pytest` (SQLite temporar) |
| `ci.yml` | `backend-postgres` | Serviciu PostgreSQL 16: Alembic upgrade → downgrade → upgrade, apoi `pytest` cu `TEST_DATABASE_URL` |
| `ci.yml` | `frontend` | `npm run lint` (ESLint 9 + react-hooks), `npm test` (Vitest + RTL), `npm run build` |
| `cd.yml` | `docker-e2e` | `docker compose up --build --wait`, smoke `curl` (health, lecții, SPA, proxy, 404 pe API), `npm run e2e` (flux complet + axe-core pe 5 teme) pe containere, `down -v` |

---

## 7. Securitate și confidențialitate

- **Integritatea examenului**: răspunsurile corecte, variantele acceptate și cuvintele-cheie ale compunerii nu ies niciodată din API înainte de trimitere. Lumi refuză contextul `exam`.
- **Validare la intrare**: Pydantic (limite de lungime, intervale de preferințe, `X-Student-Id` cu regex), 400 pentru ID-uri de întrebare necunoscute.
- **Containere**: utilizatori fără privilegii, imagini slim/alpine, fără compilatoare în imaginea finală. nginx trimite `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy` și `server_tokens off`.
- **Fallback SPA**: rutele `/api/*` necunoscute întorc 404, iar căile din afara `dist/` sunt refuzate.
- **Date personale**: elevul e identificat printr-un ID aleator din browser. Numele introdus la examen este opțional.

---

## 8. Ghid pe roluri

| Rol | Fișiere principale |
|---|---|
| Backend + DB | `backend/app/api/`, `services/exam_service.py`, `models/entities.py`, `alembic/`, `seed_*.py` |
| AI | `backend/app/services/ai_tutor.py`, `services/ai/`, [AI_DOCUMENTATION.md](../AI_DOCUMENTATION.md) |
| Frontend 1 (Învățare) | `LearningMode.jsx`, `Home.jsx`, `AccessibilityBar.jsx`, `AudioPlayer.jsx`, `ReadingRuler.jsx`, `SchemaViewer.jsx`, `AiTutorDrawer.jsx`, `SyllableText.jsx` |
| Frontend 2 (Examen + UI) | `ExamMode.jsx`, `ResultsPage.jsx`, `Header.jsx`, `App.jsx`, `styles/dyslexia.css` |
| Conținut / pedagogie | `seed_data.py`, `seed_curriculum.py`, [PEDAGOGY_AND_CES_COMPLIANCE.md](PEDAGOGY_AND_CES_COMPLIANCE.md) |
| QA | `backend/tests/`, `frontend/src/__tests__/`, `frontend/tests/`, `frontend/e2e/`, [QA_TEST_PLAN.md](QA_TEST_PLAN.md) |
| DevOps | `docker-compose.yml`, `*/Dockerfile`, `frontend/nginx.conf`, `.github/`, `.env.example` |

**Principii de design** (pe scurt; detalii în [PEDAGOGY_AND_CES_COMPLIANCE.md](PEDAGOGY_AND_CES_COMPLIANCE.md)):
- Încărcare cognitivă redusă (Sweller): pași mici și un singur concept pe ecran.
- Dublă codare (Paivio): text, audio și schemă.
- Abordare multisenzorială (Orton-Gillingham): silabe colorate, citire karaoke.
- Fundaluri pastel cu strălucire redusă și contrast AA verificat automat.
