"""Turning engine scores into things people understand: winning chances, move
labels (Best ... Blunder), per-move accuracy, and arrow thickness.

Raw centipawn differences mislead: losing 200 cp when already +900 changes
nothing, losing 200 cp at 0.00 can decide the game. So everything here works on
winning chances (a logistic curve over centipawns, the same curve lichess uses),
and a move's cost is how many percentage points of winning chances it gave away.
"""
import math

MATE_CP = 100000


def win_pct(cp):
    """Centipawns -> winning chances 0..100 for the side the score favours
    (the same curve lichess uses)."""
    cp = max(-MATE_CP, min(MATE_CP, cp))
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)


def score_cp(cp=None, mate=None):
    """UCI score -> a single number in centipawns (mates become huge values)."""
    if mate is not None:
        if mate > 0:
            return MATE_CP - mate
        return -(MATE_CP - abs(mate))          # mate 0 = side to move is mated
    return int(cp or 0)


def to_white(info, white_to_move):
    """(cp, mate) from White's point of view for one parsed info dict."""
    cp = score_cp(info.get("cp"), info.get("mate"))
    mate = info.get("mate")
    if not white_to_move:
        cp = -cp
        mate = -mate if mate is not None else None
    return cp, mate


def fmt_eval(cp, mate=None):
    """White-perspective score as text: +0.35, -1.20, +M3, -M2, #."""
    if mate is not None:
        if mate == 0:
            return "#"
        return ("+" if mate > 0 else "-") + f"M{abs(mate)}"
    if abs(cp) >= MATE_CP - 1000:
        return "+M" if cp > 0 else "-M"
    return f"{cp / 100:+.2f}"


def classify(loss, is_best=False):
    """Move quality from the winning-chances lost (in percentage points)."""
    if loss <= 0 or (is_best and loss < 5):      # matching the engine's top move only counts
        return "Best"                           # as "Best" if the evaluation didn't swing
    if loss < 2:
        return "Excellent"
    if loss < 5:
        return "Good"
    if loss < 10:
        return "Inaccuracy"
    if loss < 20:
        return "Mistake"
    return "Blunder"


def move_accuracy(loss):
    """0..100 accuracy of one move (lichess-style curve on winning-chance loss)."""
    return max(0.0, min(100.0, 103.1668 * math.exp(-0.04354 * max(0.0, loss)) - 3.1669))


def softmax_shares(win_pcts, temperature=5.0):
    """Turn per-line winning chances into arrow weights that sum to 1."""
    if not win_pcts:
        return []
    top = max(win_pcts)
    w = [math.exp((p - top) / temperature) for p in win_pcts]
    total = sum(w)
    return [x / total for x in w]
