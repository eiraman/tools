<!--
SPDX-FileCopyrightText: 2026 Paolo Ungari and contributors
SPDX-License-Identifier: Apache-2.0
-->

# Changelog

All notable changes to the Eiraman tools are documented in this file. The format is based on
[Keep a Changelog 1.1](https://keepachangelog.com/en/1.1.0/), and the tools follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) (see
[community/VERSIONING.md](https://github.com/eiraman/community/blob/main/VERSIONING.md)). All tools in this
repository share one version, exposed as `__version__` and by `--version`.

## [Unreleased]

## [0.6.2] - 2026-11-28 (local candidate, not released)

Bump: PATCH. Change Request CR-037 (Discovery and Design as iterations); alignment to the final text of The
Eiraman Guide 1.0.0-rc.7 (CR-041, WP-41B). Written against: The Eiraman Guide 1.0.0-rc.7 (RFC 0007 and RFC 0008; the
Guide does not change for the tools). Depends on: role-profiles 0.12.0 (commit `e118432`). Version: stays 0.6.2,
because it is still a local candidate that no release has carried (the last release is 0.4.0): the per-field limit of
`valida_wire.py` below is a new behaviour, compatible with the earlier `wire.json`, and the other changes are tests,
baseline, references and documentation (VERSIONING.md, sections 2.2 and 2.3).

### Changed
- `valida_wire.py`: a field may have its own limit in `_dialetto/wire.json` (`limiti.campo_caratteri_<FIELD>`, e.g. `campo_caratteri_IN`: 2400), so an order can list every file the role needs. The other tools change version number only.
- `.github/workflows/tests.yml`: `PROFILES_REF` is the full SHA of the registry commit `e118432` (role-profiles 0.12.0), which
  also pins `TOOLS_REF` to this release; the 61 tests pass against it.
- `tests/test_valida_wire.py`: new test of the limit of the field `IN` (2,400 characters pass, 2,401 fail, the other fields keep 800).
- `tests/baseline_registro.txt` and `tests/test_valida_profilo.py`: the baseline is the 51 standard profiles of the
  candidate registry (the 49 of before, plus `governo/interprete`, superseded, and `governo/manager-ai`; the two
  templates of `_modello/` are not in the baseline, as before); the test of the map version label uses the SD4 cell
  now in the map (`opus` at `high`); the `metodo` check is tried with `The Eiraman Guide 1.0.0-rc.7` (it accepts any
  version `X.Y.Z[-rc.N]`, none is pinned).
- `README.md`: rc.7 as the Guide the tools are written against, `valida_wire.py` listed, 51 profiles in the
  baseline, `release_diff.py` examples from `v1.0.0-rc.6`.

## [0.6.1] - 2026-11-28 (local candidate, not released)

Bump: PATCH. Independent review of CR-035.

### Changed
- `valida_profilo.py`: `sezioni_assenti` is accepted only for a closed list of profile ids (today `manager-ai`); for any other profile it is refused with a message, so the exception cannot spread. New test. One version for all tools.

## [0.6.0] - 2026-11-28 (local candidate, not released)

Scope: Change Request CR-035 of the method project (the AI Manager, proposal of 28/11/2026, section 6 and 7). Written
against: The Eiraman Guide 1.0.0-rc.7 (local candidate, RFC 0007; the Guide does not change). Depends on: role-profiles
(local candidate: `governo/manager-ai` 0.1.0, map `_seniority/seniority.json` 0.4.0, `_dialetto/wire.json` 0.4.0). Version
bump: MINOR: new accepted forms, compatible with the earlier profiles.

### Added
- `valida_profilo.py`: a profile governed by laws instead of lists of permissions (the AI Manager) may omit the two sections
  «Azioni consentite» and «Azioni vietate», declaring them in `profilo.json` (`sezioni_assenti`, with
  `sezioni_assenti_motivo`). Only those two sections can be omitted; a declared section that is still there, or a missing
  reason, fails. The state «sostituito» is accepted (a superseded profile stays in the registry, nothing is deleted).

### Changed
- `valida_profilo.py`: the comparison of section 10 with the catalogue no longer looks at the map version number inside
  «(versione X.Y.Z)»: it is a label, and a map that changes one level (SD4) does not invalidate the generated section of the
  profiles of the other levels. The cells (model, effort, fallback) are still compared.
- `valida_wire.py`, `attiva_profilo.py`, `release_diff.py`: version number only (one version for all tools); `valida_wire.py`
  reads the senders from `wire.json`, so the sender `manager-ai` needs no change.

## [0.5.0] - 2026-11-27

Scope: Change Request CR-033 of the method project (Digital Seniority as a pyramid, decisions D11-D23). Written
against: The Eiraman Guide 1.0.0-rc.7 (local candidate, RFC 0007). Depends on: role-profiles 0.12.0 (local
candidate, map `_seniority/seniority.json` 0.3.0 and `_dialetto/wire.json` 0.2.0). Version bump: MINOR: new checks and
a new tool, compatible with maps that keep the earlier fields. **Local candidate, not released.**

### Added
- `valida_wire.py`: deterministic format check of Eiraman Wire messages against `_dialetto/wire.json` (header, fields
  and their order, verdicts, diagnosis codes, forbidden symbols such as `!` and `!!`, length caps). A message that
  fails is not delivered (Guide §12, «Messages between agents»).
- `attiva_profilo.py`: with a map that declares `"assegnazione": "ruolo"`, section 10 states the level of the role,
  the reviewer one level up (`rivisto_da`), the rule for the risk class and the rarity of promotion, and adds the
  columns type, oracle and risk class. The level argument accepts `ruolo` (the level of the role).
- `valida_profilo.py`: with such a map, every profile needs `seniority.ruolo`; every task needs `seniority` equal to
  the level of the role, `tipo` (procedura, esperienza, nuovo), `oracolo` (deterministico, test, rubrica, nessuno)
  and `classe_rischio` (true or false).

- `tests/test_valida_wire.py`: nine cases for the Wire format check (valid message, header, `!!`, `!` inside code,
  forbidden symbol, order and repetition, verdict and diagnosis, length, unknown field).

### Changed
- `valida_wire.py` (review of the profiles, CR-033, B3): one Wire form shared with the environment hook. The sender must be one of `mittenti` of `wire.json` (`coordinator`, `interprete`); `!`, `!!` and the other forbidden symbols are no longer searched inside code and inside quoted words (`"…"`, `«…»`), so the Human Manager's words pass as written; the error for a wrong order lists the field order; the registry is found next to the tool (`_strumenti/`), in a project kit (`tools/` beside `role-profiles/`) or through `EIRAMAN_WIRE`. It exposes `intestazione()` for `registra_agente.py`. The tool is also shipped with the AI Coordinator tools of the registry (`controllore/tools/`) and in the kit.
- `tests/test_valida_wire.py`: 15 cases (adds uppercase header, unknown sender, numbered answers in one field, prose and `Q1:` lines, `!` inside quotes, and a check that the examples of the registry `wire.json` pass).
- `attiva_profilo.py`: a profile MAY declare `seniority.rivisto_da`; section 10 then says where the work of the role goes («Il lavoro di questo ruolo va …») instead of the reviewer one level up (decision 4 of the review of the profiles: reports of the AI Reviewer and of the Security Officer reach the Human Manager unfiltered).
- `tests/test_valida_profilo.py`: the fallback tests drop `assegnazione` from the copied map and no longer fix the
  model configurations, so they hold with the map 0.3.0 and with earlier maps (run with the candidate registry and
  with registry 0.11.0: OK).
- `__version__` 0.5.0 in the three existing tools.
- Section 10 no longer says that the agent joins the team at the highest level of its tasks when the map assigns by
  role (Guide 1.0.0-rc.7 §7.1, «Team participation»).


## [0.4.0] - 2026-11-27

Scope: Change Request CR-030 of the method project (work package WP-30E), "latest version everywhere".
Written against: The Eiraman Guide 1.0.0-rc.6. Depends on: role-profiles 0.11.0 (a local candidate, not yet
tagged). Version bump: MINOR (VERSIONING 2.3): the validator adds a check, a compatible addition to the
public interface (a new reason to refuse a profile); no argument, exit code or output format changes.

**Compatible with registries >= 0.11.0 only:** profiles whose `metodo` does not cite the Guide with a version (all registries before 0.11.0) are now rejected.

### Added

- `valida_profilo.py`: the `metodo` field of `profilo.json` must cite the Guide with a version, in the form
  `The Eiraman Guide X.Y.Z[-rc.N]`, optionally followed by `; ` and the sections (the rule of VERSIONING §5).
  A value that cites the specification 0.3 or any other source, or has no version, is refused with a
  message. A trailing newline and a `; ` followed only by spaces are refused too. Tests cover accepted and refused values; the registry candidate 0.11.0 passes (49 of 49).
- Test: a `CHANGELOG.md` inside a profile folder (present in every folder since role-profiles 0.11.0) does
  not change the result of either tool; the tools read only `PROFILO.md`, `profilo.json` and the family's
  `FAMIGLIA.md`, never scan the folder.

### Changed

- The registry tests follow role-profiles 0.11.0: `tests/baseline_registro.txt` lists the 49 standard
  profiles (the 48 of 0.6.0 plus `governo/security-officer`) and the test expects 49. The baseline is the
  output of `valida_profilo.py` on those folders from the registry root, as CI does.
- CI: `PROFILES_REF` in `tests.yml` pins role-profiles 0.11.0
  (`717ab65b155c6275d49e1ae7365a8cbcea131380`, a candidate that must be replaced by the published commit
  before release). **Order of publication:** role-profiles 0.11.0 must be published before this release;
  its `TOOLS_REF` then moves to tools 0.4.0 in a later registry release.
- `attiva_profilo.py`: the message for SD5 without `--motivo` refers to the Guide (§7, Digital Seniority)
  instead of the specification 0.3 (§4 bis). Wording only.
- `README.md`: 49 standard profiles; the `release_diff.py` examples use `v1.0.0-rc.5` and `HEAD` (rc.6 is
  not yet tagged).

## [0.3.2] - 2026-11-26

Scope: Change Request CR-010 of the method project. Corrections from the independent re-review of 0.3.0 and
0.3.1 (REV-CONS-C). Version bump: PATCH, fixes that restore the behaviour the entry 0.3.0 declared.

### Fixed

- `attiva_profilo.py`: `fallback_indicativo` given as `1` or `0` was accepted and read as "not indicative",
  although the entry 0.3.0 said that a value that is not true or false is refused; it is now refused. Also
  refused, with a message that names the field: `compiti` of `fallback_eccezione` that is not a text, and a
  `fallback` or a `livello` that is not the name of a level of the map (they ended in an unexplained error).
- Tests: the invalid values above are covered; the cases without the exception check that no exception row is
  written, and the case of a map without the new fields checks the last row of the table against a fixed text.
- `README.md`: the baseline holds the 48 standard profiles of the pinned registry (it said 40).

### Notes on 0.3.0, recorded here

- The generated catalogue does not carry the mark `"provata": false` of the configurations not yet tested
  (Guide §7.1, "Catalogue"): the mark is in the map and in its explanation only.
- RFC 0003, "Impact", names three changes under Tools. The role label in the run records and the Manager View
  (governance share, progress with its denominator) are carried out in the registry, in `controllore/`
  (role-profiles 0.6.0), where the Manager View generator lives; no tool of this repository reads run
  records. The rows of RFC 0003 and the count of eleven transpositions are in `TRACEABILITY.md` of the Guide
  1.0.0-rc.3; no tool of this repository, or of the guide repository, checks that table.
- Not changed by this release: after generating, the fallback tests run the validator on the same profile,
  which compares section 10 with the same generator; that check cannot fail and proves nothing by itself.

## [0.3.1] - 2026-11-26

Scope: Change Request CR-010 of the method project (Wave CONS-01). Version bump: PATCH, tests and CI only; no
tool changes its behaviour.

### Changed

- The registry tests follow role-profiles 0.6.0: `tests/baseline_registro.txt` lists the 48 standard profiles
  of that release, the 47 of 0.4.1 plus `analisi-funzionale/scrum-master-ai` (registry 0.5.0), and the test
  expects 48. The templates in `_modello/` stay outside the baseline. Registry 0.6.0 uses the fallback fields
  of the Digital Seniority map that tools 0.3.0 introduced.
- CI: `PROFILES_REF` in `tests.yml` pins role-profiles 0.6.0
  (`8eb5fa852faeac6ea91219b85beb30b4f512c31b`, a local candidate, not yet tagged). **Order of publication:**
  role-profiles 0.6.0 must be published before this release, and tools 0.3.0 before role-profiles 0.6.0.
- `attiva_profilo.py`, `valida_profilo.py` and `release_diff.py` change only their version number.

## [0.3.0] - 2026-11-26

Scope: Change Request CR-010 of the method project (Wave CONS-01), which carries out the tools part of CR-009
after Guide 1.0.0-rc.3 (RFC 0003, item 10; decision D4 of the Human Manager on the fallback level). Version
bump: MINOR, the generator reads two new optional fields of the Digital Seniority map; nothing changes for a
map without them.

With a map that has neither field, the generated text is byte for byte the one of 0.2.3, so role-profiles
v0.4.1 and the unpublished registry candidates 0.5.0 and 0.5.1 validate as before. The registry tests still
pin role-profiles v0.4.1 and its 47-profile baseline; they follow the next registry release in a later PATCH.
`valida_profilo.py` and `release_diff.py` change only their version number.

Known limit: the generated catalogue states the fallback level and its exception only. The other rules of
the Guide §7.1 on tasks outside the catalogue are not in the generated text: the AI Coordinator records the
task, proposes adding it to the catalogue and reports the share of such tasks in the cycle review
("Fallback"), and raises the level at the first failure for lack of capability ("Promotion and reduction").
They are in the AI Coordinator profile and in the explanation of the map.

### Added

- `attiva_profilo.py`, generated catalogue (section 10 of `PROFILO.md`): two optional fields of
  `_seniority/seniority.json`.
  - `fallback_indicativo: true`: the fallback level is an indicative value that the mandate of the project
    sets. The sentence and the row of the table say so.
  - `fallback_eccezione: {"livello": "SDn", "compiti": "..."}`: tasks outside the catalogue of the named kinds
    start at the level of the exception. The table gains a second fallback row and the sentence names the
    exception. When the fallback is indicative, the exception is marked as indicative too (RFC 0003, item 10:
    value and exception are both Guidance).
  - A map with an invalid value is refused with a message that names the field, and no profile is written:
    `fallback_indicativo` that is not true or false; `fallback_eccezione` without `livello` or `compiti`, with
    a level that is not in the map, or with a level not higher than `fallback`. The validator then reports
    that section 10 cannot be compared.
- `README.md`: the two fields are documented.
- Tests: five cases on the generated catalogue (map without the new fields; indicative fallback with the
  exception; indicative fallback alone; fixed fallback with the exception; invalid maps refused). 33 tests.

## [0.2.3] - 2026-11-26

Scope: Change Requests CR-004, CR-005 and CR-006 of the method project (Wave REL-07).

### Changed

- The registry tests follow role-profiles 0.4.1: `tests/baseline_registro.txt` lists the 47 standard
  profiles of that release, the 43 of 0.3.0 plus `governo/revisore-architettura-applicativa-dati`,
  `governo/revisore-architettura-cloud`, `governo/revisore-legale-compliance` and
  `governo/revisore-test-qualita`, and the test expects 47. The templates in `_modello/` stay outside the
  baseline.
- CI: `PROFILES_REF` in `tests.yml` pins role-profiles v0.4.1
  (`a49e54b579025bff9afbe32b90c6a75771d4c6ee`).

### Fixed

- CI, `compliance.yml`: the local-path check removes http(s) URLs from the matched lines and matches
  again, so a path segment inside a URL is no longer flagged. The block is the one of `role-profiles`
  v0.4.1, keeping this repository's exclusions of `valida_profilo.py` and `tests/` (CR-005, CR-006).

## [0.2.2] - 2026-11-26

### Changed

- The registry tests follow role-profiles 0.3.0: `tests/baseline_registro.txt` lists the 43 standard
  profiles of that release, the 41 of 0.2.0 plus `governo/revisore-privacy` and
  `governo/revisore-sicurezza`, and the test expects 43. The templates in `_modello/` stay outside the
  baseline.
- CI: `PROFILES_REF` in `tests.yml` pins role-profiles v0.3.0
  (`adeedb4c940c637f93d46a9b58d22839e6dfee7a`).

## [0.2.1] - 2026-11-26

### Changed

- The registry tests follow role-profiles 0.2.0: `tests/baseline_registro.txt` lists the 41 standard
  profiles of that release, the 40 earlier ones plus `governo/revisore-ai`, and the test expects 41. The
  templates in `_modello/` stay outside the baseline, as in the role-profiles CI.
- CI: `PROFILES_REF` in `tests.yml` pins role-profiles v0.2.0
  (`77ca4d0e80ac4c0fef441ae39ea141b117590eca`).

## [0.2.0] - 2026-11-26

### Added

- `release_diff.py`: report of the differences between two Git refs for the independent scope review of a
  release (files added, removed and renamed; lines per modified file; Markdown headings removed or
  renamed; RFC 2119 key word counts; JSON keys removed; removed lines). With tests.
- `__version__` and `--version` in `valida_profilo.py`, `attiva_profilo.py` and `release_diff.py`, and a
  test that keeps them equal to the latest release in this changelog.
- This changelog, and the CI workflow `changelog.yml`.

## [0.1.0] - 2026-11-25

First public release, published as commit `558ddb2` of `github.com/eiraman/tools` during the restricted
launch of 25 November 2026. It was not tagged; the version number was assigned afterwards
(VERSIONING.md). The tag `v0.1.0` will be applied retroactively to that commit. The role-profiles CI pins this commit as `TOOLS_REF`.

### Added

- `valida_profilo.py`, the Role Profile validator: the two files, required sections and fields, status,
  qualification suite, the task catalogue against section 10, and forbidden content.
- `attiva_profilo.py`: writes section 10 (task catalogue) of `PROFILO.md` and the activation file of a
  profile at a Digital Seniority level for Claude Code, Codex or GitHub Copilot.
- Unit tests, with a baseline of the expected output for the 40 published profiles.
- CI: unit tests against a pinned `role-profiles` commit, compliance checks (DCO and AI declaration,
  REUSE, secrets and deny-list).

### Changed

- Before publication, the organisation-specific forbidden terms moved from the code to a local file
  excluded from Git (`.eiraman-deny.local`, or the path in `EIRAMAN_DENY_FILE`); the code keeps only
  generic patterns (local paths, credentials, private keys).
- The validator accepts the English statuses `draft`, `qualified`, `maintained` and `suspended` beside
  the Italian ones.
- Licence: Apache-2.0. Earlier copies of the scripts, distributed in the eiraman.tech kit under MIT, keep
  that licence.

[Unreleased]: https://github.com/eiraman/tools/compare/v0.3.2...main
[0.3.2]: https://github.com/eiraman/tools/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/eiraman/tools/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/eiraman/tools/compare/v0.2.3...v0.3.0
[0.2.3]: https://github.com/eiraman/tools/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/eiraman/tools/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/eiraman/tools/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/eiraman/tools/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/eiraman/tools/releases/tag/v0.1.0
