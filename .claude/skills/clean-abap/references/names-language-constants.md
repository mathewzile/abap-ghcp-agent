# Names, Language, and Constants

## Names

Apply these defaults only after [project naming resolution](../../abap-development-guide/references/naming.md).

- Use descriptive, pronounceable names that convey meaning and use solution-domain or business-domain terminology.
- Prefer consistent `snake_case` for local names, interfaces, methods, and variables where project conventions allow it.
- Use nouns or noun phrases for classes and interfaces; use verbs or verb phrases for methods. Boolean methods commonly start with `is_`, `has_`, or `can_`.
- Prefer plural names for collections and use one term consistently for one concept.
- Avoid unnecessary abbreviations, noise words such as `data`, `info`, and `object`, and names that obscure ABAP built-in functions.
- Avoid Hungarian notation and technical prefixes for variables and parameters in new code.
- Use design-pattern names only when the class really implements that pattern.

## Language

- Follow the [project architecture guidance](../../abap-development-guide/references/modern-abap-and-architecture.md#guidance) for procedural entry points.
- Prefer functional and expression-oriented syntax where it improves readability: inline declarations, `NEW`, `VALUE`, `COND`, `SWITCH`, table expressions, and string templates.
- Avoid obsolete language elements when the supported release permits a modern equivalent.
- Check the lowest supported ABAP release before using newer syntax. Clean code rules for names, structure, and comments still apply to older releases.
- Do not optimize based on fear. Measure real bottlenecks, especially database time, before sacrificing clarity.

## Constants and enumerations

- Replace meaningful magic numbers and coded literals with descriptive constants or enumerations.
- Name constants for their meaning, not merely their value or type.
- Prefer ABAP enumerations where the release supports them. Otherwise group related constants and keep unrelated constants separate.
- Do not introduce constants that merely repeat an already self-explanatory literal.

## Newer language features

- Use `FINAL( variable )` for immutable local values where the target release is 7.57 or higher.
