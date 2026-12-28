# Product alternatives

**Which products should a shopper see when their first choice is unavailable?** The system screens the catalogue for compatibility, scores the remaining products and returns a ranked shortlist. A planner can inspect the reason behind every rejection and the contribution of each score component.

[Catalogue](data/input.csv) · [Candidate decisions](examples/results.csv) · [Ranking code](src/analysis.py)

## How the shortlist is built

Original recommendation workflow: hard compatibility rules precede weighted similarity scoring.

![Original analytical workflow](docs/workflow.webp)

The original implementation checks product type, teamwear and amateur-football status, including same-team matching for amateur football and rival-team exclusions. It blends global and type-specific attributes (60/40 where specialist rules exist), uses fuzzy text matching and records per-attribute contributions. The runnable edition demonstrates a smaller attribute set, simplified group matching and text similarity, with illustrative weights; it is not an exact reproduction of every production rule.

### Runnable example decision logic

```mermaid
flowchart TD
    A["Select a source product"] --> B["Remove the source and check existing relationships"]
    B --> C{"New and compatible candidate?"}
    C -->|No| D["Record exclusion"]
    C -->|Yes| E["Compare name, price and launch date"]
    E --> F{"Category-specific rules?"}
    F -->|Yes| G["Blend general and specialist scores"]
    F -->|No| H["Use general score only"]
    G --> I["Rank with a stable tie break"]
    H --> I
    I --> J["Return top candidates and score breakdown"]
```

## Why a near-identical product can lose

The source is **A**, an adult trail and road shoe with a wide fit. The existing catalogue already links B to A. The task is to discover additional options.

| Candidate | General contribution | Specialist contribution | Outcome |
|---|---:|---:|---|
| D · Ridge Lite | 0.4359 | 0.4500 | First. Compatible surface and fit outweigh weaker name and price similarity. |
| E · Ridge Run | 0.5500 | 0 | Second. The name and price match, but the surface and fit differ. |
| B | — | — | Already linked |
| C | — | — | Incompatible club pairing despite matching attributes |
| F | — | — | Junior audience |

Compatibility is checked before scores are calculated. Product F has no eligible peer in this catalogue. Returning an empty shortlist avoids filling a slot with an unsuitable product.

## How to interpret the score

Within each group, weights are divided by their sum. Footwear assigns 45% of the total to specialist features. Bags use general features only. The output columns already include those weights, so the two contributions add to the final score before rounding.

- Names use a case-insensitive sequence comparison. Prices use relative distance from the source price.
- Launch similarity declines linearly to zero at the configured date window.
- Surfaces match if the two sets overlap. Fit requires an exact match.

The score measures similarity, not purchase probability. Surface compatibility is a preference in this illustration. If a mismatch makes a shoe unsuitable, move that check to the eligibility stage. Before rollout, review empty shortlists, availability at display time and shopper outcomes including returns. The sample evaluates all pairs for transparency. Large catalogues should partition candidates before scoring.

## Run locally

Use Python 3.11 or later from the repository root. The standard library is sufficient.

```bash
python -m unittest discover -s tests -v
python -m src.run
```

[run.py](src/run.py) reads the [configuration](config.example.toml) and input CSV, calls [validation.py](src/validation.py) and passes the records to [analysis.py](src/analysis.py). It replaces examples/results.csv. The [tests](tests/test_rules.py) include a comparison with the supplied reference output. Run them on the original settings before experimenting.

This independent portfolio example uses fictional data and illustrative thresholds. All processing is local. No production integrations or credentials are required.
