# Hour 8 — release boundary qualification

Baseline e00a33c; six independent workstreams activated. Implementation and QA independently reproduced the unlisted/stale-file control against the original build. Prior 21 tests passed despite extra output. No actual exposure established.

- H08-01: fail closed on unexpected public or dist paths, missing assets, directory mismatches and symlinks. Exact 20-file generated inventory, including empty .nojekyll. Three new static tests including isolated unexpected and stale paths. Existing Pages workflow runs these checks before upload.
- H08-02: privacy statement distinguishes local interaction and host IP logging. Existing browser coverage includes external request observation, clipboard, theme and search.
- H08-03: public teaching control explicitly not redaction, and download raw pinned artifacts for arithmetic verification. Original OpenRCA full-task evaluation is not equivalent to this component ranking. All measurement counts unchanged.

Public Pages GET returned 404; source qualification does not imply hosting. No private RepoLens implementation, credential or resume information added. No changes to flagship repositories. No new frontend dependencies. Release remains NO-GO.
