# Rollout pack: brand-world-agents for the Fernlow brand and content team

> **This scenario is fictional.** Fernlow, its 40-person team, every person named here and
> every number about them are invented. The system they are learning is the real one in
> this repo.

This folder is my working pack for rolling out brand-world-agents to one team. It covers
the trends, concept, synthetic testing and brief agents, the brand check, the knowledge
base and the skills library. I am the adoption lead. Helen, Head of Brand, is the sponsor.
The plan runs for eight weeks:

1. A pilot with six people.
2. Three half-day hands-on sessions, one for each audience.
3. Four weeks of embedding with champions and follow-up.

The team is Fernlow's in-house brand and content team. Its account leads look after the
brand's internal clients and two retail partners. The internal clients are the
washing-up, surface spray and laundry product teams. That is where the "client material"
in this pack comes from: retailer sales data, unreleased campaign plans and anything with
personal data in it.

## The team

| Sub-team | Lead | People |
|---|---|---|
| Strategy and planning (14) | Priya | Sam, Aisha, Josh, Hannah, Kwame, Ellie, Ravi, Megan, Callum, Zara, Owen, Freya, Imran |
| Creative, copy and design (12) | Tom | Rhys, Nadia, Lewis, Chloe, Ben, Maya, Dev, Isla, Jordan, Sofia, Kieran |
| Production and project management (8) | Grace | Liam, Amara, Ethan, Rosie, Femi, Holly, Adam |
| Client and account (6) | Daniel | Lucy, Tariq, Emma, Will, Jess |

The pilot group is Sam, Aisha, Nadia, Lewis, Liam and Lucy. The champions are Sam, Aisha,
Nadia, Liam, Lucy and Chloe. Rhys, a senior copywriter, is the sceptic, and his objection
gets a proper hearing in the creative session.

## What is in the pack

| Folder | What it holds |
|---|---|
| [`SPEC.md`](SPEC.md) | What I agreed to build before building it |
| [`01-adoption-plan.md`](01-adoption-plan.md) | The 8-week plan: pilot, cohorts and why, measures with targets, risks, the Friday report |
| [`02-readiness/`](02-readiness/) | The 12-question survey, 40 responses, my two-page readout |
| [`03-sessions/`](03-sessions/) | Machine setup and three facilitator packs: strategy, creative, production and accounts |
| [`04-resources/`](04-resources/) | One-page cards for the four agents and the brand check, the first-brief guide, the FAQ |
| [`05-champions/`](05-champions/) | The six champions, their monthly rhythm, the feedback form, the pilot story |
| [`06-comms/`](06-comms/) | Launch email from Helen, note to the leads, reply to Rhys, week-4 update |
| [`07-measurement/`](07-measurement/) | Dataset, generator, trace counter, dashboard builder, week-8 readout |
| [`08-feedback/`](08-feedback/) | Eight interviews, the themes, the changes I am asking for |
| [`tools/check_copy.py`](tools/check_copy.py) | Checks one line of copy against the real brand rules |

## Commands used in this pack

Everything runs from the repo root after `make install`, inside the `.venv`.

```bash
export BRANDWORLD_MODEL=stub                      # offline: training uses this
brandworld trends                                  # rank the trend notes
brandworld run --trend "Calm" --out outputs/aisha    # full flow, stops for your approval
brandworld content-engine --out outputs/liam        # survey panel to content matrix
python rollout/tools/check_copy.py "Lasts for years."   # brand rules on one line of copy
python rollout/07-measurement/count_traces.py outputs  # weekly use from trace.md files
python rollout/07-measurement/build_dashboard.py --out site/index.html
```

The dashboard is rebuilt on every push to `main` and published with GitHub Pages by
[`.github/workflows/pages.yml`](../.github/workflows/pages.yml). Tests for the pack live in
[`tests/test_rollout.py`](../tests/test_rollout.py). They check the data, the dashboard, the
counter and the copy checker. They also check that every command quoted here parses, and
that every page in this folder passes the same brand check it teaches.
