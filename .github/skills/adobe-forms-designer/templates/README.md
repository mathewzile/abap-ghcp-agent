# Skeleton template

`skeleton.xdp` is not committed yet. A hand-written XDP is not a safe starting point, because Designer 11.0 for SAP writes processing instructions, library defaults, and a connection set that the cloud *Maintain Form Templates* app expects.

To create it once:

1. In Adobe LiveCycle Designer 11.0 for SAP solutions, create a new blank A4 portrait form with one master page and no data connection.
2. Save it as XDP (not PDF) to this folder as `skeleton.xdp`.
3. Confirm the first lines contain `<?xfa generator="AdobeLiveCycleDesigner_V11…_SAP"?>` and the template namespace `http://www.xfa.org/schema/xfa-template/3.3/`.

For a new form, the agent copies the skeleton, adds a data connection to the form's `.xsd` by asking the user to do it in Designer (the `fileDigest` instruction is Designer-owned), and then builds the layout.
