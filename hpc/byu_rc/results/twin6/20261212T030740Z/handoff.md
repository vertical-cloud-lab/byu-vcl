# What a person has to add before an ORC session can copy data off ORC

The ORC session of 2026-12-12 (issue 557) couldn't copy anything off ORC except into this repo. CLAUDE.md's ORC
subsection (PR #562) has it upload bundles to Box and OneDrive and send encrypted artifacts to the lab's
`zenodo-dataset.yml`, but four things are missing, and each is a change the Claude GitHub App can't make:

1. **`BOX_ORC_UPLOAD_LINK` and `ONEDRIVE_ORC_UPLOAD_LINK` don't reach the session.** They're secrets of the `byu-rc`
   environment, but `claude.yml`'s `claude-orc` job passes neither to its "Run Claude Code" step.
2. **There's no artifact upload step** in the `claude-orc` job, so an encrypted bundle has no way out of the runner.
3. **The session can't read the `ORC_DATA_AGE_RECIPIENT` repo variable** (the variables API answers 403), so it
   can't encrypt to the ORC data key.
4. **This repo has no caller workflow** for `vertical-cloud-lab/.github`'s `zenodo-dataset.yml`.

## 1-3: `claude.yml`, job `claude-orc`

Add an `env:` block to the "Run Claude Code" step:

```yaml
      - name: Run Claude Code
        uses: anthropics/claude-code-action@v1
        env:
          BOX_ORC_UPLOAD_LINK: ${{ secrets.BOX_ORC_UPLOAD_LINK }}
          ONEDRIVE_ORC_UPLOAD_LINK: ${{ secrets.ONEDRIVE_ORC_UPLOAD_LINK }}
          ORC_DATA_AGE_RECIPIENT: ${{ vars.ORC_DATA_AGE_RECIPIENT }}
          CLAUDE_TRANSCRIPT_AGE_RECIPIENT: ${{ vars.CLAUDE_TRANSCRIPT_AGE_RECIPIENT || 'age1kf0wgmqu2h03tmr3v5q48ql4dwafyhf7m7fdamhlns7kdlqv03kq2e69pf' }}
        with:
          ...
```

Then add a step after it that uploads whatever the session left in `$RUNNER_TEMP/orc-artifacts/`. The session puts
only `age`-encrypted files there, and the step refuses anything else, since a public repo's artifacts can be
downloaded by anyone signed in:

```yaml
      - name: Refuse unencrypted ORC artifacts
        if: always()
        run: |
          d="$RUNNER_TEMP/orc-artifacts"
          [ -d "$d" ] || exit 0
          bad="$(find "$d" -type f ! -name '*.age' ! -name 'MANIFEST.csv' | head -5)"
          if [ -n "$bad" ]; then echo "unencrypted files in $d, not uploading: $bad"; rm -rf "$d"; exit 1; fi
      - name: Upload the ORC data (encrypted)
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: orc-data-${{ github.run_id }}
          path: ${{ runner.temp }}/orc-artifacts/
          if-no-files-found: ignore
          retention-days: 30
```

`MANIFEST.csv` holds names, sizes and sha256 values only (no paths on ORC beyond `~/...`), so it can go unencrypted.

## 4: `.github/workflows/orc-data.yml`

The caller template from `zenodo-dataset.yml`'s header, as it stands on `vertical-cloud-lab/.github` `main`
(PRs 13-15):

```yaml
name: Archive ORC data
on:
  workflow_dispatch:
    inputs:
      title: {description: "Campaign record title (keep it stable)", required: true}
      run_id: {description: "Run that uploaded the data artifact", required: true}
      artifact: {description: "Artifact name", required: true}
      mode: {description: "draft, or community after publishing", default: draft}
jobs:
  dataset:
    permissions: {contents: read, actions: read}   # actions: read fetches the artifact
    uses: vertical-cloud-lab/.github/.github/workflows/zenodo-dataset.yml@main
    with:
      title: ${{ inputs.title }}
      run_id: ${{ inputs.run_id }}
      artifact: ${{ inputs.artifact }}
      mode: ${{ inputs.mode }}
      target: ${{ vars.ZENODO_DATASET_TARGET || 'sandbox' }}
      environment: orc-data   # holds ORC_DATA_AGE_IDENTITY; never byu-rc
    secrets: inherit
```

## Box and OneDrive from the runner

`vertical-cloud-lab/.github` has `scripts/onedrive_request_upload.py` for a OneDrive Request-files link.
`zenodo-dataset.yml` says a Box File Request step is planned but not written yet. Until there is a Box uploader,
a session with the links can do OneDrive only, and Box stays with a person.
