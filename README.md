# Outpost

**See chess the way real players see it.** Outpost is a Windows chess analysis app that shows the moves
*humans at your rating* actually play, not just the engine's perfect line, with arrows drawn right
on the board, including boards in other windows on your screen.

### **[Get Outpost on Gumroad →](https://homicidesteam.gumroad.com/)**

Available as a **1 day**, **1 week**, **1 month** or **lifetime** license.

![Outpost: Maia 1400 and opening-book arrows with move predictions](screenshots/analyze.png)

## What it does

**Human move predictions.** Pick any rating from 1200 to 1900. Outpost uses the Maia neural networks,
trained on millions of real online games, to show which moves players at that level are most likely
to play, with a percentage for each. Turn on several ratings at once to compare them. Each one has its
own colour, and thicker arrows mean likelier moves.

**Engine evaluation.** Stockfish shows the objectively best moves and an eval bar, getting deeper as it
thinks.

**Opening book.** See book moves as you play through an opening, and switch between your own Polyglot
(.bin) books.

**Screen overlay: analyse any board on your screen.** Select a chess board in another window and
Outpost reads the position live and draws its arrows on top of it, in a transparent overlay that never
gets in the way of your clicks. It works out which side is which and whose move it is by itself.
Calibrate once and it's remembered.

Chess Autoplay

The Chess Autoplay feature allows users to automatically play chess games while using the overlay feature. It seamlessly integrates with the overlay, enabling users to automate their moves without needing to interact directly with the chessboard. The feature detects the current game state and executes legal moves automatically, providing a smooth and convenient experience while the overlay is active. This allows users to explore automated gameplay without interrupting their normal use of the overlay.

Where you can use it within chess.com and lichess rules:
- analysis boards and game reviews on chess.com or lichess;
- your own finished games, studies, and positions you set up yourself;
- streams, videos and broadcasts you're watching.

Not during your own live games, correspondence or daily games, or puzzles on those sites: both ban outside
help there, and can close your account for it.

**Game review.** Load or paste a PGN and every move gets a label from Best to Blunder, with an accuracy
score for each player, an eval graph, the better move shown as an arrow, and how likely each rating
level was to play each move. Export it as an annotated PGN.

**Practice mode.** Play against a human-like opponent at any rating from 1200 to 1900, with chess clocks
(1+0 up to 30+0), take-backs, and a review when the game ends.

## Getting started

1. Buy a license on **[Gumroad](https://homicidesteam.gumroad.com/)**. The installer and your license
   key are on your Gumroad receipt straight away.
2. Run the Outpost installer.
3. Paste your key into the activation screen. Time-limited licenses start counting from this moment,
   not from when you bought them.

**Requirements:** Windows 10 or 11 (64-bit). You need the internet to activate, and the app checks your
license when it starts; it keeps working offline for up to 3 days. Each key works on one PC.

**Fair play:** Outpost is built for study, review and practice. Using any analysis help, including the
screen overlay, during your own games on chess.com, lichess or other sites breaks their rules.

---

## How it's built

<details>
<summary>Technical overview (architecture, algorithms, testing)</summary>

```mermaid
flowchart LR
    subgraph Input
        S[Screen capture<br/>Win32 GDI] --> V[Board recognition<br/>NumPy, no ML]
        U[Built-in board / PGN]
    end
    V --> T[Position tracker<br/>reconciles frames with legal moves]
    U --> A
    T --> A[Analysis dispatcher<br/>threads, per-engine locks]
    A --> M[lc0 + Maia nets<br/>UCI subprocesses]
    A --> F[Stockfish<br/>streaming multi-PV]
    A --> B[Polyglot book]
    M & F & B --> R[Arrows, eval bar,<br/>move lists]
    R --> O[Click-through overlay<br/>on the other window]
```

**Stack:** Python 3, Tkinter/ttk with a custom dark theme, NumPy, Pillow and python-chess. It talks the UCI
protocol to lc0 and Stockfish, calls Win32 through ctypes (GDI capture, the DWM dark title bar), is
compiled to native code with Nuitka, and installs with Inno Setup.

- **Board recognition without machine learning.** After one calibration with the starting position,
  Outpost learns each piece's silhouette and classifies squares by shape. A full read takes about 9 ms,
  about 2 ms after a move, and identical frames are skipped. It works with any board theme or piece set.
- **Exact grid alignment** ([`samples/grid_align`](samples/grid_align)). A hand-drawn selection is
  snapped onto the real grid by scoring about 2,000 candidate grids in one vectorised NumPy pass.
  On 80 test boards, including scaled and anti-aliased ones, the error after alignment was 0 px.
- **Evaluation people can read** ([`samples/eval_math`](samples/eval_math)). Move labels and accuracy
  are based on lost winning chances rather than raw centipawns.
- **Licensing** ([`samples/ed25519`](samples/ed25519)). The owner key is signed with Ed25519,
  implemented in pure Python from RFC 8032. Customer keys are checked against Gumroad's license API
  using only its public endpoint, so no secret ships inside the app.
- **Engines that keep working.** Engines start in the background when the app opens, each has its own
  lock, a crashed engine restarts itself, and Stockfish runs at low priority so it never slows down the
  Maia predictions.
- **Testing without the real environment.** The tests use synthetic board images, fake UCI engines,
  fake licence servers and stand-in modules that drive the real application code.

| Sample | What it shows | Run |
|---|---|---|
| [`samples/ed25519`](samples/ed25519) | Ed25519 signatures in pure Python | `python test_ed25519.py` |
| [`samples/grid_align`](samples/grid_align) | Snapping a selection onto a board's grid | `python demo.py` (numpy, Pillow) |
| [`samples/eval_math`](samples/eval_math) | Winning chances, move labels, accuracy | `python test_eval_math.py` |

</details>

## About

Made by [flaws555](https://github.com/flaws555). Human move predictions use the
[Maia Chess](https://github.com/CSSLab/maia-chess) networks, run with
[Leela Chess Zero](https://github.com/LeelaChessZero/lc0); evaluation by [Stockfish](https://stockfishchess.org).

Outpost itself is proprietary; this repository holds a showcase and a few MIT-licensed code samples
(see [LICENSE](LICENSE)).
