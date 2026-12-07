---
name: "Cloud Form Templates"
description: "Use when creating, editing, or reviewing standalone SAP cloud Adobe Form layouts (.xdp) and their CDS or OData form data schemas (.xsd)."
applyTo: "**/*.xdp,**/*.xsd"
---
# Cloud Form Template Instructions

- Standalone cloud form templates (an `.xdp` next to its `.xsd`, not inside an ABAP repository object) follow the `adobe-forms-designer` skill. Use the `abap-form-designer` agent for changes.
- Target Adobe LiveCycle Designer 11.0 for SAP solutions only (generator ends in `_SAP`, XFA template 3.3).
- Never edit the `.xsd`; it is generated from the CDS or OData form data provider. A schema change is a CDS change.
- Keep the XML declaration, encoding, `<?xfa?>` and `<?formServer?>` instructions, `connectionSet`, and `fileDigest` exactly as found. Do not read raw `.xdp` files into context: they hold large base64 images. Use the skill's `check_xdp.py outline`.
- Prefer layout and data binding over scripts. Script only for conditional hiding that data cannot express. Never sort in the form; recommend a CDS custom entity.
- Sample data must be synthetic. Do not send data with personal data to any external service.
- Reopen the changed `.xdp` in Designer 11.0 for SAP and test it in the target system; these steps cannot be automated.
