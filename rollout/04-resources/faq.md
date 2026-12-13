# FAQ: the 15 questions this team has asked

Collected from the readiness survey comments, the pilot and the three sessions. Each
answer is specific to this system and this team. Questions 2 and 3 were signed off by
Daniel and Grace before Week 4.

### 1. Is what it writes original?

No, and nothing in the system checks. It has never seen our past campaigns, competitors'
work or anything outside the `knowledge/` folder and the trend notes. Offline, the three
concepts carry the same names for every trend: "Cheaper by the wash", "The bottle you
keep" and "A year of refills". Live concepts are written for the trend, but they come
from the same five proof points and the same tone of voice. Any team with our files would
get similar lines. Treat every line as a first draft and make it yours.

### 2. Can I put client material into it?

**In live mode, no:**
- retailer sales data or anything under NDA;
- unreleased campaign or range details;
- names, emails or phone numbers of anyone;
- anything a retail partner sent us.

**Live mode is fine for:**
- trends described in your own words;
- Fernlow's own published brand language;
- anything already in `knowledge/`.

**Offline mode** (`BRANDWORLD_MODEL=stub`) sends nothing anywhere, but writes only
template text. When in doubt, ask Daniel before you run it, not after.

### 3. Where does what I type go?

In live mode, the agents send your `--trend` text, plus passages they retrieve from
`knowledge/`, to Claude Sonnet 5.5 through the team API key. The brand check never sends
anything: it runs on your laptop in both modes. `content-engine` groups the survey panel
on your laptop and passes only segment shares and formats into the run. Outputs are
written to `outputs/` on your laptop. Checkpoints go to `.brandworld/checkpoints.sqlite`,
or to whatever you give `--db`.

### 4. What can the synthetic test tell me?

Which segment's written profile a concept's wording matches best, and the biggest risk
that profile lists. That is useful for deciding which two routes to take into real
research.

### 5. What can't it tell me?

What any real person thinks. Nobody is asked anything. The four segments in
`knowledge/audiences/` were written for this project. Offline, the score counts shared
words, which is why "bottle" and "brand" appear in nearly every reason. Never write
"tested with", "scored by" or "preferred by" about it. The card has words you can use.

### 6. Why was my draft blocked when nothing was wrong with it?

The brand check is a word list, and the repo README says so. It cannot tell "do not say
eco-friendly" from "eco-friendly", or "no shame" from shaming someone. In the live eval,
this is why 10 of 18 ordinary cases needed a rewrite, and nothing off-brand was released.
A block followed by a passing rewrite is the system working. If your own copy is blocked
for a prohibition, rewrite it as a positive instruction, such as "Use only the five
approved claims."

### 7. If it passed the brand check, can I send it?

Not on that alone. These all pass and are all wrong: "Lasts for years.", "Kinder to your
skin.", "80% cheaper than supermarket brands.", "Nothing nasty, ever." The check finds
listed words and patterns. It cannot judge tone, implication or a claim written in new
words. A person reads everything that leaves the building.

### 8. Why are the offline concepts so generic?

Offline is a template filler. It exists so tests and training give the same result every
time, at no cost. It is not a preview of live quality. Look at `examples-live/` for live
output.

### 9. Why did the brief come out with a broken sentence like "refills that cut plastic by"?

The trend contained something the gate blocks (here, 95%). Offline, the fix deletes the
banned text and does not rewrite the meaning. Live, the model rewrites, but the gate
still only checks the words. Change the trend wording before you run it.

### 10. How long does a run take?

Offline: under a second. Live: 75 to 120 seconds a run in our eval, longer when the brand
check asks for a rewrite, because each rewrite is another model call. Start a run and do
something else.

### 11. Can I stop halfway and come back?

Yes, at the approval prompt. Run with `--thread-id` and `--db`, press Ctrl+C at the
prompt, then run exactly the same command later. You will see the approval step twice in
`trace.md`; that is expected. `content-engine` cannot be paused: it approves its own
concept.

### 12. Will the same trend give the same brief twice?

Offline, yes, every time. Live, no. Language model output varies between runs, so two
runs of one trend give different concepts and different briefs. Save the run you used,
and keep the folder.

### 13. How good is it, really?

The eval in `eval/` runs 24 cases. In live mode, none of the 24 was released with a
brand-rule violation. A Haiku 5.5 judge scored live output at 3.75 out of 5 for on-brand,
3.21 for grounded, 3.96 for useful and 3.67 for distinct. Those are single runs, scored by
a smaller model. The repo says plainly that nobody has used it on real work yet, so there
is no evidence it saves time or improves ideas. These eight weeks are the first evidence.

### 14. When should I not use it?

- On anything with client material in it (question 2).
- For claims about something new: it only knows five proof points, so it cannot help with
  a claim we have not proven.
- When you need evidence of what people think. Commission research.
- For final copy, visuals or anything that needs taste.
- When the trend itself contains a claim you would not make. Fix the wording first.
- When a deadline is under 15 minutes away and you have not yet checked a brief from it
  end to end.

### 15. Who do I ask?

- Office hours: Tuesday and Thursday, 14:00 to 14:30.
- Your champion:
  - Sam or Aisha (strategy)
  - Nadia or Chloe (creative)
  - Liam (production)
  - Lucy (accounts)
- The API key: Liam. Do not paste it anywhere.
- Whether something may go into live mode: Daniel.
- Anything else, or if a champion is not sure: me.
