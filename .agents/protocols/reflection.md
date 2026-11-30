# Reflection Protocol

## When Active

When `pipeline.reflection_enabled` is `true` in `openspec/config.yaml`, every sub-agent applies this self-review after its primary phase work and before returning the envelope. When `false` or absent, skip it entirely.

## Protocol

### Step 1: Determine Reflection Depth

Resolve the depth in this order:

1. **Per-change override**: if the change's `plan-spec.yaml` declares `reflection_depth`, use that value.
2. **Config default**: otherwise read `pipeline.reflection_depth` from `openspec/config.yaml`.

The resolved value is `"light"` (Step 2a only) or `"full"` (default — Step 2b + Step 3).

### Step 2a: Lightweight Format Check

- (a) **Format compliance**: output matches the skill's stated output format (section headings, field types, required structure).
- (b) **Section presence**: all required sections present and non-empty.

### Step 2b: Full Checklist

- (a) **Format compliance** (as above).
- (b) **Section completeness**: all required sections present, non-empty, substantively complete (no placeholder content).
- (c) **Path concreteness**: concrete file paths where the skill or role requires them; no `<path>` / `TODO` placeholders.
- (d) **Contradiction detection**: no contradictions with the input artifacts.

### Step 3: Adversarial Self-Critique (Full Checklist only)

1. **Sentinel anticipation**: "What would the Sentinel flag?".
2. **Alternative approaches**: "What did I not consider?" — at least one implicitly rejected alternative or trade-off.
3. **Concrete risk list**: specific, actionable risks, appended to the envelope's `risks` array.

### Step 4: Assign Confidence

- **`"high"`**: no issues found; all criteria passed on first evaluation.
- **`"medium"`**: issues found AND corrected; or reflection disabled and no self-assessment performed (default fallback).
- **`"low"`**: issues that could NOT be fully resolved — `reflection_notes` MUST document what remains unresolved.

### Step 5: Populate Reflection Fields

Set `confidence` (Step 4) and `reflection_notes`: issues found and corrected, unresolved issues, key adversarial observations — or a brief confirmation.

## Revision Instruction

Issues detected in Steps 2a, 2b, or 3 MUST be fixed inline before returning the envelope — never returned as a separate report; note the corrections in `reflection_notes`.
