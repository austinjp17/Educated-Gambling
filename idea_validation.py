import vectorbt as vbt
import numpy as np
import pandas as pd


def delayed_exit(entries: pd.Series, delay: int) -> pd.Series:
    """
    Returns exit signals exactly `delay` bars after entries.
    Exits beyond the data length are ignored.
    """
    n = len(entries)
    exits = np.zeros(n, dtype=bool)
    entry_idx = np.where(entries.values)[0]

    for idx in entry_idx:
        exit_idx = idx + delay
        if exit_idx < n:  # only set if within bounds
            exits[exit_idx] = True

    return pd.Series(exits, index=entries.index)

def describe_event_effect(price_data, Ind: vbt.IndicatorFactory, ticker):
    """
    Describes price action following an indicator event on a given 
    """
    res = Ind.run(price_data)
    entries = res.ind == 1.0
    # Set exits to True 7 steps after each entry
    important_cols = [
        'Total Return [%]', 'Max Drawdown [%]', 'Win Rate [%]',
        'Profit Factor', 'Sharpe Ratio', 'Expectancy', 'Total Trades'
    ]

    holding_periods = [1, 2, 3, 4, 5, 7, 14]
    stats_list = []

    for d in holding_periods:
        exits = delayed_exit(entries, d)
        pf = vbt.Portfolio.from_signals(
            price_data,
            entries,
            exits,
            freq='d'
        )
        stats = pf.stats()[important_cols]
        stats['Holding Days'] = d
        stats_list.append(stats)

        # print(f"--- \n\n\n Holding Days: {d} \n{pf.stats()}")
    summary = pd.DataFrame(stats_list).set_index('Holding Days')
    print(f"\n\n--- {ticker} ---\n{summary}")
    return summary

def aggregate_stats(symbols: list[str], Ind: vbt.IndicatorFactory):
    """Run get_stats_for_ticker on multiple tickers and aggregate results."""
    data_package = vbt.YFData.download(symbols,
        missing_index='drop',
        interval="1D",
        start="12 months ago"
        ).get('Close')
    
    stats_all = {
        ticker: describe_event_effect(data_package[ticker], Ind, ticker)
                 for ticker in symbols}
    
    combined = pd.concat(stats_all, axis=1)
    avg_stats = combined.groupby(level=1, axis=1).mean()  # average across tickers
    print("AVG: ", avg_stats)
    return avg_stats, combined  # return both mean and full detail



if __name__ == "__main__":
    # Example Indicator & Backtest
    def ta_momentum(close, window = 14, entry = 30, exit = 70, slow = 50, fast = 10):
        trend = np.full(close.shape, np.nan)

        rsi: vbt.IndicatorFactory = vbt.RSI.run(close, window = window, short_name="rsi")
        slow_ma: vbt.IndicatorFactory = vbt.MA.run(close, slow)
        fast_ma = vbt.MA.run(close, fast)

        ma_signal = fast_ma.ma_above(slow_ma).to_numpy()
        rsi_above = rsi.rsi_above(exit).to_numpy()
        rsi_below = rsi.rsi_below(entry).to_numpy()

        for x in range(len(close)):
            if rsi_above[x] == True and ma_signal[x] == True:
                trend[x] = 1
            elif rsi_below[x] == True or ma_signal[x] == False:
                trend[x] = -1
            else:
                trend[x] = 0
        return trend

    myInd = vbt.IndicatorFactory(
        class_name="Combination",
        short_name="comb",
        input_names=["close"],
        param_names=["window", "entry", "exit", "slow", "fast"],
        output_names=["ind"]
    ).from_apply_func(
        ta_momentum,
        window=14,
        entry=30,
        exit=70,
        slow=50,
        fast=10
    )

    symbols=["GOOGL", "AAPL"]

    # print(data_package.columns)
    # describe_event_effect(data_package, myInd)

    aggregate_stats(symbols, myInd)
