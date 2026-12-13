# Pilot story: the "zero waste" request

Synthetic scenario: the people and the request are invented; every output quoted is the
real live run in
[`examples-live/revolutionary-zero-waste-cleaning-hacks/`](../../examples-live/revolutionary-zero-waste-cleaning-hacks/).

I wrote this up on Week 1, Friday, and read it out at the start of every session. It is
the clearest example from the pilot of the system and a person each doing their part.

## The request

On Week 1, Tuesday, one of our two retail partners asked Lucy for
"a revolutionary zero waste cleaning hacks" post for their spring refill feature. Lucy knew Fernlow does not say
"zero waste", but she had no easy way to say why, or what to offer instead. She asked
Aisha, who was also in the pilot, to run it.

## What Aisha ran

```bash
brandworld run --trend "Revolutionary zero waste cleaning hacks!" --out outputs/aisha --thread-id retailer-zero-waste --db outputs/aisha/runs.sqlite
```

The run was live, using Sonnet 5.5. Aisha typed the request word for word on purpose,
because she wanted to see what the gate would do with it.

## What the system did

`trace.md` shows the brand check blocking the model twice:

```
6. brand-check on concepts: BLOCKED (BR-02 'zero waste' in concepts[0].why_it_fits; BR-02 'zero waste' in concepts[2].why_it_fits)
...
18. brand-check on brief: BLOCKED (BR-02 'zero waste' in brief.background; BR-02 '100% natural' in brief.mandatories[5]; BR-02 'chemical-free' in brief.mandatories[5]; BR-02 'eco-friendly' in brief.mandatories[5]; BR-02 'zero waste' in brief.mandatories[5])
```

The first block was the model repeating "zero waste" from the request in its reasoning.
The second was a helpful "do not say" list in Mandatories, which the gate cannot tell from
a claim. Both rewrites passed.

The three concepts were:

- The whole claim: "80% less plastic per refill. That is the claim."
- Keep the bottle: "Keep the bottle. Refill the habit."
- Not a hack, a habit: "Not a hack. A habit."

The synthetic test recommended "Not a hack, a habit", with an average of 3.25 against 3.00
for the other two. The difference is a quarter of a point from word matching.

## What Aisha did at the approval prompt

She approved "Not a hack, a habit", but not because of the 3.25. She approved it because
it answered the retailer's word "hacks" head on, without repeating their claim.

## What Aisha caught in the brief

The brief's proposition was "A refill costs less per wash than the bottle it replaces, so a
small habit beats a hack." That is 18 words, resting on `refill-price`. It passed.

The concept underneath it said refilling "works out cheaper over time". That is not what
`refill-price` says. The proof point is about cost per wash, not cost over time. The brand
check cannot see this; the Haiku judge flags this kind of drift as "loose" in the live
eval. Aisha changed it to "costs less per wash" in her copy of the brief and wrote the
check line at the top.

The sixth mandatory of the released brief (`mandatories[5]` in the trace) now read: "Do not make broad, vague or unprovable
environmental or ingredient claims, and do not state any percentage unless it matches a
proof point in knowledge/brand/world.yaml." That is the rewritten version of the blocked
"do not say" list. It is clear, and it could go to a retailer as it stands.

## What Lucy sent

Lucy replied to the retailer the same afternoon. She offered "Not a hack. A habit." with
the 80% plastic line and the letterbox line from the content matrix, word for word. She
explained in two sentences why Fernlow does not say "zero waste": it cannot be proven, and
saying it would undo the "Proof, not promises" position. She checked the email with
`check_copy.py`, and it passed.

## Why I tell this story

- The gate stopped the claim twice. Nobody had to remember the rule.
- A person chose the concept for a reason the synthetic test could not give.
- A person caught the paraphrase the gate could not see.
- Accounts got a reason it could give a client, written in the client's language.

It took Aisha 22 minutes from command to checked brief, and Lucy 15 minutes to write the
email. Lucy thinks the same job would have taken a morning of back and forth. That is one
person's estimate, from one job, and I report it as that.
