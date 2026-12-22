# ABAP Guide Overview

The DSAG ABAP Guide provides selected practical recommendations, not exhaustive or universally applicable rules (pp. 17-20).

## Chapter map

Use the topic-specific reference instead of loading the complete guide.

- Clean Core, pp. 32-52: clean-core definition, extension approaches, SAP-code modifications, architecture, and ABAP Cloud.
- Core Data Services, pp. 53-67: VDM, view types, annotations, view entities, access control, associations, extensibility, and analytics.
- Modern ABAP Development, pp. 68-107: architecture, packages, dependencies, object orientation, SOLID, design patterns, testability, Clean ABAP, modern language tools, and RAP.
- Software Testing with ABAP Unit, pp. 108-142: test strategy, fundamentals, test techniques, advanced techniques, tools, responsibilities, and Code-Test-Repeat.
- User Interface and Documentation, pp. 143-156: Fiori, SAPUI5, ABAP Doc, source documentation, and version-control documentation.
- Application Lifecycle Management, pp. 174-196: quality assurance, code review, quality gates, monitoring, version control, Git, deployment, security aspects, and risks.
- Open Source, pp. 197-219: abapGit, external dependencies, namespaces, and lifecycle.
- Integration, pp. 220-225: IDoc, RFC, SOAP, OData, HTTP, events, Clean Core, and borderline technology decisions.
- Security, pp. 226-261: vulnerabilities, secure development, authorization, secure file access, security reviews, automated checks, and ATC.
- Generative AI, pp. 262-271: developer responsibility, decision-making, SAP AI tools, GitHub Copilot, and AI-assisted development.
- Conclusion, p. 272.

## Application

For an implementation task, identify the affected chapter first. Combine the relevant guide reference with `clean-abap` for detailed style rules and with the target SAP framework rules for CDS, RAP, UI, or integration objects.

## Repository files

Checked 2026-12-22 against SAPSE.adt-vscode 1.2.1, [ADT What's New](https://help.sap.com/docs/ABAP_Cloud/d165a95020e94e419319f02c21874ffb/8cb7b1ee76c14816a80187ac7afbda49.html) and [AFF 2972144](https://github.com/SAP/abap-file-formats/blob/2972144db54e8e5e4d68bab63bbd8f8b6755f008/docs/specification.md).

- Preserve the owning object's metadata/source split, subobject, content type and language suffixes. Use UTF-8 without BOM, LF and a final newline for AFF text, with two-space indentation for JSON. Keep generated or binary-compatible resource structures intact.
- AFF can change incompatibly without a version bump. Check the current type definition and the target backend separately. A format in AFF does not establish editor or MCP support.
- [MSAG](https://github.com/SAP/abap-file-formats/tree/main/file-formats/msag) does not yet include message long texts. [ENHS](https://github.com/SAP/abap-file-formats/tree/main/file-formats/enhs) covers BAdIs only. For [ENHO](https://github.com/SAP/abap-file-formats/tree/main/file-formats/enho), the optional ABAP source belongs to source code plug-ins, not BAdI implementations.
