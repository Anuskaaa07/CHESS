import tkinter as tk
from tkinter import font, simpledialog
from ChessEngine import GameState
from ChessAI import choose

SIZE = 80

SYMBOLS = dict(zip(
    'KQRBNPkqrbnp',
    '♔♕♖♗♘♙♚♛♜♝♞♟'
))


class ChessGUI:
    def __init__(self, root):
        self.root = root
        root.title('Scratch Chess')

        self.gs = GameState()
        self.selected = None
        self.ai = False
        self.job = None

        families = set(font.families(root))

        family = next(
            (f for f in (
                'Segoe UI Symbol',
                'Apple Symbols',
                'DejaVu Sans',
                'Arial Unicode MS'
            ) if f in families),
            'TkDefaultFont'
        )

        self.piece_font = (family, -62)

        self.canvas = tk.Canvas(
            root,
            width=640,
            height=640,
            highlightthickness=0
        )

        self.canvas.pack()
        self.canvas.bind('<Button-1>', self.click)

        self.status = tk.StringVar()
        tk.Label(
            root,
            textvariable=self.status
        ).pack(pady=4)

        controls = tk.Frame(root)
        controls.pack(pady=4)

        self.ai_button = tk.Button(
            controls,
            text='AI OFF',
            command=self.toggle_ai
        )

        self.ai_button.pack(side='left')

        tk.Button(
            controls,
            text='Undo (Z)',
            command=self.undo
        ).pack(side='left')

        tk.Button(
            controls,
            text='Reset (R)',
            command=self.reset
        ).pack(side='left')

        for key, action in [
            ('a', self.toggle_ai),
            ('z', self.undo),
            ('r', self.reset)
        ]:
            root.bind(
                '<KeyPress-' + key + '>',
                lambda event, fn=action: fn()
            )

        self.refresh()

    def refresh(self):
        self.moves = self.gs.get_valid_moves()
        result = self.gs.status()
        check = self.gs.in_check()

        self.canvas.delete('all')

        targets = {
            m.end for m in self.moves
            if m.start == self.selected
        }

        for r in range(8):
            for c in range(8):

                x, y = c * SIZE, r * SIZE
                piece = self.gs.board[r][c]

                color = (
                    '#eeeed2'
                    if (r + c) % 2 == 0
                    else "#6893A0"
                )

                if check and piece == (
                    'K' if self.gs.turn == 'w' else 'k'
                ):
                    color = '#e53935'

                self.canvas.create_rectangle(
                    x, y,
                    x + SIZE, y + SIZE,
                    fill=color,
                    outline=''
                )

                if self.selected == (r, c):
                    self.canvas.create_rectangle(
                        x + 2, y + 2,
                        x + SIZE - 2,
                        y + SIZE - 2,
                        outline='yellow',
                        width=4
                    )

                if (r, c) in targets:
                    self.canvas.create_oval(
                        x + 30, y + 30,
                        x + 50, y + 50,
                        fill="#303c5b",
                        outline=''
                    )

                if piece != '.':
                    self.canvas.create_text(
                        x + 40,
                        y + 40,
                        text=SYMBOLS[piece],
                        font=self.piece_font,
                        fill='black'
                    )

        turn = (
            'White'
            if self.gs.turn == 'w'
            else 'Black'
        )

        self.status.set(
            result or (
                turn + ' to move'
                + (' — Check' if check else '')
            )
        )

        if (
            self.ai
            and self.gs.turn == 'b'
            and not result
            and self.job is None
        ):
            self.job = self.root.after(
                100, self.ai_move
            )

    def click(self, event):

        if self.gs.status() or (
            self.ai and self.gs.turn == 'b'
        ):
            return

        r = event.y // SIZE
        c = event.x // SIZE

        if not (0 <= r < 8 and 0 <= c < 8):
            return

        if self.gs.color(
            self.gs.board[r][c]
        ) == self.gs.turn:

            self.selected = (
                None
                if self.selected == (r, c)
                else (r, c)
            )

        elif self.selected is not None:

            matches = [
                m for m in self.moves
                if m.start == self.selected
                and m.end == (r, c)
            ]

            if len(matches) > 1:

                answer = simpledialog.askstring(
                    'Promotion',
                    'Choose Q, R, B or N:',
                    parent=self.root
                )

                if answer is None:
                    return

                matches = [
                    m for m in matches
                    if m.promotion ==
                    answer.strip().lower()
                ]

                if not matches:
                    return

            if matches:
                self.gs.make_move(matches[0])

            self.selected = None

        self.refresh()

    def cancel_ai(self):

        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

    def ai_move(self):

        self.job = None

        if (
            self.ai
            and self.gs.turn == 'b'
            and not self.gs.status()
        ):

            move = choose(self.gs, 3, 1.5)

            if move:
                self.gs.make_move(move)

        self.refresh()

    def toggle_ai(self):

        self.cancel_ai()
        self.ai = not self.ai

        self.ai_button.config(
            text='AI ON' if self.ai else 'AI OFF'
        )

        self.selected = None
        self.refresh()

    def undo(self):

        self.cancel_ai()
        self.gs.undo_move()

        if self.ai and self.gs.turn == 'b':
            self.gs.undo_move()

        self.selected = None
        self.refresh()

    def reset(self):

        self.cancel_ai()
        self.gs = GameState()
        self.selected = None
        self.refresh()


def main():
    root = tk.Tk()
    ChessGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()