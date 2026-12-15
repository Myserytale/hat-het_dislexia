# Cerințe și matricea de trasabilitate (RTM)

Fiecare cerință este legată de codul care o implementează și de testele automate care o verifică.
Căile de test sunt relative la `backend/tests/` (Pytest) și `frontend/` (teste Node/Vitest).

## 1. Cerințe funcționale (FR)

| ID | Cerință | Prioritate |
| --- | --- | --- |
| FR-01 | Elevul vede lista lecțiilor, filtrabilă după categorie, dificultate, etichetă și căutare fără diacritice | Must |
| FR-02 | O lecție este împărțită în fragmente scurte cu text, audio, indiciu vizual și quiz | Must |
| FR-03 | Fiecare lecție are o hartă mentală (noduri + relații) | Must |
| FR-04 | Elevul poate asculta textele (TTS `ro-RO`) | Must |
| FR-05 | Preferințele de accesibilitate se salvează per elev și sunt validate | Must |
| FR-06 | Progresul pe lecții (fragmente, quiz-uri, finalizare) se salvează | Should |
| FR-07 | Asistentul Lumi explică socratic, fără rezolvări directe | Must |
| FR-08 | Lumi folosește lecția deschisă și istoricul conversației | Should |
| FR-09 | Elevul alege una din cele 3 simulări EN | Must |
| FR-10 | Simularea are cronometru 120 min + timp suplimentar CES (max 60) | Must |
| FR-11 | Itemii închiși și cu răspuns scurt se notează automat, tolerant la diacritice și la o greșeală de tastare | Must |
| FR-12 | Compunerea se notează după barem (lungime, structură, varietate, temă) | Must |
| FR-13 | Raportul arată scorul (incl. 10p oficiu), greșelile explicate și lecțiile recomandate | Must |
| FR-14 | Rezultatele se salvează și pot fi redeschise; istoric cu evoluția scorului | Should |
| FR-15 | Feedback pentru compunere după predarea simulării | Could |

## 2. Cerințe nefuncționale (NFR)

| ID | Cerință |
| --- | --- |
| NFR-01 | Conformitate CES: în modul examen nu există asistență de conținut (UI + server) |
| NFR-02 | Răspunsurile corecte nu ajung la client înainte de predare |
| NFR-03 | Accesibilitate WCAG 2.1 AA (contrast, etichete, focus vizibil, ținte ≥ 48px) |
| NFR-04 | Conținut „chunked”: fragmente ≤ 600 caractere, audio fără simboluri vizuale |
| NFR-05 | Asistentul funcționează și fără cheie AI (mod euristic offline); eșecurile LLM nu blochează elevul |
| NFR-06 | Validarea datelor de intrare (limite, ID-uri, lungimi) |
| NFR-07 | Rulează pe SQLite (dev/test) și PostgreSQL 16 (producție), cu migrări Alembic |
| NFR-08 | Testele nu modifică baza de date de dezvoltare |

## 3. Matricea de trasabilitate

