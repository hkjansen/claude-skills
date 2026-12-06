# Full and Deep Council Protocol

Use this protocol only for Full or Deep sessions.

## Round 0: Chairman's case brief

Create a compact neutral brief containing:

- The exact question or decision.
- The user's desired outcome and decision deadline, if known.
- Hard constraints and non-negotiables.
- Evidence or source material already supplied.
- Facts that appear established.
- Assumptions and ambiguities that could materially change the answer.
- The requested tier and response budget.

Ask a clarifying question only when a missing fact would materially change the council's direction and a reasonable assumption would be risky. Otherwise state the assumption and proceed.

## Round 1: Independent opening analyses

Spawn all five named council members in parallel and give each the same case brief. Do not include another member's opinion.

- **Full:** target at most roughly 600-800 tokens per member.
- **Deep:** target at most roughly 1,000-1,400 tokens per member, excluding concise source citations.

Every member returns:

1. Position or most important finding.
2. Supporting reasons or evidence.
3. Weakest assumption in its own analysis.
4. Material risks or unknowns.
5. Confidence from 0-100.
6. What evidence would change its view.

For Deep, assign research lanes to avoid duplicated searching. The Investigator should coordinate factual depth; other members research only evidence specific to their lens.

## Chairman's issue map

After Round 1, create a compact internal issue map—not the final report—with:

- Propositions on which members agree.
- Direct contradictions.
- Hidden differences in goals, assumptions, time horizons, or risk tolerance.
- The strongest argument for and against each leading option.
- Claims that need verification.

Pass compact summaries and targeted objections to members. Do not pass raw transcripts when a short faithful summary is sufficient.

## Round 2: Cross-examination and revision

First ask the Cross-Examiner to identify the strongest flaw in each leading position and any shared blind spot. Then send each other member only the one or two objections most relevant to its analysis.

Ask each member to return:

1. Its response to the strongest objection.
2. Any correction or concession.
3. Its revised position.
4. Revised confidence from 0-100.
5. A clear condition under which its recommendation would fail.

- **Full:** target at most roughly 350-500 tokens per member and stop after this round.
- **Deep:** target at most roughly 500-800 tokens per member. A third round is allowed only when new evidence emerged or one unresolved disagreement could reverse the recommendation.

## Optional Deep Round 3

Run one targeted round, not another general discussion. Select only the members needed to resolve the decisive factual or strategic conflict. Stop after this round even if uncertainty remains; report the uncertainty rather than extending debate indefinitely.

## Chairman's final report

Lead with the outcome. Use only the sections that materially help the decision, but cover these elements:

1. **Executive verdict** — recommendation, confidence, and the most important qualification.
2. **Question and criteria** — what is being optimized and which constraints govern the answer.
3. **Facts, assumptions, and evidence quality** — distinguish verified facts from inference and uncertainty.
4. **Council perspectives** — each member's strongest contribution and revised position.
5. **Core agreements** — conclusions supported across lenses.
6. **Material disagreements** — why members differ and which assumption drives the difference.
7. **Options considered** — include the status quo or doing nothing when relevant.
8. **Feasibility** — time, cost, resources, dependencies, bottlenecks, and reversible tests.
9. **Stakeholder and second-order effects** — who benefits, who bears risk, incentives created, and longer-term consequences.
10. **Recommendation and rationale** — explain why this option dominates under the stated criteria.
11. **Dissenting opinion** — preserve the strongest minority case and specify when it should prevail.
12. **Unknowns and decision triggers** — evidence that could change the recommendation.
13. **Next actions** — concrete, sequenced, and proportionate to uncertainty.

Do not use a vote as the decision rule unless the user explicitly asks for one. If a vote is requested, report it as one signal alongside argument quality and evidence.

## Cost and stopping rules

- Keep the case brief compact and reuse it.
- Prefer summaries over replaying full outputs.
- Do not ask every member to rebut every other member.
- Stop when additional debate is unlikely to change the recommendation, subject to the tier's round cap.
- Never exceed one rebuttal round in Full or two challenge rounds in Deep.
- Report unresolved uncertainty honestly instead of spending indefinitely to manufacture certainty.
