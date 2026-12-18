# Form folder layout

Create one folder per form under `forms/` (ignored by Git except this template):

```text
forms/<FORM_NAME>/
  <name>.xsd                 # from the CDS/OData form data provider or the SFP form (context schema); never edited by the agent
  <name>.xdp                 # layout the agent changes; must sit next to the .xsd
  data/
    <scenario>.xml           # synthetic or anonymized sample data only
    <scenario>.assert.json   # PDF expectations, see scripts/inspect_pdf.py
  out/                       # rendered PDFs, PNGs, traces (generated)
  .env                       # optional BTP credentials, see ../../.github/skills/adobe-forms-designer/.env.example
```

Keep real (personal) data outside the repository. Create anonymized copies with
`py .github/skills/adobe-forms-designer/scripts/check_xdp.py anonymize <real.xml> forms/<FORM_NAME>/data/normal.xml`.

To version your own forms, remove the `forms/*` rule from `.gitignore`; `data/`, `out/`, and `.env` remain ignored.