| Cerință | Backend | Frontend | Teste |
| --- | --- | --- | --- |
| FR-01 | `GET /api/lessons` (`api/lessons.py`) | `pages/LearningMode.jsx` | `test_content_integrity.py::test_filter_lessons_by_category`, `test_students_progress_history.py::test_lessons_search_ignores_diacritics_and_case`, `::test_lessons_filter_by_tag_and_difficulty` |
| FR-02 | `GET /api/lessons/{id}`, `seed_data.py`, `seed_curriculum.py` | `pages/LearningMode.jsx` | `test_content_integrity.py::test_every_lesson_has_at_least_two_chunks`, `::test_quick_quiz_is_well_formed` |
| FR-03 | `visual_scheme` în lecții | `components/SchemaViewer.jsx` | `test_content_integrity.py::test_visual_scheme_edges_reference_existing_nodes`, `::test_visual_scheme_has_no_orphan_nodes` |
| FR-04 | `audio_text`, `audio_prompt` | `components/AudioPlayer.jsx` | `test_content_integrity.py::test_audio_text_has_no_visual_only_symbols`, `test_exam_security_and_accommodations.py` |
| FR-05 | `GET/PUT /api/preferences` + `X-Student-Id` | `context/AccessibilityContext.jsx`, `components/AccessibilityBar.jsx` | `test_preferences.py`, `test_known_issues.py::test_BUG_003*`, `test_students_progress_history.py::test_preferences_are_isolated_per_student` |
| FR-06 | `GET /api/progress`, `PUT /api/progress/{lesson_id}` | `pages/LearningMode.jsx` | `test_students_progress_history.py::test_progress_*` |
| FR-07 | `POST /api/ai/chat`, `services/ai_tutor.py`, `services/ai/guardrails.py` | `components/AiTutorDrawer.jsx` | `test_ai_tutor.py`, `test_ai_guardrails.py`, `test_ai_lumi_issue2.py::test_paraphrased_cheating_requests_are_redirected` |
| FR-08 | `context_id`, `history` în `/api/ai/chat` | `components/AiTutorDrawer.jsx` | `test_ai_lumi_issue2.py::test_llm_receives_lesson_chunks_and_client_history`, `::test_offline_tutor_grounds_unknown_question_in_open_lesson` |
| FR-09 | `GET /api/exams`, `GET /api/exams/{id}` | `pages/ExamMode.jsx` | `test_content_integrity.py::test_curriculum_has_8_to_10_lessons_and_3_simulations` |
| FR-10 | `accommodated_duration_minutes`, `extra_time_minutes` ≤ 60 | `pages/ExamMode.jsx` | `test_exam_security_and_accommodations.py`, `test_known_issues.py::test_BUG_003d*` |
| FR-11 | `ExamService.is_correct_answer` | `pages/ExamMode.jsx` | `test_exam_scoring.py`, `test_students_progress_history.py::test_short_answer_*`, `::test_multiple_choice_matching` |
| FR-12 | `ExamService.evaluate_essay` | `pages/ExamMode.jsx` (contor de cuvinte) | `test_exam_scoring.py::test_essay_word_count_thresholds`, `::test_repetitive_filler_essay_does_not_get_full_marks`, `::test_off_topic_essay_loses_topic_points` |
| FR-13 | `POST /api/exams/submit` | `pages/ResultsPage.jsx` | `test_exam_scoring.py::test_feedback_message_matches_score_band`, `::test_recommendations_*`, `test_content_integrity.py::test_every_simulation_sums_to_90_points_per_mec_structure` |
| FR-14 | `GET /api/exams/results`, `GET /api/exams/results/{id}` | `pages/ResultsPage.jsx` | `test_students_progress_history.py::test_result_persists_feedback_duration_and_accommodations`, `::test_history_is_scoped_to_student_and_reports_kpis` |
| FR-15 | `POST /api/ai/essay-feedback`, `services/ai/essay_coach.py` | `pages/ResultsPage.jsx` | `test_ai_lumi_issue2.py::test_essay_feedback_*` |
| NFR-01 | `/api/ai/chat` → 403 pentru `exam` | `AiTutorDrawer` ascuns în `ExamMode` | `test_ai_lumi_issue2.py::test_exam_context_is_refused_server_side`, `test_exam_security_and_accommodations.py` |
| NFR-02 | `SECRET_QUESTION_FIELDS` în `api/exams.py` | — | `test_exam_security_and_accommodations.py`, `test_students_progress_history.py::test_exam_payload_hides_rubric_keywords` |
| NFR-03 | — | `styles/dyslexia.css`, componente | `test_wcag_accessibility.py` |
| NFR-04 | conținut seed | — | `test_content_integrity.py::test_chunks_are_short_enough_for_dyslexic_readers` |
| NFR-05 | `llm_client.py` (fallback), `ai_tutor.py` | — | `test_ai_lumi_issue2.py::test_provider_failures_fall_back_to_offline_tutor`, `test_ai_llm_client.py` |
| NFR-06 | Pydantic `schemas.py`, `api/deps.py` | — | `test_known_issues.py::test_BUG_008*`, `test_students_progress_history.py::test_invalid_student_header_is_rejected` |
| NFR-07 | `core/database.py`, `alembic/` | — | `test_database.py` (+ job PostgreSQL în CI) |
| NFR-08 | `tests/conftest.py` (DB temporară) | — | întreaga suită |

## 4. Reguli CES → implementare

| Regulă CES | Cerințe | Verificare |
| --- | --- | --- |
| Timp suplimentar ≤ 60 min | FR-10 | `test_BUG_003d_extra_time_is_limited_to_ministry_maximum_of_60_minutes` |
| Citirea subiectelor | FR-04 | audio pe fiecare cerință (`audio_prompt`) |
| Fără indicii la examen | NFR-01 | `test_exam_context_is_refused_server_side` |
| Barem 90p + 10p oficiu | FR-13 | `test_every_simulation_sums_to_90_points_per_mec_structure` |
