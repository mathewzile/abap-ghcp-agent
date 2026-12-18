# XDP anatomy (Designer 11.0 for SAP)

Seen in the reference form described in `designer-for-sap-scope.md` (not part of this repository).

## Top level

```
<?xml …?> <?xfa generator="…_SAP" APIVersion="…"?>
<xdp:xdp>
  <template>         layout, bindings, scripts
  <config>
  <connectionSet>    <xsdConnection> → relative <uri>.\<name>.xsd</uri>, <rootElement>, fileDigest PI
  <datasets>
  <localeSet>
  <xmpmeta>
```

Keep all of it. Inside `<template>` the first lines are `<?formServer …?>` instructions (for example `defaultPDFRenderFormat acrobat10.0dynamic`, `allowRenderCaching 0`, `formModel both`). Keep them as they are.

`<?templateDesigner expand/rowpattern/floatingFieldPlaceholder …?>` instructions hold Designer UI state. They may change with edits; do not hand-craft them.

## SFP variant (older Designer)

Same structure, with `template` namespace `…/xfa-template/2.8/`, an empty `<uri/>` in the `xsdConnection`, `<?digestForSAP digest=…?>` instructions after `<?templateDesigner …?>`, and a root subform named after the XSD root (`data`). Refs may be unprefixed (`bind ref="INTERFACE_STRUCTURE.META_DATA"`). Embedded static logos are `<image contentType="image/jpg">` base64; static rich text is `<exData contentType="text/html">`. Never print or edit either.

## Layout

- `pageSet` → `pageArea` (master page) → `contentArea`, plus header/footer subforms placed on the page area.
- `subform layout=`: `tb` (top to bottom flow), `lr-tb` (flow left to right, wrapping), `table`, `row`, `position` (absolute). Prefer flow and `table`/`row` so content moves when other content grows or is hidden.
- Repeats: `<occur min= max=>` on a subform. `max="-1"` is unlimited. A subform bound to a repeating data node needs `max` greater than 1 or -1.
- Overflow: `<overflow leader= trailer=>` for headers and footers that repeat across pages; `<breakBefore>`/`<break>` for page breaks; `<keep>` for keep together and keep with next.
- Visibility: `presence` is `visible`, `hidden` (removed from layout, no space), `invisible` (space kept), or `inactive`.

## Binding

- `<bind match="dataRef" ref="$.A.B[*]"/>` binds explicitly. The context of a bound subform becomes the base for relative `$.` refs of its children. Subforms with `match="none"` do not change the context.
- Bound to a repeating node: `[*]` and an `occur` with max above 1.
- No explicit `ref`: Designer matches by name; `check_xdp.py check` only verifies explicit refs.
- In scripts, `$record` is the record root (the XSD root element, e.g. `Form`).

## Embedded content

Images are base64 in `<image>` elements and are the main reason files are large (the example is 541 KB). Linked images (`href="http…"`) are not allowed. Never print or edit image data.

## Scripts

`<event activity="ready|initialize|…" ref="$form|$layout|…"><script contentType="application/x-javascript">…</script></event>`. Designer leaves empty event stubs; they are harmless.
