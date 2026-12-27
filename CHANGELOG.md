# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.5.0] - 2026-12-27

### Added

- A `--gitlab-code-quality-fingerprint` option supporting `stable` (default) and `random` fingerprints.

### Changed

- Running pytest in GitLab CI automatically writes `pytest-warnings.json`. To generate a report locally or in another CI environment, pass `--gitlab-code-quality-report=pytest-warnings.json`.

## [0.4.0] - 2026-12-13

### Added

- Support for Python 3.15.

### Removed

- Support for Python 3.9 and 3.10. The minimum supported Python version is now 3.11.
- Support for pytest versions older than 7.2.1. This minimum aligns with pytest's declared support for Python 3.11.

## [0.3.1] - 2026-04-27

### Added

- Support for older `pytest` versions up to v5

## [0.3.0] - 2025-11-23

### Added

- CI validation for Python 3.14

### Fixed

- The `fingerprint` is now uses a proper stable hash.
  Should prevent the warnings from showing up as fixed & re-introduced all the time.

## [0.2.1] - 2024-09-09

### Added

- Also support Python 3.9 - 3.11 in addition to the already supported 3.12 (see [#2](https://github.com/NiclasvanEyk/pytest-gitlab-code-quality/pull/2))

## [0.2.0] - 2024-04-03

### Added

- initial version of the plugin
