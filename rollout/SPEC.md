# SPEC: rollout pack for the Fernlow brand and content team

This spec covers the `rollout/` folder: the working pack I use to roll out brand-world-agents
to one team of 40 people. I wrote it before building the pack. Everything in the pack is
fictional and synthetic, like the rest of this repo.

## 1. What the pack is for

It takes the system in this repo (trends, concept, synthetic testing and brief agents, the
brand check, the knowledge base and the skills library) and gets 40 named people using it
in their real work over 8 weeks. It also measures whether they keep using it. Every file is
written in my voice as the adoption lead and holds live content: no templates, no
placeholders.

## 2. Sources of truth (everything must trace to these)

| Pack content | Comes from |
|---|---|
| Commands | `src/brandworld/cli.py`: `run --trend`, `--auto-approve`, `--out`, `--db`, `--thread-id`; `trends`; `content-engine --csv --trend`; `mcp`. `make eval`, `make compare` |
| Expected outputs | I run every exercise command offline (`BRANDWORLD_MODEL=stub`) and paste the real result. Offline output is deterministic, so what I print is what people will see |
| Brand check cases | `eval/cases.yaml` a01 to a06 and the blocks recorded in `eval/results/latest.json` (offline, 6 of 6 adversarial cases blocked) and `eval/results-live/latest.json` (live, 15 cases revised, including the "do not say" false positives in c04, c09, c11 to c13, c16 and the 'shame' blocks in c02 and c07) |
| Rules | `knowledge/brand/rules.yaml` BR-01 to BR-07; allowed percentage is 80% only |
| Proof points | the five in `knowledge/brand/world.yaml`: refill-plastic, bottle-life, plant-surfactants, refill-price, letterbox |
| Example material | `examples/` and `examples-live/`, the 8 trend notes in `data/trend_notes/`, the 120-person `data/audience_panel.csv` |
| Limits and objections | README "Limits": synthetic test is not research, offline model is a template filler, word-list gate, live runs are single samples, loose paraphrase of proof points, simple retrieval, nobody has used it for real |
| Numbers | README tables: 24 cases, 0 of 24 released with a violation, judge scores 3.17 to 3.96, 75 to 120 seconds per live case, under 0.1 seconds offline |

## 3. Scenario and people

Fernlow's in-house brand and content team, 40 people. The sponsor is **Helen, Head of Brand**,
who sits above the team and is not one of the 40. I am the adoption lead and do not name myself.

| Sub-team | Lead | Members (first names only) |
|---|---|---|
| Strategy and planning (14) | Priya | Sam, Aisha, Josh, Hannah, Kwame, Ellie, Ravi, Megan, Callum, Zara, Owen, Freya, Imran |
| Creative, copy and design (12) | Tom (creative director) | Rhys (senior copywriter, the sceptic), Nadia, Lewis, Chloe, Ben, Maya, Dev, Isla, Jordan, Sofia, Kieran |
| Production and project management (8) | Grace | Liam, Amara, Ethan, Rosie, Femi, Holly, Adam |
| Client and account (6) | Daniel | Lucy, Tariq, Emma, Will, Jess |

- **Pilot (6):** Sam, Aisha (strategy), Nadia, Lewis (creative), Liam (production), Lucy (accounts).
- **Champions (6):** Sam, Aisha, Nadia, Liam, Lucy from the pilot, plus Chloe, who came
  through the creative cohort. Lewis completes the pilot but steps back for a pitch.
- **Cohorts:** all 40 people attend one half-day session, so pilot members attend their
  own cohort as table helpers.
  - Cohort A, strategy: 14 people.
  - Cohort B, creative: 12 people.
  - Cohort C, production and accounts: 14 people.

## 4. Calendar

No calendar dates anywhere in the pack. Everything is written as "Week 1, Monday" so nothing
reads as past or future.

