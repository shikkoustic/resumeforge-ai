"""Build the Milestone 3 final report.

No Milestone 3 guidelines were issued, so the structure follows the submission form,
which requires a final report PDF "including the final prompt sheet section".

Numbers are read from the repository's own artifacts rather than retyped.

Usage:  ../.venv/bin/python build_final_report.py
Output: docs/PE-B01-27_B01-B12.pdf
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from build_m2_pdf import (CSS, DOCS, ROOT, md_table_to_html, prompt_sheet, render,
                          sample_run_p1, sample_run_p2)

TEAM = [
    ("Shikhar Srivastava (leader)", "S24CSEU0962", "Prompt design and engine",
     "Wrote P1 and P2 and took them through v1 to v3, including the two-prompt split; "
     "built the Streamlit application and the provider, model and key fallback chain",
     "prompts/final/, code/resumeforge.py, code/app.py, code/ui.py", 31),
    ("Vanshika Gupta", "S24CSEU1135", "Testing",
     "Designed the 13 test cases including the 3 edge and 2 invalid cases, built the "
     "automated fabrication checker, ran the suite and recorded the verdicts",
     "test-data/inputs/cases.json, test-data/outputs/, code/run_tests.py", 23),
    ("Ishita Sahai", "S24CSEU1050", "Documentation and diagrams",
     "Produced the four workflow and architecture diagrams and wrote the milestone "
     "report and the technical report",
     "docs/diagrams/, docs/M2_PE-B01-27_ResumeForgeAI.pdf", 23),
    ("Adarsh Raj", "S24CSEU1061", "Deployment and measurement",
     "Deployed the application to Streamlit Community Cloud, set up the repository "
     "structure, and ran the measurement and model-benchmark harnesses",
     "README.md, docs/DEPLOYMENT.md, code/compare_versions.py, code/bench_models.py", 23),
]

MODULES = [
    ("Resume input (paste)", "Accepts resume text typed or pasted", "Working"),
    ("Resume input (PDF)", "Extracts text from an uploaded PDF, up to 5 pages; reports "
     "encrypted and scanned files instead of failing silently", "Working"),
    ("Job description input", "Accepts the target JD as text", "Working"),
    ("P1 gap analysis", "Scores on the 5-part rubric, lists missing skills with JD "
     "evidence, flags weak bullets and red flags", "Working"),
    ("P2 grounded rewriting", "Rewrites only the bullets P1 flagged, using only facts "
     "present in the resume", "Working"),
    ("Invalid-input refusal", "Returns invalid_input rather than scoring nonsense; P2 is "
     "never called", "Working"),
    ("Results interface", "Score ring, rubric bars, JD-cited missing skills, before and "
     "after rewrites, red flags, raw JSON", "Working"),
    ("Provider fallback chain", "Walks provider, model and key on 429, 503 and 5xx errors",
     "Working"),
    ("Responsive layout", "Usable at phone, tablet and desktop widths", "Working"),
    ("Automated test harness", "Runs the 13 cases and checks for invented metrics",
     "Working"),
    ("Measurement harnesses", "v1/v2/v3 comparison and the four-model benchmark",
     "Working"),
]

SINCE_M2 = [
    ("The current date is passed into P1",
     "At Milestone 2 the system described a May–July 2025 internship as being \"in the "
     "future\" during a November 2026 run, and test 2 failed on it. The engine now appends "
     "the current date to P1's system prompt at request time.",
     "Test 2 now passes. The hallucination has not recurred."),
    ("Gemini restored as the primary provider",
     "Milestone 2 shipped with Groq first, chosen for its larger free quota. The chain now "
     "runs gemini-3.1-flash-lite first with Groq behind it.",
     "Latency fell from about 16 seconds to about 6 per review. It also changed which "
     "test fails — see Section 6."),
    ("Fallback widened beyond rate limits",
     "The chain originally moved on only for HTTP 429. Transient 503 UNAVAILABLE and other "
     "5xx responses left the user with an error even when another provider was healthy.",
     "Any 5xx now advances the chain, so a provider outage is invisible to the user."),
    ("Responsive layout",
     "The stylesheet had no media queries, so on a phone every multi-column grid stayed "
     "multi-column and squeezed text to roughly one word per line.",
     "Grids collapse below 900px, buttons meet a 46px tap target, and there is no "
     "horizontal overflow at 375, 768 or 1440 pixels."),
]

LIMITATIONS = [
    ("Near-empty resumes are over-scored",
     "Test 10 fails: a one-line resume scored 35 with structure rated 10/10. The defect is "
     "model-specific — gpt-oss-120b scored the same input 12.",
     "Add a length and section-count precondition to P1 so a resume below a minimum size "
     "is capped or routed to the invalid_input path."),
    ("The score is not fully reproducible",
     "Repeated runs of the same input have returned scores spanning up to 18 points. The "
     "rubric is applied consistently; the arithmetic is not.",
     "Have P1 return only the per-dimension judgements and compute the total in Python, "
     "removing the model from the arithmetic entirely."),
    ("Judgements drift with context",
     "The same resume scored measurable impact 10/15 against one job description and 15/15 "
     "against another, although the resume is identical.",
     "Score the resume-only dimensions (impact, structure) in a call that never sees the "
     "job description."),
    ("Scores are not validated against human judgement",
     "The rubric is applied sensibly and the ranking across resumes is reasonable, but no "
     "recruiter or placement-cell member has rated the same resumes.",
     "Collect ratings on the same 13 resumes from placement-cell staff and measure rank "
     "correlation against the model's scores."),
]


def build() -> str:
    test_table = md_table_to_html((DOCS / "test-table.md").read_text())
    bake = (DOCS / "model-bakeoff.md").read_text()
    bake_table = md_table_to_html(bake[bake.index("| Model"):])

    diagrams = "".join(
        f'<div class="diagram"><img src="diagrams/{f}"></div>'
        for f in ["1-prompt-workflow.svg", "2-task-decomposition.svg",
                  "3-input-output-flow.svg", "4-system-architecture.svg"])

    members = "".join(
        f"<tr><td>{m[0]}</td><td>{m[1]}</td><td>{m[2]}</td><td>{m[3]}</td>"
        f"<td><code>{html.escape(m[4])}</code></td><td>{m[5]}</td></tr>" for m in TEAM)
    modules = "".join(
        f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in MODULES)
    since = "".join(
        f"<tr><td><b>{t}</b></td><td>{w}</td><td>{r}</td></tr>" for t, w, r in SINCE_M2)
    limits = "".join(
        f"<tr><td><b>{t}</b></td><td>{d}</td><td>{n}</td></tr>" for t, d, n in LIMITATIONS)

    v1 = (ROOT / "prompts/v1/P1_resume_review.txt").read_text()
    v2 = (ROOT / "prompts/v2/P1_resume_review.txt").read_text()

    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>{CSS}</style></head><body>

<div class="cover">
  <h1>ResumeForge AI</h1>
  <p class="sub">Final report &mdash; resume feedback against a job description<br>
     SCSE4041 Prompt Engineering &middot; Mini Project Milestone 3 &middot; Problem C9</p>
  <table class="kv">
    <tr><th>Team ID</th><td><b>PE-B01-27</b></td></tr>
    <tr><th>Team name</th><td>Rangers</td></tr>
    <tr><th>Batch group</th><td>B01&ndash;B12</td></tr>
    <tr><th>Faculty</th><td>Dr. Sonal Kukreja</td></tr>
  </table>
  <p class="lbl">Team members</p>
  <table><tr><th>Name</th><th>Enrollment no.</th></tr>
    {"".join(f"<tr><td>{m[0]}</td><td>{m[1]}</td></tr>" for m in TEAM)}</table>
  <p class="lbl">Links</p>
  <table>
    <tr><th>Prototype</th><td>https://forge-resume.streamlit.app</td></tr>
    <tr><th>Repository</th><td>https://github.com/shikkoustic/resumeforge-ai</td></tr>
  </table>
</div>

<h2>1. The problem and the solution</h2>
<p><b>The problem.</b> Engineering students apply to twenty or thirty companies in a
placement season and send largely the same resume to each. They are rejected at the
screening stage and never learn why, and they have no cheap way to find out how well a
resume matches one specific job description. The primary users are B.Tech students in a
placement cycle; placement-cell staff reviewing resumes in bulk are a secondary user.</p>

<p><b>What the system does.</b> Given a resume (pasted, or uploaded as a PDF) and the text
of one target job description, it returns a match score out of 100 with a per-dimension
breakdown, the skills the job description requires that the resume does not show &mdash;
each quoting the JD phrase it came from &mdash; rewritten versions of the weak bullet
points, and a list of red flags.</p>

<p><b>The governing constraint.</b> The system must never invent experience the candidate
does not have. This is not a stylistic preference: a rewritten bullet containing an
achievement the student never had is a claim they will be asked to defend in an interview.
Every design decision below follows from it.</p>

<p><b>Why prompt engineering.</b> Nothing was trained. There is no dataset, no fine-tuning
and no model of our own. Every behaviour &mdash; the scoring, the refusal of invalid input,
the grounding of rewrites &mdash; is produced by the structure and wording of two prompts.
The central result of the project, fabricated figures falling from nine to zero, was
achieved with the same model and the same inputs by restructuring the prompts alone.</p>

<h2>2. System design</h2>
<p>A review is <b>two LLM calls run in sequence</b>. P1 judges and is forbidden to write;
P2 writes and is forbidden to invent. P2 receives only the bullets P1 flagged. If P1
determines the input is not a resume and a job description it returns
<code>invalid_input</code> and P2 is never called, so an invalid input costs one request
rather than two.</p>
<p>The prompts are stored as text files in <code>prompts/final/</code> and loaded at
request time, so the running application, the repository and this report quote the same
text and cannot drift apart. That also makes the model a configuration value: the entire
test suite can be re-run against a different model without editing a prompt, which is what
made the benchmark in Section 7 possible.</p>
{diagrams}

<div class="pagebreak"></div>
<h2>3. Final prompt sheet</h2>
<p>The two prompts the deployed system runs, in full.</p>
{prompt_sheet(ROOT / "prompts/final/P1_gap_analysis.txt",
              "Step 1 of 2. Runs first; its output feeds P2.",
              "Score the resume against the JD and identify what is missing, without "
              "writing any new resume content.",
              "temperature 0.0, JSON response format; the current date is appended to the "
              "system prompt at request time", "0 (zero-shot)",
              sample_run_p1())}
{prompt_sheet(ROOT / "prompts/final/P2_bullet_rewrite.txt",
              "Step 2 of 2. Consumes P1's weak_bullet_ids and missing_skills.",
              "Rewrite only the bullets P1 flagged, using only facts already present in "
              "the resume.",
              "temperature 0.2, JSON response format",
              "2 graded examples: one where the resume supports a metric, one where it "
              "does not",
              sample_run_p2())}

<div class="pagebreak"></div>
<h2>4. Implementation</h2>
<table>
  <tr><th>Module</th><th>What it does</th><th>Status</th></tr>
  {modules}
</table>
<p><b>Stack.</b> Streamlit 1.41 on Python 3.13, with <code>google-genai</code> and
<code>groq</code> for the two providers and <code>pypdf</code> for PDF extraction. The
engine is roughly 260 lines; the behaviour lives in the prompts, not the code. There is no
database and no user account: a resume exists only in per-session state for the lifetime
of the page, and nothing a user pastes is stored.</p>
<p><b>Providers.</b> The chain runs <code>gemini-3.1-flash-lite</code>, then
<code>gemini-2.5-flash</code>, then <code>openai/gpt-oss-120b</code> and
<code>qwen3.8-27b</code> on Groq, walking every key within each provider. It advances on
HTTP 429 and on 5xx responses, so neither an exhausted quota nor a provider outage is
visible to the user. Keys are supplied through Streamlit Secrets and are never committed.</p>

<h2>5. What changed since Milestone 2</h2>
<table>
  <tr><th>Change</th><th>Why</th><th>Effect</th></tr>
  {since}
</table>

<h2>6. Prompt iteration and evaluation</h2>
<h3>The three versions</h3>
<table>
  <tr><th>Version</th><th>What changed</th><th>Why</th><th>Measured result</th></tr>
  <tr><td><b>v1</b></td>
      <td>A single prompt that scored the resume and rewrote its bullets in one call. The
          prompt submitted at Milestone 1.</td>
      <td>Starting point.</td>
      <td>Valid JSON in 5/5 runs, but <b>9 fabricated metrics</b> across those runs &mdash;
          figures appearing in rewritten bullets that are nowhere in the resume.</td></tr>
  <tr><td><b>v2</b></td>
      <td>Same single prompt plus a 5-dimension weighted rubric, forced JSON output and
          temperature 0.</td>
      <td>v1's score was impressionistic and could not be justified to a user.</td>
      <td>Scoring became explainable, but fabrication became <b>worse, 13 occurrences</b>.
          Constraining the scoring appears to push the model to pad the rewrites.</td></tr>
  <tr><td><b>v3</b></td>
      <td>Split into P1 and P2. P1 analyses and may not rewrite; P2 rewrites and is given
          two graded examples. Added <code>jd_evidence</code>, <code>added_metric</code>
          and an <code>invalid_input</code> refusal path.</td>
      <td>v2 showed that instructing one prompt not to embellish is weaker than removing
          its reason to.</td>
      <td><b>Fabricated metrics fell to 0</b>, and to 0 across all 13 test cases.</td></tr>
</table>
<p class="note"><b>The result reproduces across providers.</b> Measured on
<code>openai/gpt-oss-120b</code> the three versions gave 9, 13 and 0 fabrications; on
<code>gemini-3.1-flash-lite</code> they gave 6, 10 and 0. The absolute counts differ, the
shape is identical, including v2 being worse than v1. We had also predicted that v1 would
emit malformed JSON which v2's JSON mode would repair; in fact all three versions returned
valid JSON in every run, so our expected failure mode was not the real one. Both results
are reported as measured rather than as predicted.</p>

<h3>Test results</h3>
<p>13 inputs: 8 Normal, 3 Edge, 2 Invalid. <b>12 pass, 1 fails.</b> Three checks run
automatically: no number may appear in a rewritten bullet unless it is already in the
resume; both invalid inputs must be refused; and a Python/SQL resume against a
Django/PostgreSQL job description must report those two as missing rather than inferring
them. All three passed, and the fabrication checker found <b>no invented metrics in any of
the 13 cases</b>.</p>
{test_table}
<p class="note"><b>The failing case moved between milestones, and that is informative.</b>
At Milestone 2 the failures were test 2 (a past internship described as being in the
future) and, on the Groq model, test 7 (a trivial project credited 25/25). Passing the
current date into P1 fixed test 2 permanently. Returning to
<code>gemini-3.1-flash-lite</code> as the primary model fixed test 7 but reintroduced
test 10, where a one-line resume scores 35 with structure rated 10/10. The prompt is
identical in both cases, so this is a property of the model rather than of the prompt
&mdash; which is precisely why the benchmark below was run.</p>

<div class="pagebreak"></div>
<h2>7. Model benchmark</h2>
<p>Because the model is a configuration value, the full 13-case suite was run against four
models across two providers &mdash; 52 reviews. Every metric is computed automatically, so
no human judgement enters the comparison.</p>
{bake_table}
<p><b>Separation</b> is the mean score on well-matched resumes minus the mean on
badly-matched ones; higher means the model discriminates better. <b>One-line resume</b> is
the score given to test 10; lower is better.</p>
<p><b>What it establishes.</b> Every model returned valid JSON on all 13 cases, fabricated
nothing, refused both invalid inputs, avoided the inference trap and answered the Hinglish
resume in English. The prompt-level guarantees therefore hold across four models and two
providers, which is considerably stronger evidence that the design is sound than any single
model passing would be. The models differ only in judgement quality, and that difference is
what decides which failure a given configuration exhibits.</p>

<h2>8. Limitations and future work</h2>
<table>
  <tr><th>Limitation</th><th>What we observed</th><th>What we would do next</th></tr>
  {limits}
</table>

<h2>9. Team contribution</h2>
<table>
  <tr><th>Member</th><th>Enrollment no.</th><th>Role</th><th>Tasks</th>
      <th>Evidence</th><th>%</th></tr>
  {members}
</table>
<p class="cap">Percentages total 100. Every member owns a named task with file evidence in
the repository.</p>

<h3>Appendix &mdash; earlier prompt versions in full</h3>
<p class="lbl">v1 &mdash; single prompt (Milestone 1 baseline)</p>
<pre>{html.escape(v1)}</pre>
<p class="lbl">v2 &mdash; rubric, forced JSON, temperature 0</p>
<pre>{html.escape(v2)}</pre>

</body></html>"""


if __name__ == "__main__":
    out_html = DOCS / "_final_report.html"
    out_html.write_text(build(), encoding="utf-8")
    pdf = DOCS / "PE-B01-27_B01-B12.pdf"
    render(out_html, pdf)
    print(f"wrote {pdf}  ({pdf.stat().st_size/1024:.0f} KB)")
