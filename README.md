<p align="center">
  <img src="docs/cover.png" width="440" alt="A Complete Roadmap to Trade with AI in 2027. 7 Jobs for Claude, 1 for You">
</p>

# A Complete Roadmap to Trade with AI in 2027

**7 jobs for Claude, 1 for you.**

At a fund nobody does everything. Some people get the data, some have the ideas, some are paid to kill those ideas, some decide how much to risk. And 1 person signs.

Claude can do 7 of these jobs. The last one is yours.

There is a catch: Claude sounds just as sure when it's wrong. So every job here ends with a check it can't talk its way past. Either plain code, or a link you open yourself. If a check fails, you stop.

## Start

You need [Claude Code](https://code.claude.com/docs/en/quickstart) and Python 3.10 or newer.

```
git clone https://github.com/helicerat/trade-with-ai
cd trade-with-ai
claude
```

Then type `start`. Claude asks you 4 questions and takes you through the jobs 1 at a time. Close it whenever you like. Next time type `start` again and it picks up from the same place.

No Claude Code? Run `pip install -r requirements.txt`, paste the prompts below into the chat you use and run the checks yourself. On a Mac type `python3` instead of `python`.

## The map

| | Who | What they do | What you get | The check |
|:-:|---|---|---|---|
| | **You** | set the limits | `rules.md` | written before you see a number |
| 1 | Data engineer | gets the prices | `prices.csv` | `python check.py prices` |
| 2 | Researcher | turns an idea into a rule | `idea.md` | you open every link |
| 3 | Programmer | writes the rule as code | `strategy.py` | `python check.py rule` |
| 4 | Skeptic | tries to kill it | `verdict.md` | `alphadesk audit` |
| 5 | Risk manager | decides how much | `risk.md` | `python check.py size` |
| 6 | Trader | follows it for a month on paper | `orders.csv` | prices nobody has seen yet |
| 7 | Analyst | compares the month with the test | `report.md` | `python check.py live` |
| 8 | **You** | decide | `decision.md` | it's your money |

Everything lands in a folder called `work`. Git ignores it, so you can't publish it by accident.

## Before you start

Write 4 lines in `work/rules.md` by hand. Do it now, before you see a single number. After a good backtest everyone gets brave.

1. The money I can lose without changing how I live
2. The biggest drop I'd sit through, in percent
3. How many hours a week I'll really give this
4. What I won't trade

Claude can ask the questions. It doesn't get to write the answers.

**Why bother.** 2 professors went through the accounts of 66,465 US households from 1991 to 1996. The ones who traded the most made 11.4% a year. The market made 17.9%. [Trading Is Hazardous to Your Wealth](https://faculty.haas.berkeley.edu/odean/papers%20current%20versions/individual_investor_performance_final.pdf)

## 1. Data engineer

Every later job trusts this file, so be boring about it.

```
You are my data engineer. Get me daily prices for [what you want to trade], as far back
as free data goes.

Save them as work/prices.csv with 2 columns: date and close. The close must be adjusted
for splits and dividends. Put the script that downloads them in work/get_prices.py so we
can run it again tomorrow.

Then tell me where the data comes from, what is missing from it, and which 3 dates I
should look up by hand to see if it's right.

If a download fails, say so and stop. Don't fill holes and don't make up a single price.
```

**The check.** `python check.py prices` looks for holes, repeated dates and prices that got stuck, then shows you the 5 biggest days. Look 2 of them up. If the market didn't do that, throw the file away.

**Where it goes wrong.** The download fails and the file gets filled with sample prices. They look exactly like real ones.

**Learn it.** [The time series chapter](https://wesmckinney.com/book/time-series) of Python for Data Analysis, free online, by the person who started pandas.

## 2. Researcher

"Buy the dip" means 10 different things to 10 people. The researcher turns it into a rule a stranger could follow, and finds out who tried it before you.

```
You are my researcher. My idea: [1 sentence].

Turn it into a rule a stranger could follow without asking me anything. Then write
work/idea.md with 5 answers:

1. Who loses the money I make, and why would they keep doing it?
2. Who tested this before? Open every link yourself and tell me what they found, with
   the number.
3. Did it still work after it was published?
4. What result would make us drop it? Write the number now, before we test anything.
5. What is your training cutoff? You may have read how the years before it ended, so a
   test on them proves less.

Mark every line "I opened it" or "I'm guessing".
```

**The check.** Open every link. The number in `idea.md` has to be on that page.

**Where it goes wrong.** Papers that don't exist, and real papers that say something else.

**Learn it.** 2 professors took 97 ideas from finance papers and watched what happened to them later. After publication they paid 58% less. [Does Academic Research Destroy Stock Return Predictability?](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2156623)

## 3. Programmer

The rule becomes 1 small file. You don't have to read code, but you do have to understand the rule.

```
You are my programmer. Read work/idea.md.

Write work/strategy.py with 1 function, positions(prices). It says how much of my money
is in the market after each day's close, from 0 (all in cash) to 1 (all in). It may use
prices up to that day and nothing later.

Before you run anything, explain the rule back to me line by line in plain words and
wait for my yes.

Then run: python check.py rule

Add a line to work/tries.csv for every version you run, the failed ones too: date, what
changed, Sharpe.
```

**The check.** `python check.py rule` compares your rule with just holding, then tries to break it:

- **Does it know tomorrow?** The script hides the future and asks your rule again, up to 200 times. The answer has to be the same every time.
- **Does it survive you?** It trades everything 1 day late, because some day you will.
- **Is it better than monkeys?** 1,000 monkeys hold the market just as often as your rule does, on random dates. You have to beat 950 of them.

A ✕ means stop. Don't ask Claude to fix the rule until it passes. Test 14 rules that are pure luck and it's a coin flip that 1 of them gets through.

**Where it goes wrong.** The code uses a price you couldn't have known yet. The backtest looks amazing, and that's the only sign.

**Learn it.** A 7-point checklist for testing a strategy, by Rob Arnott, Campbell Harvey and Harry Markowitz, who won a Nobel for portfolio theory. [A Backtesting Protocol in the Era of Machine Learning](https://people.duke.edu/~charvey/Research/Published_Papers/P138_A_backtesting_protocol.pdf)

## 4. Skeptic

Open a new chat for this one, or type `/clear`. A chat that wrote the code will defend it.

```
You didn't write this strategy and you get paid for finding what's wrong with it. Read
work/idea.md, work/strategy.py and work/tries.csv.

Give me the 3 most likely reasons it will lose money, the worst first. For each one run
a test that could prove you wrong and show me the number.

Then count the versions in work/tries.csv and run:
alphadesk audit work/backtest.csv --tries [that number]

Write work/verdict.md: keep, drop or not enough data, and 1 sentence why. Don't suggest
fixes.
```

**The check.** [alphadesk](https://github.com/helicerat/alphadesk) is my other repo. You tell it how many versions you tried, it tells you how often luck alone would look this good.

**Where it goes wrong.** You forget to count. Take 1,000 random rules and 1 year of prices: the best one usually shows a Sharpe above 3, and it knows nothing.

**Learn it.** [The Deflated Sharpe Ratio](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf), the paper on how much of a good backtest you should take back for every extra try.

## 5. Risk manager

A good rule with too much money in it can still ruin you.

```
You are my risk manager. Read work/rules.md, then run:
python check.py size --limit [the biggest drop from rules.md]

Explain the answer in money, not percent. Show me the 3 worst days in work/backtest.csv
and what they would have done to my account.

Write work/risk.md: how much goes in, how much stays in cash, and the number at which we
stop. If my rules can't take this strategy, say so.
```

**The check.** `python check.py size --limit 15` cuts the past profit in half, plays 5,000 possible years and tells you how much to put in so that 19 years out of 20 stay inside your limit.

**What to expect.** Less than you'd like. I ran it on simply holding the whole US market: down 16% at some point in a normal year, 34% or more in 1 year out of 20. If 15% is your limit, 44% of your money goes in and the rest stays in cash.

**Learn it.** [Value at Risk](https://ocw.mit.edu/courses/18-s096-topics-in-mathematics-with-applications-in-finance-fall-2013/resources/lecture-7-value-at-risk-var-models/), lecture 7 of MIT's finance math course, free.

## 6. Trader, on paper

Claude has read how every year in your test ended. It hasn't read next month.

```
You are my trader, on paper only. No broker, no keys, no real money for 1 month.

Every trading day after the close run work/get_prices.py, then python check.py today, and
tell me what the rule wants. I'll tell you the price I could really get. Write it to
work/orders.csv: date, position, price, note.

If I skip a day, write down what I was left holding and why I skipped. Don't talk me
into a trade and don't talk me out of one.
```

**The check.** The month itself. These are the first prices that neither of you has seen.

**Where it goes wrong.** On day 9 the rule wants something that feels stupid and you skip it. Write that down too. It's the most useful line in the file.

**Learn it.** When you want code to place the paper orders for you: [Alpaca's paper account](https://docs.alpaca.markets/docs/paper-trading), free, with fake money, you only need an email.

## 7. Analyst

The month is over. Now the notes get read by someone who didn't trade it.

```
You are my analyst. Run: python check.py live

Write work/report.md, 1 page: did I follow the rule, did I get the prices the backtest
assumed, and is the result inside the range the backtest allows.

If it's inside the range, say so and stop. Don't explain a normal month and don't
suggest improvements.
```

**The check.** `python check.py live` compares every paper trade with the rule, your prices with the close, and the month with what the backtest allows.

**Where it goes wrong.** You ask why last week was bad and get a beautiful story. There is always a story.

## 8. You

Claude can't do this one. It isn't its money.

Answer 3 questions by hand in `work/decision.md`:

1. Did every check pass?
2. Can I lose the number from job 5 and still sleep?
3. Do I know who loses the money I make?

3 times yes and you can start thinking about real money. Small, and you press the buttons. Anything else is a stop. Write down 1 reason and the date you'll look again.

Stop is the usual answer. It's also the cheapest one.

## How an idea dies

"Buy the dip" as a rule: when the US stock market closes lower 3 days in a row, hold it for the next 5 days. 100 years of prices, 1 command:

```
$ python check.py rule --folder example

strategy.py   26,360 days, 1926-2026, in the market on 32% of them
0.05% cost per trade, money in cash earns nothing

                 your rule   just holding
  per year            1.9%          10.2%
  worst drop          -62%           -84%
  Sharpe              0.22           0.65

  ✓ future    with tomorrow hidden it gives the same answer on 200 of 200 days
  ✓ late      Sharpe 0.22 on time, 0.27 if you trade 1 day late
  ✕ monkeys   beats 35% of 1,000 monkeys who buy on random dates, it takes 95%
```

It made money for 100 years, and 65% of the monkeys did better. The market goes up over time, so random days make money too.

This kills 1 version of the idea on 1 market, not every dip there is. The whole folder is in [`example`](example), from the 4 lines to the decision. To run it yourself:

```
pip install -r requirements.txt
python example/get_prices.py
python check.py rule --folder example
```

## And one that's still alive

Hold the market only while it closes above its average price of the last 200 days. Put this in `example/strategy.py` and run the same command:

```python
def positions(prices):
    close = prices["close"]
    return (close > close.rolling(200).mean()).astype(float)
```

```
                 your rule   just holding
  per year           10.1%          10.2%
  worst drop          -36%           -84%
  Sharpe              0.90           0.65

  ✓ future    with tomorrow hidden it gives the same answer on 200 of 200 days
  ✓ late      Sharpe 0.90 on time, 0.83 if you trade 1 day late
  ✓ monkeys   beats 100% of 1,000 monkeys who buy on random dates
```

Every check passes. Then the skeptic gets it:

- Since 2000 it made 5.8% a year and just holding made 8.5%. What you pay for is a smaller drop, -36% instead of -55%.
- Trading used to cost a lot more. At 0.5% per trade the 10.1% turns into 7.4%.
- It's one of the most famous rules there is. Nobody knows how many versions people threw away before this one got famous, so "1 try" isn't true.

So it doesn't make you richer than holding. It might help you sleep, and that's a decision for job 8.

## Free prices

| What | Where | Watch out |
|---|---|---|
| The whole US stock market, daily since 1926 | [Kenneth French's library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), `example/get_prices.py` gets it for you | 1 to 2 months behind, no single stocks |
| Single stocks and ETFs | [yfinance](https://github.com/ranaroussi/yfinance) | for personal use only, and companies that died are mostly missing, so old tests look better than they were |
| Crypto | [Binance's public files](https://data.binance.vision/?prefix=data/spot/monthly/klines/BTCUSDT/1d/) | no key needed, only coins that traded there |

## The animal on the cover

It's the common octopus, after plate 54 of Ernst Haeckel's [Kunstformen der Natur](https://commons.wikimedia.org/wiki/File:Haeckel_Gamochonia.jpg), 1904. It has about 500 million neurons and [2/3 of them are in its arms](https://www.nhm.ac.uk/discover/octopuses-keep-surprising-us-here-are-eight-examples-how.html). An arm can taste, touch and move by itself. Where to go is up to the head.

So Claude gets the arms and you stay the head.

An octopus called [Paul](https://en.wikipedia.org/wiki/Paul_the_Octopus) also picked 8 winners out of 8 at the 2010 World Cup. Before you hire one, ask how many animals were guessing that summer. That's job 4.

## What it won't do

- Tell you what to buy
- Connect to a broker or ask for your keys
- Promise you a profit. Most ideas die at job 3 or 4, and it's cheaper to lose them there

Nothing here is financial advice.

MIT license. The price files belong to the people who publish them, so the repo downloads them and doesn't keep a copy.
