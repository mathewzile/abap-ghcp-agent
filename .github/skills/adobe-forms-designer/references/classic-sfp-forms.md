# SFP forms (transaction SFP)

Read this when the form is an SFP form object rather than a cloud form template. The agent edits only the layout (`.xdp`). Interface, context, and ABAP calling code stay with the user.

## Recognizing the profile

`check_xdp.py check` reports `profile sfp` when the XSD root element is `data` (or, without an XSD, when the file is not Designer 11 / XFA 3.3). **The Designer version does not identify the profile**: SFP forms are saved by whatever Designer the SAP GUI uses.

| Seen in | Generator | XFA template | Notes |
|---|---|---|---|
| `ZMC01_DEMO_FORM` | `AdobeLiveCycleDesigner_V11.0.9…_SAP` | 3.3 | `defaultPDFRenderFormat acrobat10.0dynamic` |
| `EHHSS_AIF_RAS_MAIN` | `AdobeLiveCycleDesignerES_V9.0.1…_SAP` | 2.8 | static PDF format, `digestForSAP` instructions, many scripts |

Both render through the BTP Forms service.

- Never change the generator or template namespace; `check` fails if either differs from the baseline. Use only features valid for the file's XFA version.
- Refs can be `$.A.B`, or unprefixed and relative to the parent's node.
- A data change means a change to the interface or the form context in SFP: hand it back to the user.
- Deployment is the form's Layout tab, activation, SFP test, and the real print program.

## The XSD mirrors the form context

The XSD exported with the layout describes the **context** tree (not only the interface), so the special nodes can be read from it. `check`, `outline`, and `sample` do this; the user does not define anything.

| Context node | How the XSD declares it | Data XML delivers | `sample` generates |
|---|---|---|---|
| Graphic | `base64Binary` with `xfa:contentType` | base64 BMP (seen), `xfa:contentType`, `xfa:transferEncoding` | bordered grey BMP, 160×60 px |
| Address | string, documented `ADDRESS-NUMBER` | lines separated by CR+LF | three lines (six with `--long`) |
| Text (SAPscript Include Text) | `xsd:any` XHTML | `xfa:contentType="text/html"` with XHTML `div`s | XHTML dummy paragraph (twelve with `--long`) |
| Alternative | `xsd:choice` | exactly one branch element | one branch; pick with `--branch NODE=BRANCH` |
| Folder | plain group | nested elements | nested elements |

Other text node types (text module, dynamic or literal text) and other node types (loops with conditions, currency and quantity fields) have not been seen; check the rendered result before relying on them.

## Test data

Do not write scenario XML by hand:

```
py check_xdp.py sample <xsd> data/true.xml
py check_xdp.py sample <xsd> data/false.xml --branch ALTERNATIVE=FALSE
py check_xdp.py sample <xsd> data/long.xml --long
py check_xdp.py sample <xsd> data/many-rows.xml --rows 40
```

- **One file per Alternative branch.** `check --data` warns about a branch no file covers.
- `--rows` applies to the outermost repeating nodes; nested repeats get at most two rows, and repeats collapse to one row beyond 60 000 elements.
- Values are generic. Edit the file where a script depends on specific values (scores, colors, flags); otherwise charts and conditional parts render empty.
- A real XML is optional. The user gets it from the generated form function module with `getxml = abap_true`. Anonymize it first (`check_xdp.py anonymize`): addresses and user names are replaced, graphics are left intact, and Include Text is replaced only with `--all-text`.
- If the user also has the PDF printed by SAP, compare its words with the render of the anonymized real XML; only the replaced values should differ.

## What the report must say

- Which nodes were simulated (`sample` prints them). Real graphics differ in size and aspect ratio; real texts and addresses differ in line count.
- **Look at the PNG pages.** A fixed-height field with long text spills over its border, and `inspect_pdf.py` does not detect that. Report it, and propose a height that grows (`minH`) in a flowed container.
- Static logos and static rich text inside the `.xdp` may be moved, resized, or deleted, never rewritten.

## Rendering note

Rendering goes through the SAP Forms service by Adobe on BTP, not the ADS behind the SFP system. Fonts can differ. A pass is evidence, not proof (see the manual steps).
