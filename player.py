import copy
import re

import game
from color import Color
from pawn import Pawn
from pawn_type import PawnType

PROMOTION_CHOICES = {
    "d": PawnType.DAME,
    "t": PawnType.TOUR,
    "f": PawnType.FOU,
    "c": PawnType.CAVALIER,
}

# We define this dictionnary to convert the board coordinates from (0,0) to a8 for example
board_square = {
    # rows
    "a": 0,
    "b": 1,
    "c": 2,
    "d": 3,
    "e": 4,
    "f": 5,
    "g": 6,
    "h": 7,
    "A": 0,
    "B": 1,
    "C": 2,
    "D": 3,
    "E": 4,
    "F": 5,
    "G": 6,
    "H": 7,
    # lines
    "1": 7,
    "2": 6,
    "3": 5,
    "4": 4,
    "5": 3,
    "6": 2,
    "7": 1,
    "8": 0,
}


class Player:
    def __init__(self, board, color: Color):
        self.en_passant_target: Pawn | None = None
        self.has_rock = False
        self.has_win = False
        self.color = color
        self.king_in_check = False
        self.king_in_checkmate = False
        self.in_stalemate = False
        self.board = board
        self.taken_pieces = []
        self.points = 0
        self.simulation_board = []
        self.simulation_points = 0
        self.simulation_taken_pieces = []
        self.king_available_moves = []
        self.king_attacked_moves = []

    def ask_promotion_choice(self):
        while True:
            choice = (
                input(
                    "Promotion ! Choisissez une pièce : Dame (d), Tour (t), Fou (f), Cavalier (c) : "
                )
                .strip()
                .lower()
            )
            if choice in PROMOTION_CHOICES:
                return PROMOTION_CHOICES[choice]
            print("Choix invalide. Entrez d, t, f ou c.")

    def is_promotion_move(self, start_pawn, end_row):
        return (
            start_pawn is not None
            and start_pawn.get_type() == PawnType.PION
            and (
                (self.color == Color.BLANC and end_row == 0)
                or (self.color == Color.NOIR and end_row == 7)
            )
        )

    def get_promotion_choices_for_move(self, move: str):
        move = move.strip()
        if not re.fullmatch(r"[a-hA-H][1-8]-[a-hA-H][1-8]", move):
            return []

        start_col = board_square[move[0]]
        start_row = board_square[move[1]]
        end_row = board_square[move[4]]
        start_pawn = self.board[start_row][start_col]

        if (
            start_pawn is not None
            and start_pawn.get_color() == self.color
            and self.is_promotion_move(start_pawn, end_row)
        ):
            return list(PROMOTION_CHOICES.values())

        return []

    def look_if_king_in_checkmate_or_stalemate(self):
        # This funtion is called before the user plays his move to check if his in checkmate or in stalemate

        self.king_attacked_squares = game.King_attacked_moves(self.board, self.color)
        self.king_available_moves = game.King_available_moves(
            self.board, self.color, self.king_attacked_squares
        )
        king_in_check_before_play = game.is_king_in_check(
            self.board, self.color, self.king_attacked_squares
        )

        # Just to make it explicit
        self.king_in_check = king_in_check_before_play

        all_legal_moves = self.get_all_legal_moves(self.board, self.color)

        if king_in_check_before_play:
            # If the king is in check before we play we check if there's a solution to avoid check and otherwise it's checkmate
            blocking_moves = self.get_checks_blocking_moves(self.board, self.color)
            # print("All legal moves:", blocking_moves)
            if blocking_moves == []:
                print("You are in checkmate")

                self.king_in_checkmate = True
                return True
        elif not king_in_check_before_play:
            if all_legal_moves == []:
                self.in_stalemate = True
                return True

    def play(self, move: str):
        # We are making a move and we check if the move is valid and if the king is in check after the move
        # We'll see if we decide not to do the simulation again in the play funtion

        if self.king_in_check:
            print(
                "Your king is in check, you must play a move that gets your king out of check"
            )

        promotion_choice = None
        move = move.strip()
        promotion_choices = self.get_promotion_choices_for_move(move)
        if promotion_choices:
            promotion_choice = self.ask_promotion_choice()

        # Start the simulation with the corresponding piece
        simulation_ok = self.test_play(move, promotion_choice)
        if not simulation_ok:
            print("Something went wrong when you played you move")
            return False
        self.king_attacked_squares = game.King_attacked_moves(
            self.simulation_board, self.color
        )
        self.king_available_moves = game.King_available_moves(
            self.simulation_board, self.color, self.king_attacked_squares
        )
        king_in_check = game.is_king_in_check(
            self.simulation_board, self.color, self.king_attacked_squares
        )

        if not king_in_check:
            # Apply the move to the actual board since it's valid and doesn't put the king in check.
            self.king_in_check = False
            # deepcopy is not working so we have to copy the board manually
            for i in range(len(self.board)):
                for j in range(len(self.board[i])):
                    self.board[i][j] = self.simulation_board[i][j]

            self.points = self.simulation_points
            self.taken_pieces = self.simulation_taken_pieces.copy()

            # print(self.board)
            return True

        elif king_in_check:
            print("King is in check, move not allowed")
            return False

    def test_play(self, move: str, promotion_choice: PawnType | None = None):
        self.simulation_board = copy.deepcopy(self.board)
        self.simulation_points = self.points
        self.simulation_taken_pieces = self.taken_pieces.copy()
        pattern = r"[a-hA-H][1-8]-[a-hA-H][1-8]"
        move = move.strip()

        if not re.fullmatch(pattern, move):
            print("Invalid format, please use the format 'a2-a3' or 'A2-A3'")
            return False

        # print("Valid move format")

        # Convert move string to coordinates
        start_col = board_square[move[0]]
        start_row = board_square[move[1]]
        end_col = board_square[move[3]]
        end_row = board_square[move[4]]
        print(start_col, start_row, end_row, end_col)

        start_pawn = self.simulation_board[start_row][start_col]
        end_pawn = self.simulation_board[end_row][end_col]

        if start_pawn is None:
            # print("No piece at starting position")
            return False

        # Check if the piece belongs to the player
        if isinstance(start_pawn, Pawn) and start_pawn.get_color() != self.color:
            print("This is not your piece, you can only play your pieces")
            return False

        mov = (end_col - start_col, end_row - start_row)
        # Track whether this move is an en passant capture.
        is_en_passant = False
        en_passant_pawn = None

        if not game.is_movement_allowed(
            self.simulation_board, mov, start_pawn, position=(start_row, start_col)
        ):
            print("Move not allowed for this piece ------------------")
            return False

        if start_pawn.get_type() == PawnType.PION:
            direction = -1 if self.color.name == "BLANC" else 1

            # Forward pawn moves must land on empty squares.
            if mov[0] == 0:
                if end_pawn is not None:
                    print("A pawn cannot move forward onto an occupied square")
                    return False

                # A two-square advance is only valid if the intermediate square is empty.
                if abs(mov[1]) == 2:
                    middle_row = start_row + direction
                    if self.simulation_board[middle_row][start_col] is not None:
                        print("A pawn cannot jump over another piece")
                        return False

            # Diagonal pawn moves are captures, including en passant on an empty destination square.
            elif abs(mov[0]) == 1 and mov[1] == direction:
                if end_pawn is None:
                    candidate = self.simulation_board[start_row][end_col]
                    # En passant is only allowed against the pawn that just advanced two squares.
                    if candidate is None:
                        print("En passant not allowed")
                        return False
                    if (
                        candidate.get_type() != PawnType.PION
                        or candidate.get_color() == self.color
                    ):
                        print("En passant not allowed")
                        return False

                    is_en_passant = True
                    en_passant_pawn = candidate
                elif end_pawn.color == self.color:
                    print("You cannot take your own piece")
                    return False
            else:
                print("Move not allowed for this pawn")
                return False

        # Check for piece at the final destination
        if end_pawn is not None and end_pawn.color == self.color:
            # print("You cannot take your own piece")
            return False

        # Detect if the move is ROCK
        is_rock = False
        is_big_rock = False

        if (
            start_pawn.get_type() == PawnType.ROI
            and abs(end_col - start_col) == 2
            and not start_pawn.has_moved
        ):
            is_rock = True
            if end_col - start_col == -2:
                is_big_rock = True
                print("Long castle detected")
            else:
                print("Short castle detected")

        # Check if rock is valid
        if is_rock:
            tower_col = 0 if is_big_rock else 7
            tower = self.simulation_board[start_row][tower_col]

            # Check if tower has moved
            if (
                tower is None
                or tower.get_type() != PawnType.TOUR
                or tower.get_color() != self.color
                or tower.get_has_moved()
            ):
                print("Castle not allowed because the tower is not valid")
                return False

            # Check if piece on the way for ROCK (Tower and King)
            direction = -1 if is_big_rock else 1

            for col in range(start_col + direction, tower_col, direction):
                if self.simulation_board[start_row][col] is not None:
                    print(
                        "Castle not allowed because there is a piece between the king and the tower"
                    )
                    return False
            king_path_to_rock = game.King_castle_moves(
                self.simulation_board, self.color, direction
            )
            for castle_square in king_path_to_rock:
                if castle_square in self.king_attacked_moves:
                    print(
                        "Castle not allowed because the king would be in check on the way"
                    )
                    return False

        # print("Valid chess move")
        # Take opponent piece if there is one
        if is_en_passant:
            print("En passant")
            # Remove the adjacent pawn captured via en passant.
            if en_passant_pawn is None:
                return False
            self.take(en_passant_pawn)
        elif not is_rock and end_pawn is not None and end_pawn.color != self.color:
            # print("You take an opponent piece")
            self.take(end_pawn)

        # Move the tower for ROCK
        if is_rock:
            tower_col = 0 if is_big_rock else 7
            new_tower_col = start_col + (-1 if is_big_rock else 1)

            self.simulation_board[start_row][new_tower_col] = self.simulation_board[
                start_row
            ][tower_col]
            self.simulation_board[start_row][tower_col] = None
            self.simulation_board[start_row][new_tower_col].set_has_moved(True)

        # Move the piece
        start_pawn.set_has_moved(True)

        self.simulation_board[end_row][end_col] = start_pawn
        self.simulation_board[start_row][start_col] = None

        is_promotion = start_pawn.get_type() == PawnType.PION and (
            (self.color == Color.BLANC and end_row == 0)
            or (self.color == Color.NOIR and end_row == 7)
        )

        if is_promotion:
            if promotion_choice is None:
                promotion_choice = PawnType.DAME
            start_pawn.set_type(promotion_choice)

        # Only a pawn that has just moved two squares can be captured en passant next turn.
        if (
            not is_promotion
            and start_pawn.get_type() == PawnType.PION
            and abs(end_row - start_row) == 2
        ):
            self.en_passant_target = start_pawn
        else:
            self.en_passant_target = None

        return True

    def take(self, taken_piece: Pawn):
        # Add points for taken piece
        self.simulation_points += taken_piece.get_points()

        # Add taken piece to the list of taken pieces
        self.simulation_taken_pieces.append(taken_piece)

        # Remove taken piece from board
        for row in self.simulation_board:
            for i in range(len(row)):
                if row[i] == taken_piece:
                    row[i] = None

    def set_pinned_pieces_to_true(self, board, color):
        for row in board:
            for piece in row:
                if piece is not None and piece.get_color() == color:
                    piece.set_is_pinned(True)

    def get_all_legal_moves(self, board, color):
        legal_moves = []
        annotated_moves = game.get_all_annotated_moves(board, color)
        # print("Annotated moves:", annotated_moves)
        for move in annotated_moves:
            promotion_choices = self.get_promotion_choices_for_move(move)

            if promotion_choices:
                move_is_legal = False
                for promotion_choice in promotion_choices:
                    if self.test_play(move, promotion_choice):
                        self.king_attacked_moves = game.King_attacked_moves(
                            self.simulation_board, self.color
                        )
                        if not game.is_king_in_check(
                            board=self.simulation_board,
                            color=self.color,
                            king_attacked_moves=self.king_attacked_moves,
                        ):
                            move_is_legal = True
                            break
                if move_is_legal:
                    legal_moves.append(move)
            else:
                if self.test_play(move):
                    self.king_attacked_moves = game.King_attacked_moves(
                        self.simulation_board, self.color
                    )
                    if game.is_king_in_check(
                        board=self.simulation_board,
                        color=self.color,
                        king_attacked_moves=self.king_attacked_moves,
                    ):
                        pass
                    else:
                        legal_moves.append(move)
        return legal_moves

    def get_checks_blocking_moves(self, board, color):
        blocking_moves = []
        annotated_moves = game.get_all_annotated_moves(board, color)
        for move in annotated_moves:
            promotion_choices = self.get_promotion_choices_for_move(move)

            if promotion_choices:
                move_blocks_check = False
                for promotion_choice in promotion_choices:
                    if self.test_play(move, promotion_choice):
                        self.king_attacked_moves = game.King_attacked_moves(
                            self.simulation_board, self.color
                        )
                        if not game.is_king_in_check(
                            board=self.simulation_board,
                            color=self.color,
                            king_attacked_moves=self.king_attacked_moves,
                        ):
                            move_blocks_check = True
                            break
                if move_blocks_check:
                    blocking_moves.append(move)
            else:
                if self.test_play(move):
                    self.king_attacked_moves = game.King_attacked_moves(
                        self.simulation_board, self.color
                    )
                    if not game.is_king_in_check(
                        board=self.simulation_board,
                        color=self.color,
                        king_attacked_moves=self.king_attacked_moves,
                    ):
                        blocking_moves.append(move)
        return blocking_moves

    def get_has_rock(self):
        return self.has_rock

    def get_en_passant_target(self):
        return self.en_passant_target

    def get_color(self):
        return self.color
