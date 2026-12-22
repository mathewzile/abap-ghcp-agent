# Scripting exceptions

Scripts are the last resort. Each one needs a reason in the report and a scenario that proves both branches.

## Allowed

1. **Conditional hiding that data cannot express.** One line, set on `initialize` or `ready` of the owning subform or field:
   ```
   if ($record.Root.Flag.value === "false") { this.presence = "hidden"; }
   ```
   Use `hidden` in flowed layout so the space is released. The example form hides its `Approver` subform this way. Write the data-driven alternative into the recommendations if one exists.
2. **Standard library objects.** Page X of Y (`xfa.layout.page`, `pageCount`) is the standard Designer object and is accepted as is.

Scripts use JavaScript or FormCalc; only constructs that run on the server (ADS) are allowed. No `app.*`, `event.target`, `xfa.host.*` dialogs.

## Not done by default: sorting

CDS results cannot be ordered in the form declaratively, and form-side sorting is fragile:

- The example form sorts sections with `instanceManager` moves (in `ChecklistResults`, `ready`) and questions by rewriting data in the `Form` `initialize` event. Both depend on instance counts and on the order scripts run; they can break pagination or silently fail on empty data.
- **Recommendation to give the user:** replace the CDS view used for the form data with a **CDS custom entity** whose query implementation class reads the data, sorts it in ABAP, and returns it in order. The form then needs no sort script.

The agent writes or changes a sort script only after the user explicitly confirms, and then states these risks again in the report.

## Candidates to report, not to change

- Empty event stubs Designer left behind.
- Scripts replaceable by a data change (for example blanking `0000-00-00` dates).

## Server run behavior

Confirmed by rendering the example form through the SAP Forms service by Adobe (`formType=print`):

- Scripts without `runAt` run in the ADS render. The `ready` hide script on `Approver` hides and shows the block correctly, and the page counter scripts work.
- The two sort scripts (`instanceManager` moves on `ready`, data rewrite on `initialize`) sort sections and questions correctly, including across pages, when the data is complete.
- **Sort scripts fail silently on incomplete data.** The question sort reads `EvidenceFilename` for every question without a guard. With that node missing, the script stopped and the questions printed in data order, with no error in the response. This supports the CDS custom entity recommendation.
- Script errors did not appear in the render trace (it came back empty on success). A silently failing script is only caught by asserting the printed result.

## Test data must be complete

Scripts assume every node the XSD requires (`minOccurs` of 1) is present, as the real service delivers it, even when empty. Sample data missing such nodes can disable a script and make a correct form look broken. `check_xdp.py check --data` warns about missing required nodes; fix the data, not the form.
