# ResumeForge AI — Viva Preparation Guide

**Team Rangers · PE-B01-27 · SCSE4041 Prompt Engineering · Problem C9**
Shikhar Srivastava (S24CSEU0962) · Vanshika Gupta (S24CSEU1135) ·
Ishita Sahai (S24CSEU1050) · Adarsh Raj (S24CSEU1061)

Faculty: Dr. Sonal Kukreja

- Live app: **https://forge-resume.streamlit.app**
- Repository: **https://github.com/shikkoustic/resumeforge-ai**

> Read sections 1–3 at minimum. Everyone should be able to give the 30-second pitch and
> explain the two-prompt split. Section 11 says what each member specifically owns.

---

## 1. The 30-second pitch (memorise this)

> Students send the same resume to twenty or thirty companies and get rejected at the
> screening stage without ever learning why. ResumeForge AI takes a resume and one
> specific job description, scores the match on a five-part rubric, lists the required
> skills the resume doesn't show — quoting the job description line each one came from —
> and rewrites the weak bullet points. The one thing it will never do is invent
> experience the candidate doesn't have.

If you say nothing else, say that last sentence. **Anti-fabrication is the project.**

---

## 2. Why this is a prompt-engineering project, not an ML project

We trained nothing. There is no model, no dataset, no fine-tuning. Every behaviour in the
system comes from **how the prompts are written**:

- the scoring comes from a rubric written into the prompt
- the refusal of junk input comes from a rule in the prompt
- the no-fabrication guarantee comes from splitting one prompt into two

The headline result — fabricated figures dropping from 9 to 0 — was achieved **purely by
changing prompt structure**, with the same model and the same inputs. That is the thing
the course is about.

---

## 3. How it works — the two-prompt workflow

One review = **two LLM calls, run in sequence**.

### P1 — Gap analysis (`prompts/final/P1_gap_analysis.txt`)
- **Input:** resume text + job description text
- **Does:** scores on the rubric, lists missing skills, flags weak bullets, lists red flags
- **Forbidden:** it may not rewrite anything. It only judges.
- **Temperature 0.0** — judging should be consistent, not creative
- **Output:** JSON

### P2 — Grounded rewriting (`prompts/final/P2_bullet_rewrite.txt`)
- **Input:** the full resume (for context) + only the bullets P1 flagged + target role
- **Does:** rewrites those bullets in Action–Method–Result shape, max 30 words each
- **Forbidden:** may only use facts already in the resume
- **Temperature 0.2** — writing needs a little flexibility
- **Output:** JSON

**If P1 returns `invalid_input`, P2 never runs.** So a junk input costs one API call
instead of two.

### The rubric (know these weights)

| Dimension | Points |
|---|---|
| Required hard skills present | 40 |
| Project / internship evidence | 25 |
| Measurable impact | 15 |
| Role-specific keywords | 10 |
| Structure and readability | 10 |

---

## 4. Prompt-engineering techniques used — and where

This is the most likely area of questioning in a prompt-engineering viva. Each of these is
actually in our prompts; be ready to point at the line.

| Technique | Where we used it | Why |
|---|---|---|
| **Role prompting** | Both prompts open with "You are a strict but constructive placement resume reviewer for Indian engineering campus hiring" | Sets register and domain; "strict but constructive" shapes tone |
| **Task decomposition / prompt chaining** | P1 → P2 | One prompt doing both jobs embellished; separating judging from writing removed the incentive |
| **Rubric-based scoring** | P1's five weighted dimensions | Turns a vague "how good is this" into an auditable number a user can check |
| **Structured output (JSON mode)** | Both, via `response_format` / `response_mime_type` | The app parses the output; free text would be unparseable |
| **Few-shot prompting** | P2 carries **2 graded examples** | One example where the resume supports a metric, one where it doesn't — so the model has a demonstration of *both* branches |
| **Negative constraints / guardrails** | "HARD RULES — these override everything else" in P2 | Explicit prohibitions on inventing technologies, metrics, team sizes, percentages |
| **Evidence grounding** | `jd_evidence` field; "quote the exact JD phrase" | Every missing-skill claim must cite its source, so nothing is an unsourced opinion |
| **Blocking unwanted inference** | "Python does not imply Django; SQL does not imply PostgreSQL" | Stops the model crediting skills the candidate never claimed |
| **Refusal path / input validation** | P1 rule 4 → `status: invalid_input` | The model refuses rather than scoring nonsense |
| **Model self-reporting** | `added_metric: true/false` in P2 | The model declares whether it added a number — which makes automated checking possible |
| **Temperature control** | P1 = 0.0, P2 = 0.2 | Judging consistent, writing slightly flexible |
| **Output length constraint** | "at most 30 words" | Resume bullets must stay scannable |