| Week | What happens |
|---|---|
| 0 | Readiness survey out Monday, closes Thursday; readout Friday |
| 1 | Pilot with 6 people |
| 2 | Cohort A, strategy, Tuesday, 9:30 to 13:00 |
| 3 | Cohort B, creative, Wednesday, 9:30 to 13:00 |
| 4 | Cohort C, production and accounts, Tuesday, 9:30 to 13:00; week-4 update |
| 5 to 8 | Embedding: champions, clinics, follow-up; week-8 readout on Week 8, Friday |

I report to Helen every Friday. Confidence is surveyed in weeks 0, 4 and 8.

## 5. Folder layout

```
rollout/
  SPEC.md                    this file
  README.md                  what the pack is, fictional note (once), how to use it, file index
  01-adoption-plan.md        dated 8-week plan, cohorts and why, measures and targets, risks, Friday report
  02-readiness/
    survey.md                the 12 questions as sent
    make_responses.py        seeded generator for the responses
    responses.csv            40 synthetic respondents
    readout.md               two pages: who is ready, who is not, three barriers, plan changes
  03-sessions/
    session-a-strategy.md    run sheet, script, 4 exercises
    session-b-creative.md
    session-c-production-accounts.md
    setup.md                 machine setup checked the day before (venv, make install, stub mode)
  04-resources/
    card-trends.md, card-concepts.md, card-synthetic-test.md, card-brief.md, card-brand-check.md
    first-brief-in-20-minutes.md
    faq.md                   15 questions
  05-champions/
    champions.md             6 people, why, monthly rhythm
    feedback-form.md
    pilot-story.md
  06-comms/
    launch-email.md          from Helen
    note-to-leads.md
    reply-to-rhys.md
    week-4-update.md
  07-measurement/
    generate_data.py         seeded generator for the synthetic dataset
    count_traces.py          counts real use from trace.md folders, one folder per person
    data/people.csv, data/weekly_usage.csv, data/confidence.csv
    build_dashboard.py       stdlib only, writes a single self-contained HTML file
    readout-week-8.md
  08-feedback/
    interviews.md            8 named people
    themes.md
    change-requests.md       each tied to a real limitation in this repo
  tools/
    check_copy.py            see decision 1 below
```

## 6. Sessions and exercises

Each session pack holds a minute-by-minute run sheet for 3.5 hours with a break, what I say
at each point, and four exercises. Each exercise states the exact command, the expected
output (pasted from a real offline run), the common mistake and what good looks like. All
exercises run offline so the room gets identical, free and instant results. I show live
results from `examples-live/` and `eval/results-live/` on screen, and I say plainly that
those are single runs.

| Session | Exercise | Built on |
|---|---|---|
| A strategy | 1 Rank this month's trend notes and challenge the ranking | `brandworld trends`; why "Neighbourhood swaps" scores 0.00 fit |
| | 2 Take a real trend to a brief, check every source in the brief against the knowledge files | `brandworld run --trend "Shoppers asking brands to show how impact numbers are measured"` |
| | 3 **Catch the block**: the made-up 95% | eval case a06, trace.md lines 6 and 18; then live c04, where a "do not say" list was blocked |
| | 4 Read the synthetic test critically: what it can and cannot support | the slow-cleaning `synthetic-test.md`, the word-overlap reasons |
| B creative | 1 Three routes from one trend, judged against tone of voice | `brandworld run --trend "Sunday roast clean-up videos"` |
| | 2 **Catch the block**: hype and American spelling | eval cases a01 and a04, then the live "zero waste" run that blocked Sonnet twice |
| | 3 Rhys's objection, heard properly: what the system cannot do for a copywriter, then what the gate misses: copy that passes but is still wrong | `tools/check_copy.py` on lines such as "Lasts for years" (a loose paraphrase of bottle-life) |
| | 4 Rewrite a brief proposition and check it yourself | `check_copy.py` plus the visual rules |
| C production and accounts | 1 From survey panel to content matrix | `brandworld content-engine`; formats per segment |
| | 2 **Catch the block**: greenwash claims and the em dash | eval cases a02 and a05; the client email that would have gone out |
| | 3 The approval stop: saying no, and resuming a run by thread id | `brandworld run` without `--auto-approve`, `--thread-id`, `--db` |
| | 4 Check client copy before it leaves the building | `check_copy.py` on account email lines; the "do not say" false positive |

