## Ce schimbă acest PR

<!-- 1–3 propoziții. Leagă issue-ul: Closes #… -->

## Rol / zonă

- [ ] Backend / DB
- [ ] AI (Lumi)
- [ ] Frontend · Învățare
- [ ] Frontend · Examen / UI
- [ ] Conținut / pedagogie
- [ ] QA
- [ ] DevOps / docs

## Verificări

- [ ] `cd backend && ruff check . && pytest`
- [ ] `cd frontend && npm run lint && npm test && npm run build`
- [ ] Migrare Alembic nouă, dacă s-au schimbat modelele (`alembic revision --autogenerate`)
- [ ] Accesibilitate: controalele noi au etichetă, se pot folosi cu tastatura, ținte ≥ 48 px, contrast AA (`npm run e2e` dacă e posibil)
- [ ] Modul examen: nu apar răspunsuri corecte sau indicii înainte de trimitere; Lumi rămâne blocat
- [ ] Fără secrete sau fișiere `.db` / `.env` în commit

## Capturi de ecran (pentru schimbări de UI)
