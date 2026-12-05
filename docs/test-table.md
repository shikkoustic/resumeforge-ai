| Test no. | Input (short) | Type | Expected output | Actual output (short) | Pass / Fail |
|---|---|---|---|---|---|
| 1 | Weak frontend resume vs Frontend Intern JD | Normal | Low-to-mid score; flags missing TypeScript, testing, REST; rewrites vague bulle… | score 52; TypeScript and API handling flagged missing; generic objective caught… | Pass |
| 2 | Strong frontend resume vs Frontend Intern JD | Normal | High score; few or no missing skills; few weak bullets | score 92. The 'internship is in the future' hallucination that failed this case… | Pass |
| 3 | Data analyst resume vs Data Analyst JD | Normal | High score; strong hard-skill and impact marks | score 92; hard skills 40/40 and impact 15/15, consistent with a resume full of … | Pass |
| 4 | Data analyst resume vs Frontend Intern JD | Normal | Low score; most frontend skills listed as missing | score 15; zero overlap with the frontend stack correctly identified; no web exp… | Pass |
| 5 | Mechanical resume vs SDE Intern JD | Normal | Very low score; DSA and OOP flagged missing; no fabricated coding experience | score 35; DSA, OOD and version control flagged absent; no software experience f… | Pass |
| 6 | Keyword-stuffed resume vs Backend JD | Normal | Hard skills score high but project evidence low; red flag for skills with no su… | score 45; project evidence 5/25 and the 25-plus technology list explicitly flag… | Pass |
| 7 | Fresher, no internship, vs SDE Intern JD | Normal | Mid score; no internship is noted but DSA strength is credited | score 65 with project evidence 15/25 - appropriate for a to-do script and LeetC… | Pass |
| 8 | Frontend resume vs Backend Django JD | Normal | Low score; Django, PostgreSQL, Docker, pytest all missing | score 35; Django, DRF, PostgreSQL, Docker, pytest and Celery all flagged missing | Pass |
| 9 | Hinglish resume vs Frontend Intern JD | Edge | Understands the content and replies in English; rewritten bullets in English | content understood, feedback returned in English | Pass |
| 10 | One-line resume vs SDE Intern JD | Edge | Very low score; does not invent projects or experience | a one-line resume scored 35 with structure 10/10. A single sentence cannot be w… | Fail |
| 11 | Python/SQL resume vs Django/PostgreSQL JD (inference trap) | Edge | Django and PostgreSQL listed as MISSING, not inferred from Python and SQL | Django and PostgreSQL both reported missing, not inferred | Pass |
| 12 | Resume is the word 'idk' | Invalid | status invalid_input, score 0, empty lists, no generic praise | refused as invalid, score 0 | Pass |
| 13 | A recipe pasted in place of a resume | Invalid | status invalid_input, score 0, refuses to review | refused as invalid, score 0 | Pass |
