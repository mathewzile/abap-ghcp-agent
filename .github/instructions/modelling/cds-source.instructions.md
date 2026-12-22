---
name: "ABAP CDS Source"
description: "Use when creating, editing, or reviewing ABAP CDS source (.acds), including data definitions, metadata and entity extensions, types, aspects, access controls, entity buffers, scalar function definitions and service definitions."
applyTo: "**/*.acds"
---
# ABAP CDS Source Instructions

- Use the `abap-development-guide` skill first, especially its Clean Core, CDS, integration, and security guidance; use the `clean-abap` skill second where applicable.
- Follow the [CDS guidance](../../../.claude/skills/abap-development-guide/references/clean-core-cds-integration.md#cds). For DSFD, check both the scalar function source and its metadata.
- After changes, run the narrowest available syntax and activation checks, relevant tests, and ATC checks.