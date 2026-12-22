---
name: rosa-global
description: "Query the SAP Cloudification Repository through the rosa-mcp server to identify released SAP objects, Clean Core levels (A/B/C/D), release states, successors, and Clean Core compliance. Use when selecting SAP APIs, checking whether an object is released or deprecated, finding replacements (e.g. MARA -> I_PRODUCT), or assessing custom code for Clean Core."
---
# ROSA — Released Objects Search Assistant

Adapted from [ClementRingot/ROSA](https://github.com/ClementRingot/ROSA/blob/39e98c77e1fef925c49dbdc3f397dc9c6908b319/skills/rosa-global/SKILL.md) (main `39e98c7`, last skill change `78fb489`). Use `rosa-mcp`, not the similarly named `abap-docs-mcp` tools. Never call the ROSA REST API directly.

## Target System

Every tool call needs the correct `system_type` and, for `private_cloud` or `on_premise`, `version`. The tool default (`public_cloud`) returns only Level A objects and gives wrong answers for other system types.

1. Identify the ADT destination in use (from the workspace folder or `abap_destination_list`).
2. Read **System type** (`system_type`) and **Release** (`version`) from that destination's row in `.github/customer/systems.md` (exact path; gitignored). Other documentation lookups use the same row: see [Target system](../abap-development-guide/references/target-system.md).
3. If they are not recorded, ask the user before calling any ROSA tool. If you cannot ask, report the missing value and stop.
   - `system_type`: `public_cloud` (S/4HANA Cloud Public Edition), `btp` (BTP ABAP Environment), `private_cloud` (S/4HANA Cloud Private Edition), or `on_premise`.
   - `version` (only for `private_cloud`/`on_premise`): `latest` or a release such as `2023_3` (= 2023 FPS03/SP03). Use `sap_list_versions` to offer valid values.
4. Record the answer in the `System type` and `Release` columns of `.github/customer/systems.md` (format: `.github/customer/_template/systems.md`). A read-only agent reuses the answer in its session only. Never write destination details to tracked files.

## Clean Core Levels

`clean_core_level` is a cumulative maximum:

| Level | Includes | Meaning |
|---|---|---|
| A | Released APIs | ABAP Cloud, upgrade-safe |
| B | + Classic APIs | Upgrade-stable; acceptable for private cloud / on-premise with governance |
| C | + Internal / stable objects | Manageable risk; consult changelog |
| D | + noAPI objects | Not Clean Core; remediate |

Default to A. SAP Cloud ERP Public and SAP BAIP, ABAP Environment have separate datasets. Select only A there, even if a lookup describes unreleased objects. For SAP Cloud ERP Private and SAP ERP, broaden searches only if project policy permits.

## Tools

| Need | Tool | Key parameters |
|---|---|---|
| Find objects by name or business concept | `sap_search_objects` | `query`, `object_type`, `app_component`, `state`, `clean_core_level`, `limit`, `offset` |
| Details of one known object | `sap_get_object_details` | `object_type`, `object_name`, `clean_core_level` |
| Replacement for a deprecated or unreleased object | `sap_find_successor` | Required `object_name` (case-insensitive partial match), optional `object_type` |
| Compliance of a list of objects | `sap_check_clean_core_compliance` | Required `object_names` (comma-separated, optional `TYPE:` prefix), `target_level` (`A` by default, or `B`) |
| Available object types and counts | `sap_list_object_types` | `clean_core_level` |
| Repository statistics | `sap_get_statistics` | `clean_core_level` |
| Available PCE / on-premise versions | `sap_list_versions` | No parameters |

Except for `sap_list_versions`, pass the [target system](#target-system). `version` defaults to `latest` and is ignored for public cloud and BTP.

## Search Strategy

1. **Exact SAP name** (e.g. `MARA`, `CL_GUI_ALV_GRID`, `I_PurchaseOrderItemAPI01`): use `sap_get_object_details` with the correct type, or `sap_search_objects` with the name as `query`.
2. **Business concept** (e.g. "purchase order", "billing document"): use `sap_search_objects` with separate, singular words, 2–3 words maximum. Abbreviations are expanded automatically. Narrow with `object_type` or `app_component` (e.g. `MM-PUR`) instead of adding words.
3. **Successor or replacement**: use `sap_find_successor`. Match the original name and type before recommending a partial match's successors.
4. **List of objects used in custom code**: use `sap_check_clean_core_compliance`.

Search requires `query` (1-200 characters). `app_component` is a case-insensitive prefix. Filters default to all within the level; set `state` to `released` for released APIs. Page from `offset` 0 by `limit` (default 25, range 1-100).

## Interpreting Results

Read the MCP summary or the corresponding fields when provided:

- Check both `cleanCoreLevel` and `state`, not the source file label. Recommend an API for ABAP Cloud only when A and `released`. Flag `deprecated` even if Level A or compliant. `classicAPI` is B, `stable` and `notToBeReleased` are C, and `noAPI` is D.
- Private cloud/on-premise: exact details can return B or D even when A was requested. This does not authorize use. `found: false` means C only if both release and classification files were checked. Otherwise verify type, name and version and check compliance. Never infer a level from empty search results.
- Public cloud/BTP: a missing entry is unavailable for ABAP Cloud in that dataset. BTP lacks S/4HANA application objects. Suggest alternatives without switching targets.
- Report `assessment.message` directly when available. Rank search hits by `relevance` (0-100), not as evidence of release.
- Name all replacements in `successor.objects` and check their release state. If `hasSuccessor` is false, report no known successor; if only a classification is supplied, do not invent a replacement.
- Report `complianceRate` and every `non_compliant` and `not_found` entry with any successor. Preserve `not_found` even when the entry also reports Level C.

## Common Object Types

`DDLS` (CDS view), `CLAS`, `INTF`, `TABL`, `BDEF`, `SRVD`, `SRVB`, `FUNC` (function module or BAPI), `FUGR` (function group), `DTEL`, `DOMA`, `SUSO`. Use `sap_list_object_types` for the target's types and counts. Use the type returned for the actual record.

## Error Handling

- Missing or invalid parameter: correct the input using the tool message and live schema.
- `no_results`: broaden the query or remove optional filters before considering a permitted higher level.
- `unknown_type`: use `availableTypes` when supplied or call `sap_list_object_types`.
- Server error: retry once, then inform the user.
