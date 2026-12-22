# Designer for SAP: scope and sources

## Target

- Adobe LiveCycle Designer **11.0 for SAP solutions**. Fingerprint in the file: `<?xfa generator="AdobeLiveCycleDesigner_V11.0.<n>…_SAP" APIVersion="3.6…"?>`.
- Template namespace `http://www.xfa.org/schema/xfa-template/3.3/`; connection set namespace `http://www.xfa.org/schema/xfa-connection-set/2.8/`.
- Output: print PDF rendered by Adobe Document Services (ADS). In the cloud this is the SAP Forms service by Adobe on BTP, which S/4HANA Cloud uses for form templates maintained in the *Maintain Form Templates* app.
- Data source: an XSD generated from a CDS-based or Gateway OData form data provider. The agent never edits it.
- For standalone cloud templates, preserve the XML declaration, encoding, `<?xfa?>` and `<?formServer?>` instructions, `connectionSet` and `fileDigest` exactly as found. Add scripts only for conditional hiding that binding cannot express. Do not sort in the form; request ordered data from a CDS custom entity. The general [sorting exception](scripting-exceptions.md#not-done-by-default-sorting) does not apply to this profile.

## SFP forms

A second profile exists for the layout of SFP forms (see `classic-sfp-forms.md`). The Designer version is whatever the file declares (seen: ES 9 with template namespace 2.8, and 11.0 with 3.3). Use the XFA specification version that matches the namespace, never features above it. The rest of this note describes the cloud profile.

## Source order

1. This skill and any form template in the user's `forms/` folder.
2. SAP Help Portal: SAP Forms service by Adobe, and Adobe Forms in SAP S/4HANA Cloud (form templates, Maintain Form Templates, form data providers).
3. Adobe LiveCycle Designer ES4 help and the XFA 3.3 specification, for XFA behavior shared with Designer 11.0.
4. SAP Notes and SAP Community posts: hints only. Confirm each by a render before relying on it.

Reject: AEM Forms Designer and Adobe Experience Manager Forms documentation, Acrobat DC JavaScript API (`app.*`, `event.target`, `this.getField`), and XFA 3.4+ or XFA 4.0 features. Many online answers assume Adobe's own Designer or Acrobat; they do not apply.

## Out of scope features

Interactive forms (submit, execute, signatures, web service calls), form fragments from other systems, PCL/ZPL/PostScript output, dynamic forms for on-screen use, script objects that call back to the backend. The agent reports these as out of scope and does not emulate them.

## Verification status

What this skill states as fact was either seen in the reference form used to build it or is standard XFA 3.3. The reference form ("the example form" in these notes) is a customer HSE inspection checklist created with Designer 11.0.9 for SAP; it is not part of this repository. Anything not yet confirmed by a render in a real tenant is marked "to confirm". Do not present a "to confirm" item as proven.
