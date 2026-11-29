# Release Notes

## 1.8.5 — Dutch pawn capture attempts

The Dutch referee omits pawn captures from the opening prompt until the first
automatic notice, and for the rest of any turn on which Can-I? gets a no.
Direct attempts during those periods return `NONSENSE` and leave both
scoresheets untouched. Older Dutch games apply the same rule when resumed.
On later turns, asking is optional and a yes still allows any move.

## 1.8.4 — Dutch / Can-I rules

Dutch / Can-I is the main new gameplay feature of the 1.8 series. Select
`ruleset="dutch"` or use `DutchGame`. The referee announces the first legal
pawn capture opportunity once. Either player may ask Can-I? on later turns
and try any move after either answer. A pawn capture following a positive
answer is announced “with Can-I”. Schema 10 preserves the enquiry state and
public announcements when resuming games and reads schemas 3 through 9.

## 1.8.3 — Pawn move suggestions

Pawn diagonals now follow each ruleset's public pawn hints, including when a
game resumes. A hidden pawn's two-square advance could previously highlight an
extra diagonal in Cincinnati, Wild 16, and RAND. Legal en passant captures
remain available in all seven rulesets.

## 1.8.2 — Double-check announcements

All seven rulesets announce double checks in a fixed order based on direction.
Loading a saved referee answer applies the same order.

## 1.8.1 — Python 3.11–3.15 support

- Restore compatibility with Python 3.11, 3.12, 3.13, and 3.14 while retaining
  Python 3.15 support. The package now requires Python 3.11 or newer.
- Build and validate distributions and run the complete test suite against the
  installed wheel on all five supported Python versions.
- Keep the CPython 3.15.2 development/deployment pin and existing game rules,
  public APIs, and serialization behavior.

## 1.8.0 — Python 3.15

- Move the supported runtime to CPython 3.15.2 and validate the complete test suite on that interpreter.

## Kriegspiel v. 1.7.3

- **English Any?**: after a positive `Any?` answer, one failed required pawn
  try still releases the player to make any legal move, but no longer allows
  asking `Any?` again in the same ply.
- **CrazyKrieg Any?**: applied the same one-question-per-ply behavior after a
  failed required pawn try.
- **Testing**: added focused English and CrazyKrieg regression coverage for
  repeated `Any?` attempts after the release.

## Kriegspiel v. 1.7.2

- **English En Passant**: English games now announce en passant captures
  explicitly and use the capturing pawn's landing square for that announcement.
- **Serialization**: schema `9` preserves en passant announcement metadata
  while still reading schemas `3` through `8`.
- **Testing**: added focused English and cross-ruleset coverage for en passant
  announcement behavior.

## Kriegspiel v. 1.7.1

- **CrazyKrieg Material**: public material summaries now count actual board
  pieces from the Crazyhouse engine state and omit pawn-capture counts, leaving
  reserve contents as the public source for captured material.
- **English Any? Coverage**: strengthened tests to prove a failed required pawn
  try releases the player to make any legal move.

## Kriegspiel v. 1.7.0

- **CrazyKrieg Support**: added first-class `crazykrieg` ruleset handling plus a dedicated `kriegspiel.crazykrieg.CrazyKriegGame` convenience entrypoint.
- **Crazyhouse Engine**: CrazyKrieg now uses `python-chess` Crazyhouse boards with public reserves, legal drops, hidden drop squares, and reserve-aware game-end checks.
- **Referee Announcements**: captures announce the exact unit entering reserve, promoted pawns are announced as pawns when captured, drops announce only the dropped piece type, promotions remain silent, and illegal attempts are public.
- **Serialization**: schema `8` preserves exact capture identity, drop announcements, Crazyhouse FEN, and Crazyhouse move stacks while still reading schemas `3` through `7`.
- **Testing**: added focused CrazyKrieg engine, serialization, and rules-comparison coverage for reserves, drops, promoted-pawn capture identity, `Any?`, and public illegal attempts.

## Kriegspiel v. 1.6.0

