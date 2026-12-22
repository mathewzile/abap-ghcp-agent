---
name: "ABAP Dictionary Source"
description: "Use when creating, editing, or reviewing ABAP Dictionary tables or structures represented by .ddic files."
applyTo: "**/*.ddic"
---
# ABAP Dictionary Source Instructions

- Use the `abap-development-guide` skill first for architecture, Clean Core, security, and quality rules; use the `clean-abap` skill second where applicable.
- Consult the [Dictionary guidance](../../../.claude/skills/abap-development-guide/references/modern-abap-and-architecture.md#dictionary) before changing a table or structure.
- After changes, run activation-dependent checks and the narrowest relevant ATC and tests.