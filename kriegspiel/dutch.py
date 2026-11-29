"""Dutch / Can-I referee using the Bussum club rules."""

from kriegspiel.game import KriegspielGame
from kriegspiel.rulesets import RULESET_DUTCH


class DutchGame(KriegspielGame):
    """Dutch convenience entrypoint, including typed snapshot and JSON restore."""

    def __init__(self, *, ruleset=RULESET_DUTCH):
        if ruleset != RULESET_DUTCH:
            raise ValueError("game must use the dutch ruleset")
        super().__init__(ruleset=ruleset)
