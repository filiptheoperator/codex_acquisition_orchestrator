# Release Checklist

Use this checklist before every meaningful repository release, dataset handoff, or GitHub sync.

## 1. Protect the current state

- create a local archive backup of the repository
- confirm which files belong to the release scope
- make sure no accidental local editor or cache files are included

## 2. Validate the workflow scope

- confirm the active acquisition scope still matches `README.md`
- confirm the current operating rules still match `PROJECT_STATUS.md`
- if ICP logic changed, update `config/icp_profiles/*.yaml`
- if workflow behavior changed, update the relevant `project info/*.md`

## 3. Validate the dataset run

- confirm the correct raw input file is in `data/raw/`
- confirm the correct ICP profile is selected explicitly
- run the intended pipeline flow
- review generated artifacts before release

Core verification command:

```bash
python3 -m unittest tests.test_source_ingest tests.test_icp_filter tests.test_research_notes tests.test_review_prep tests.test_clickup_export tests.test_make_reviewed_sample tests.test_build_full_clickup_export tests.test_run_demo
```

## 4. Verify release outputs

- check `runs/` for the expected run outputs
- verify the review sheet and reviewed CSV are aligned
- verify the final ClickUp export file is the intended one
- confirm any new naming or export behavior is documented

## 5. Prepare repository changes

- review `git status`
- update `.gitignore` if new local-only files appeared
- commit code, docs, config, and workflow updates together only when they belong to the same checkpoint
- keep commit messages short and descriptive

## 6. Sync to GitHub

- push the intended branch to GitHub
- confirm the remote branch is up to date
- keep `main` readable and release-ready

## 7. Close the checkpoint

- record important decisions in the repository, not only in chat
- confirm the next operator can understand the current state from the repo alone
