# Preparing a research job batch

The generate_job_batch.py script converts a campaign manifest into deterministic JSON Lines job records.

It is deliberately offline: it does not dispatch jobs, call a model/provider, create queue records, or produce ballots. Generated rows are planned jobs, not evidence that agents ran. Provider/model, usage, cost and ballot fields remain null until a separately approved execution system records verified results.

Before execution, validate the manifest against schemas/campaign-manifest.schema.json, freeze the task and ballot schema versions, and require explicit approval for any paid provider. The max_concurrency and max_cost_usd fields are campaign controls for a future dispatcher; this generator does not enforce runtime spending or concurrency because it does not execute work.