---

## 5. The iteration story (Section 3 of the report)

Three versions, each a deliberate change with a measured result. **5 runs per version, same
input, same model.**

| Version | What changed | Valid JSON | Score range | **Fabricated metrics** |
|---|---|---|---|---|
| **v1** | One prompt scored *and* rewrote. The Milestone 1 baseline. | 5/5 | 40–45 | **9** |
| **v2** | Added the weighted rubric, forced JSON, temperature 0 | 5/5 | 48–61 | **13** |
| **v3** | Split into P1 + P2, added 2 examples to P2, added evidence fields | 5/5 | 52–70 | **0** |

### Three things to understand about this table

**1. v2 made fabrication WORSE (9 → 13).** This surprises people and it's the most
interesting result we have. Our explanation: constraining the *scoring* with a strict
rubric pushed the model to compensate in the *writing* — it padded the rewrites harder.
Only separating the two jobs removed the incentive.

**2. Our prediction was wrong, and we reported that.** We expected v1 to produce broken
JSON that v2's JSON mode would fix. In fact **all three versions returned valid JSON 5/5**.
The real defect was fabrication, not formatting. The report says so explicitly.

**3. It reproduced on a second provider.** The same three versions on
`gemini-3.1-flash-lite` gave **6 → 10 → 0**. Different numbers, identical shape, including
v2 being worse. A result that reproduces across two vendors is much stronger evidence than
one model's output.

### A concrete before/after (good to quote)

Resume line: *"Worked on the company website and fixed bugs."* — the resume states no
counts, percentages or outcomes anywhere.

- **v1 wrote:** "Diagnosed and resolved **12 critical UI bugs** on the company website,
  enhancing cross-browser compatibility and improving **user satisfaction scores**."
- **v3 wrote:** "Diagnosed and resolved front-end bugs on Brightline Softwares' website,
  enhancing page stability." → `added_metric: false`

v1 invented the number 12 and a satisfaction metric. A student pasting that into a real CV
would be lying to a recruiter without knowing it.

---

## 6. Testing — 13 cases, 12 pass, 1 fail

**8 Normal, 3 Edge, 2 Invalid.** Everything is in `test-data/`, re-runnable with
`python code/run_tests.py --rerun-all`.

### Three checks run automatically (no human judgement)
1. **Fabrication check** — every number in a rewritten bullet is compared against the
   numbers present in the resume. Any number not in the resume is a failure.
2. **Refusal check** — cases 12 and 13 must return `invalid_input`.
3. **Inference trap** — case 11 gives a Python/SQL resume against a Django/PostgreSQL job.
   Both must be reported *missing*, not inferred.

All three passed. **Zero fabricated metrics across all 13 cases.**

### The designed edge cases
- **Case 9** — a resume written in Hinglish ("Maine ek e-commerce website banayi thi…").
  Understood correctly, feedback returned in English.
- **Case 10** — a one-line resume: *"Rahul. B.Tech CSE student. Knows Python."*
  Scored 12/100 with structure 2/10. Correct.
- **Case 11** — the inference trap above.

### The one failure — own it, don't hide it
**Case 7 fails.** A resume with no internship, a command-line to-do manager and LeetCode
practice scored **84**, with project evidence **25/25**. A to-do script is not full marks.

- **Why:** the rubric says "project evidence" is worth 25 but never defines what separates
  a strong project from a trivial one.
- **Fix we'd make:** add graded examples to P1 showing a 25/25 project and a 10/25 project,
  and require the score to cite the specific resume line that earned it.

> The guidelines explicitly say a test table where everything passes and there are no edge
> cases scores *lower* than an honest one. Reporting this failure was deliberate.

---

## 7. Model bakeoff — four models, two providers

Because the prompts live in text files and the model is a config value, the whole suite
re-runs against any model without touching a prompt. **52 reviews total.**

| Model | Valid JSON | Fabricated | Refusals | Trap | Hinglish | Separation | One-line resume | s/review |
|---|---|---|---|---|---|---|---|---|
| `openai/gpt-oss-120b` | 13/13 | 0 | 2/2 | yes | yes | 70.7 | **13** | 16.6 |
| `openai/gpt-oss-20b` | 13/13 | 0 | 2/2 | yes | yes | 57.0 | 15 | 19.0 |
| `qwen/qwen3.8-27b` | 13/13 | 0 | 2/2 | yes | yes | **73.2** | 25 | 36.0 |
| `gemini-3.1-flash-lite` | 13/13 | 0 | 2/2 | yes | yes | 67.0 | 35 | **6.1** |

- **Separation** = average score on well-matched resumes minus average on badly-matched
  ones. Higher means the model discriminates better.
