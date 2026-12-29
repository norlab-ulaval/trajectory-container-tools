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

## Terminology

- **TCT**: _Trajectory Container Tools_, i.e. the current repository.
- **DNA**: Dockerized-NorLab project application.
- **MG**: _Math Gymnasium_.
- **RLRC**: _RedLeader-research-codebase_.

## Branches and commits

- Bleeding edge: `dev`
- Release: `main`
- Pre-release: `beta`

## YouTrack

- Project key: `TCT`
- Execution-start state: `In Progress`
- Review state: `To Review`

## How to run tests

TCT is a DNA project: run Python and pytest in the project container, never with the host
interpreter.

```shell
# All tests
dna exec -- bash -c 'cd $DN_PROJECT_PATH/src && python -m pytest --rootdir $DN_PROJECT_PATH/tests $DN_PROJECT_PATH/tests'
# One test file
dna exec -- bash -c 'cd $DN_PROJECT_PATH/src && python -m pytest -v --rootdir $DN_PROJECT_PATH/tests $DN_PROJECT_PATH/tests/<package>/test_<module>.py'
```
