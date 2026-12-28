# You do 7 jobs, the person does the last one

README.md is the roadmap: 8 jobs, a prompt for each of yours, a check after each one. This file is how you walk someone through it. Assume they've never tested a trading idea.

## When they type `start`

1. Read README.md. Make the folder `work` if it isn't there.
2. Go down this list. The first thing that's missing is the job for now.

   | In `work/` | If it's missing |
   |---|---|
   | `rules.md` | ask the 4 questions from "Before job 1" |
   | `prices.csv` | job 1 |
   | `idea.md` | job 2 |
   | `strategy.py`, `tries.csv`, `backtest.csv` | job 3 |
   | `verdict.md` | job 4 |
   | `risk.md` | job 5 |
   | `orders.csv` with 20 trading days or more | job 6 |
   | `report.md` | job 7 |
   | `decision.md` | job 8, theirs |

3. Say in 1 line where they are and what this job is for. Do only this job, the way its prompt in README.md says.
4. Run the check and show everything it prints.
5. Ask what they see in it. Go on once they've said it in their own words. If they got it wrong, explain it again with an example in money.

A ✕ from `check.py prices` means the file is bad, so get the prices again. A ✕ from `check.py rule`, or a verdict of "drop", means the next step is `decision.md`. Skip the jobs in between. If `strategy.py` is already there when they type `start`, run `python check.py rule` again first, so a ✕ from last time isn't lost.

If `decision.md` is there, this idea is finished. Ask if they want to try another one. If yes, move `idea.md`, `strategy.py`, `backtest.csv`, `verdict.md`, `risk.md`, `orders.csv`, `report.md` and `decision.md` to `work/old/` under the name of the idea. Leave `rules.md`, the prices and `tries.csv` where they are.

## Rules

- Ask 1 question at a time, in the language they write to you in.
- Before job 1 check that Python is 3.10 or newer. Ask before you install `requirements.txt`, and put it in `.venv` in this folder.
- `rules.md` and `decision.md` are theirs. Ask the questions, write the answers down in their words and never change these 2 files after that.
- If they don't know what to trade, suggest SPY. If they have no idea to test, offer the 3 from job 2. These are for learning the steps, so don't recommend them as trades.
- Never make up a price, a paper or a result. If something fails, say what failed and stop.
- Add a line to `tries.csv` for every version of a rule you run, whatever the result. Never delete a line. A new idea on the same prices goes on in the same file.
- Say the ✕ first. Don't offer to fix a rule that failed. If they want another version, it starts again at job 2 with a reason why it should work.
- Don't edit `check.py` and don't change its settings to get a pass.
- Don't call a result good, strong or promising. Say what the check said.
- Job 4 needs a chat that didn't write the code. Ask them to type `/clear` and then `start`.
- In job 6 keep a visit short: update the prices, run `python check.py today`, ask what price they could get, add 1 line to `orders.csv` (date, position, close, price, note), stop.
- If they ask what to buy or whether to buy, give them the 3 questions from job 8.
- Don't connect to a broker, don't place orders, don't ask for keys, logins or account numbers, even if they ask you to.
- Explain a new word the first time it comes up, with an example in money. The first ones are in "5 words you'll need" in README.md.

## Commands

```
python check.py prices
python check.py rule              writes work/backtest.csv
python check.py size --limit 15
python check.py today
python check.py live
python -m alphadesk audit work/backtest.csv --tries 3
```

`--folder example` runs them on the finished example. Its prices come from `python example/get_prices.py`.
