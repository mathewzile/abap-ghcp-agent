# ABAP GitHub Copilot Workspace

A reusable Visual Studio Code workspace for agent-assisted SAP ABAP development with:

- Repository-wide Copilot routing in `.github/`
- File-specific ABAP File Format (AFF) instructions
- Project ABAP and Clean ABAP skills in `.claude/skills/`
- `sap-developer-orchestrator`, `modern-abap-solution-architect`, `modern-abap-design-reviewer`, `modern-abap-developer`, `modern-abap-reviewer`, and `abap-form-designer` agents in `.github/agents/`
- Guidance for an ADT-compatible multi-root workspace

Development standards live in skills. Root and file-specific instructions provide discovery, object routing, AFF handling, and validation workflow.

## Prerequisites

Install and configure:

1. [Visual Studio Code](https://code.visualstudio.com/)
2. [GitHub Copilot](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot)
3. [ABAP Development Tools for VS Code](https://marketplace.visualstudio.com/items?itemName=SAPSE.adt-vscode)
4. Access and development authorization for at least one supported SAP system

The SAP extension supports RFC connections for on-premise or private-cloud systems and HTTP connections for SAP BTP ABAP environment or SAP S/4HANA Cloud Public Edition. Available object types and features depend on both the extension and the connected backend release.

## Set Up The Workspace

1. Clone this repository.
2. Create `abap.code-workspace` in the repository root with the base content below.
3. Open `abap.code-workspace` in Visual Studio Code.
4. Run `ABAP: New Destination` from the Command Palette and complete the connection setup.
5. Run `ABAP: Add Destination as Folder to Workspace...` or add the required package.
6. Save the workspace when prompted.

Keep the repository root as the first entry in `abap.code-workspace`. Copilot resolves `.github/` relative to each workspace folder, so the root folder must be the one that contains `.github/`:

```jsonc
{
  "folders": [
    { "name": "ABAP Copilot Workspace", "path": "." }
  ]
}
```

Do not add `.github` itself as a workspace folder. That nests the lookup to `.github/.github/` and silently disables every instruction, skill, and agent.

Every entry after it must be a developer-defined, connected SAP destination, for example:

```jsonc
{
  "name": "<DESTINATION_ID>",
  "uri": "abap:/repotree-v1/<DESTINATION_ID>"
}
```

Workspace files are ignored by Git so every developer can maintain their own SAP destinations and layout. Do not commit credentials, tokens, or connection secrets.

## Using Copilot For ABAP

The workspace discovery path is:

1. `.github/copilot-instructions.md` routes virtual-filesystem, ADT MCP, AFF, and skill discovery.
2. `.github/instructions/` applies object and extension-specific workflow instructions.
3. `.claude/skills/abap-development-guide/` supplies project development standards.
4. `.claude/skills/clean-abap/` supplies general Clean ABAP guidance when it does not conflict with the project guide.

Select the `modern-abap-developer` agent in Copilot Chat for ABAP work. It adds a scope boundary, an ordered context budget so only the needed guidance is loaded, and an activation, test, and ATC validation gate.

Locate ABAP objects through the ABAP Explorer directory or package before asking Copilot to inspect or modify them. The SAP extension exposes repository objects through a virtual filesystem, so ordinary local filesystem search cannot discover every object.

Enable the ADT MCP server in the ABAP Development Tools settings when agentic object creation, activation, testing, or ATC operations are required. Use MCP lifecycle tools for supported objects rather than manually fabricating repository files.

Objects marked as unsupported by ABAP Development Tools for VS Code must be edited with ABAP Development Tools for Eclipse or SAP GUI.

## Delivering A Requirement

Select the `sap-developer-orchestrator` agent in a Copilot chat and paste the requirement, naming the ADT destination and package:

```text
XBB_DEV package ZSD_ORDER: <requirement>
```

It runs the workflow below and asks you when it needs a decision.

1. The architect designs; its open questions come to you.
2. The design reviewer passes or fails the design.
3. You approve the design and choose the transport.
4. The developer builds one work package at a time, and the reviewer checks each one against the design.
5. With several packages, the reviewer checks them all together.
6. You accept the result, report a defect, or change the requirement.

After two failed reviews of the same design or package it asks you what to do. It never releases transports or commits to git, and form layouts stay with `abap-form-designer`.

Each run keeps its requirement, design, reviews, and state in `docs/changes/<date>-<slug>/` (gitignored). To continue in a new chat, select the agent and send `resume docs/changes/<folder>`.

Setup, in VS Code settings:

- `adt.mcpServer.enabled`, and `adt.mcpServer.enableEditFileToolForABAPObjects` so the developer can edit objects.
- `adt.mcpServer.accessRestrictions`: list your destination and every package to be changed.

The agents name no model, so they use the one selected in the chat. Pinning a `model:` that your Copilot plan does not offer makes the agent fail with `400 The requested model is not supported`. If your plan offers stronger models, select one for the run, or add `model:` lines to the architect and reviewer agents.

## Customer Naming Conventions

Customer naming conventions override the workspace defaults. Customer files are gitignored; only `.github/customer/_template/` is committed.

1. Copy `.github/customer/_template/systems.md` to `.github/customer/systems.md` and add one row per ADT destination ID (the segment after `abap:/repotree-v1/`), with its role (DEV/QAS/PRD), a profile name, and its system type and release. Several destinations can share one profile; leave it empty for default naming. The system type and release drive the ROSA, keyword documentation, feature availability, and lint lookups: see `.claude/skills/abap-development-guide/references/target-system.md`.
2. For each profile, copy `naming-objects.md` and/or `naming-variables.md` from the template to `.github/customer/<profile>/` and adapt every row you use. Maintain all object types in use so one package does not mix customer and default styles.

How it works: Copilot maps the target destination to its profile and applies customer rules per object type or variable kind. Anything not maintained falls back to defaults: Clean ABAP (no Hungarian notation) for variables, and `Z` + type prefix (`ZCL_`, `ZIF_`, `ZI_`, ...) for objects. Fallback names are flagged; set `Unlisted types: ask` in a profile to be asked instead. Unmapped destinations use defaults and Copilot says so. Rules and defaults live in `.claude/skills/abap-development-guide/references/naming.md`.

To re-verify the setup end to end, run `/verify-naming-conventions <destination>` in Copilot Chat.

## Reviewing ABAP

Select the `modern-abap-reviewer` agent and pass a destination plus one target:

```text
XBB_DEV transport XBBK900123
XBB_DEV package ZSD_ORDER
XBB_DEV objects CLAS ZCL_SD_ORDER_PRICING, DDLS ZI_SALESORDER
```

The reviewer is read-only: it never edits files, runs commands, or changes, activates, fixes, or transports objects. It always runs ATC (which stores a check result in the system) and ABAP Unit, and checks Clean Core (ATC plus ROSA released-object lookup), naming (customer profile first, defaults otherwise), and runtime robustness (dumps, memory, uncaught exceptions). Given a design file, it also checks the code against it.

The first line of its answer is `REVIEW RESULT: PASS` or `REVIEW RESULT: FAIL (<reasons>)`, followed by a summary and a findings table sorted by severity: Blocker, Major, Minor, then Existing Blocker, Existing Major, Existing Minor, then Info. Blocker and Major findings fail the review. For transports, findings in code the transport did not change are rated "Existing" and never block. The review also fails with `CONNECTION` when the ADT MCP server or the destination is not reachable, and with `ATC` when ATC cannot run; it never falls back to a static-only review.

### ADT MCP server access

The reviewer runs locally in VS Code only. The ADT extension registers the ADT MCP server itself; enable `adt.mcpServer.enabled` in the settings. The agents refer to it by the name `ADT MCP Server`. It exposes every destination configured and logged on in the extension (the workspace folders). To review another system, add it with `ABAP: New Destination`; no change to `.mcp.json` is needed. If the server is disabled or the destination is not logged on, the review fails with `CONNECTION`.

CI support is planned; see [TODO.md](TODO.md).

## Designing Adobe Forms

Select the `abap-form-designer` agent to create or change SAP cloud Adobe Form layouts. It works on a form folder with the data schema (`.xsd`, from the CDS or OData form data provider, never edited), the layout (`.xdp`), and optional sample data (`data/*.xml`):

```text
forms/<FORM_NAME>/<name>.xsd
forms/<FORM_NAME>/<name>.xdp
forms/<FORM_NAME>/data/*.xml
```

It targets Adobe LiveCycle Designer 11.0 for SAP solutions only, avoids scripting where layout and data binding suffice, and recommends a CDS custom entity instead of sorting in the form. Each change is verified by rendering PDFs through the SAP Forms service by Adobe on BTP and checking text and geometry; it fails if it cannot render.

Setup:

1. `pip install requests pymupdf` (Python 3.9+).
2. Create a service key for the SAP Forms service by Adobe in your BTP subaccount and set `ADS_TOKEN_URL`, `ADS_CLIENT_ID`, `ADS_CLIENT_SECRET`, and `ADS_API_URL` in your environment. Never commit them; `.env` and `out/` are git-ignored.
3. For new forms, create `.claude/skills/adobe-forms-designer/templates/skeleton.xdp` in Designer once (see the README in that folder).

Sample data is sent to BTP. Use synthetic data; the agent anonymizes supplied data first. Reopening the result in Designer 11.0 for SAP and uploading it in *Maintain Form Templates* stay manual.

## ABAP File Formats

Repository representations follow [SAP ABAP File Formats](https://github.com/SAP/abap-file-formats). The scoped instructions cover ABAP source, CDS, RAP behavior, DDIC, XSLT, metadata, and related AFF resources supported by this workspace.

## Maintaining Guidance

These skills run only when you invoke them in Copilot Chat or Claude Code:

- `/update-abap-guidance [scope, release, or source]` audits and updates ABAP guidance, AFF coverage, and discovery rules.
- `/update-rosa-skill [commit or tag]` syncs the local ROSA skill with upstream guidance and live MCP tool definitions. Defaults to `main`.
- `/verify-naming-conventions <destination>` tests customer naming and fallback rules without creating ABAP repository objects.

All skills live in [.claude/skills/](.claude/skills/), which GitHub Copilot and Claude Code both read; do not add copies under `.github/skills/`. Run the manual skills in Copilot agent mode. In Claude Code, open the repository root. Claude Code needs its own access to the required MCP tools; the VS Code ADT connection is not automatically shared.
