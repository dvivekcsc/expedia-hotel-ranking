# Expedia Hotel Ranking
# Are top hotels better, or just on top?

Hotels at the top of a search page get more clicks. Is that because they're better,
or because they're on top? I used 9.9 million hotel listings from Expedia searches
to separate the two.

**[View the live dashboard]([YOUR-STREAMLIT-LINK](https://expedia-hotel-ranking-urqyuqjs43r46jqmourq7z.streamlit.app/))**

## The answer

**Position alone matters a lot.** Even when hotels were shown in random order, the
top 5 were **2.2 times as likely to be clicked** as hotels lower on the page.

| Top 5 vs. lower hotels | Click rate | Times as likely |
|---|---|---|
| **Random order** (mostly position) | 10.5% vs. 4.8% | **2.2x** |
| Random order, same star rating | 9.9% vs. 4.5% | 2.2x |
| Expedia's order (position plus better hotels) | 14.0% vs. 3.2% | 4.4x |

## Why it matters

If a site ranks hotels by clicks, the hotels already on top keep winning, partly
because they're on top. Good hotels lower down may never get a fair chance.

**My recommendation:** correct clicks for position, then A/B test a ranking that gives
more weight to stars, price, and location. The main measure would be the share of
searches that end in a booking.

## How I did it

1. **Used the random searches as an experiment.** About 30% of searches (121,546)
   showed hotels in random order, so hotels landed at the top by chance.
2. **Compared the top 5 with the rest** within each search, then averaged across
   searches.
3. **Checked whether the order was really random.** Price and location were balanced,
   but top-5 hotels had 4.3% more stars.
4. **Tested whether that changed the answer.** Comparing only hotels with the same
   star rating gave the same result: 2.2x.
5. **Estimated the size of a follow-up A/B test** for a new ranking.

## Limitations

- Random order wasn't perfectly balanced on stars, so other traits could be slightly
  uneven too.
- Searches with bookings are overrepresented, mainly in Expedia's order. Booking rates
  here aren't real-world rates and can't be compared between the two orders.
- Higher-rated, cheaper, and better-located hotels were booked more often, but that
  shows what people prefer, not what causes a booking.
- The data is from 2013, and shoppers may behave differently now.

## What's in this repository

| File | What it is |
|---|---|
| `Expedia_Search_Ranking.ipynb` | The full analysis |
| `app.py` | The Streamlit dashboard |
| `data/` | Small summary files the dashboard uses |

## Run the dashboard yourself

    pip install -r requirements.txt
    streamlit run app.py

To rerun the full analysis, download the data from
[Kaggle](https://www.kaggle.com/c/expedia-personalized-sort). The raw data isn't
included here.

**Tools:** Python, pandas, matplotlib, Altair, Streamlit

*This is a personal project and isn't affiliated with Expedia.*