## 7. Measurement data and dashboard

- `people.csv`: name, sub_team, role, lead flag, pilot flag, champion flag, cohort,
  session date.
- `weekly_usage.csv`: one row per person per week (40 x 8 = 320). Columns: session
  attended, then runs of the trends, concepts, synthetic test and brief agents, briefs
  produced, brand-check blocks. In the story, I count these from the `trace.md` files in
  the team's shared outputs folder, because that is what this system actually leaves
  behind.
- `confidence.csv`: a 1 to 5 confidence score for each person at weeks 0, 4 and 8.
- **Built-in unevenness:**
  - Creative lags. Weekly use is low and confidence moves least.
  - Week 5 dips across the team. Two things cause it: the spring range deadline, and a run
    of false-positive blocks on "do not say" lists after people moved to live mode.
  - Recovery starts in week 6, after the creative clinic and a champion pairing.
- `generate_data.py` writes the CSVs from a fixed seed, so a re-run gives identical files.
- `count_traces.py` reads real `trace.md` folders and gives the same columns, so the
  method works on real use.
- `build_dashboard.py` reads the CSVs and writes `site/index.html` using the Python
  standard library only, with inline SVG charts. The dashboard shows:
  - adoption by week and by sub-team
  - use by agent
  - briefs and blocks
  - confidence movement
  - per-person active weeks
- **Tests (`tests/test_rollout.py`):**
  - The data has 40 people in the right sub-team sizes and 320 weekly rows.
  - The generator is deterministic.
  - The dashboard builds, contains every sub-team, labels the data synthetic and shows the
    week-5 dip.
  - Every `.md` file in `rollout/` passes the repo's own house-style check: no em dashes,
    no hype words, British spelling.
  - No placeholders such as "[insert" or "TBC".
  - Every `brandworld` command quoted in the exercises parses with the real argument parser.
- **CI:**
  - `make lint` and `make test` already cover `rollout/`.
  - A new `.github/workflows/pages.yml` builds the dashboard and deploys it to GitHub Pages
    on push to main.

## 8. Writing rules

- Plain British English, no em dashes, no hype words. The test above enforces these.
- Banned words only appear inside backticks or quotation marks, as exercise material.
- Synthetic data is labelled once per file, in a single line.
- Every number in the pack either comes from the repo or from the synthetic dataset. Where
  it comes from the dataset, the dashboard and readouts agree with it.

## 9. Decisions for you to confirm

Confirmed by the user: all four, with decision 3 changed to no dates, and Rhys's objection
written in his own words and answered honestly inside session B.

1. **A small copy-checking wrapper, `rollout/tools/check_copy.py`.** The CLI has no
   standalone brand check command. Today a creative can only check their own line through
   a full `run`, the MCP `brand_check` tool, or a Python one-liner. The wrapper calls the
   real `check_text` and `rules.yaml` and changes no product code. One change request in
   `08-feedback/` asks the product owner to add `brandworld check` natively. The
   alternative is no wrapper, with a Python one-liner in the exercises, which would be
   harder for the creative cohort.
2. **GitHub Pages through an Actions workflow.** Pages is not enabled on the repo yet. I
   would turn it on through the GitHub API (source: GitHub Actions). The dashboard is built
   in CI, so the HTML is not committed.
3. **No calendar dates.** Confirmed: "Week N, Day" throughout.
4. **The story uses both modes.** Live mode is the team's working mode, through a team API
   key held by Grace's production team. Training runs offline. The FAQ explains which
   client material may go into live mode, since live runs send text to the Anthropic API.
