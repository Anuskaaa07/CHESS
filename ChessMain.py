
import pygame as p
from ChessEngine import GameState
from ChessAI import choose
import platform


def main():
    p.init()

    screen = p.display.set_mode((640, 690))
    p.display.set_caption("Chess Game")
    clock = p.time.Clock()

    if platform.system() == "Darwin":
        font = p.font.SysFont("Apple Symbols", 62)
    else:
        font = p.font.SysFont("Segoe UI Symbol", 62)

    small = p.font.SysFont("Arial", 20)

    symbols = dict(zip(
        'KQRBNPkqrbnp',
        '♔♕♖♗♘♙♚♛♜♝♞♟'
    ))

    gs = GameState()
    selected = None
    ai = False
    pending = []
    running = True

    while running:
        moves = gs.get_valid_moves()
        status = gs.status()

        for e in p.event.get():

            if e.type == p.QUIT:
                running = False

            elif e.type == p.KEYDOWN:

                if e.key == p.K_r:
                    gs = GameState()
                    selected = None
                    pending = []

                elif e.key == p.K_z:
                    gs.undo_move()

                    if ai and gs.turn == 'b':
                        gs.undo_move()

                    selected = None
                    pending = []

                elif e.key == p.K_a:
                    ai = not ai
                    selected = None
                    pending = []

                elif pending and e.unicode.lower() in ('q', 'r', 'b', 'n'):
                    for m in pending:
                        if m.promotion == e.unicode.lower():
                            gs.make_move(m)
                            break

                    pending = []
                    selected = None

            elif (
                e.type == p.MOUSEBUTTONDOWN
                and e.button == 1
                and not status
                and not pending
                and not (ai and gs.turn == 'b')
            ):

                c = e.pos[0] // 80
                r = e.pos[1] // 80

                if r >= 8:
                    continue

                if gs.color(gs.board[r][c]) == gs.turn:
                    selected = (r, c) if selected != (r, c) else None

                elif selected:
                    matches = [
                        m for m in moves
                        if m.start == selected and m.end == (r, c)
                    ]

                    if len(matches) > 1:
                        pending = matches

                    elif matches:
                        gs.make_move(matches[0])
                        selected = None

                    else:
                        selected = None

        # AI move
        if running and ai and gs.turn == 'b' and not gs.status():
            m = choose(gs, 3, 1.5)

            if m:
                gs.make_move(m)

        moves = gs.get_valid_moves()
        status = gs.status()

        # Draw chessboard
        for r in range(8):
            for c in range(8):

                rect = p.Rect(c * 80, r * 80, 80, 80)
                piece = gs.board[r][c]

                p.draw.rect(
                    screen,
                    p.Color(
                        '#eeeed2' if (r + c) % 2 == 0
                        else '#769656'
                    ),
                    rect
                )

                if (
                    piece == ('K' if gs.turn == 'w' else 'k')
                    and gs.in_check()
                ):
                    p.draw.rect(
                        screen,
                        p.Color('#e53935'),
                        rect
                    )

                if selected == (r, c):
                    p.draw.rect(
                        screen,
                        p.Color('yellow'),
                        rect,
                        4
                    )

                if any(
                    m.start == selected and m.end == (r, c)
                    for m in moves
                ):
                    p.draw.circle(
                        screen,
                        p.Color('#a4c639'),
                        rect.center,
                        10
                    )

                if piece != '.':
                    text = font.render(
                        symbols[piece],
                        True,
                        p.Color('black')
                    )

                    screen.blit(
                        text,
                        text.get_rect(center=rect.center)
                    )

        # Bottom information panel
        p.draw.rect(
            screen,
            p.Color('#222222'),
            (0, 640, 640, 50)
        )

        message = (
            'Promote: Q / R / B / N'
            if pending
            else status or (
                'White' if gs.turn == 'w' else 'Black'
            ) + ' to move'
        )

        screen.blit(
            small.render(message, True, p.Color('white')),
            (8, 641)
        )

        screen.blit(
            small.render(
                'A: AI ' + ('ON' if ai else 'OFF')
                + '   Z: Undo   R: Reset',
                True,
                p.Color('white')
            ),
            (8, 665)
        )

        p.display.flip()
        clock.tick(30)

    p.quit()


if __name__ == '__main__':
    main()