- **English Support**: added first-class `english` ruleset handling plus a dedicated `kriegspiel.english.EnglishGame` convenience entrypoint.
- **English Any? Rule**: supports the English “Any?” question, where a positive answer requires one pawn-capture try and then releases the player if that try is illegal.
- **Referee Announcements**: English illegal attempts are public, captures announce the square without pawn-vs-piece identity, promotions remain silent, and stalemate remains a draw.
- **Testing**: added focused English engine, serialization, and rules-comparison coverage while keeping branch coverage expectations intact.

## Kriegspiel v. 1.5.0

- **RAND Support**: added first-class `rand` ruleset handling plus a dedicated `kriegspiel.rand.RandGame` convenience entrypoint.
- **RAND Announcements**: added public rebuffs, typed pawn-vs-piece capture announcements, promotion notices, RAND pawn-try source-square announcements, and the RAND ladder stalemate rule.
- **Serialization**: schema `7` now preserves RAND promotion and pawn-try-square metadata while still reading schemas `3`, `4`, `5`, and `6`.
- **Testing**: added focused RAND engine, serialization, and rules-comparison coverage for pawn tries, en passant, promotion, public rebuffs, and stalemate.

## Kriegspiel v. 1.4.4

- **Public Material Summary**: added an engine-owned material summary derived from completed public capture announcements, with ruleset-specific pawn-capture counts for Cincinnati and Wild 16.

## Kriegspiel v. 1.4.3

- **Wild 16 Pawn Tries**: promotion captures now count as one pawn try per capture square instead of one per promotion piece choice.

## Kriegspiel v. 1.4.2

- **Wild 16 Attempts**: failed illegal attempts are now removed from the current askable move list while remaining private from the opponent.

## Kriegspiel v. 1.4.1

- **Ruleset Isolation**: Cincinnati and Wild 16 no longer expose hidden pawn-capture tries when their automatic pawn-capture announcement says none are available
- **Safety**: `ASK_ANY` post-answer constraints are now scoped to Berkeley+Any only, preventing Berkeley-specific state from affecting other rulesets
- **Testing**: added regression coverage for cross-ruleset action leakage around `ASK_ANY`, Cincinnati binary pawn captures, and Wild 16 pawn-try counts

## Kriegspiel v. 1.4.0

- **Cincinnati Support**: added first-class `cincinnati` ruleset handling plus a dedicated `kriegspiel.cincinnati.CincinnatiGame` convenience entrypoint
- **Referee Announcements**: added explicit `NONSENSE` answers and Cincinnati-style binary pawn-capture announcements for the next player to move
- **Serialization**: schema `6` now preserves Cincinnati pawn-capture announcement metadata while still reading schemas `3`, `4`, and `5`
- **Testing**: added focused Cincinnati engine and serialization coverage while keeping the full package at 100% line and branch coverage

## Kriegspiel v. 1.3.3

- **API Ownership**: moved the shared engine implementation into `kriegspiel.game.KriegspielGame`, with `BerkeleyGame` now acting as the backward-compatible wrapper instead of the other way around
- **Public Naming**: added `KriegspielGameSnapshot` as the neutral snapshot name while keeping `BerkeleyGameSnapshot` as a compatibility alias
- **Serialization**: generic loading now rebuilds `KriegspielGame` directly, while wrapper classmethods still round-trip into their own subclasses

## Kriegspiel v. 1.3.2

- **Public API**: added `kriegspiel.game.KriegspielGame` and package-level exports so the shared engine now has a neutral, intuitive entrypoint instead of only Berkeley-named imports
- **Compatibility**: kept `BerkeleyGame` as a backward-compatible public name and left existing serialized game data compatible
- **Coverage**: tightened branch coverage around public formatting, ruleset policy edges, shared snapshot helpers, and shared-engine wrapper behavior

## Kriegspiel v. 1.3.1

- **Wild 16 Entry Point**: added `kriegspiel.wild16.Wild16Game` as a dedicated convenience wrapper over the shared hidden-board engine
- **Test Organization**: moved Wild 16 engine behavior checks into a dedicated `tests/test_wild16.py` file so Berkeley and Wild 16 coverage are easier to navigate separately

