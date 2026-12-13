# Change requests to the product owner

Synthetic data: figures about the Fernlow team in this file are invented; every command output is real.

From: me, adoption lead. Week 8, Friday. Based on the [themes](themes.md), the
[interviews](interviews.md), the champion forms and the [week-8 readout](../07-measurement/readout-week-8.md).

Each request names the limitation as it stands in this repo, what we saw in the rollout,
and the smallest change that would fix it. They are in priority order. The first three
need no model and no change to the eval baseline.

| # | Request | Area | Priority |
|---|---|---|---|
| 1 | `brandworld check` command, logged | CLI | Must |
| 2 | Let the gate tell a prohibition from a claim | Brand check, schema | Must |
| 3 | Record who ran each job | Trace | Must |
| 4 | `content-engine` must stop for approval | Content engine | Must |
| 5 | Tie a percentage to its claim, not only its number | Rules | Should |
| 6 | Don't release a revision that only deleted words | Revise step | Should |
| 7 | Label every synthetic table row | Render | Should |
| 8 | Give the testing agent the proof points | Testing agent | Should |
| 9 | Add a method note for the 80% claim | Knowledge base | Should |
| 10 | Show which words made a trend's fit score | Trends agent | Could |

---

## 1. A built-in `brandworld check` command that writes a log

**Limitation:** `src/brandworld/cli.py` has four commands: `run`, `trends`,
`content-engine` and `mcp`. The brand check can only be reached through a full run, the
MCP `brand_check` tool or Python. For the rollout I wrote
`rollout/tools/check_copy.py`, a wrapper around `check_text`. It works, but it is outside
the product and leaves no record.

**What we saw:** copy checking is creative's and accounts' main use. Rhys says he uses it
"most days" and Will uses it on every retailer email. None of that shows in the usage
data, which is one reason creative's figure (7 of 12) is probably too low.

**Change:** add `brandworld check [TEXT] [--file PATH] [--headline]`, with the same output
and exit codes as `check_copy.py`, and append one line per check to a log file. The
wrapper's tests in `tests/test_rollout.py` can move across.

## 2. Let the gate tell a prohibition from a claim

**Limitation:** the README says the brand check "cannot tell 'do not say eco-friendly' from
'eco-friendly', so it blocks some harmless drafts". `check_text` matches banned terms
anywhere in any field.

**What we saw:** in the live eval, 6 of 18 ordinary cases were blocked for a "do not say"
list in `brief.mandatories`, and 2 more for "shame" in `brief.tone`. In the rollout this
was the most common office-hours question, and it was behind the 11 "it's broken"
messages in week 5.

**Change:** add a `do_not_say: list[str]` field to `CreativeBrief` in `schemas.py`. Tell
the brief agent to put prohibited terms there and not in mandatories. Add `do_not_say` to
the fields `flatten` skips in `brand_check.py`, the same way it already skips
`citations`. Render it in `brief.md` as "Words we do not use". Add an eval case that
expects this field to pass.

## 3. Record who ran each job

**Limitation:** `write_outputs` in `render.py` writes status, model and thread id into
`trace.md`, and nothing about the person. `run_flow` records `{"by": "cli"}` for an
approval.

**What we saw:** Daniel needs to know who approved a brief that turns up in a retailer
thread. My measurement relies on everyone using `--out outputs/` plus their first name (`outputs/aisha`), and
`count_traces.py` reads the folder name. That is a convention, not a record.

**Change:** add a `--by NAME` option to `run` and `content-engine`, defaulting to the
operating system user name. Write it into the approval decision and into the trace
header as "- Run by:".

## 4. `content-engine` must stop for approval

**Limitation:** `run_content_engine` in `content_engine.py` calls `run_flow` with
`auto_approve=True`, so the brief and matrix are written without a person saying yes.
Every other path stops.

**What we saw:** production uses `content-engine` more than any other command. Grace: "My
team assumed someone had approved it." Exercise C1 teaches people to look for this, which
is a workaround, not a fix.

