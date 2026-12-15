# 📖 Hat-Hét Dislexia — Evaluarea Națională

> **Aplicație adaptată pentru elevii cu dislexie dedicată pregătirii pentru Evaluarea Națională (clasa a VIII-a), pornind cu materia de Limba și Literatura Română.**

[![CI Pipeline](https://github.com/Myserytale/hat-het_dislexia/actions/workflows/ci.yml/badge.svg)](https://github.com/Myserytale/hat-het_dislexia/actions)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB.svg)](https://reactjs.org/)
[![Docker](https://img.shields.io/badge/DevOps-Docker%20Compose-2496ED.svg)](https://www.docker.com/)

---

## 🌟 Despre Proiect

Elevii cu dislexie se confruntă la Evaluarea Națională cu un efort cognitiv imens legat de descifrarea textelor lungi, aglomerația vizuală și gestionarea timpului. **Hát-Hét Dislexia** rezolvă aceste provocări prin două moduri complementare:

### 1. 📘 Modul de Învățare
- **10 lecții din programa EN**: substantiv, fonetică, figuri de stil, compunere, verb, adjectiv, pronume, sintaxă, ortografie și punctuație, text nonliterar și argumentativ.
- **Lecții pe bucăți mici (*Chunking*)**: Fiecare noțiune este împărțită în pași simpli (1-2 fraze esențiale).
- **Materiale Audio & Sinteză Vocală**: Elevul poate asculta textele și explicațiile prin Web Speech API (`ro-RO`).
- **Scheme Mentale Vizuale**: Hărți pastelate care evidențiază legăturile gramaticale.
- **Riglă de Citire Activă**: Ghid vizual pe axa cursorului pentru a nu sări rândurile.
- **Paletă Cromatică Pastelată**: Culori calde (Crem, Mentă, Piersică, Cer) care combat sindromul Meares-Irlen (stresul vizual).
- **Fonturi Specializate**: Lexend, Atkinson Hyperlegible și OpenDyslexic cu spațiere generoasă.
- **Asistent AI Ghidat („Lumi”)**: Asistent educațional socratic care ajută elevul să își organizeze ideile și explică noțiunile fără a oferi rezolvarea pe tavă.

### 2. 🎓 Modul de Examen
- **3 simulări ale Evaluării Naționale**: structură conform modelului Ministerului Educației (Subiectul I A 30p, Subiectul I B 30p, Subiectul II 30p + 10p din oficiu), cu itemi grilă, cu răspuns scurt și compunere.
- **Adaptări CES Aprobate Exclusiv**:
  - Timp suplimentar (+60 minute, total 180 minute cu cronometru adaptat).
  - Citire audio a cerințelor și a textului suport.
  - Fără indicii sau asistent AI pe durata examenului.
- **Diagnostic Post-Simulare**: 
  - Notare automată + acordarea celor 10 puncte din oficiu.
  - Identificarea exactă a fiecărei greșeli cu explicații calde și constructive.
  - **Recomandări Țintite**: Butoane cu trimitere directă înapoi la lecțiile din programa pe care elevul are nevoie să le repete!

---

## 🚀 Pornire Rapidă (Quick Start)

### Opțiunea A: Cu Docker Compose (Recomandat — O singură comandă)
```bash
cp .env.example .env              # opțional: chei AI, porturi, CORS
docker compose up -d --build      # SQLite păstrat în volumul Docker `backend_data`
```
- Aplicația web: `http://localhost:3000`
- API Backend & Swagger Docs: `http://localhost:8000/docs`
- Cu PostgreSQL 16: setează `DATABASE_URL` în `.env` (vezi `.env.example`) și rulează `docker compose --profile postgres up -d --build`

---

### Opțiunea B: Rulare Locală (Pentru Dezvoltare)

#### 1. Backend (FastAPI + Python 3.12+)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Pe Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt   # aplicația + pytest, ruff, bandit
uvicorn app.main:app --reload --port 8000
```
API-ul și documentația interactivă vor fi disponibile la `http://localhost:8000/docs`.

#### 2. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Interfața se va deschide la `http://localhost:5173` (cu proxy automat către backend pe `/api`).

---

## 📚 Documentație

| Document | Conținut |
| --- | --- |
| [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) | Ghid pentru elevi, părinți și profesori |
| [`docs/PEDAGOGY_AND_CES_COMPLIANCE.md`](docs/PEDAGOGY_AND_CES_COMPLIANCE.md) | Fundamente pedagogice, adaptări CES, plan de validare și KPI |
| [`docs/REQUIREMENTS_AND_RTM.md`](docs/REQUIREMENTS_AND_RTM.md) | Cerințe FR/NFR și matricea de trasabilitate cod ↔ teste |
| [`docs/QA_TEST_PLAN.md`](docs/QA_TEST_PLAN.md) | Plan QA: catalog TC-01…TC-30, audit WCAG, jurnal defecte |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Arhitectura sistemului |
| [`docs/ER_DIAGRAM.md`](docs/ER_DIAGRAM.md) | Schema bazei de date și migrări |
| [`AI_DOCUMENTATION.md`](AI_DOCUMENTATION.md) | Asistentul Lumi și funcțiile AI |

---

## 👥 Structura Echipei & Responsabilități

| Rol | Responsabilități Cheie | Fișiere Principale |
| :--- | :--- | :--- |
| **👑 Backend Dev + DB + DevOps** *(Lead)* | API REST FastAPI, Modele SQLAlchemy, Barem examen, Docker, CI/CD | `backend/app/`, `Dockerfile`, `docker-compose.yml`, `.github/` |
| **💻 Frontend Dev** | Arhitectură React, Rutare, Stare accesibilitate, Interfață adaptivă | `frontend/src/` |
| **🎨 UI/UX Designer** | Teme pastelate, Tipografie dislexie (Lexend), Riglă de citire | `frontend/src/styles/dyslexia.css` |
| **🤖 AI Dev** | Modelul Socratic Lumi, Prompt engineering, Guardrails anti-fraudă | `backend/app/services/ai_tutor.py` |
| **🧪 QA / Software Tester** | Suită teste automate Pytest, Verificare WCAG 2.1 AA/AAA | `backend/tests/` |
| **📋 Project Manager / BA** | Aliniere cu programa Evaluării Naționale și legislația CES | `docs/ARCHITECTURE.md` |
| **🔬 Educational Researcher** | Fundamente pedagogice: Teoria Dublului Codaj & Orton-Gillingham | `docs/ARCHITECTURE.md` |

Detalii complete pentru fiecare rol se găsesc în [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## 🧪 Testare Automată (QA)

Suita QA acoperă API-ul, notarea examenului, asistentul AI, integritatea conținutului, securitatea modului de examen și accesibilitatea WCAG 2.1:
```bash
cd backend
pytest -v                 # teste backend + verificări WCAG statice

TEST_DATABASE_URL=postgresql+psycopg://… pytest   # aceeași suită pe PostgreSQL (baza este golită!)

cd ../frontend
npm test                  # Vitest + React Testing Library (componente și utilitare)
npm run e2e               # flux E2E + audit axe-core WCAG pe 5 teme (aplicația trebuie să ruleze)
```
Catalogul de teste, matricea de contrast WCAG și jurnalul defectelor sunt în [`docs/QA_TEST_PLAN.md`](docs/QA_TEST_PLAN.md).

La fiecare push și PR, GitHub Actions rulează `ci.yml` (Ruff, Bandit, pytest pe SQLite și pe PostgreSQL 16 cu Alembic, ESLint, Vitest, build) și `cd.yml` (imaginile Docker, smoke test, E2E + audit WCAG pe containere).

---

## 📜 Licență
Proiect realizat pentru sprijinirea accesului egal la educație al elevilor cu dificultăți de învățare.
