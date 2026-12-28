# trajectory-container-tools (TCT)

## Description

A library for managing trajectory related data. It provides trajectory dataclasses of various
types, factory functions, a rosbag extractor, a pandas dataframe extractor and various utilities.

## Layout

- `.dockerized_norlab/` contains DNA configuration files.
- `notebooks/` contains Jupyter notebook for interactive examples.
- `src/` contains repository source code.
- `tests/` contains tests files.
- `artifact/` contains runtime produced data such as experimental log, plot and trained model.
- `data/` contains input data such as _test data_, _demo data_ or _experimental data_.
- `.junie/plans/` contains the plans and `.junie/ai_artifact/reports/` the reports. Older
  references to `.junie/active_plans/`, `.junie/ai_artifact/plans/` or
  `.junie/ai_ignored/archive_plans/` now mean `.junie/plans/`; the file names did not change.

## Terminology

- **TCT**: _Trajectory Container Tools_, i.e. the current repository.
- **DNA**: Dockerized-NorLab project application.
- **MG**: _Math Gymnasium_.
- **RLRC**: _RedLeader-research-codebase_.
- **R2S2R**: Real to sim to real, i.e. real environment to simulated environment to real
  environment.
- **RL**: Reinforcement learning, a learning paradigm where an agent learns a policy by
  interacting with its environment.
- **Deep-RL**: Deep reinforcement learning, a deep-learning variant of RL.
- **Model-Based RL**: RL method where the algorithm explicitly learns the environment model,
  i.e. the system dynamic.
- **Controller**: Control theory analogue of a policy. It usually implies a known motion dynamic
  and a cost instead of a reward. It is the term usually used in robotics.
- **Resilient controller**: A controller that can cope with adverse conditions in such a way that
  it falls on its feet after losing control.

## Branches and commits

- Bleeding edge: `dev`
- Release: `main`
- Pre-release: `beta`
- Create a branch only when the user asks for one. Branch from the bleeding-edge branch.
- Name a branch `<type>-<short-description>-<ISSUE-ID>`, where `<type>` is a Conventional Commits
  type, e.g. `fix-refactor-extract-csv-feature-TCT-107`.
- Never commit to a release, pre-release or bleeding-edge branch; send changes there through a
  pull request.
- Commit only when the user asks. Use a Conventional Commits message with `[ISSUE-ID]` in the
  subject.
- `CHANGELOG.md` and `version.txt` are generated from commit messages by `semantic-release`; do
  not edit them. For a breaking change, use `!` in the commit subject and include a
  `BREAKING CHANGE:` footer with the migration note.

## YouTrack

- Project key: `TCT`
- Execution-start state: `In Progress`
- Review state: `To Review`

Use these state names exactly and verify that they are permitted by the YouTrack field schema.

## How to run tests

TCT is a DNA project: run Python and pytest in the project container, never with the host
interpreter.

```shell
# All tests
dna exec -- bash -c 'cd $DN_PROJECT_PATH/src && python -m pytest --rootdir $DN_PROJECT_PATH/tests $DN_PROJECT_PATH/tests'
# One test file
dna exec -- bash -c 'cd $DN_PROJECT_PATH/src && python -m pytest -v --rootdir $DN_PROJECT_PATH/tests $DN_PROJECT_PATH/tests/<package>/test_<module>.py'
```
