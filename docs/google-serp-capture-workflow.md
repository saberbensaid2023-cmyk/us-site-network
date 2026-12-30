# Manual Google SERP capture workflow

## Purpose and boundaries

The research agents use Exa-powered browser search. Exa results are useful for discovering pages, but they are not Google's exact US organic rankings. Agents must not label Exa output as a Google SERP observation.

This workflow adds a separate human-observed Google check after blind agent ballots have been locked. It does not scrape Google, automate searches, bypass access controls, or upload screenshots. The capture archive is private local evidence and must stay outside the public Git repository.

## 1. Build a small, deduplicated query worklist

Once genuine agent ballots have been locked and validated, create a manageable manual-review queue:

```bash
python scripts/build_serp_capture_queue.py build/locked-ballots.json \\
  --limit 50 \\
  --max-per-project 5 \\
  --output build/google-serp-pilot-queue.json
```

The builder deduplicates query spelling/case/whitespace and prioritizes queries seen across more distinct agent IDs, then median rankability score and nomination rank. It records the associated agents and project IDs, and caps selected queries per project (five by default) so one popular nomination cannot consume the entire pilot. Adjust the cap only when there is a reason to allocate more SERP review to a project. This is a worklist heuristic, not a vote count, demand estimate, observed rank, or proof of independence. Do not generate a real queue from synthetic example ballots.

## 2. Capture the actual results page

1. Open Google manually in a browser.
2. Set the search context to United States and English (US). Record the exact query.
3. Capture a screenshot or PDF showing the query and the organic result being cited. Keep the ranking page URL separately.
4. Save the capture locally. Do not include personal tabs, account details, email addresses, or unrelated private information.

A screenshot is a record of one observation, not proof of a universal or permanent rank. Personalization, location, device, and time can change results.

## 3. Register the capture locally

Use Python 3.10+; no third-party package or paid service is required.

```bash
python scripts/register_serp_capture.py ./my-google-results.png \
  --capture-root ./.private-serp-evidence \
  --query "exact target query" \
  --position 3 \
  --result-url "https://competitor.example/ranking-page" \
  --observed-on 2026-12-30
```

The command accepts PNG, JPEG, or PDF files up to 25 MiB. It verifies the file signature, copies the capture into `captures/` under the private archive, and prints a SHA-256 manifest plus the SERP fields. It does not upload the file.

Copy the returned `serp_capture` object into the corresponding evidence record. Copy `url`, `accessed_on`, `serp_query`, `serp_position`, `serp_country`, `serp_language`, and `serp_observed_on` into that record as well. Retain the agent/project/claim identity; the operator's Google observation is additional evidence, not a new agent vote. Set `evidence_kind=observed`, `evidence_role=google_serp`, and `collection_method=manual_google_check`. Do not replace the original agent's separate evidence records.

## 4. Review the capture

Build the review queue after updating the locked ballot evidence:

```bash
python scripts/build_evidence_review.py build/locked-ballots-with-serp.json \
  --output build/evidence-review.json
```

The reviewer opens the private capture at the path recorded in `serp_capture.relative_path`, checks that the query, US/en-US context, organic position, and ranking URL match the citation, then records the Google SERP review as `pass`. The reviewer must also approve the exact linked claim and source. Do not mark the check passed merely because a file exists.

## 5. Finalize with file-integrity verification

```bash
python scripts/finalize_evidence_review.py build/evidence-review-reviewed.json \
  --capture-root ./.private-serp-evidence \
  --output build/evidence-approved.json
```

For every Google SERP citation, finalization verifies that the referenced local file exists under the supplied archive root and that its bytes match the recorded SHA-256. Missing files, path traversal, or digest mismatches fail closed. The final vote aggregation then matches the exact evidence metadata and capture hash against the approved review.

## Privacy and reproducibility

- `build/` and `.private-serp-evidence/` are local-only; never commit screenshots or raw browser captures to this public repository.
- Keep a secure backup of the private capture archive if the research must be reproducible later.
- If another reviewer needs to inspect the capture, transfer it through a private channel and verify its SHA-256. Do not make the evidence public just to create a URL.
- The capture archive is not a cloud service. The SHA-256 proves file integrity, not the truth of the ranking claim; a human must inspect the screenshot.
- The workflow does not claim Google API access, continuous rank tracking, or stable rankings.
