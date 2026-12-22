---
name: "ABAP Source"
description: "Use when creating, editing, reviewing, or testing ABAP repository source (.abap), including classes, interfaces, programs, includes, type groups, function groups and function modules."
applyTo: "**/*.abap"
---
# ABAP Source Instructions

- Use the `abap-development-guide` skill first for project rules, then the `clean-abap` skill for detailed style and ABAP Unit guidance.
- Default to cloud-compliant syntax and released APIs within backend constraints. Preserve package boundaries, existing naming prefixes and public contracts. Never edit SAP standard or generated source directly.
- Cover changed business logic with focused ABAP Unit tests in `testclasses` when available. For class behavior, work [test-first](../../../.claude/skills/abap-development-guide/references/testing-alm-and-quality.md#abap-unit).
- After source changes, run the narrowest available syntax check, relevant ABAP Unit tests, and ATC checks.