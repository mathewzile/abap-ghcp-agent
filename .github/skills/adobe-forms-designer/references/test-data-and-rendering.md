# Test data and rendering

## Scenario matrix

One `data/<scenario>.xml` and one `data/<scenario>.assert.json` per row. Generate from the XSD (or edit a supplied sample) and keep it valid against the XSD (`check_xdp.py check --data`).

| Scenario | Purpose |
|---|---|
| `normal` | Typical values in every field |
| `minimal` | Every optional node absent, empty strings for the rest |
| `long-text` | Maximum `maxLength` text in every free-text field |
| `many-rows` | Enough repeating rows for 3+ pages; header/footer and table header repeat |
| `<flag>-true`, `<flag>-false` | One per branch of each condition a script or optional node depends on |

Scenario data must be valid against the XSD, including empty required nodes; see "Test data must be complete" in `scripting-exceptions.md`. For ordering and pagination use a many-row scenario with the XML in reverse order, and `same_page` assertions to catch a heading stranded from its rows.

Generate the base files with `check_xdp.py sample` (see `classic-sfp-forms.md`), then edit values for flag scenarios. For SFP forms, `sample` fills Graphic, Address, and text nodes and needs `--branch` for the other side of an Alternative; `normal` may instead use a real anonymized XML from the system.

## Assertions

Format is documented at the top of `scripts/inspect_pdf.py`. For hidden content use paired scenarios:

- `contains` the caption and value in the visible scenario.
- `absent` the caption and value in the hidden scenario.
- `shift` for the first element below the hidden block, comparing the hidden render with the visible one (`dy_pt` negative means it moved up).

## Rendering through BTP

Prerequisites: a BTP subaccount with the SAP Forms service by Adobe and a service key. Set, outside the repository (shell profile or a git-ignored `.env`):

```
ADS_TOKEN_URL     the OAuth token endpoint of the service key
ADS_CLIENT_ID
ADS_CLIENT_SECRET
ADS_API_URL       the service's base URL
```

Then `python render_ads.py form.xdp data/*.xml --out out`. Output goes to `out/` (git-ignored): `<scenario>.pdf` and `<scenario>.trace.txt`.

Use `formType=print`. A dynamic-XFA PDF contains only a "Please wait…" page for non-Adobe readers; `inspect_pdf.py` fails on it.

## Privacy

Test data goes to an external service. Use synthetic data only.

- `check_xdp.py check --data` warns about elements that look like personal data (names, user IDs, emails, phone numbers).
- `check_xdp.py anonymize in.xml out.xml` replaces those values with same-length synthetic text; `--all-text` also replaces free text but keeps flags, numbers, dates, and times. Review the result: conditions that depend on a text value need that value kept.
- `render_ads.py` refuses files that look unsanitized unless the user confirmed with `--allow-unsanitized`.
- The scan is a heuristic safeguard; the user remains responsible for what is sent.

## Free tier

The free plan of the SAP Forms service by Adobe stamps a "Free Tier - SAP Forms service by Adobe - Free Tier" watermark on every page. It adds extra lines to the extracted text and causes "overlapping word pair" warnings (about 10 per page) that are not layout defects. Do not assert page text with watermark-free expectations such as exact line counts, and treat those overlap warnings as noise on this plan. The paid plan has no watermark.

## What a PASS does and does not mean

A passing run means the PDFs from ADS meet the assertions. It does not prove Designer opens the file, that the tenant accepts the upload, or that fonts match the production service. Those stay manual.