**Change:** pass the same `approve_fn` as `run`, and keep `--auto-approve` as an explicit
flag for tests and `make examples`.

## 5. Tie a percentage to its claim, not only its number

**Limitation:** rule BR-07 in `knowledge/brand/rules.yaml` checks only that a percentage
is in `allowed: ["80%"]`. "80% cheaper than supermarket brands" passes.

**What we saw:** Will made exactly this mistake in a retailer email draft. Every cohort's
check exercise found it.

**Change:** in `rules.yaml`, change `allowed` to pairs of number and required context
words (`80%` with `plastic`). In `check_text`, block a percentage when the context word is
not in the same sentence. This is still a word rule, with no model.

## 6. Don't release a revision that only deleted words

**Limitation:** offline, `sanitise` in `brand_check.py` deletes banned terms, and
`concepts.revise` and `brief.revise` use it. The README says the result "can read
awkwardly". In practice it produced "refills that cut plastic by", "cleaning that will
your home" and a brief whose trend became "cleaning". All three passed the gate.

**What we saw:** every cohort found this in its block exercise. Rhys and Owen both named
it as the thing to fix.

**Change:** when a revision deletes text from the trend phrase, add a line to the trace,
"trend wording changed by brand check: please rewrite the trend", and set the run's
status to `needs-review` instead of `complete`. Live mode is less affected, but the same
flag is useful there.

## 7. Label every row of the synthetic test

**Limitation:** `test_md` in `render.py` puts "SYNTHETIC - not real research" in the
heading and the caveats. The table rows carry no label.

**What we saw:** the one incident in the rollout was a table row copied into a retail deck
without its heading.

**Change:** add a final column, "Basis", with "synthetic" in every row, and the same word
in the "Recommended (synthetic)" line, which already has it.

## 8. Give the testing agent the proof points

**Limitation:** `testing.run` gives the agent the concepts and the four segment files only.
The README records that, in the second live run, the judge marked grounding down in at
least 4 cases because the synthetic test's caveats said it never saw
`knowledge/brand/world.yaml`. It names this change as "the next fix".

**What we saw:** Aisha: "It scores a concept on whether it sounds like Committed Greens,
without knowing whether the claim is one we can make."

**Change:** include the `proof_points` block of `world.yaml` in the testing prompt. Re-run
`make eval-live` and report the grounded judge score before and after.

## 9. Add a method note for the 80% claim

**Limitation:** `knowledge/brand/world.yaml` gives `refill-plastic` as a claim with no
method. The README records that "Swipe to see how we measured it" was removed from the
templates because it implied a method Fernlow does not have.

**What we saw:** Hannah, in exercise A2: the "Proof, not promises" trend (momentum 5, the
highest of the eight notes) cannot be answered honestly without it. The product team is
writing the method up.

**Change:** when the product team's note is signed off, add a `method` field to the
`refill-plastic` proof point. Then allow a "how we measured it" call to action only when
`method` is present. Add a test, like the existing hook tests, that fails if a call to
action implies a method for a proof point that has none.

## 10. Show which words made a trend's fit score

**Limitation:** `score_note` in `agents/trends.py` sets fit to the share of a note's title
and tag words found in the brand world and category files. The output shows the score
but not the words.

**What we saw:** Owen found neighbourhood swaps at 0.00 "insulting to a decent idea". The
reason is that "community", "local" and "sharing" are not in our brand vocabulary, and
nobody could see that without reading the code.

**Change:** add the matched and unmatched words to each trend's section in `trends.md`.
Do not add words to the knowledge base to raise scores. That would be tuning the ruler.

## Not requested, and why

- **A graphical interface** (Ben). It would help, but it is a different product. Copy
  checking is the main need, and request 1 makes it simpler.
- **Checking layouts against the visual rules** (Ben). The agents treat
  `knowledge/brand/visual-rules.md` as text. Checking images needs a different kind of
  system, and I would rather say so than ask for it.
- **Faster live runs.** Nobody asked.
