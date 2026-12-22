---
name: "ABAP File Format Metadata"
description: "Use when inspecting or editing AFF JSON metadata or the .jsonc virtual representation exposed by ABAP Development Tools for VS Code."
applyTo: "**/*.*.json,**/*.*.jsonc"
---
# AFF Metadata Instructions

- Apply these rules only when the file represents an ABAP repository object. Do not treat unrelated JSON configuration as AFF.
- Use the `abap-development-guide` skill first and the `clean-abap` skill second for development guidance associated with the represented object.
- Check the owning type's [AFF file structure and versioned schema](https://github.com/SAP/abap-file-formats/tree/main/file-formats), not just editor diagnostics. ADT 1.2.1 registers a permissive JSON schema, not object-specific validation.
- This route includes MSAG, SRVC, SMBC, CHKE, ENHS, ENHO and DSFD metadata. Follow the [object-specific limits](../../../.claude/skills/abap-development-guide/references/guide-overview.md#repository-files).
- Treat `.jsonc` files as the VS Code extension's virtual representation; do not assume `.jsonc` is an official portable AFF extension.
- Follow the [workspace lifecycle and unsupported-object routes](../../copilot-instructions.md). Leave unsupported-object markers intact.