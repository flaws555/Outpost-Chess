"""Run:  python test_eval_math.py"""
from eval_math import classify, fmt_eval, move_accuracy, score_cp, softmax_shares, to_white, win_pct

assert abs(win_pct(0) - 50) < 1e-9
assert win_pct(300) > 75 and win_pct(-300) < 25
assert abs(win_pct(150) + win_pct(-150) - 100) < 1e-9          # symmetric
assert win_pct(10 ** 9) <= 100

# the same 200 cp drop matters much less when the game is already decided
assert win_pct(900) - win_pct(700) < win_pct(100) - win_pct(-100)

assert score_cp(mate=3) > score_cp(cp=5000) > score_cp(cp=0) > score_cp(mate=-3)
assert to_white({"cp": 40}, white_to_move=False) == (-40, None)
assert to_white({"mate": 2}, white_to_move=False)[1] == -2
assert fmt_eval(35) == "+0.35" and fmt_eval(-120) == "-1.20"
assert fmt_eval(0, mate=3) == "+M3" and fmt_eval(0, mate=-2) == "-M2" and fmt_eval(0, mate=0) == "#"

assert classify(0) == "Best" and classify(1) == "Excellent" and classify(4) == "Good"
assert classify(7) == "Inaccuracy" and classify(15) == "Mistake" and classify(30) == "Blunder"
assert classify(3, is_best=True) == "Best"
assert classify(25, is_best=True) == "Blunder"     # engine's first choice, but the position collapsed

assert move_accuracy(0) > 99.9 and move_accuracy(50) < 15
assert all(move_accuracy(a) >= move_accuracy(a + 1) for a in range(100))

w = softmax_shares([60.0, 58.0, 40.0])
assert abs(sum(w) - 1) < 1e-9 and w[0] > w[1] > w[2]
assert softmax_shares([]) == []

print("eval_math OK")
