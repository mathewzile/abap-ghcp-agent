---
name: "ABAP File Format Resources"
description: "Use when editing AFF text resources, CSN models, or form resources represented by .properties, .csn, or .xdp files."
applyTo: "**/*.*.properties,**/*.csn,**/*.xdp"
---
# AFF Resource Instructions

- Apply these rules only when the file belongs to an ABAP repository object's AFF representation. A standalone cloud form template (`.xdp` with its `.xsd`) follows `.github/instructions/forms/form-template.instructions.md` instead.
- Use the `abap-development-guide` skill first and the `clean-abap` skill second for development guidance associated with the represented object.
- Use the [repository file guidance](../../../.claude/skills/abap-development-guide/references/guide-overview.md#repository-files) for resource naming and format.
- Validate and activate the complete owning repository object after changing a resource file.