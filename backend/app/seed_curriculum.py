"""Grade 8 Evaluarea Națională curriculum expansion (issue #7): 6 lessons + 2 full simulations.

Every lesson follows the dyslexia rules used by the seed lessons: 3-4 short chunks (Orton-Gillingham:
one concept per step, explicit question-trick), natural `audio_text` for TTS (no visual-only symbols),
`highlight_keywords` that appear in the chunk text, a `visual_clue` and color-coded `visual_scheme`
(Dual Coding), and a formative `quick_quiz` with a warm hint (Cognitive Load Theory).

Each simulation follows the MEC model: Subiectul I A (30p) + Subiectul I B (30p) + Subiectul II (30p)
+ 10p din oficiu = 100p. Reading texts are original, written for these simulations.
"""

LESSONS = [
    {
        "id": "verbul-moduri-timpuri",
        "title": "Verbul: Moduri, Timpuri și Predicatul",
        "category": "Morfologie",
        "difficulty": "Esențial EN",
        "order": 5,
        "summary": "Recunoaște verbul după întrebarea «Ce face?», află modurile și timpurile lui și deosebește predicatul verbal de cel nominal.",
        "audio_summary": "Verbul arată ce face cineva sau ce se întâmplă. Are moduri personale și nepersonale, iar la modul indicativ are mai multe timpuri. Un verb la mod personal poate fi predicat.",
        "tags": ["verb", "morfologie", "moduri", "timpuri", "predicat", "subiectul-I-B"],
        "chunks": [
            {
                "chunk_index": 1,
                "title": "1. Ce este verbul?",
                "content": "Verbul arată o acțiune, o stare sau o existență.\n• Acțiune: alerg, scriu, citește\n• Stare: doarme, stă, se bucură\n• Existență: este, există\n\nÎntrebarea cheie: Ce face? sau Ce se întâmplă?",
                "audio_text": "Verbul arată o acțiune, o stare sau o existență. De exemplu: alerg, doarme, există. Întrebarea cheie este: ce face?",
                "highlight_keywords": ["acțiune", "stare", "existență", "Ce face?"],
                "visual_clue": "🏃 acțiune | 😴 stare | 🌍 există",
                "quick_quiz": {
                    "question": "Care dintre cuvinte este un verb?",
                    "options": ["Frumos", "Aleargă", "Masă", "Repede"],
                    "correct_index": 1,
                    "hint": "Pune întrebarea «Ce face?». Care cuvânt răspunde?",
                    "explanation": "«Aleargă» răspunde la întrebarea «Ce face?», deci este verb."
                }
            },
            {
                "chunk_index": 2,
                "title": "2. Moduri personale și nepersonale",
                "content": "Modurile PERSONALE au persoană (eu, tu, el):\n• Indicativ: citesc\n• Conjunctiv: să citesc\n• Condițional-optativ: aș citi\n• Imperativ: citește!\n\nModurile NEPERSONALE nu au persoană:\n• Infinitiv: a citi\n• Gerunziu: citind\n• Participiu: citit\n• Supin: de citit",
                "audio_text": "Modurile personale au persoană: indicativ, citesc; conjunctiv, să citesc; condițional, aș citi; imperativ, citește. Modurile nepersonale nu au persoană: infinitiv, a citi; gerunziu, citind; participiu, citit; supin, de citit.",
                "highlight_keywords": ["PERSONALE", "NEPERSONALE", "Conjunctiv", "Gerunziu"],
                "visual_clue": "👤 personale (eu, tu, el) | 🚫👤 nepersonale",
                "quick_quiz": {
                    "question": "La ce mod este verbul «să plecăm»?",
                    "options": ["Indicativ", "Conjunctiv", "Imperativ", "Gerunziu"],
                    "correct_index": 1,
                    "hint": "Privește cuvântul mic din fața verbului: «să».",
                    "explanation": "Conjunctivul se recunoaște după «să»: să plec, să plecăm."
                }
            },
            {
                "chunk_index": 3,
                "title": "3. Timpurile indicativului",
                "content": "Indicativul are cele mai multe timpuri:\n• Prezent: scriu (acum)\n• Imperfect: scriam (în trecut, neterminat)\n• Perfect compus: am scris\n• Perfect simplu: scrisei\n• Mai-mult-ca-perfect: scrisesem\n• Viitor: voi scrie / o să scriu",
                "audio_text": "Indicativul are mai multe timpuri. Prezent: scriu. Imperfect: scriam. Perfect compus: am scris. Perfect simplu: scrisei. Mai mult ca perfect: scrisesem. Viitor: voi scrie.",
                "highlight_keywords": ["Prezent", "Imperfect", "Perfect compus", "Viitor"],
                "visual_clue": "⏪ trecut | ⏺️ acum | ⏩ viitor",
                "quick_quiz": {
                    "question": "«Am citit o carte.» Verbul este la timpul:",
                    "options": ["Prezent", "Perfect compus", "Viitor", "Imperfect"],
                    "correct_index": 1,
                    "hint": "Acțiunea s-a terminat, iar verbul are două cuvinte: «am» + «citit».",
                    "explanation": "«Am citit» este perfect compus: auxiliarul «am» plus participiul «citit»."
                }
            },
            {
                "chunk_index": 4,
                "title": "4. Predicatul verbal și nominal",
                "content": "Predicatul verbal este un verb la mod personal: «Ana citește.»\nPredicatul nominal este un verb copulativ (a fi, a deveni, a ajunge, a rămâne) plus un nume predicativ: «Ana este veselă.»\n\nTruc: dacă după «este» urmează o însușire, ai predicat nominal!",
                "audio_text": "Predicatul verbal este un verb la mod personal, ca în Ana citește. Predicatul nominal are un verb copulativ, ca a fi sau a deveni, și un nume predicativ, ca în Ana este veselă.",
                "highlight_keywords": ["Predicatul verbal", "Predicatul nominal", "nume predicativ"],
                "visual_clue": "🟦 verbal = acțiune | 🟩 nominal = a fi + însușire",
                "quick_quiz": {
                    "question": "În «Cerul devine senin.» predicatul este:",
                    "options": ["Verbal", "Nominal"],
                    "correct_index": 1,
                    "hint": "«A deveni» este un verb copulativ, ca «a fi».",
                    "explanation": "«Devine senin» = verb copulativ + nume predicativ, deci predicat nominal."
                }
            }
        ],
        "visual_scheme": {
            "title": "Harta Verbului",
            "nodes": [
                {"id": "v1", "label": "VERBUL", "color": "#FDE68A", "description": "Ce face? Ce se întâmplă?"},
                {"id": "v2", "label": "Moduri personale", "color": "#BAE6FD", "description": "Indicativ, Conjunctiv, Condițional, Imperativ"},
                {"id": "v3", "label": "Moduri nepersonale", "color": "#FECDD3", "description": "Infinitiv, Gerunziu, Participiu, Supin"},
                {"id": "v4", "label": "Timpuri", "color": "#BBF7D0", "description": "Prezent, trecut, viitor"},
                {"id": "v5", "label": "Predicat", "color": "#FED7AA", "description": "Verbal sau nominal"}
            ],
            "edges": [
                {"from_node": "v1", "to_node": "v2", "relation": "are"},
                {"from_node": "v1", "to_node": "v3", "relation": "are"},
                {"from_node": "v2", "to_node": "v4", "relation": "se conjugă la"},
                {"from_node": "v2", "to_node": "v5", "relation": "poate fi"}
            ]
        }
    },
    {
        "id": "adjectivul-grade-comparatie",
        "title": "Adjectivul și Gradele de Comparație",
        "category": "Morfologie",
        "difficulty": "Esențial EN",
        "order": 6,
        "summary": "Adjectivul răspunde la întrebarea «Ce fel de?». Învață gradele de comparație și adjectivele care nu se compară.",
        "audio_summary": "Adjectivul arată cum este cineva sau ceva și răspunde la întrebarea ce fel de. Are grade de comparație: pozitiv, comparativ și superlativ.",
        "tags": ["adjectiv", "morfologie", "grade de comparație", "superlativ", "subiectul-I-B"],
        "chunks": [
            {
                "chunk_index": 1,
                "title": "1. Ce este adjectivul?",
                "content": "Adjectivul arată cum este o ființă sau un lucru.\nÎntrebarea cheie: Ce fel de?\n• casă mare\n• copil vesel\n• zi însorită\n\nAdjectivul se acordă cu substantivul: fată harnică, fete harnice.",
                "audio_text": "Adjectivul arată cum este o ființă sau un lucru și răspunde la întrebarea ce fel de. De exemplu: casă mare, copil vesel. El se acordă cu substantivul: fată harnică, fete harnice.",
                "highlight_keywords": ["Ce fel de?", "se acordă"],
                "visual_clue": "🏠 casă + 📏 mare",
                "quick_quiz": {
                    "question": "Care este adjectivul în «o pisică albă»?",
                    "options": ["o", "pisică", "albă"],
                    "correct_index": 2,
                    "hint": "Întreabă: ce fel de pisică?",
                    "explanation": "«Albă» spune ce fel de pisică este, deci este adjectiv."
                }
            },
            {
                "chunk_index": 2,
                "title": "2. Gradele de comparație",
                "content": "• Pozitiv: frumos\n• Comparativ de superioritate: mai frumos\n• Comparativ de egalitate: la fel de frumos\n• Comparativ de inferioritate: mai puțin frumos\n• Superlativ relativ: cel mai frumos\n• Superlativ absolut: foarte frumos",
                "audio_text": "Gradele de comparație sunt: pozitiv, frumos; comparativ, mai frumos, la fel de frumos sau mai puțin frumos; superlativ relativ, cel mai frumos; superlativ absolut, foarte frumos.",
                "highlight_keywords": ["Pozitiv", "Comparativ", "Superlativ"],
                "visual_clue": "🪜 frumos → mai frumos → cel mai frumos",
                "quick_quiz": {
                    "question": "«Cel mai înalt munte» – adjectivul este la gradul:",
                    "options": ["Pozitiv", "Comparativ", "Superlativ relativ", "Superlativ absolut"],
                    "correct_index": 2,
                    "hint": "Caută cuvintele «cel mai».",
                    "explanation": "«Cel mai înalt» compară muntele cu toți ceilalți: superlativ relativ."
                }
            },
            {
                "chunk_index": 3,
                "title": "3. Adjective fără grade",
                "content": "Unele adjective nu au grade de comparație, pentru că însușirea lor nu poate crește:\n• perfect, unic, veșnic, principal, extraordinar\n\nNu spunem «cel mai perfect»! Spunem doar «perfect».",
                "audio_text": "Unele adjective nu au grade de comparație, de exemplu perfect, unic sau veșnic. Nu spunem cel mai perfect, spunem doar perfect.",
                "highlight_keywords": ["nu au grade", "perfect", "unic"],
                "visual_clue": "⭐ unic = nu se compară",
                "quick_quiz": {
                    "question": "Care adjectiv NU are grade de comparație?",
                    "options": ["mare", "unic", "vesel", "rapid"],
                    "correct_index": 1,
                    "hint": "Poate ceva să fie «mai unic» decât altceva?",
                    "explanation": "«Unic» înseamnă «singurul de acest fel», deci nu se poate compara."
                }
            }
        ],
        "visual_scheme": {
            "title": "Harta Adjectivului",
            "nodes": [
                {"id": "a1", "label": "ADJECTIVUL", "color": "#FDE68A", "description": "Arată cum este ceva"},
                {"id": "a2", "label": "Ce fel de?", "color": "#BAE6FD", "description": "Întrebarea cheie"},
                {"id": "a3", "label": "Grade de comparație", "color": "#BBF7D0", "description": "Pozitiv, Comparativ, Superlativ"},
                {"id": "a4", "label": "Acord", "color": "#FECDD3", "description": "Gen, număr și caz ca substantivul"}
            ],
            "edges": [
                {"from_node": "a1", "to_node": "a2", "relation": "răspunde la"},
                {"from_node": "a1", "to_node": "a3", "relation": "are"},
                {"from_node": "a1", "to_node": "a4", "relation": "face"}
            ]
        }
    },
    {
        "id": "pronumele-tipuri",
        "title": "Pronumele: Personal, Reflexiv, Posesiv, Demonstrativ",
        "category": "Morfologie",
        "difficulty": "Esențial EN",
        "order": 7,
        "summary": "Pronumele ține locul unui nume. Învață să deosebești pronumele personal, reflexiv, posesiv și demonstrativ.",
        "audio_summary": "Pronumele ține locul unui substantiv, ca să nu îl repetăm. Cele mai importante sunt pronumele personal, reflexiv, posesiv și demonstrativ.",
        "tags": ["pronume", "morfologie", "personal", "reflexiv", "posesiv", "demonstrativ", "subiectul-I-B"],
        "chunks": [
            {
                "chunk_index": 1,
                "title": "1. Ce este pronumele?",
                "content": "Pronumele ține locul unui substantiv, ca să nu îl repetăm.\n«Ana citește. Ea citește repede.» – «ea» ține locul Anei.\n\nPronumele personal: eu, tu, el, ea, noi, voi, ei, ele.\nForme scurte: mi, ți, îl, o, le.",
                "audio_text": "Pronumele ține locul unui substantiv. De exemplu: Ana citește, ea citește repede. Pronumele personale sunt eu, tu, el, ea, noi, voi, ei și ele.",
                "highlight_keywords": ["ține locul", "Pronumele personal"],
                "visual_clue": "👧 Ana → ea",
                "quick_quiz": {
                    "question": "Ce pronume poate înlocui «Mihai și Dan»?",
                    "options": ["Ei", "Ele", "Noi", "El"],
                    "correct_index": 0,
                    "hint": "Sunt doi băieți despre care vorbim.",
                    "explanation": "Pentru mai mulți băieți despre care vorbim folosim «ei»."
                }
            },
            {
                "chunk_index": 2,
                "title": "2. Pronumele reflexiv",
                "content": "Pronumele reflexiv arată că acțiunea se întoarce asupra celui care o face.\n• mă spăl, te piepteni, se îmbracă, își amintește\n\nTruc: «Ea se spală» = o spală pe ea însăși.",
                "audio_text": "Pronumele reflexiv arată că acțiunea se întoarce asupra celui care o face: mă spăl, te piepteni, se îmbracă. Ea se spală înseamnă că se spală pe ea însăși.",
                "highlight_keywords": ["reflexiv", "se întoarce"],
                "visual_clue": "🔁 acțiunea se întoarce",
                "quick_quiz": {
                    "question": "În «Copilul se îmbracă repede», «se» este pronume:",
                    "options": ["Personal", "Reflexiv", "Posesiv"],
                    "correct_index": 1,
                    "hint": "Pe cine îmbracă copilul? Pe el însuși.",
                    "explanation": "Acțiunea se întoarce asupra copilului, deci «se» este pronume reflexiv."
                }
            },
            {
                "chunk_index": 3,
                "title": "3. Pronumele posesiv și demonstrativ",
                "content": "• Posesiv – arată al cui este ceva: al meu, a ta, ai lui, ale noastre.\n«Caietul este al meu.»\n• Demonstrativ – arată spre ceva aproape sau departe: acesta, aceea, același.\n«Acesta este ghiozdanul meu.»",
                "audio_text": "Pronumele posesiv arată al cui este ceva: al meu, a ta. Pronumele demonstrativ arată spre ceva: acesta, aceea, același.",
                "highlight_keywords": ["Posesiv", "Demonstrativ", "al meu"],
                "visual_clue": "🎒 al meu | 👉 acesta",
                "quick_quiz": {
                    "question": "«Aceea este casa bunicii.» – «Aceea» este pronume:",
                    "options": ["Posesiv", "Demonstrativ", "Reflexiv", "Personal"],
                    "correct_index": 1,
                    "hint": "Cuvântul arată spre ceva, ca un deget.",
                    "explanation": "«Aceea» arată spre ceva aflat departe, deci este pronume demonstrativ."
                }
            }
        ],
        "visual_scheme": {
            "title": "Familia Pronumelui",
            "nodes": [
                {"id": "pr1", "label": "PRONUMELE", "color": "#FDE68A", "description": "Ține locul unui nume"},
                {"id": "pr2", "label": "Personal", "color": "#BAE6FD", "description": "eu, tu, el, ea"},
                {"id": "pr3", "label": "Reflexiv", "color": "#BBF7D0", "description": "mă, te, se, își"},
                {"id": "pr4", "label": "Posesiv", "color": "#FECDD3", "description": "al meu, a ta"},
                {"id": "pr5", "label": "Demonstrativ", "color": "#FED7AA", "description": "acesta, acela"}
            ],
            "edges": [
                {"from_node": "pr1", "to_node": "pr2", "relation": "poate fi"},
                {"from_node": "pr1", "to_node": "pr3", "relation": "poate fi"},
                {"from_node": "pr1", "to_node": "pr4", "relation": "poate fi"},
                {"from_node": "pr1", "to_node": "pr5", "relation": "poate fi"}
            ]
        }
    },
    {
        "id": "sintaxa-propozitiei",
        "title": "Sintaxa Propoziției: Subiect, Predicat, Atribut, Complement",
        "category": "Sintaxă",
        "difficulty": "Esențial EN",
        "order": 8,
        "summary": "Află rolul fiecărui cuvânt în propoziție pornind de la predicat și punând întrebări simple.",
        "audio_summary": "În sintaxă pornim mereu de la predicat. Subiectul arată cine face acțiunea, atributul descrie un substantiv, iar complementul completează verbul.",
        "tags": ["sintaxă", "subiect", "predicat", "atribut", "complement", "subiectul-I-B"],
        "chunks": [
            {
                "chunk_index": 1,
                "title": "1. Subiectul și predicatul",
                "content": "Predicatul spune ce face subiectul: Ce face?\nSubiectul arată cine face acțiunea: Cine? Ce?\n«Copiii aleargă.» – Cine aleargă? copiii = subiect; aleargă = predicat.\n\nÎncepe mereu cu predicatul!",
                "audio_text": "Predicatul spune ce face subiectul. Subiectul arată cine face acțiunea. În propoziția copiii aleargă, aleargă este predicat, iar copiii este subiect. Începe mereu cu predicatul.",
                "highlight_keywords": ["Predicatul", "Subiectul", "Cine?"],
                "visual_clue": "1️⃣ Predicat → 2️⃣ Cine? = Subiect",
                "quick_quiz": {
                    "question": "Care este subiectul în «Vântul bate puternic»?",
                    "options": ["bate", "Vântul", "puternic"],
                    "correct_index": 1,
                    "hint": "Găsește predicatul «bate» și întreabă: ce bate?",
                    "explanation": "Ce bate? Vântul. Deci «vântul» este subiectul."
                }
            },
            {
                "chunk_index": 2,
                "title": "2. Atributul",
                "content": "Atributul stă lângă un substantiv și îl descrie.\nÎntrebări: Care? Ce fel de? Al cui? Câți?\n• «floarea roșie» – Ce fel de floare? roșie\n• «cartea fratelui» – A cui carte? fratelui",
                "audio_text": "Atributul stă lângă un substantiv și îl descrie. Răspunde la întrebările care, ce fel de, al cui. De exemplu: floarea roșie, cartea fratelui.",
                "highlight_keywords": ["Atributul", "Ce fel de?", "Al cui?"],
                "visual_clue": "🌹 floarea + roșie",
                "quick_quiz": {
                    "question": "În «Am văzut un câine mare», «mare» este:",
                    "options": ["Subiect", "Atribut", "Complement"],
                    "correct_index": 1,
                    "hint": "«Mare» descrie un substantiv: ce fel de câine?",
                    "explanation": "«Mare» descrie substantivul «câine», deci este atribut."
                }
            },
            {
                "chunk_index": 3,
                "title": "3. Complementele",
                "content": "Complementul stă lângă verb și completează acțiunea.\n• Direct: Pe cine? Ce? – «Citesc o carte.»\n• Indirect: Cui? – «Îi dau mamei o floare.»\n• De loc: Unde? – «Merg la școală.»\n• De timp: Când? – «Plec dimineața.»\n• De mod: Cum? – «Scrie frumos.»",
                "audio_text": "Complementul completează verbul. Complementul direct răspunde la pe cine sau ce. Cel indirect răspunde la cui. Cele circumstanțiale răspund la unde, când și cum.",
                "highlight_keywords": ["Complementul", "Direct", "Indirect", "Unde?"],
                "visual_clue": "🎯 Ce? | 🎁 Cui? | 📍 Unde? | ⏰ Când? | 🎨 Cum?",
                "quick_quiz": {
                    "question": "În «Ne întâlnim mâine», «mâine» este complement circumstanțial de:",
                    "options": ["Loc", "Timp", "Mod"],
                    "correct_index": 1,
                    "hint": "Întreabă: când ne întâlnim?",
                    "explanation": "«Mâine» răspunde la întrebarea «Când?», deci este complement de timp."
                }
            }
        ],
        "visual_scheme": {
            "title": "Harta Propoziției",
            "nodes": [
                {"id": "s1", "label": "PREDICAT", "color": "#FDE68A", "description": "Ce face?"},
                {"id": "s2", "label": "SUBIECT", "color": "#BAE6FD", "description": "Cine? Ce?"},
                {"id": "s3", "label": "ATRIBUT", "color": "#BBF7D0", "description": "Care? Ce fel de?"},
                {"id": "s4", "label": "COMPLEMENT", "color": "#FECDD3", "description": "Pe cine? Cui? Unde? Când? Cum?"}
            ],
            "edges": [
                {"from_node": "s2", "to_node": "s1", "relation": "face acțiunea din"},
                {"from_node": "s3", "to_node": "s2", "relation": "descrie substantive ca"},
                {"from_node": "s4", "to_node": "s1", "relation": "completează"}
            ]
        }
    },
    {
        "id": "ortografie-punctuatie",
        "title": "Ortografie și Punctuație: Cratima și Virgula",
        "category": "Ortografie",
        "difficulty": "Esențial EN",
        "order": 9,
        "summary": "Scrie corect formele care se confundă ușor (s-a / sa, i-a / ia, s-au / sau) și pune virgula la locul ei.",
        "audio_summary": "Cratima leagă cuvinte rostite împreună. Formele care se confundă se verifică prin trucuri simple. Virgula nu se pune între subiect și predicat.",
        "tags": ["ortografie", "punctuație", "cratimă", "virgulă", "scriere corectă", "subiectul-I-B"],
        "chunks": [
            {
                "chunk_index": 1,
                "title": "1. Cratima",
                "content": "Cratima (-) leagă cuvinte rostite împreună, fără pauză.\n• s-a dus, mi-a spus, n-am știut, într-o zi\n\nTruc: forma cu cratimă se poate spune și pe lung: «n-am» = «nu am», «într-o» = «în» + «o».",
                "audio_text": "Cratima leagă cuvinte rostite împreună: s-a dus, mi-a spus, într-o zi. Truc: forma cu cratimă se poate spune și pe lung. N-am înseamnă nu am.",
                "highlight_keywords": ["Cratima", "într-o", "n-am"],
                "visual_clue": "🔗 cuvânt + cuvânt",
                "quick_quiz": {
                    "question": "Care formă este scrisă corect?",
                    "options": ["Sa dus acasă.", "S-a dus acasă.", "Sa-dus acasă."],
                    "correct_index": 1,
                    "hint": "«S-a dus» = «se» + «a dus».",
                    "explanation": "Pronumele «se» și verbul «a» se leagă prin cratimă: «s-a dus»."
                }
            },
            {
                "chunk_index": 2,
                "title": "2. Forme care se confundă",
                "content": "• s-a (s-a dus) / sa (cartea sa)\n• i-a (i-a spus) / ia (ia cartea!) / ea (pronume)\n• s-au (s-au jucat) / sau (ori)\n• l-a (l-a văzut) / la (merg la școală)\n\nTruc: pune «ori» în loc de «sau». Dacă are sens, scrii fără cratimă!",
                "audio_text": "Atenție la formele care se confundă: s-a și sa, i-a și ia, s-au și sau, l-a și la. Truc: dacă poți pune ori în loc de sau, scrii sau fără cratimă.",
                "highlight_keywords": ["s-au", "sau", "i-a", "la"],
                "visual_clue": "🔍 s-a ≠ sa | i-a ≠ ia",
                "quick_quiz": {
                    "question": "Completează: «Mama ___ dat un cadou.»",
                    "options": ["ia", "i-a", "ea"],
                    "correct_index": 1,
                    "hint": "Mama a dat cadoul cuiva: «îi» + «a» dat.",
                    "explanation": "«I-a dat» = «îi» + «a dat», deci se scrie cu cratimă."
                }
            },
            {
                "chunk_index": 3,
                "title": "3. Virgula",
                "content": "• NU punem virgulă între subiect și predicat: «Elevul citește.»\n• Punem virgulă la adresare: «Mihai, vino aici!»\n• Punem virgulă între cuvinte enumerate: «mere, pere, prune»\n• Punem virgulă înainte de «dar», «însă», «ci».",
                "audio_text": "Nu punem virgulă între subiect și predicat. Punem virgulă când strigăm pe cineva, când enumerăm și înainte de dar sau însă.",
                "highlight_keywords": ["virgulă", "adresare", "dar"],
                "visual_clue": "✋ subiect predicat | 📣 Mihai, vino!",
                "quick_quiz": {
                    "question": "Care propoziție are virgula pusă corect?",
                    "options": ["Elevul, citește.", "Ana, vino repede!", "Mere pere, prune."],
                    "correct_index": 1,
                    "hint": "Căutăm o adresare: strigăm pe cineva.",
                    "explanation": "«Ana» este strigată (vocativ), deci se desparte prin virgulă."
                }
            }
        ],
        "visual_scheme": {
            "title": "Scrierea Corectă",
            "nodes": [
                {"id": "o1", "label": "SCRIERE CORECTĂ", "color": "#FDE68A", "description": "Ortografie și punctuație"},
                {"id": "o2", "label": "Cratima", "color": "#BAE6FD", "description": "s-a, i-a, într-o"},
                {"id": "o3", "label": "Forme confundate", "color": "#FECDD3", "description": "sa / s-a, sau / s-au"},
                {"id": "o4", "label": "Virgula", "color": "#BBF7D0", "description": "Adresare, enumerare, «dar»"}
            ],
            "edges": [
                {"from_node": "o1", "to_node": "o2", "relation": "folosește"},
                {"from_node": "o1", "to_node": "o3", "relation": "verifică"},
                {"from_node": "o1", "to_node": "o4", "relation": "folosește"}
            ]
        }
    },
    {
        "id": "textul-nonliterar-argumentativ",
        "title": "Textul Nonliterar și Textul Argumentativ",
        "category": "Lectură",
        "difficulty": "Esențial EN",
        "order": 10,
        "summary": "Deosebește textul literar de cel nonliterar, găsește ideea principală și construiește un text argumentativ.",
        "audio_summary": "Textul nonliterar prezintă informații reale. Ideea principală spune pe scurt despre ce este textul. Un text argumentativ are opinie, argumente și concluzie.",
        "tags": ["text nonliterar", "lectură", "idee principală", "argumentare", "subiectul-I-A", "subiectul-II"],
        "chunks": [
            {
                "chunk_index": 1,
                "title": "1. Text literar sau nonliterar?",
                "content": "Textul LITERAR este creat din imaginație și transmite emoții: poezie, basm, povestire.\nTextul NONLITERAR prezintă informații reale: articol, afiș, reclamă, rețetă, instrucțiuni.\n\nÎntrebarea cheie: Este inventat sau real?",
                "audio_text": "Textul literar este creat din imaginație, ca o poezie sau un basm. Textul nonliterar prezintă informații reale, ca un articol, un afiș sau o rețetă.",
                "highlight_keywords": ["LITERAR", "NONLITERAR", "informații reale"],
                "visual_clue": "🧚 imaginație | 📰 realitate",
                "quick_quiz": {
                    "question": "Care este un text nonliterar?",
                    "options": ["O poezie despre toamnă", "Un afiș pentru un concert", "Un basm"],
                    "correct_index": 1,
                    "hint": "Care dintre ele te informează despre ceva real?",
                    "explanation": "Afișul anunță un eveniment real, deci este un text nonliterar."
                }
            },
            {
                "chunk_index": 2,
                "title": "2. Ideea principală",
                "content": "Ideea principală spune, pe scurt, despre ce este tot textul.\nPași:\n1. Citește titlul.\n2. Subliniază un cuvânt-cheie în fiecare paragraf.\n3. Leagă cuvintele-cheie într-o singură propoziție.",
                "audio_text": "Ideea principală spune pe scurt despre ce este textul. Citește titlul, subliniază un cuvânt cheie în fiecare paragraf și leagă-le într-o singură propoziție.",
                "highlight_keywords": ["Ideea principală", "cuvânt-cheie"],
                "visual_clue": "🔑 + 🔑 + 🔑 = 💡",
                "quick_quiz": {
                    "question": "Ce te ajută cel mai mult să găsești ideea principală?",
                    "options": ["Numărul de virgule", "Cuvintele-cheie din fiecare paragraf", "Lungimea textului"],
                    "correct_index": 1,
                    "hint": "Gândește-te la pașii de mai sus.",
                    "explanation": "Cuvintele-cheie din fiecare paragraf, legate între ele, formează ideea principală."
                }
            },
            {
                "chunk_index": 3,
                "title": "3. Textul argumentativ",
                "content": "Un text argumentativ are trei părți:\n• Opinia: «Consider că lectura este importantă.»\n• Argumentele (cel puțin două): «În primul rând... În al doilea rând...»\n• Concluzia: «Așadar, ...»\n\nConectori utili: deoarece, pentru că, în concluzie.",
                "audio_text": "Un text argumentativ are trei părți. Opinia, de exemplu: consider că lectura este importantă. Cel puțin două argumente. Și concluzia, care începe adesea cu așadar.",
                "highlight_keywords": ["Opinia", "Argumentele", "Concluzia"],
                "visual_clue": "💭 Opinie → 1️⃣ 2️⃣ Argumente → ✅ Concluzie",
                "quick_quiz": {
                    "question": "Ce cuvânt introduce de obicei concluzia?",
                    "options": ["Așadar", "Deoarece", "Pentru că"],
                    "correct_index": 0,
                    "hint": "«Deoarece» și «pentru că» explică o cauză.",
                    "explanation": "«Așadar» anunță că urmează concluzia textului."
                }
            }
        ],
        "visual_scheme": {
            "title": "Harta Textului Nonliterar",
            "nodes": [
                {"id": "t1", "label": "TEXT NONLITERAR", "color": "#FDE68A", "description": "Informații reale"},
                {"id": "t2", "label": "Ideea principală", "color": "#BAE6FD", "description": "Despre ce este tot textul"},
                {"id": "t3", "label": "TEXT ARGUMENTATIV", "color": "#BBF7D0", "description": "Convinge cititorul"},
                {"id": "t4", "label": "Opinie + 2 argumente + concluzie", "color": "#FECDD3", "description": "Structura argumentării"}
            ],
            "edges": [
                {"from_node": "t1", "to_node": "t2", "relation": "are"},
                {"from_node": "t1", "to_node": "t3", "relation": "poate fi"},
                {"from_node": "t3", "to_node": "t4", "relation": "conține"}
            ]
        }
    },
]