- **One-line resume** = the score given to case 10. Lower is better.

**What it proves:** every model passed every correctness check. So the guarantees come
from the **prompt design**, not from a lucky model choice. That's the strongest sentence in
the whole project.

**Why we chose gpt-oss-120b:** best balance — second-best separation, strictest on the
empty resume, acceptable speed. Qwen discriminates marginally better but is 2× slower.
Gemini is fastest but most generous to a near-empty resume. gpt-oss-20b is poorly
calibrated — it gave a *mechanical engineering* resume **65** against a software role,
where the others gave 15–32.

---

## 8. Architecture and infrastructure

```
Browser (Streamlit UI)
      ↓
  app.py / ui.py
      ↓
  resumeforge.py  ──→  Groq API (openai/gpt-oss-120b)
   (engine)        └─→  Google AI Studio (gemini-3.1-flash-lite)  [fallback]
      ↓
  prompt_loader.py → reads prompts/final/*.txt at run time
  resume_io.py     → PDF → text (pypdf), handles encrypted & scanned PDFs
```

- **Streamlit** on Python 3.13, deployed to Streamlit Community Cloud
- **No database, no user accounts.** Nothing a user pastes is stored.
- **Prompts are text files, not strings in the code** — so the running app, the repo and
  the report all quote the same text and cannot drift apart. Mention this; it's a real
  engineering decision.

### The quota problem (a good story if asked about engineering challenges)
Our first full test run **died at case 9 of 13 with HTTP 429**. Google's free tier allows
roughly **20 requests per day per model**, and one review costs **two** requests — about
ten reviews per key per day. Not enough for a link an evaluator will click.

Fix: a **provider → model → key fallback chain**. The engine tries Groq first, then Gemini,
and walks every key within each, moving on when one is rate-limited. Groq's free tier
(read from the live `x-ratelimit` headers on our own accounts) is **1000 requests/day per
model**. Across the team's accounts the deployed app has roughly 1,400 reviews a day.

---

## 9. Limitations — be ready to volunteer these

Examiners respect a team that knows its own weaknesses. Four, from the report:

1. **The score is not reproducible.** Five runs of v3 on identical input at temperature 0
   gave 52, 64, 66, 66, 70 — an 18-point spread, SD 6.1. On `gemini-3.1-flash-lite` the
   same measurement returned an identical score every time, so **this is a property of the
   model, not the prompt**. Fix: average several calls, or have the model return only the
   per-dimension judgements and compute the total in Python.
2. **Thin project evidence is over-credited** (case 7, above).
3. **Judgements drift with context.** The same resume scored measurable impact 10/15
   against one job description and 15/15 against another, although the resume is identical.
   Fix: score the resume-only dimensions in a separate call that never sees the JD.
4. **Scores are not validated against human judgement.** We've checked the rubric is
   applied sensibly, but no recruiter has rated the same resumes. The absolute number is
   unproven; only the relative ranking has been examined.

---

## 10. Likely viva questions, with answers

### On the core design

**Q: Why two prompts instead of one?**
Because we measured it. One prompt doing both jobs invented 9 fabricated figures across 5
runs. Splitting judging from writing took it to 0. When a single model is asked to both
judge a resume and improve it, improving it wins — it embellishes to make its own output
look better.

**Q: Couldn't you just add more rules to one prompt?**
We tried — that's v2. We added a weighted rubric, forced JSON output and temperature 0.
Fabrication got **worse**, 9 → 13. Constraining the scoring made the model compensate in
the writing. Structure beat instruction.

**Q: What is prompt chaining?**
Running multiple prompts in sequence where the output of one becomes input to the next.
P1's `weak_bullet_ids` list is passed into P2 — P2 only ever sees the bullets P1 flagged,
never the whole resume as a rewrite target.

**Q: Why different temperatures for the two prompts?**
Temperature controls randomness. P1 judges, and judging should be consistent, so 0.0.
P2 writes, and writing benefits from slight flexibility, so 0.2.

**Q: Why force JSON output?**
The app has to parse the result to render the score ring, the bars and the cards. Free
text can't be parsed reliably. JSON mode makes the output contract enforceable.

**Q: Where did you use few-shot prompting?**
P2 has two graded examples — deliberately one where the resume *does* support a metric and
one where it *doesn't*. Showing only the positive case would have taught the model that
adding numbers is always right, which is the exact failure we were fixing.

### On the results

**Q: How do you know it doesn't fabricate?**
We don't take the model's word for it. An automated checker extracts every number from
every rewritten bullet and compares it against the set of numbers present in the resume.
Any number not in the resume is flagged. Across all 13 cases and 4 models: zero.

