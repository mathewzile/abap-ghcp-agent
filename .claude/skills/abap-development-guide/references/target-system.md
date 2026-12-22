# Target System

The system type and release of a destination decide which APIs, syntax, and features are valid. Use them for every lookup below, not only ROSA.

## Resolution

1. Identify the ADT destination.
2. Read **System type** and **Release** from its row in `.github/customer/systems.md` (exact path; gitignored).
3. If they are missing, ask the user. If you cannot ask, report the missing value and stop.
4. Record the answer in that row (format: `.github/customer/_template/systems.md`). A read-only agent keeps it for its session only. Never write destination details to tracked files.

| System type | Meaning |
| --- | --- |
| `public_cloud` | S/4HANA Cloud Public Edition |
| `btp` | BTP ABAP Environment |
| `private_cloud` | S/4HANA Cloud Private Edition |
| `on_premise` | On-premise |

**Release** applies to `private_cloud` and `on_premise` only: `latest` or a value from `rosa-mcp` `sap_list_versions`, such as `2023_3` (2023 FPS03).

## ABAP Language Version

Documentation and lint settings follow the language version of the code, not only the system type. `public_cloud` and `btp` are always ABAP for Cloud Development. `private_cloud` and `on_premise` can hold both, so take it from the package, the existing objects, or the requirement, and ask when it changes the answer.

## Lookups

| Question | Source | How to apply the target |
| --- | --- | --- |
| Released APIs, successors, Clean Core level | `rosa-mcp` (`rosa-global` skill) | `system_type` = System type; `version` = Release |
| Keyword syntax and semantics | `abap-docs-mcp` `search` and `fetch` | `abapFlavor`: `cloud` for ABAP for Cloud Development, else `standard`. The offline keyword documentation cannot be filtered by release |
| Is a feature available in this release? | `abap-docs-mcp` `abap_feature_matrix` | Read the column for the release: `2022*` = 7.57, `2023*` = 7.58, `2025*` = 8.16. It has no cloud column and no support package detail |
| SAP Help product documentation | `abap-docs-mcp` `search` with online sources | Pass `product` and `version` only as copied from a returned result |
| Lint | `abap-docs-mcp` `abap_lint` | `version`: `Cloud` or `Standard` by language version |
| Which object types can this system create? | ADT `abap_repository_list_creatable_types`, then `abap_object_get_aff_specification` | Ask the system itself. Never infer object type support from the system type or release |

Check keyword syntax against the release before relying on it: documentation that describes a feature does not show that the target system has it.
