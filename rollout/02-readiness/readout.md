# Readiness readout

Synthetic data: the 40 responses in [`responses.csv`](responses.csv) are invented.

For Helen and the four leads, Week 0, Friday. Every one of the 40 people answered. The
survey itself is in [`survey.md`](survey.md).

## Headline

The team is further along with AI than I expected: 17 of 40 use an AI tool at least
weekly. It is much less ready for this tool, which runs from Terminal and makes claims on
Fernlow's behalf. Average confidence that "I could use this tool on a live job without
help" is 2.55 out of 5. Only 8 people answer 4 or 5. Three barriers explain most of the
gap, and each one changes the plan.

## Who is ready

I combined questions 2, 5, 6 and 12 into a readiness score from 1 to 5. Seventeen people
score 4 or 5:

| Sub-team | Ready (4 or 5) |
|---|---|
| Strategy and planning | Priya, Sam, Aisha, Josh, Kwame, Ellie, Ravi, Zara, Freya (9 of 14) |
| Creative | Nadia, Lewis, Chloe (3 of 12) |
| Production | Grace, Liam, Amara, Rosie (4 of 8) |
| Accounts | Lucy (1 of 6) |

The pilot comes from this group: Sam, Aisha, Nadia, Lewis, Liam and Lucy. They cover
every sub-team, and all six use AI tools at least weekly. I left out Priya and Grace,
although both are ready. Leads in the pilot would make it feel like a management exercise,
and I need both of them to front their cohort sessions.

## Who is not ready yet

Seven people score 1 or 2: Owen in strategy; Rhys, Ben, Dev, Jordan and Kieran in
creative; and Will in accounts. They are not a problem to manage. Each one told me
something specific:

- **Rhys** is the only person who never uses AI tools. He wrote: "Three concepts with the
  same names for every trend is a template, not thinking, and I do not want my name on
  it." He has read `examples/` and he is right about the offline output. Every offline run
  produces "Cheaper by the wash", "The bottle you keep" and "A year of refills". That is
  why he gets a proper hearing in session B, not a pilot place.
- **Owen** worries about invented statistics. The 95% case in `eval/cases.yaml` is made
  for him. Exercise A3 shows the gate blocking it.
- **Ben** wrote "I don't use Terminal and I am not sure I want to start". He scored
  Terminal comfort at 1.
- **Will** sends copy to retailers every week and scored 1 on knowing what Fernlow can
  claim.
- **Jordan** wrote "If it writes the first idea, the second idea gets harder to find."
- **Dev and Kieran** gave no comment and score low on Terminal and on confidence.

The other 16 are in between: willing, but not yet sure what they would use it for.

## Barrier 1: the command line

| Sub-team | Terminal comfort, mean (1 to 5) | People at 1 or 2 |
|---|---|---|
| Strategy | 3.29 | 1 of 14 |
| Creative | 1.67 | 11 of 12 |
| Production | 3.00 | 1 of 8 |
| Accounts | 1.67 | 6 of 6 |

Nineteen people, almost all of them in creative and accounts, rate themselves 1 or 2 on
typing a command and reading what comes back. The system has no other interface: `brandworld run`,
`brandworld trends` and `brandworld content-engine` are the product. On top of that, the
CLI has no command that checks a single line of copy. That is the job creatives and
account leads most need it for: 7 of 12 creatives have had copy sent back for a brand rule
several times in six months.

**How this changes the plan:**

- Liam sets up every machine before each session, following
  [`../03-sessions/setup.md`](../03-sessions/setup.md). Nobody does setup during the session.
- A pilot member sits at two of the three tables in each session.
- I added [`../tools/check_copy.py`](../tools/check_copy.py), one command that runs the real
  brand rules on a line of copy. I am asking the product owner for a built-in version.
- Every command on the quick-reference cards can be copied and pasted as it stands.
- Creative and accounts were going to share a session. They now go in different rooms,
  each next to a sub-team that is more comfortable with Terminal.

## Barrier 2: client confidentiality, and not knowing what we can claim

Client confidentiality is the biggest worry for 15 people, including 7 of the 8 in
production and 5 of the 6 in accounts. Daniel wrote: "We hold retailer sales data under
NDA. Where does what I type go?"

The same two sub-teams score lowest on "I know exactly which claims Fernlow can and cannot
make": 2.38 in production and 2.33 in accounts, against 3.36 in strategy.

Daniel's question has a precise answer. In live mode, the text you type into `--trend` is
sent to the model provider along with the knowledge base passages the agents retrieve.
In offline mode nothing leaves the machine. The `content-engine` command groups the
survey panel on the machine and passes only segment shares and formats into the run. The
claims question also has a precise answer: Fernlow has five proof points in
`knowledge/brand/world.yaml`, and the only percentage it may use is 80%.

**How this changes the plan:**

- Before Week 4, Daniel and Grace sign off a short list of what may and may not go into
  live mode. It is now questions 2 and 3 of the [FAQ](../04-resources/faq.md).
- Session C has an exercise on checking a real retailer email (C4).
- The brand check card opens with the five proof points.
- Cohort C goes last, in Week 4, because 5 of the 8 in production need two weeks' notice
  of a half day.

## Barrier 3: authorship, and distrust of the output, in creative

Eight of the 12 creatives name originality and authorship as their biggest worry. Creative
trusts a cited AI draft least of the four sub-teams (2.75), and has the lowest confidence
(2.08). This is not fear of the tool. It is a fair reading of what the tool produces
offline, and it would harden if the session sold generation to them.

**How this changes the plan:**

- Session B is built around review, not generation: what the gate catches, what it
  misses, and what a copywriter adds that the system cannot. Two of its four exercises
  are about where the system falls short.
- Rhys reviews the session B draft in Week 1. In the session he gives his objection in his
  own words and I answer it on the record
  ([`../06-comms/reply-to-rhys.md`](../06-comms/reply-to-rhys.md)).
- I put live output next to offline output every time, so nobody judges the tool by the
  templates alone, and nobody thinks the live version writes finished copy.

## Other things worth knowing

- **Learning preference:**
  - 21 people prefer a hands-on session.
  - 14 prefer pairing with a colleague.
  - 5 prefer a written guide.

  Champions pairing in weeks 5 to 8 is not an extra; for a third of the team it is how
  they learn.
- **Accuracy and invented claims** is the biggest worry for 10 of the 14 in strategy.
  Session A puts source checking into exercise 2, not into a slide.
- **Seven of the 14 strategists** don't know whether their copy has been sent back for
  a brand rule. The brand rules are not something they currently see.
