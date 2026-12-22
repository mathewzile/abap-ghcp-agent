---
name: update-abap-guidance
description: "Audit and update ABAP Copilot instructions and skills from Clean ABAP, the German ABAP Development Guide, SAP ABAP File Formats, and ABAP Development Tools for VS Code release information."
argument-hint: "Optional scope, release, or source to prioritize"
user-invocable: true
disable-model-invocation: true
---
# Update ABAP Guidance

Audit and update this workspace's ABAP Copilot discovery path and development guidance. Honor any optional scope, release, or source supplied with the skill invocation.

Report unavailable ADT or upstream evidence rather than assuming support.

Skills live only in `.claude/skills/`, which GitHub Copilot and Claude Code both read. Do not recreate copies under `.github/skills/`.

## Sources

Check the current upstream content and version history before editing:

1. SAP Clean ABAP: https://github.com/SAP/styleguides/blob/main/clean-abap/CleanABAP.md
2. ABAP Development Guide: https://github.com/1DSAG/ABAP-Leitfaden
3. SAP ABAP File Formats: https://github.com/SAP/abap-file-formats
4. Installed `SAPSE.adt-vscode` extension manifest and version history.
5. ABAP Development Tools for VS Code What's New: https://help.sap.com/docs/abap-cloud/abap-development-tools-for-visual-studio-code/what-s-new

Prefer authoritative source files, release notes, tags, commits, and the installed extension manifest over summaries or third-party commentary. Record the source version, tag, commit, extension version, or retrieval date used for each accepted update.

The ABAP Development Guide is written in German. Translate only the guidance relevant to this workspace into concise technical English. Preserve normative strength and distinctions such as MUST, SHOULD, recommendation, exception, release condition, and product limitation. When a translation is ambiguous, retain the German term in parentheses and do not strengthen the rule.

## Discovery Architecture

Preserve this separation of concerns:

- [Root Copilot instructions](../../../.github/copilot-instructions.md): discovery and routing only, including the ABAP virtual filesystem, ADT MCP lifecycle operations, AFF source-of-truth, unsupported-object handling, scoped-instruction routing, and skill precedence.
- [File-specific instructions](../../../.github/instructions/): concise `applyTo` routing, owning object, editing and validation steps, and critical safeguards at the point of use. Leave detailed standards in the skills.
- [Project ABAP Development Guide skill](../abap-development-guide/SKILL.md): project-specific development standards translated and curated from the ABAP Development Guide, including precedence and links to focused references.
- [Clean ABAP skill](../clean-abap/SKILL.md): general Clean ABAP standards derived from the canonical SAP guide, with links to focused references.
- [Modern ABAP Developer agent](../../../.github/agents/modern-abap-developer.agent.md): role, scope, progressive discovery, actionable execution steps and validation gate. Link to detailed standards without requiring a lookup for routine steps.

Project-specific guidance takes precedence over Clean ABAP. Keep this as an authority rule; do not rely on instruction loading order.

## Preservation and discovery checks

Keep one authoritative source for each detailed standard, not just one occurrence of its meaning.

- Preserve self-contained review checklists, agent steps in execution order, critical safeguards and short topic reminders that save a lookup. Keep their wording consistent with the authority. A link alone does not replace an actionable check.
- Before deleting, moving or shortening a rule, record its old location, purpose, proposed disposition, surviving location or evidence of obsolescence, and effect on discovery. Check each clause, including triggers, exceptions, mandatory wording and required confirmations. Remove repetition only when it adds no distinct value on that task's path. If uncertain, retain it and flag the overlap.
- Before editing, capture the current working-tree baseline, including uncommitted changes. Compare the same representative tasks before and after: a small source edit, a class behavior change, a review and any affected specialist workflow. Count initial context separately from additional reference reads and text. Use the same unit (tokens if available, otherwise characters); identify estimates, not billing claims.
- Walk each path from its actual entry point. Respect required skills, stop once the task is answerable and do not count every link as an automatic read. Reject consolidation that requires extra reads to recover existing steps. Justify unavoidable growth from new requirements.

## Workflow

1. Inventory the root instructions, every `*.instructions.md`, both ABAP skills, and all skill references. Validate YAML frontmatter, relative links, names, descriptions, and discovery locations.
2. Inspect the installed `SAPSE.adt-vscode` extension version and manifest. Compare its registered languages, filename patterns, object support, AFF behavior, MCP capabilities, and release notes with the current scoped instructions.
3. Check the What's New documentation for additions, removals, renamed object types, changed file representations, lifecycle tools, backend requirements, and compatibility restrictions since the locally captured guidance.
4. Check SAP ABAP File Formats for current filename rules, extensions, object schemas, and compatibility notes. Distinguish official AFF extensions from VS Code virtual representations such as `.jsonc`.
5. Compare Clean ABAP and the ABAP Development Guide with the skill content. Add only meaningful new or changed guidance. Preserve release conditions and documented exceptions.
6. Inventory rules by meaning, source and task. Apply the preservation and discovery checks above to distinguish redundant text from intentional reinforcement.
7. Resolve conflicts by documented precedence. Do not silently merge incompatible rules; preserve the higher-authority rule and note the conflict in the maintenance report.
8. Preserve support for development on every ABAP object/file type currently supported by ABAP Development Tools for VS Code. Add, update, split, or remove scoped instruction files when extension support changes.
9. Do not invent AFF representations, object support, schemas, or release capabilities. Unsupported objects must continue to route to ABAP Development Tools for Eclipse or SAP GUI.
10. Make the smallest focused edits. Validate changed Markdown, YAML frontmatter, relative links, `applyTo` coverage and the rule inventory. Compare the final diff with the baseline and restore any unintentionally lost or weakened guidance.

## Required Invariants

- Detailed ABAP standards belong to the two development skills and their references. Root instructions remain routing-only.
- Every supported ABAP source or AFF representation has an unambiguous discovery route.
- Every scoped instruction references the applicable development skill or skills.
- The project guide's precedence over Clean ABAP remains explicit.
- AFF guidance retains https://github.com/SAP/abap-file-formats as its source of truth.
- Virtual-workspace search begins from the ABAP Explorer directory or package.
- New repository objects and lifecycle operations use the ADT MCP server when supported.
- Preserve user-authored guidance unless the inventory demonstrates redundancy, a higher-authority conflict, obsolescence or an equivalent move.

## Completion Report

Report:

- Sources and versions checked.
- Files changed and why.
- Supported extension/object coverage before and after.
- Removed, moved or weakened rules with their reasons and surviving locations; intentional reminders retained.
- Before/after context size and additional reads per task, assumptions and reasons for increases.
- German guidance translated, including any retained German terms or ambiguity.
- Validation performed and any unresolved source, backend, or extension limitations.

If no update is needed, make no edits. Report only checks actually completed and identify any unverified sources or paths.