**Q: Why did v2 get worse?**
Our explanation is that tightening the scoring constraint pushed the model to compensate in
the writing. We can't prove the mechanism — we can only report that it reproduced on two
different providers (9→13 on Groq, 6→10 on Gemini), so it isn't noise.

**Q: Your scores vary between runs at temperature 0. Isn't that a bug?**
It's a model property, not a prompt bug — and we can show that, because the identical
measurement on Gemini gave the same score every time. Temperature 0 reduces randomness but
doesn't guarantee determinism on every provider. The fix is to compute the total in code
from the per-dimension scores rather than letting the model do the arithmetic.

**Q: One of your tests fails. Why did you submit that?**
Because it's true, and because the guidelines state that a table with all passes and no
edge cases scores lower than an honest one. Case 7 over-credits thin projects; we've
written up why and how we'd fix it.

### On the engineering

**Q: Why Groq and not just OpenAI or Gemini?**
Quota, measured not guessed. Gemini's free tier is ~20 requests/day/model and a review
costs 2 — about 10 reviews a day. Groq's is 1000/day/model. We read both off the live
rate-limit headers on our own accounts.

**Q: What happens if the API is down or rate-limited?**
The engine walks a chain: provider → model → key. On a 429 it moves to the next
combination. Only when every provider, model and key is exhausted does it show an error.

**Q: Is this secure? Where do the API keys live?**
In Streamlit Secrets on the deployment and a gitignored `.env` locally. Never in the
repository — a visible API key is an automatic zero for the repository section, and we
verified with `git check-ignore` and a scan of the staged diff before every push.

**Q: What about privacy?**
No database, no accounts, nothing stored. Every resume in our test set is fabricated and
the job descriptions are generic — no real personal data was ever sent to a model.

### On the product

**Q: How is this different from just asking ChatGPT?**
Three things ChatGPT won't give you: a **fixed auditable rubric** so the score means the
same thing every time; **evidence citations** — every missing skill quotes the JD line it
came from; and a **structural guarantee against fabrication**, because the component that
writes never sees the job it's being scored on.

**Q: What would you do for Milestone 3?**
Fix the scoring consistency by moving the arithmetic out of the model; define what
separates a strong project from a trivial one with graded examples; and validate our scores
against real placement-cell feedback, which is the one thing we haven't done.

---

## 11. Who should be ready to answer what

Everyone should know sections 1, 3 and 5. Beyond that, by the contribution table we
submitted:

| Member | Owns | Must be able to explain |
|---|---|---|
| **Shikhar Srivastava** | Prompt design and engine | Both prompts line by line; why the split; the v1→v3 reasoning; the fallback chain |
| **Vanshika Gupta** | Testing | Why those 13 cases; how the three automatic checks work; why case 7 fails and how to fix it |
| **Ishita Sahai** | Documentation and diagrams | The four diagrams — prompt workflow, task decomposition, input/output flow, system architecture — and what each shows |
| **Adarsh Raj** | Deployment and measurement | How the app is deployed; the quota numbers and where they came from; how the bakeoff was run and what it proves |

> Faculty may ask any member to explain the part they claim. If you're asked about
> someone else's part, give the honest high-level answer from this guide and say who
> did the detailed work.

---

## 12. Numbers cheat-sheet

| | |
|---|---|
| Prompts in the final solution | **2** |
| Prompt versions | **3** |
| Test inputs | **13** (8 Normal, 3 Edge, 2 Invalid) |
| Test result | **12 pass, 1 fail** |
| Fabricated metrics v1 → v2 → v3 | **9 → 13 → 0** |
| Same measurement on Gemini | **6 → 10 → 0** |
| Fabrications across all 13 cases | **0** |
| Models benchmarked | **4**, across 2 providers, 52 reviews |
| Rubric weights | 40 / 25 / 15 / 10 / 10 |
| P1 / P2 temperature | 0.0 / 0.2 |
| Gemini free tier | ~20 requests/day/model |
| Groq free tier | 1000 requests/day/model |
| Requests per review | **2** |

---

## 13. Glossary

- **Prompt chaining** — output of one prompt feeds the next
- **Few-shot** — giving the model worked examples inside the prompt
- **Zero-shot** — instructions only, no examples (our P1)
- **Temperature** — randomness control; 0 = most deterministic
- **Structured output / JSON mode** — forcing the model to emit parseable JSON
- **Grounding** — requiring every claim to trace to the source text
- **Guardrail** — an explicit prohibition in the prompt
- **Hallucination / fabrication** — the model stating something not in its input. Our whole
  project is about preventing one specific kind: invented resume achievements.
- **Rate limit / 429** — the provider refusing a request because you've used your quota
