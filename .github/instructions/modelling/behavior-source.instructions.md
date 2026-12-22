---
name: "RAP Behavior Source"
description: "Use when creating, editing, or reviewing RAP behavior definitions or behavior extensions represented by .abdl files."
applyTo: "**/*.abdl"
---
# RAP Behavior Source Instructions

- Use the `abap-development-guide` skill first for RAP, architecture, Clean Core, security, and testing guidance; use the `clean-abap` skill second for implementation details.
- Follow the [RAP guidance](../../../.claude/skills/abap-development-guide/references/modern-abap-and-architecture.md#guidance) for business object changes.
- Keep behavior definitions aligned with their CDS entities and behavior implementation classes.
- After changes, activate the affected RAP objects and run relevant ABAP Unit and ATC checks.