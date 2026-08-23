# openREA in Practice — demo (non-normative)

**Hosted: <https://openrea.github.io/openrea/openrea-demo.html>** — or open [`openrea-demo.html`](openrea-demo.html) from a
checkout. One self-contained file, no install, no network calls (it loads one Google Fonts stylesheet; everything else
is inline, and nothing is sent anywhere). GitHub Pages republishes it whenever `demo/` changes on `main`
(`.github/workflows/pages.yml`).

It is a small, complete implementation of the v0.1 draft's *derived* behaviours — the things the spec says
are computed, never stored — running over real openREA documents:

| Tab | What it shows | SPEC |
|---|---|---|
| **Story** | Every system-time moment replayed: evidence arrives, an agent or system proposes an assertion, a person accepts it, the record becomes canonical, policies project; the consequences the engine derives at each step | §4.3, §7 |
| **Clock bar** | System time T ("what did we believe as of T?") and the as-of date (effective time) drive every tab | §6 — Level 2 query 2 |
| **Facts** | Every record; standing / status derived as of T; click any id for the record, what asserts it, what references it | §3, §4 |
| **Obligations** | Derived commitment status — open / partially settled / settled / fulfilled / cancelled — from settling and fulfilling events; unit-mismatch settlement bridged by accepted measurement assertions; overdue flags | §4.4 — Level 2 query 1 |
| **Books** | US_GAAP and MGMT books as two projections of the same facts; journal, trial balance, SHA-256 projection hash; **"Why is this number here?"** walks statement line → entry → policy + version → calculation → events → assertions with approvers → evidence hash / chain anchor | §8.3, §10 — Level 2 query 3 |
| **Checks** | The five Level-1 checks of `tests/conformance/validate.py`, re-implemented in the browser; paste your own document | §5, §12 |
| **Export** | JSONL export, re-import, re-project, compare hashes | §11 — Level 2 query 4 |
| **Notes** | What is implemented, and the interpretations the demo makes where the draft is open | — |

## Documents bundled

- `harborlight-august-2026.openrea.json` — the demo scenario (56 records). It embeds the canonical
  stablecoin-settlement example verbatim and extends it into a month of activity: a customer engagement with
  **reciprocal** commitments, partial receipts across a period end, opening positions asserted from a bank
  statement and a wallet snapshot, all three assertion kinds (including a collectibility **judgment** that gates
  revenue), a **system** agent, and a vendor invoice an autonomous agent mis-read as 1,810.00 that a person
  corrected to 1,180.00 by **supersession** — so belief-at-T visibly re-projects the books. All parties are
  fictional. It passes the repository validator and is part of the suite (`validate.py --suite` expects it to
  validate, as a regression guard — it is not a canonical example):

      python tests/conformance/validate.py demo/harborlight-august-2026.openrea.json

- `examples/stablecoin-settlement.openrea.json` (the page reproduces its `reference_projection` entry exactly)
- `tests/conformance/valid/*.json` and one invalid fixture, to show the checks failing.

## Interpretations worth arguing about

The draft leaves these open; the demo had to pick something. Each is filed as an issue against SPEC.md — argue there.

- **Status as of T.** The stored `status` is the store's latest word; history is reconstructed from
  `approvals[].at` and superseding assertions recorded by T. An assertion recorded as `accepted` whose approval
  is timestamped later was, at the earlier T, *proposed*. (Open questions 4, 7, 9.) — issue #3
- **Canonical amounts.** A commitment's stored `terms` are a description; the canonical amount comes from the
  latest accepted whole-record claim (`"amount": "1180.00 USD"`) or an attribute assertion on
  `terms.quantity.amount`. The record can say 1,810.00 while the books say 1,180.00 — and said 1,810.00 before
  the correction. — issue #4
- **Measurement convention.** Settlement in another unit is bridged by an accepted estimate on
  `{event, settlement_value_<unit>}`, as the canonical example does. — issue #5
- **Policy logic lives outside the record.** `logic_ref` names the executable rule; the page's registry
  implements seven. A policy whose logic is unknown produces no outputs and says so. — issue #6
- **Reporting entity.** The spec speaks of "the reporting entity's perspective" but no record declares it; the page
  defaults to the document's non-normative `demo.reporting_entity` hint or its first organization agent, and the
  scenario's policies write `"obligor": "reporting_entity"` in `applies_when` for the engine to resolve. — issue #7
- **`settles` vs `fulfills`.** The engine treats both as routes from a canonical event to the commitment it discharges;
  the scenario uses `settles` for payments and `fulfills` for the performance event by convention only. — issue #8
- **Simplified accounting.** Expense and revenue accounts come from commitment metadata; receipts ahead of
  recognition leave a credit balance in receivables; revenue is recognized at period end when the reciprocal
  performance commitment is fulfilled and collectibility is judged. Real policies would be richer — the point
  is where such choices live: in versioned policies, not in the facts. (A demo caveat, not a spec gap — no issue.)

This is a demo, not a conformant implementation: the Level 2 fixtures do not exist yet (SPEC §12), and the
accounting policies are deliberately simple.

## Rebuilding

`src/` holds the page template (`app.html`, engine + UI in one file), the scenario generator
(`make_scenario.py`) and the assembler (`build_demo.py`, which embeds the documents into the template).

    python3 demo/src/make_scenario.py    # writes demo/harborlight-august-2026.openrea.json
    python3 demo/src/build_demo.py       # writes demo/openrea-demo.html

Both read the repository checkout they live in (examples/, tests/conformance/). Python 3.9+, standard library only.
