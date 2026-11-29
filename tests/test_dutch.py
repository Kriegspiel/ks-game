import chess
import pytest

from kriegspiel import DutchGame, KriegspielAnswer, KriegspielGame, KriegspielMove
from kriegspiel import MainAnnouncement as MA, QuestionAnnouncement as QA, SpecialCaseAnnouncement as SCA
from kriegspiel.rulesets import CanIState
from kriegspiel.serialization import deserialize_berkeley_game, serialize_berkeley_game

ASK = KriegspielMove(QA.ASK_ANY)


def move(game, uci):
    return game.ask_for(KriegspielMove(QA.COMMON, chess.Move.from_uci(uci)))


def first_notice():
    game = DutchGame()
    assert game.can_i_state == CanIState.LOCKED
    assert ASK not in game.possible_to_ask
    assert game.ask_for(ASK).main_announcement == MA.IMPOSSIBLE_TO_ASK
    assert move(game, "e2e4").can_i_notice is None
    answer = move(game, "d7d5")
    assert answer.can_i_notice == "white"
    assert game.can_i_state == CanIState.AUTOMATIC
    assert ASK not in game.possible_to_ask
    assert not game.must_use_pawns
    return game


def test_automatic_notice_and_private_coordinates_survive_reconnect(tmp_path):
    game = first_notice()
    assert game.ask_for(ASK).main_announcement == MA.IMPOSSIBLE_TO_ASK
    assert move(game, "e4f5").main_announcement == MA.ILLEGAL_MOVE
    snapshot = game.snapshot()
    kind, public = snapshot.black_scoresheet.moves_opponent[-1][-1]
    assert kind == QA.COMMON and public == KriegspielAnswer(MA.ILLEGAL_MOVE)
    file = tmp_path / "dutch.json"
    game.save_game(file)
    resumed = DutchGame.load_game(file)
    assert isinstance(resumed, DutchGame)
    assert set(resumed.possible_to_ask) == set(game.possible_to_ask)
    assert resumed.can_i_state == CanIState.AUTOMATIC
    answer = move(resumed, "e4d5")
    assert answer.with_can_i and answer.capture_at_square == chess.D5
    assert answer.captured_piece_announcement is None and answer.can_i_notice is None
    saved_answer = deserialize_berkeley_game(serialize_berkeley_game(resumed)).snapshot().white_scoresheet.moves_own[-1][-1][1]
    assert saved_answer == answer and "with_can_i=True" in str(saved_answer)
    assert "can_i_notice=white" in str(snapshot.black_scoresheet.moves_own[-1][-1][1])
    assert resumed.can_i_state == CanIState.AVAILABLE
    assert ASK in resumed.possible_to_ask
    assert DutchGame.from_snapshot(resumed.snapshot()).snapshot().black_scoresheet == resumed.snapshot().black_scoresheet


@pytest.mark.parametrize("uci,marked", [("d5e4", True), ("d5d4", False), ("g8f6", False)])
def test_explicit_yes_allows_any_move_even_after_a_failed_try(uci, marked):
    game = first_notice()
    assert move(game, "g1f3").can_i_notice is None
    assert game.ask_for(ASK).main_announcement == MA.HAS_ANY
    assert not game.must_use_pawns
    assert move(game, "d5c4").main_announcement == MA.ILLEGAL_MOVE
    resumed = deserialize_berkeley_game(serialize_berkeley_game(game))
    assert resumed.can_i_state == CanIState.YES and ASK not in resumed.possible_to_ask
    answer = move(resumed, uci)
    assert answer.move_done and answer.with_can_i == marked
    assert answer.can_i_notice is None
    assert ASK in resumed.possible_to_ask


def test_plain_capture_and_public_no_still_allow_all_tries():
    game = first_notice()
    move(game, "g1f3")
    plain = move(game, "d5e4")
    assert plain.capture_at_square == chess.E4 and not plain.with_can_i
    assert game.ask_for(ASK).main_announcement == MA.NO_ANY
    assert game.snapshot().black_scoresheet.moves_opponent[-1][-1] == (QA.ASK_ANY, KriegspielAnswer(MA.NO_ANY))
    resumed = DutchGame.from_snapshot(game.snapshot())
    assert resumed.can_i_state == CanIState.NO and ASK not in resumed.possible_to_ask
    assert move(resumed, "b2a3").main_announcement == MA.ILLEGAL_MOVE
    assert move(resumed, "d2d3").move_done
    assert ASK in resumed.possible_to_ask


def test_unqueried_and_queried_nonpawn_capture_never_identify_capturer():
    game = first_notice()
    move(game, "e4d5")
    assert game.ask_for(ASK).main_announcement == MA.NO_ANY
    result = move(game, "d8d5")
    assert result.capture_at_square == chess.D5
    assert not result.with_can_i and result.captured_piece_announcement is None


def test_first_opportunity_can_be_en_passant_or_belong_to_black():
    game = DutchGame()
    for uci in ("e2e4", "a7a6", "e4e5"):
        assert move(game, uci).can_i_notice is None
    assert move(game, "d7d5").can_i_notice == "white"
    answer = move(game, "e5d6")
    assert answer.capture_at_square == chess.D5 and answer.with_can_i
    assert not answer.en_passant_announced
    game = DutchGame()
    for uci in ("a2a3", "e7e5"):
        assert move(game, uci).can_i_notice is None
    assert move(game, "d2d4").can_i_notice == "black"


def test_pinned_pawn_does_not_unlock_and_promotion_capture_uses_original_pawn():
    game = DutchGame()
    game._board = chess.Board("4r2k/8/p7/3p4/4P3/8/8/4K3 b - - 0 1")
    game._generate_possible_to_ask_list()
    assert move(game, "a6a5").can_i_notice is None
    assert ASK not in game.possible_to_ask
    game._board = chess.Board("1r5k/P7/8/8/8/8/7p/4K3 b - - 0 1")
    game._generate_possible_to_ask_list()
    assert move(game, "h8g8").can_i_notice == "white"
    answer = move(game, "a7b8n")
    assert answer.with_can_i and not answer.promotion_announced
    assert answer.captured_piece_announcement is None


def test_knight_check_and_silent_castling():
    game = DutchGame()
    game._board = chess.Board("3k4/8/8/4N3/8/8/8/4K2R w K - 0 1")
    game._generate_possible_to_ask_list()
    assert move(game, "e5f7").special_announcement == SCA.CHECK_KNIGHT
    assert move(game, "d8e8").move_done
    assert move(game, "e1g1") == KriegspielAnswer(MA.REGULAR_MOVE)


def test_answer_validation_and_ruleset_guard():
    with pytest.raises(ValueError, match="can_i_notice"):
        KriegspielAnswer(MA.ILLEGAL_MOVE, can_i_notice="white")
    with pytest.raises(ValueError, match="with_can_i"):
        KriegspielAnswer(MA.REGULAR_MOVE, with_can_i=True)
    with pytest.raises(ValueError, match="dutch"):
        DutchGame.from_snapshot(KriegspielGame().snapshot())
