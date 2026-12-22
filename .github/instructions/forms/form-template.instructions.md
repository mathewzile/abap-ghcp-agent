---
name: "Cloud Form Templates"
description: "Use when creating, editing, or reviewing standalone SAP cloud Adobe Form layouts (.xdp) and their CDS or OData form data schemas (.xsd)."
applyTo: "**/*.xdp,**/*.xsd"
---
# Cloud Form Template Instructions

- For repository-owned `.xdp`, follow [AFF resources](../coding/aff-resources.instructions.md) instead.
- For standalone cloud templates, use the `abap-form-designer` agent and the `adobe-forms-designer` skill's [cloud profile](../../../.claude/skills/adobe-forms-designer/references/designer-for-sap-scope.md#target). Inspect layouts with `check_xdp.py outline`, not raw XML.
- Never edit the generated `.xsd`. Route schema changes to the CDS or OData provider using `abap-development-guide` then `clean-abap`.
- Use synthetic test data only. Never send personal data to external services.
- Follow the skill's [test data and rendering workflow](../../../.claude/skills/adobe-forms-designer/references/test-data-and-rendering.md). Report reopening in Designer and testing in the target system as manual steps.
