---
name: adobe-forms-designer
description: Create or change SAP Adobe Form layouts (.xdp) against a CDS or OData form data schema (.xsd) for Adobe LiveCycle Designer 11.0 for SAP solutions, or against an SFP form's context schema, minimizing scripting, and verify them by rendering PDFs through the SAP Forms service by Adobe on BTP. Use for form layout changes, conditional hiding, repeating tables, page overflow, and form test data.
---

# Adobe Forms Designer (cloud forms and SFP forms)

Rules and tooling for the `abap-form-designer` agent. Two profiles, detected by `check_xdp.py check`:

- **cloud:** Adobe LiveCycle Designer 11.0 for SAP solutions (XFA template 3.3).
- **sfp:** an SFP form (XSD root `data`), saved by any `_SAP` Designer (seen: ES 9 with XFA 2.8, and 11.0 with XFA 3.3). Version and generator stay as found.

Neither is Adobe's own Designer, AEM Forms, or Acrobat.

When not already running as the `abap-form-designer` agent, follow the [form designer role](../../../.github/agents/abap-form-designer.agent.md). Use synthetic data only and report any missing rendering prerequisites.

## Workflow

1. Identify the form folder: `*.xsd`, `*.xdp`, optional `data/*.xml`.
1b. SFP form (`profile sfp`)? Read `references/classic-sfp-forms.md` now; it covers the context nodes (Graphic, Address, Include Text, Alternative) and data generation.
2. Understand the layout with `scripts/check_xdp.py outline <xdp> --xsd <xsd>` (never read the raw `.xdp`; it embeds large base64 images). Read scripts with `check_xdp.py scripts <xdp> [--name <owner>]`.
3. Choose the solution in this order: layout and binding, then a data source change request, then a script. See `references/no-script-patterns.md` and `references/scripting-exceptions.md`.
4. Edit the `.xdp` with narrow exact replacements. Preserve every processing instruction and the `connectionSet`.
5. `check_xdp.py check <xdp> --xsd <xsd> --baseline <original.xdp> --data data/*.xml`.
6. `check_xdp.py anonymize` any supplied data, or generate it with `check_xdp.py sample <xsd> data/<scenario>.xml`, then `render_ads.py <xdp> data/*.xml --out out`.
7. `inspect_pdf.py out/<scenario>.pdf --assert data/<scenario>.assert.json --png-dir out`.
8. Report. Always list the manual steps: reopen in Designer 11.0 for SAP, upload in *Maintain Form Templates*, print once.

## Context budget

Read only what the task needs, in this order:

1. `references/designer-for-sap-scope.md` — before using any feature or external documentation.
2. `references/no-script-patterns.md` — any layout or binding change.
3. `references/scripting-exceptions.md` — only when a script is being considered or reviewed.
4. `references/xdp-anatomy.md` — when editing XML directly.
4b. `references/classic-sfp-forms.md` — any SFP form, before step 3.
5. `references/test-data-and-rendering.md` — when building scenarios, rendering, or asserting.

## Tooling

Python 3.9+. `check_xdp.py` uses only the standard library. `render_ads.py` needs `requests`; `inspect_pdf.py` needs `pymupdf` (`pip install requests pymupdf`). Run them as `python <path>`; do not use `python -I`.

| Script | Purpose |
|---|---|
| `scripts/check_xdp.py` | `outline`, `scripts`, `check`, `anonymize`, `sample` |
| `scripts/render_ads.py` | Render one PDF per data file through BTP (needs `ADS_*` environment variables) |
| `scripts/inspect_pdf.py` | Text and geometry assertions, PNG pages |

`templates/skeleton.xdp` is the starting point for a new form. It must be created in Designer 11.0 for SAP; see `templates/README.md`. Without it, a request for a new form is `FAIL INPUT`.
