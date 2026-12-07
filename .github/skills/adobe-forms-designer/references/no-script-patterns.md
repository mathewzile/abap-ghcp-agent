# Patterns without scripting

Use these before a script. Items marked "to confirm" must be proven by a render in the pilot before the agent treats them as reliable.

| Need | Pattern |
|---|---|
| Show a block only when data exists | Bind the subform to the optional XSD node (`match=dataRef`) and set `occur min=0`. The subform is instantiated only if the node is in the XML. |
| Repeating rows | Table `row` subform bound to the repeating node with `[*]`, `occur max=-1`. |
| Header and footer on every page | Page-area subforms, or `overflow leader`/`trailer`. |
| Repeat a table header on each page | Header row as an overflow leader of the table. |
| Keep a heading with its content | `<keep next="contentArea"/>` on the heading row (verified in the ADS render on the example form). A table that carries `keep intact="contentArea"` moves to the next page as one block; without `keep next` on the heading above it, the heading is left alone at the page bottom. Place the element where Designer does: after the subform's children, before the closing tag. |
| Page breaks | `breakBefore` on the subform. |
| Fixed text, label variants | Static `draw` text. Locale-dependent text via the form's text resources, not data scripts. |
| Number, date, currency format | `<format><picture>` clauses on the field, for example `date{DD.MM.YYYY}`, `num{z,zzz,zz9.99}`. Check the locale in the render. |
| Empty or zero dates (`0000-00-00T00:00:00`) | Prefer null from the data source. A picture clause that shows nothing for the value is possible but **to confirm**. |
| Long text | Multi-line text field with `h` unset so it expands, in a flowed parent. |
| Conditional content by a data flag | Ask for a data source change: deliver the optional node only when the condition holds, or deliver two nodes. This avoids a script. |

## Page numbers

Page X of Y objects in the Designer library are field elements with a `layout:ready` script (`xfa.layout.page(this)` and `xfa.layout.pageCount()`); the example form uses them. The agent treats them as accepted standard library scripts, not as something to remove. A scriptless alternative is **to confirm** and must not be promised.

## Choosing hide semantics

- Content that should leave no gap: `presence=hidden` in a flowed (`tb`, `table`, `row`) parent. Nothing moves in `position` layout.
- Content that keeps its space: `invisible`.
