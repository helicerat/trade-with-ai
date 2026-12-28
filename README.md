<p align="center">
  <img src="docs/cover.png" width="440" alt="A Complete Roadmap to Trade with AI in 2027. From Your First Idea to Your First Trade">
</p>

# A Complete Roadmap to Trade with AI in 2027

**From your first idea to your first trade.**

This is a way to test a trading idea before you put money on it. You bring the idea, Claude does the work, and small scripts check Claude.

In an investment fund, different people get the prices, write the code, look for reasons the idea won't work and decide how much money to risk. Here Claude does 7 of those jobs. The 8th one, saying yes or no, is yours.

Claude sounds just as sure when it's wrong as when it's right. So each of its jobs ends with a check it can't argue with: a script, a link you open yourself, or a month of new prices. If a check fails, you stop.

## What a check looks like

Take "buy the dip". Written as a rule, it says: when the US stock market closes lower 3 days in a row, buy it and hold for 5 days. Here is that rule on 100 years of prices ([Sharpe and other new words](#5-words-youll-need) are explained below):

```
$ python check.py rule --folder example

                 your rule   just holding
  per year            1.9%          10.2%
  worst drop          -62%           -84%
  Sharpe              0.22           0.65

  ✓ future    with tomorrow hidden it gives the same answer on 200 of 200 days
  ✓ late      Sharpe 0.22 on time, 0.27 if you trade 1 day late
  ! holding   just holding made more money and had a better Sharpe
  ✕ monkeys   beats 35% of 1,000 monkeys who buy on random dates, needs 95%
```

The rule made 1.9% a year. Buying once and never selling made 10.2%.

Then the script sent in 1,000 monkeys. They own the market as often as the rule does, but on random dates, and 641 of them did better. So waiting for 3 red days was no better than picking dates at random. The idea stops here, before it costs you money.

## Start

You need [Claude Code](https://code.claude.com/docs/en/quickstart), which comes with a paid Claude plan, [Python](https://www.python.org/downloads/) 3.10 or newer and [git](https://git-scm.com/downloads). In a terminal:

```
git clone https://github.com/helicerat/trade-with-ai
cd trade-with-ai
claude
```

Then type `start`. Claude asks you 4 questions and takes you through the jobs in order. You can close it at any point. When you come back, type `start` again and it goes on from the same job.

**No terminal?** Press the green Code button at the top of this page, choose Download ZIP and unpack it. Open the folder in the Code tab of the [Claude desktop app](https://code.claude.com/docs/en/desktop-quickstart) and type `start`. You don't need git for this, but you do need Python.

**No Claude Code?** Paste the prompts below into any chat. You'll have to save the files and run the scripts yourself. Begin with `pip install -r requirements.txt`, and on a Mac type `python3` instead of `python`.

## 5 words you'll need

- **Rule.** An idea written so exactly that a stranger could follow it. "Buy the dip" isn't a rule yet. "Buy after 3 red days, sell 5 days later" is.
- **Backtest.** Running a rule on old prices to see how it would have done.
- **Drop.** How far your money falls from its highest point. $1,000 that turns into $700 is a 30% drop, even if it comes back later.
- **Sharpe.** Profit compared with how bumpy the ride was. Higher is better. Holding the US market for 100 years gives 0.65. If your backtest shows 3, look for a mistake first.
- **On paper.** Trades you write down but don't make. No money moves.

## The jobs

| | Who | What they do | File | Check |
|:-:|---|---|---|---|
| | **You** | set your limits | `rules.md` | |
| 1 | Data engineer | gets the prices | `prices.csv` | `check.py prices` |
| 2 | Researcher | turns your idea into a rule | `idea.md` | you open every link |
| 3 | Programmer | turns the rule into code | `strategy.py` | `check.py rule` |
| 4 | Skeptic | looks for reasons it will lose | `verdict.md` | `alphadesk audit` |
| 5 | Risk manager | decides how much money goes in | `risk.md` | `check.py size` |
| 6 | Trader | follows the rule for a month on paper | `orders.csv` | the month itself |
| 7 | Analyst | compares the month with the backtest | `report.md` | `check.py live` |
| 8 | **You** | say yes or no | `decision.md` | |

The files are saved in a folder called `work` on your computer. Git skips that folder, so they won't end up on GitHub.

Job 6 takes a month, with 1 short visit a day. Do the rest at your own pace.

## Before job 1

Write 4 answers in `work/rules.md` before you see any results. Once a backtest looks good, it's hard to be honest about them.

1. How much money can I lose without changing how I live?
2. What's the biggest drop I could sit through without selling, in percent?
3. How many hours a week do I have for this?
4. What won't I trade?

If you typed `start`, Claude asks you these and saves what you say.

**Read:** [Trading Is Hazardous to Your Wealth](https://faculty.haas.berkeley.edu/odean/papers%20current%20versions/individual_investor_performance_final.pdf). Brad Barber and Terrance Odean looked at 66,465 US households from 1991 to 1996. The ones who traded the most made 11.4% a year. The market made 17.9%.

## 1. Data engineer

First you need prices. Every other job uses them, so a mistake here spoils everything after it.

```
You are my data engineer. Get me daily prices for [what you want to trade], as far back
as free data goes.

Save them as work/prices.csv with 2 columns: date and close. The close must be adjusted
for splits and dividends. Put the script that downloads them in work/get_prices.py so we
can run it again tomorrow.

Then run python check.py prices and show me everything it prints.

Tell me where the data comes from, what is missing from it, and which 3 dates I should
look up by hand to see if it's right.

If a download fails, say so and stop. Don't fill holes and don't make up a single price.
```

Not sure what to put in the brackets? `SPY` works. It's a fund that owns about 500 of the biggest US companies, and its prices are free back to 1993.

"Adjusted" is there for a reason. When a stock splits 2 for 1, its price halves overnight and nobody loses anything. In a raw file that looks like a 50% crash.

**Check:** the script looks for holes in the dates, repeated days and prices that stopped moving. Then it shows the 5 biggest days. Look 2 of them up. If the market didn't move like that, delete the file.

**Watch out:** when a download fails, Claude may fill the file with sample prices. They look like real ones.

**Read:** [the time series chapter](https://wesmckinney.com/book/time-series) of Python for Data Analysis. It's free online, and Wes McKinney, who wrote it, also started pandas, the tool Claude will use here.

## 2. Researcher

Your idea becomes a rule, and you find out who tried it before you.

No idea yet? Take a famous one:

- own the market only while it's above its average of the last 200 days
- sell in May and come back in November
- buy on the last day of every month and sell 3 days later

```
You are my researcher. My idea: [1 sentence].

Turn it into a rule a stranger could follow without asking me anything. Then write
work/idea.md with 5 answers:

1. Who loses the money I make, and why would they keep doing it?
2. Who tested this before? Open every link yourself before you list it, and tell me what
   they found, with the number.
3. Did it still work after it was published?
4. What result would make us drop it? Write the number now, before we test anything.
5. What is your training cutoff? You may have read how the years before it ended, so a
   test on them proves less.

Mark every line "I opened it" or "I'm guessing".
```

Question 1 matters most. If nobody has a reason to keep losing that money to you, the profit goes away once other people find it.

**Check:** open every link and find the number on the page.

**Watch out:** Claude can name a paper that doesn't exist, or get a real one wrong.

**Read:** [Does Academic Research Destroy Stock Return Predictability?](https://afajof.org/issue/volume-71-issue-1/) It's the 4th title on that page. David McLean and Jeffrey Pontiff followed 97 published ideas. After publication the profit was 58% lower.

## 3. Programmer

The rule becomes code. You don't have to read the code, but you do have to understand the rule.

```
You are my programmer. Read work/idea.md.

Write work/strategy.py with 1 function, positions(prices). It says how much of my money
is in the market after each day's close, from 0 (all in cash) to 1 (all in). It may use
prices up to that day and nothing later.

Before you run anything, explain the rule back to me line by line in plain words and
wait for my yes.

Then run python check.py rule and show me everything it prints.

Add a line to work/tries.csv for every version you run, the failed ones too: date, what
changed, Sharpe.
```

**Check:** the script asks 4 questions:

1. **Does it look into the future?** The script hides tomorrow's prices and asks your rule again, up to 200 times. If an answer changes, the rule was cheating.
2. **Does it still work 1 day late?** Some day you'll be late.
3. **Is it better than holding?** Holding means you buy once and never sell.
4. **Does it beat the monkeys?** It has to do better than 950 of the 1,000.

A `!` means look closer and a `✕` means stop. Don't let Claude keep changing the rule to get a pass. The monkey check lets about 1 useless rule in 20 through by luck, so after 14 useless rules the odds are 50/50 that at least 1 got through.

**Watch out:** if the backtest looks amazing, the code may be using a price nobody knew yet. That's what question 1 is for.

**Read:** [A Backtesting Protocol in the Era of Machine Learning](https://people.duke.edu/~charvey/Research/Published_Papers/P138_A_backtesting_protocol.pdf), a 7-point checklist by Rob Arnott, Campbell Harvey and Harry Markowitz, who won a Nobel for portfolio theory.

## 4. Skeptic

Type `/clear` before this job, or open a new chat, so Claude isn't judging its own work.

```
You didn't write this strategy and you get paid for finding what's wrong with it. Read
work/idea.md, work/strategy.py and work/tries.csv.

Give me the 3 most likely reasons it will lose money, the worst first. For each one run
a test that could prove you wrong and show me the number.

Then count the versions in work/tries.csv and run:
python -m alphadesk audit work/backtest.csv --tries [that number]

Write work/verdict.md: keep, drop or not enough data, and 1 sentence why. Don't suggest
fixes.
```

**Check:** the last command runs [alphadesk](https://github.com/helicerat/alphadesk), my other repo. You tell it how many versions you tried, and it tells you how often pure luck would look this good.

**Watch out:** people forget to count the versions that failed. Test 1,000 random rules on 1 year of prices and the best one usually shows a Sharpe above 3. It's still random.

**Read:** [The Deflated Sharpe Ratio](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf) by David Bailey and Marcos Lopez de Prado. It shows how to mark down a good result when you tried many versions. Heavy on math.

## 5. Risk manager

A good rule can still ruin you if you put in too much money.

```
You are my risk manager. Read work/rules.md, then run:
python check.py size --limit [the biggest drop from rules.md]

Explain the answer in dollars. Show me the 3 worst days in work/backtest.csv
and what they would have done to my account.

Write work/risk.md: how much goes in, how much stays in cash, and the number at which we
stop. If this strategy doesn't fit my rules, say so.
```

**Check:** the script assumes the future will pay half as much as the past. It cuts the past into months, shuffles them into 5,000 possible years and finds the amount where 19 years out of 20 stay inside your limit.

For scale, I ran it on the whole US market, just holding: down 16% at some point in a normal year, down 34% or more in 1 year out of 20. With a limit of 15% you'd put in 44% of your money and keep the rest in cash.

**Watch out:** the script only knows the bad years in your file. The next one can be worse.

**Read:** [Value at Risk](https://ocw.mit.edu/courses/18-s096-topics-in-mathematics-with-applications-in-finance-fall-2013/resources/lecture-7-value-at-risk-var-models/), lecture 7 of a free MIT course on math in finance. It's about how banks put a number on a bad day.

## 6. Trader, on paper

Old prices aren't a fair test for Claude, because it has read how 2008 and 2020 ended. It hasn't read next month. So for 1 month you follow the rule without money.

```
You are my trader, on paper only. No broker, no keys, no real money for 1 month.

Every trading day after the close run work/get_prices.py, then python check.py today, and
tell me what the rule wants. I'll tell you the price I could get. Write it to
work/orders.csv: date, position, close, price, note.

If I skip a day, write down what I was left holding and why I skipped. Don't talk me
into a trade and don't talk me out of one.
```

**Check:** there's no script for this one. The month is the test.

**Watch out:** one day the rule will ask for something that feels stupid, and you'll skip it. Write that down. If you skip on paper, you'll skip with money too.

**Read:** [Alpaca's paper account](https://docs.alpaca.markets/docs/paper-trading), if you'd like code to place the paper orders for you. It's free and all you need is an email.

## 7. Analyst

The month is over. Did you do what the rule said, and did it go the way the backtest said?

```
You are my analyst. Run python check.py live and show me everything it prints.

Write work/report.md, 1 page: did I follow the rule, did I get the prices the backtest
assumed, and is the result inside the range the backtest allows.

If it's inside the range, say so and stop. Don't explain a normal month and don't
suggest improvements.
```

**Check:** the script counts the days you didn't follow the rule, compares your prices with the close, and tells you if a month like yours is normal for this rule.

**Watch out:** if you ask Claude why last week was bad, it will find a reason. It would find one for a random week too.

## 8. You

Claude can't do this one, because it isn't Claude's money. Write 3 answers in `work/decision.md`:

1. Did every check pass?
2. Can I lose the amount from job 5 and still sleep?
3. Do I know who loses the money I make?

If all 3 are yes, you can think about real money. Start small and place the trades yourself. If not, stop. Either way, write down 1 reason and the date you'll look again.

Expect most ideas to end with a stop. You lose some time and keep the money.

## An idea that passed

Own the market only while it closes above its average of the last 200 days. When it closes below, stay in cash. Put this in `example/strategy.py`:

```python
def positions(prices):
    close = prices["close"]
    return (close > close.rolling(200).mean()).astype(float)
```

And run the same check:

```
                 your rule   just holding
  per year           10.1%          10.2%
  worst drop          -36%           -84%
  Sharpe              0.90           0.65

  ✓ future    with tomorrow hidden it gives the same answer on 200 of 200 days
  ✓ late      Sharpe 0.90 on time, 0.83 if you trade 1 day late
  ✓ holding   less money than just holding, but a better Sharpe
  ✓ monkeys   beats 100% of 1,000 monkeys who buy on random dates
```

It passes. The profit is about the same as holding, and the worst drop is 36% instead of 84%. Then the skeptic gets to work:

- Since 2000 the rule made 5.8% a year and holding made 8.5%.
- On SPY, where the prices start in 1993, the same rule beats 94% of the monkeys and fails.
- For most of those 100 years trading cost a lot more than it does now. At 0.5% per trade the rule makes 7.4% a year.
- The rule is famous. Nobody knows how many other versions people tried and threw away, so you can't say how much of this is luck.

So it won't make you richer than holding, but it can make a crash easier to sit through. Is that worth it to you? That's job 8.

## Run the examples

```
pip install -r requirements.txt
python example/get_prices.py
python check.py rule --folder example
```

The [`example`](example) folder has everything for "buy the dip", from the 4 answers to the decision.

## Free prices

| What | Where | Watch out |
|---|---|---|
| The whole US stock market, daily since 1926 | [Kenneth French's library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html). `example/get_prices.py` gets it for you | 1 to 2 months behind, no single stocks |
| Single stocks and funds like SPY | [yfinance](https://github.com/ranaroussi/yfinance) | personal use only. Most companies that died are missing, so old results look better than they should |
| Crypto | [Binance's public files](https://data.binance.vision/?prefix=data/spot/monthly/klines/BTCUSDT/1d/) | only coins that trade on Binance |

## The animal on the cover

It's a common octopus, drawn after plate 54 of Ernst Haeckel's [Kunstformen der Natur](https://commons.wikimedia.org/wiki/File:Haeckel_Gamochonia.jpg) (1904).

An octopus has about 500 million neurons, and [2/3 of them are in its arms](https://www.nhm.ac.uk/discover/octopuses-keep-surprising-us-here-are-eight-examples-how.html). Each arm can taste, touch and move on its own, while the head decides where to go. Here Claude is the arms and you are the head.

Another octopus, [Paul](https://en.wikipedia.org/wiki/Paul_the_Octopus), picked the winner in 8 matches out of 8 at the 2010 World Cup. Before you hire an octopus, ask how many other animals were guessing that summer. That's job 4.

## What it doesn't do

- It doesn't tell you what to buy.
- It doesn't connect to a broker and doesn't ask for your keys.
- It doesn't promise a profit. This isn't financial advice.

MIT license. The scripts download prices from the people who publish them, and this repo doesn't store any.