## Kriegspiel v. 1.3.0

- **Wild 16 Support**: added first-class `wild16` ruleset handling, including typed pawn-vs-piece capture announcements, Wild 16 pawn-try counts, and private illegal-attempt behavior
- **Answer Model**: `KriegspielAnswer` can now carry public capture-kind metadata and next-turn pawn-try counts for rulesets that announce them
- **Serialization**: schema `5` now preserves the new Wild 16 answer metadata while remaining compatible with schema `3` and `4` payloads
- **Testing**: added focused Wild 16 engine, serialization, and privacy regression coverage while keeping the full suite above the project coverage gate

## Kriegspiel v. 1.2.6

- **Serialization**: removed support for pre-canonical payloads that used the old top-level `version` field instead of `schema_version`; schema `3` remains supported for current stored games and schema `4` remains the writer format

## Kriegspiel v. 1.2.5

- **Ruleset Foundation**: Berkeley-family rule behavior now goes through an explicit ruleset policy layer, which keeps the hidden-board engine ready for future Cincinnati / Wild 16 support without hard-coding every variant into `BerkeleyGame`
- **Public Snapshots**: `BerkeleyGame` and `KriegspielScoresheet` now expose snapshot APIs, and JSON serialization rebuilds game state through those public snapshots instead of mutating private fields directly
- **Packaging Modernization**: project metadata, pytest, and coverage configuration now live in `pyproject.toml`, with build-system metadata, optional test/dev extras, and a default coverage floor
- **Developer Ergonomics**: common type/validation failures in `move.py` and `berkeley.py` now raise clearer error messages

## Kriegspiel v. 1.2.4

- **Move Identity**: `KriegspielMove` and `KriegspielAnswer` now use structured equality, ordering, and hashing instead of string-based identity
- **Performance**: Berkeley ask-generation now keeps a membership set and uses a lighter-weight visible-board / pawn-capture path
- **Benchmarks**: added a reusable move-generation benchmark helper and strengthened performance regression coverage

## Kriegspiel v. 1.2.3

- **Canonical Engine State**: `BerkeleyGame` serialization now stores `possible_to_ask`, so active turns can be resumed without losing question-state
- **Stable Schema Versioning**: serialization compatibility now uses a dedicated `schema_version` instead of tying saved payloads to the package version
- **Safety**: canonical payloads still validate `move_stack` against `board_fen` and scoresheet-derived moves before loading

## Kriegspiel v. 1.2.2

- **README Refresh**: simplified the package overview and trimmed maintainer-focused setup details from the published project description

## Kriegspiel v. 1.2.1

- **Serialization Integrity**: `BerkeleyGame` payloads now require `move_stack` and validate it against `board_fen` during deserialization
- **Safety**: malformed or inconsistent move history now fails fast instead of silently falling back to board-only restoration
- **Testing**: serialization coverage remains at 100% with explicit checks for missing and invalid `move_stack`

## Kriegspiel v. 1.1.2

- **Major Documentation Improvement**: Added comprehensive docstrings to all classes and methods
- **Code Quality**: Fixed typo in method name `_generate_possible_pawn_captures`
- **Validation Enhancement**: Resolved TODO comments with proper input validation and error messages
- **Testing**: Added comprehensive test coverage for edge cases, maintained 100% coverage
- **Developer Experience**: Enhanced README with better test instructions using `run_tests.py`
- **API Documentation**: All public methods now have detailed Args/Returns/Raises sections
- **Performance Notes**: Added documentation for known performance bottlenecks

## Kriegspiel v. 1.1.1

- Improved test coverage.
- PyPI upload fixed.
- Minor bug fixes.

## Kriegspiel v. 1.1.0

- Scoresheets are added as base functionality into `move.py` module.

## Kriegspiel v. 1.0.0

- Base version with `move.py` logic of Kriegspiel.
- Berkley rules with ANY option added.
