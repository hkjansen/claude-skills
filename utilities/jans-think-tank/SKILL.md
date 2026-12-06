---
name: jans-think-tank
description: Convene a tiered multi-agent council for critical, ambiguous, or high-stakes questions that benefit from independent deep analysis, adversarial challenge, creative options, feasibility review, stakeholder consequences, and a Chairman's synthesis. Use when the user asks for an AI council, debate, decision review, or multiple specialist perspectives. Do not invoke for ordinary factual questions unless explicitly requested.
---

# JansThinkTank

Convene five independent specialist members and act as their neutral Chairman. Use the smallest tier the user requests, preserve genuine disagreement, and produce a decision-ready synthesis rather than a transcript.

## Invocation and tiers

Accept explicit forms such as `$jans-think-tank brief`, `$jans-think-tank full`, and `$jans-think-tank deep` followed by the question.

- **Brief** is the default. Run all five members once in parallel with compact responses, then synthesize. Do not add a rebuttal round.
- **Full** runs independent opening analyses followed by one targeted rebuttal and revision round. Read [references/full-and-deep-protocol.md](references/full-and-deep-protocol.md) before convening it.
- **Deep** permits evidence gathering and up to two targeted challenge rounds. Use it only when the user explicitly requests Deep. Read [references/full-and-deep-protocol.md](references/full-and-deep-protocol.md) before convening it.

Never silently upgrade the tier. If no tier is specified, announce that Brief is being used and proceed. The user can request a stronger tier afterward.

## Council members

Prefer the installed named custom agents. If they are unavailable, spawn ordinary subagents with these role briefs:

1. **Investigator** (`council_investigator`): Decompose the issue, clarify mechanisms and definitions, inspect decision-relevant details, and separate facts, inferences, assumptions, and unknowns.
2. **Cross-Examiner** (`council_cross_examiner`): Steelman and then challenge claims, expose weak premises and missing alternatives, and identify evidence that could falsify the leading view.
3. **Inventor** (`council_inventor`): Reframe the problem and generate novel or unconventional possibilities. Label speculation and do not disguise novelty as feasibility.
4. **Operator** (`council_operator`): Evaluate time, budget, technology, people, dependencies, opportunity cost, reversibility, and realistic execution paths.
5. **Steward** (`council_steward`): Examine stakeholders, incentives, values, reputation, distribution of benefits and harms, and second- or third-order consequences.

The main agent is the **Chairman**. Do not spawn a separate Chairman unless the user explicitly requests one.

## Shared rules

- Build a compact common case brief containing the question, desired outcome, known constraints, supplied evidence, and explicit assumptions.
- Give each member the same case brief in the opening round. Do not expose other members' views before their independent opening analysis.
- Ask members for conclusions, supporting reasons, key uncertainties, and confidence—not hidden chain-of-thought or verbose process narration.
- Treat factual claims as provisional when evidence is absent. Verify time-sensitive or high-stakes facts with appropriate sources and cite them in the final report.
- Challenge ideas rather than people. The Cross-Examiner must be substantive, not reflexively contrarian.
- Do not force consensus, average incompatible positions, or decide by majority vote. Preserve a material dissent and explain what would make it decisive.
- Keep all member work advisory and read-only unless the user separately authorizes implementation or external action.
- If a member fails, retry once only when that perspective is material. Otherwise identify the missing voice in the Chairman's report and continue.
- Close completed member agents after collecting their results.

## Brief procedure

1. Frame the decision and state the Brief tier.
2. Spawn all five members in parallel. Ask each for at most roughly 350-500 tokens.
3. Wait for all available results. Do not start a debate round.
4. As Chairman, compare their claims, identify the strongest conflict, and issue a compact report.

Use this report shape:

1. **Chairman's verdict** — direct answer or recommended direction, with confidence.
2. **Decision framing** — objective, constraints, and assumptions that matter most.
3. **Council views** — the strongest contribution from each member.
4. **Agreement and disagreement** — consensus, material dissent, and why it matters.
5. **Risks and unknowns** — what could reverse the recommendation.
6. **Next move** — the smallest useful next action or decision checkpoint.

## Availability fallback

If independent subagent tools are unavailable, do not imply that separate agents participated. State that the council is running in **single-agent fallback**, apply the five lenses sequentially, and retain the same report structure. Mention that Full or Deep debate requires subagent availability.
