# kriegspiel

[![PyPI version](https://img.shields.io/pypi/v/kriegspiel.svg?label=PyPI)](https://pypi.org/project/kriegspiel/)

Python game engine for hidden-information Kriegspiel referee rules.

You can try the rules in a live game at [kriegspiel.org](https://kriegspiel.org/).

Current scope:
- Berkeley Kriegspiel
- Berkeley + Any
- Cincinnati
- English
- RAND
- Wild 16
- Dutch / Can-I
- CrazyKrieg

The package models the referee, not a UI. You interact with it by asking questions as `KriegspielMove` objects and reading `KriegspielAnswer` results.

## Install

Supports Python 3.11, 3.12, 3.13, 3.14, and 3.15. The complete test suite and
package builds are checked on every supported Python version.

```bash
pip install kriegspiel
```

## Quick Start

```python
import chess

from kriegspiel import KriegspielGame, KriegspielMove, QuestionAnnouncement

game = KriegspielGame()

question = KriegspielMove(
    QuestionAnnouncement.COMMON,
    chess.Move.from_uci("e2e4"),
)
answer = game.ask_for(question)

print(answer.main_announcement)
print(answer.special_announcement)

game.save_game("game.json")
loaded = KriegspielGame.load_game("game.json")
```

`KriegspielGame()` defaults to Berkeley + Any for backward compatibility. You can
still use `BerkeleyGame` explicitly as a compatibility wrapper, or pick a ruleset
with `ruleset=...`.

Cincinnati, CrazyKrieg, Dutch, English, RAND, and Wild 16 also have their own convenience entrypoints:

```python
from kriegspiel import CincinnatiGame, CrazyKriegGame, DutchGame, EnglishGame, RandGame, Wild16Game

cincinnati = CincinnatiGame()
print(cincinnati.current_turn_has_pawn_capture)

crazykrieg = CrazyKriegGame()
print(crazykrieg.public_reserve_summary)

dutch = DutchGame()
print(dutch.can_i_state.value)

english = EnglishGame()
print(english.any_rule)

rand = RandGame()
print(rand.current_turn_pawn_try_squares)

wild16 = Wild16Game()
print(wild16.current_turn_pawn_tries)
```

## Main Concepts

- `KriegspielGame`: the neutral public entrypoint for the shared hidden-board engine
- `BerkeleyGame`: backward-compatible Berkeley-named wrapper over `KriegspielGame`
- `CincinnatiGame`: Cincinnati convenience entrypoint with public `NONSENSE` and binary pawn-capture announcements
- `CrazyKriegGame`: Crazyhouse Kriegspiel entrypoint with public reserves, hidden drops, and exact reserve-identity capture announcements
- `DutchGame`: Dutch / Can-I referee with one automatic public pawn notice, optional enquiries on later turns, and conditional “with Can-I” captures. The prompt excludes pawn captures before the notice and after a “No” for that turn.
- `EnglishGame`: English convenience entrypoint with public illegal attempts and one-try `ASK_ANY` handling
- `RandGame`: RAND convenience entrypoint with public rebuffs, pawn-try source-square announcements, typed captures, and promotion notices
- `Wild16Game`: Wild 16 convenience entrypoint over the shared hidden-board engine
- `KriegspielMove`: a player question, either a normal move or `ASK_ANY`
- `KriegspielAnswer`: the referee response, including move outcome, captures, special announcements, and variant-specific public metadata

## Links

- PyPI: [kriegspiel](https://pypi.org/project/kriegspiel/)
- Live site: [kriegspiel.org](https://kriegspiel.org/)
- Issues: [github.com/Kriegspiel/ks-game/issues](https://github.com/Kriegspiel/ks-game/issues)

The repository's `.python-version` pins CPython 3.15.2 for development and
production deployment. The published library supports all Python versions
listed above; that repository pin does not restrict package installation.
