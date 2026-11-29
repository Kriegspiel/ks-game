import chess
import pytest

from kriegspiel import DutchGame, KriegspielAnswer, KriegspielGame, KriegspielMove
from kriegspiel import MainAnnouncement as MA, QuestionAnnouncement as QA, SpecialCaseAnnouncement as SCA
from kriegspiel.rulesets import CanIState
from kriegspiel.serialization import deserialize_berkeley_game, serialize_berkeley_game, serialize_possible_to_ask

ASK = KriegspielMove(QA.ASK_ANY)


def move(game, uci):
    return game.ask_for(KriegspielMove(QA.COMMON, chess.Move.from_uci(uci)))


def offered(game):
    return {option.chess_move.uci() for option in game.possible_to_ask if option.question_type == QA.COMMON}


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


def test_opening_excludes_pawn_captures_for_both_colors_until_the_notice():
    game = DutchGame()
    for blocked, advance, knight in [("e2d3", "e2e4", "g1f3"), ("d7e6", "d7d5", "g8f6")]:
        assert blocked not in offered(game)
        assert {advance, knight} <= offered(game)
        before = game.snapshot()
        assert move(game, blocked).main_announcement == MA.NONSENSE
        assert game.snapshot() == before
        result = move(game, advance)
        assert result.move_done

    assert result.can_i_notice == "white"
    assert {"e4d5", "e4f5", "e4e5", "g1f3"} <= offered(game)
    assert move(game, "e4f5").main_announcement == MA.ILLEGAL_MOVE
    assert "e4f5" not in offered(game)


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


def test_unqueried_pawn_capture_and_public_no_remove_only_pawn_captures_for_this_turn():
    game = first_notice()
    move(game, "g1f3")
    plain = move(game, "d5e4")
    assert plain.capture_at_square == chess.E4 and not plain.with_can_i
    before = offered(game)
    assert {"b2a3", "b2c3", "d2d3", "f3g5"} <= before
    assert move(game, "b2c3").main_announcement == MA.ILLEGAL_MOVE
    assert game.ask_for(ASK).main_announcement == MA.NO_ANY
    assert game.snapshot().black_scoresheet.moves_opponent[-1][-1] == (QA.ASK_ANY, KriegspielAnswer(MA.NO_ANY))
    resumed = DutchGame.from_snapshot(game.snapshot())
    assert resumed.can_i_state == CanIState.NO and ASK not in resumed.possible_to_ask
    pawn_squares = set(chess.square_name(square) for square in resumed._board.pieces(chess.PAWN, chess.WHITE))
    assert offered(resumed) == {uci for uci in before if uci[:2] not in pawn_squares or uci[0] == uci[2]}
    after_no = resumed.snapshot()
    assert move(resumed, "b2a3").main_announcement == MA.NONSENSE
    assert resumed.snapshot() == after_no
    assert move(resumed, "d2d3").move_done
    assert ASK in resumed.possible_to_ask
    assert {"e4d3", "e4f3"} <= offered(resumed)


@pytest.mark.parametrize("after_no", [False, True])
def test_older_dutch_save_drops_ruled_out_diagonals_without_reviving_removed_tries(after_no):
    game = DutchGame()
    if after_no:
        for uci in ("e2e4", "d7d5", "g1f3", "d5e4"):
            assert move(game, uci).move_done
        assert game.ask_for(ASK).main_announcement == MA.NO_ANY
    saved = serialize_berkeley_game(game)
    saved["library_version"] = "1.8.4"
    previous = set(game.possible_to_ask)
    previous.remove(KriegspielMove(QA.COMMON, chess.Move.from_uci("a2a3")))
    saved["game_state"]["possible_to_ask"] = serialize_possible_to_ask(previous.union(game._generate_possible_pawn_captures()))
    resumed = deserialize_berkeley_game(saved)
    assert set(resumed.possible_to_ask) == previous
    assert move(resumed, "b2a3").main_announcement == MA.NONSENSE


def test_negative_notice_excludes_en_passant_and_all_capture_promotions_but_keeps_quiet_promotions():
    game = DutchGame()
    # En passant would expose the king on e1. The pawn on a7 can only advance.
    game._board = chess.Board("4r2k/P7/8/3pP3/8/8/8/4K3 w - d6 0 2")
    game._generate_possible_to_ask_list()
    capture_tries = {"e5d6", *("a7b8" + piece for piece in "qrbn")}
    quiet_promotions = {"a7a8" + piece for piece in "qrbn"}
    assert capture_tries.isdisjoint(offered(game)) and quiet_promotions <= offered(game)
    game._can_i_state = CanIState.AVAILABLE
    game._generate_possible_to_ask_list()
    assert capture_tries <= offered(game)
    assert game.ask_for(ASK).main_announcement == MA.NO_ANY
    assert capture_tries.isdisjoint(offered(game)) and quiet_promotions <= offered(game)
    for uci in capture_tries:
        assert move(game, uci).main_announcement == MA.NONSENSE
    assert move(game, "a7a8n").move_done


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
