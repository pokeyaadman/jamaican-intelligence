# v1.2 — 2026-12-02
Recovered v1.1 branch at 92b113ff8bf791bd6ffb5c59fe78af997dcbe947; beta checks passed, dedicated v1.1 checks not confirmed. Added v1.2 intake schema, synthetic gate, seven tests and CI. No real records, consent or publication. Existing culture/business CSVs are header-only on base branch. No source retrieval this run; sources below are existing research leads, not newly verified.

## Domain rules
Culture: title, description, attribution, evidence summary and claim type; community review reference required; oral traditions require explicit clearance. Business: name, industry, parish; separate registration and operation evidence and dates; conservative 90-day pilot freshness threshold, not a statutory requirement. Owner authorization required. No contacts or private evidence tokens in preview. All datasets require licence identifier, licence evidence URL and attribution. Synthetic gate does not authenticate evidence or inspect free text for all personal data; real intake remains disabled.

## Backlog
| Priority | Task | Status |
|---|---|---|
| P0 | v1.1 dedicated CI and PR reconciliation | Pending |
| P0 | v1.2 domain schema and tests | Implemented; CI pending |
| P0 | Approve privacy notice, retention, restricted evidence storage | Human decision pending |
| P0 | Real intake security and free-text privacy review | Not deployed |
| P1 | Rights-compatible cultural pilot | Next: evaluate JNHT https://www.jnht.com/ and source-specific terms |
| P1 | Business owner pilot | Pending; COJ https://www.orcjamaica.com/ for registration only |
| P1 | Language review and speech rights | Pending; no new evidence this run |
| P2 | Public release | Blocked until human approval |

Privacy reference: https://oic.gov.jm/ (existing lead). No institutional outreach this run. Next: reconcile CI and stage one cultural source with explicit reuse evidence, or retain as metadata-only if rights uncertain.