def _mc(qid, order, section, points, prompt, options, correct, rubric, lesson, topic, audio=None):
    return {
        "id": qid, "section": section, "order": order, "points": points, "prompt": prompt,
        "type": "multiple_choice", "options": options, "correct_answer": options[correct],
        "rubric_explanation": rubric, "related_lesson_id": lesson, "topic": topic,
        "audio_prompt": audio or prompt,
    }


def _short(qid, order, section, points, prompt, correct, accepted, rubric, lesson, topic):
    return {
        "id": qid, "section": section, "order": order, "points": points, "prompt": prompt,
        "type": "short_answer", "options": None, "correct_answer": correct, "accepted_answers": accepted,
        "rubric_explanation": rubric, "related_lesson_id": lesson, "topic": topic, "audio_prompt": prompt,
    }


IA, IB, II = "Subiectul I - A", "Subiectul I - B", "Subiectul II"

EXAMS = [
    {
        "id": "simulare-en-romana-model-2",
        "title": "Simulare Evaluarea Națională: Limba și Literatura Română (Model 2 – Text narativ)",
        "year": 2026,
        "description": "A doua simulare completă după modelul MEC, cu întrebări cu răspuns scurt, adaptări CES (+60 min, audio) și compunere narativă.",
        "standard_duration_minutes": 120,
        "accommodated_duration_minutes": 180,
        "reading_text": {
            "title": "Textul 1 – „Dimineața de pe Dunăre”",
            "author": "Text original creat pentru simulare",
            "source": "Hát-Hét Dislexia",
            "paragraphs": [
                "Radu se trezi înainte de zori. Prin fereastra căsuței de lângă Dunăre se vedea doar o dungă subțire de lumină trandafirie.",
                "Bunicul îl aștepta deja pe mal, lângă barca veche, vopsită în albastru. Fără să spună nimic, îi întinse băiatului o vâslă și zâmbi.",
                "Apa era liniștită ca o oglindă. Valurile mici șopteau la marginea bărcii, iar o pereche de stârci pescuia nemișcată în stuf.",
                "Bunicul vâslea încet și îi arăta lui Radu fiecare cotitură a râului. Când soarele se ridică deasupra sălciilor, băiatul înțelese că nu va uita niciodată dimineața aceea."
            ],
            "audio_text": "Radu se trezi înainte de zori. Bunicul îl aștepta pe mal, lângă barca veche, vopsită în albastru, și îi întinse o vâslă. Apa era liniștită ca o oglindă. Valurile mici șopteau la marginea bărcii, iar doi stârci pescuiau în stuf. Bunicul vâslea încet și îi arăta lui Radu fiecare cotitură a râului. Când soarele se ridică deasupra sălciilor, băiatul înțelese că nu va uita niciodată dimineața aceea."
        },
        "questions": [
            _mc("q1", 1, IA, 6.0, "1. Unde se petrece acțiunea textului?",
                ["A. Într-un oraș mare", "B. Pe malul Dunării", "C. Într-o pădure de munte", "D. La școală"], 1,
                "Textul spune: «căsuța de lângă Dunăre» și «barca veche» de pe mal.",
                "textul-narativ-compunere", "Indici spațiali"),
            _mc("q2", 2, IA, 6.0, "2. În ce moment al zilei începe întâmplarea?",
                ["A. Seara târziu", "B. La amiază", "C. Înainte de răsăritul soarelui", "D. Noaptea, la miezul nopții"], 2,
                "Indiciul este: «Radu se trezi înainte de zori».",
                "textul-narativ-compunere", "Indici temporali"),
            _short("q3", 3, IA, 6.0, "3. Scrie numele băiatului din text.",
                   "Radu", [], "Personajul principal este numit chiar în prima propoziție: «Radu se trezi».",
                   "textul-narativ-compunere", "Personajele textului"),
            _mc("q4", 4, IA, 6.0, "4. Ce figură de stil apare în structura «Valurile mici șopteau»?",
                ["A. Epitet", "B. Personificare", "C. Comparație", "D. Hiat"], 1,
                "Valurile «șoptesc» ca oamenii: un lucru primește o acțiune omenească, deci personificare.",
                "figuri-de-stil-metafora", "Figuri de stil - Personificarea"),
            _short("q5", 5, IA, 6.0, "5. Scrie un sinonim potrivit pentru cuvântul «liniștită» din structura «Apa era liniștită».",
                   "calmă", ["calma", "calm", "tăcută", "nemișcată", "senină", "domoală", "pașnică", "lină"],
                   "Sinonime potrivite: calmă, tăcută, nemișcată, lină.",
                   "textul-narativ-compunere", "Vocabular - Sinonime"),
            _mc("q6", 6, IB, 6.0, "6. În cuvântul «zori», grupul de sunete «oi» este:",
                ["A. Diftong", "B. Hiat", "C. Triftong"], 0,
                "«Zori» are o singură silabă: vocala «o» și semivocala «i» stau împreună, deci diftong.",
                "fonetica-diftong-triftong-hiat", "Fonetica - Diftongul"),
            _mc("q7", 7, IB, 6.0, "7. În propoziția «Bunicul vâslea încet», verbul «vâslea» este la timpul:",
                ["A. Prezent", "B. Imperfect", "C. Perfect compus", "D. Viitor"], 1,
                "«Vâslea» arată o acțiune din trecut, neterminată: imperfect (eu vâsleam, el vâslea).",
                "verbul-moduri-timpuri", "Verbul - Timpul imperfect"),
            _short("q8", 8, IB, 6.0, "8. Scrie cazul substantivului «bunicului» din structura «barca bunicului».",
                   "Genitiv", ["genitivul", "cazul genitiv"],
                   "A cui barcă? A bunicului – întrebarea «al cui / a cui» arată cazul Genitiv.",
                   "substantivul-si-cazurile", "Substantivul - Cazul Genitiv"),
            _mc("q9", 9, IB, 6.0, "9. În propoziția «Radu privea râul», cuvântul «râul» este:",
                ["A. Subiect", "B. Predicat", "C. Complement direct", "D. Atribut"], 2,
                "Pe cine / ce privea Radu? Râul – complement direct.",
                "sintaxa-propozitiei", "Sintaxa - Complementul direct"),
            _mc("q10", 10, IB, 6.0, "10. Alege varianta scrisă corect:",
                ["A. Bunicul ia spus o poveste.", "B. Bunicul i-a spus o poveste.", "C. Bunicul i-au spus o poveste."], 1,
                "«I-a spus» = «îi» + «a spus», deci se scrie cu cratimă.",
                "ortografie-punctuatie", "Ortografie - Cratima"),
            {
                "id": "q11", "section": II, "order": 11, "points": 30.0,
                "prompt": "11. Redactează o compunere narativă de minimum 150 de cuvinte în care să povestești o întâmplare petrecută în natură, alături de un membru al familiei. (Plan: 1. Introducere – unde, când, cine; 2. Cuprins – întâmplarea; 3. Încheiere – ce ai simțit.)",
                "type": "essay", "options": None,
                "correct_answer": "Text narativ coerent de minimum 150 de cuvinte, cu introducere, cuprins și încheiere, despre o întâmplare în natură cu un membru al familiei.",
                "rubric_explanation": "Barem: conținut și respectarea temei (18p) + redactare, organizare și ortografie (12p).",
                "related_lesson_id": "textul-narativ-compunere", "topic": "Redactare compunere narativă",
                "essay_keywords": [
                    ["natur", "padur", "rau", "dunar", "lac", "munte", "camp", "parc", "mare", "gradin", "deal"],
                    ["bunic", "mama", "tata", "frat", "sor", "famil", "matus", "unchi", "var", "parint"],
                ],
                "audio_prompt": "Subiectul al doilea. Scrie o compunere de cel puțin 150 de cuvinte despre o întâmplare în natură, alături de cineva din familie."
            },
        ],
    },
    {
        "id": "simulare-en-romana-model-3",
        "title": "Simulare Evaluarea Națională: Limba și Literatura Română (Model 3 – Text nonliterar)",
        "year": 2026,
        "description": "A treia simulare după modelul MEC, cu text nonliterar (articol informativ), întrebări cu răspuns scurt, adaptări CES și text argumentativ.",
        "standard_duration_minutes": 120,
        "accommodated_duration_minutes": 180,
        "reading_text": {
            "title": "Textul 1 – „Albinele, grădinarii lumii”",
            "author": "Text original creat pentru simulare",
            "source": "Articol informativ (Hát-Hét Dislexia)",
            "paragraphs": [
                "Albinele sunt printre cele mai harnice insecte de pe planetă. Într-o singură zi, o albină poate vizita până la 1000 de flori.",
                "Când zboară de la o floare la alta, albinele duc polenul cu ele. Astfel, plantele pot face fructe și semințe. Acest proces se numește polenizare.",
                "Fără albine, am avea mult mai puține mere, cireșe sau castraveți. De aceea, specialiștii spun că albinele sunt «grădinarii lumii».",
                "Din păcate, numărul albinelor scade din cauza pesticidelor și a poluării. Fiecare dintre noi poate ajuta: putem planta flori și putem evita substanțele chimice în grădină."
            ],
            "audio_text": "Albinele sunt printre cele mai harnice insecte de pe planetă. Într-o singură zi, o albină poate vizita până la o mie de flori. Când zboară de la o floare la alta, albinele duc polenul cu ele, iar plantele pot face fructe și semințe. Acest proces se numește polenizare. Fără albine, am avea mult mai puține fructe și legume. Din păcate, numărul albinelor scade din cauza pesticidelor și a poluării. Putem ajuta plantând flori și evitând substanțele chimice."
        },
        "questions": [
            _mc("q1", 1, IA, 6.0, "1. Textul «Albinele, grădinarii lumii» este:",
                ["A. O poezie", "B. Un basm", "C. Un text nonliterar informativ", "D. O scrisoare"], 2,
                "Textul prezintă informații reale despre albine, deci este un text nonliterar.",
                "textul-nonliterar-argumentativ", "Textul nonliterar"),
            _short("q2", 2, IA, 6.0, "2. Câte flori poate vizita o albină într-o singură zi, conform textului? Scrie numărul.",
                   "1000", ["o mie", "1.000", "1000 de flori", "o mie de flori", "pana la 1000"],
                   "Primul paragraf spune: «până la 1000 de flori».",
                   "textul-nonliterar-argumentativ", "Informații explicite din text"),
            _short("q3", 3, IA, 6.0, "3. Scrie cum se numește procesul prin care albinele duc polenul de la o floare la alta.",
                   "polenizare", ["polenizarea"],
                   "Al doilea paragraf: «Acest proces se numește polenizare».",
                   "textul-nonliterar-argumentativ", "Informații explicite din text"),
            _mc("q4", 4, IA, 6.0, "4. Care este ideea principală a textului?",
                ["A. Albinele sunt importante pentru plante și trebuie protejate.",
                 "B. Merele sunt fructele preferate ale copiilor.",
                 "C. Pesticidele ajută plantele să crească.",
                 "D. Albinele trăiesc doar la munte."], 0,
                "Cuvintele-cheie ale paragrafelor (harnice, polenizare, grădinari, protejare) se leagă în ideea A.",
                "textul-nonliterar-argumentativ", "Ideea principală"),
            _mc("q5", 5, IA, 6.0, "5. Ce ne recomandă textul să facem pentru a ajuta albinele?",
                ["A. Să tăiem florile", "B. Să plantăm flori și să evităm substanțele chimice",
                 "C. Să folosim mai multe pesticide", "D. Să nu mâncăm fructe"], 1,
                "Ultimul paragraf: «putem planta flori și putem evita substanțele chimice».",
                "textul-nonliterar-argumentativ", "Scopul textului"),
            _mc("q6", 6, IB, 6.0, "6. În structura «cele mai harnice insecte», adjectivul «harnice» este la gradul:",
                ["A. Pozitiv", "B. Comparativ de superioritate", "C. Superlativ relativ", "D. Superlativ absolut"], 2,
                "«Cele mai harnice» compară albinele cu toate celelalte insecte: superlativ relativ.",
                "adjectivul-grade-comparatie", "Adjectivul - Gradele de comparație"),
            _short("q7", 7, IB, 6.0, "7. Ce fel de pronume este «noi» în propoziția «Fiecare dintre noi poate ajuta»? Scrie un singur cuvânt.",
                   "personal", ["pronume personal", "personale"],
                   "«Noi» înlocuiește numele persoanelor care vorbesc: pronume personal, persoana I plural.",
                   "pronumele-tipuri", "Pronumele personal"),
            _mc("q8", 8, IB, 6.0, "8. Verbul «să protejăm» este la modul:",
                ["A. Indicativ", "B. Conjunctiv", "C. Imperativ", "D. Infinitiv"], 1,
                "Conjunctivul se recunoaște după «să»: să protejăm.",
                "verbul-moduri-timpuri", "Verbul - Modul conjunctiv"),
            _mc("q9", 9, IB, 6.0, "9. În propoziția «Albinele harnice zboară», cuvântul «harnice» este:",
                ["A. Subiect", "B. Predicat", "C. Atribut", "D. Complement"], 2,
                "Ce fel de albine? Harnice – descrie substantivul, deci este atribut.",
                "sintaxa-propozitiei", "Sintaxa - Atributul"),
            _mc("q10", 10, IB, 6.0, "10. Care propoziție este punctuată corect?",
                ["A. Copii, protejați natura!", "B. Copii protejați, natura!", "C. Copii protejați natura, !"], 0,
                "«Copii» este o adresare (vocativ), deci se desparte prin virgulă de restul propoziției.",
                "ortografie-punctuatie", "Punctuație - Virgula la adresare"),
            {
                "id": "q11", "section": II, "order": 11, "points": 30.0,
                "prompt": "11. Redactează un text argumentativ de minimum 150 de cuvinte în care să îți exprimi opinia despre importanța protejării naturii. Respectă structura: opinie, cel puțin două argumente, concluzie.",
                "type": "essay", "options": None,
                "correct_answer": "Text argumentativ de minimum 150 de cuvinte: opinie clară, două argumente susținute de exemple, concluzie, conectori potriviți, ortografie corectă.",
                "rubric_explanation": "Barem: opinie și argumente (18p) + organizare, conectori și ortografie (12p).",
                "related_lesson_id": "textul-nonliterar-argumentativ", "topic": "Redactare text argumentativ",
                "essay_keywords": [
                    ["natur", "mediu", "planet", "albin", "animal", "padur", "plant"],
                    ["consider", "cred", "parere", "opini"],
                    ["concluzi", "asadar", "deci"],
                ],
                "audio_prompt": "Subiectul al doilea. Scrie un text argumentativ de cel puțin 150 de cuvinte despre importanța protejării naturii: opinie, două argumente și concluzie."
            },
        ],
    },
]
