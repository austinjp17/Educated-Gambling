import vectorbt as vbt
import numpy as np
import pandas as pd

def ta_momentum(close, window=14, entry=30, exit=70, slow=50, fast=10):
    # close: pd.DataFrame, each column is a price series
    trend = np.full(close.shape, np.nan)

    # Run indicators for each column
    rsi = vbt.RSI.run(close, window=window, short_name="rsi")
    slow_ma = vbt.MA.run(close, slow)
    fast_ma = vbt.MA.run(close, fast)

    # Signals for each column
    ma_signal = fast_ma.ma_above(slow_ma).to_numpy()
    rsi_above = rsi.rsi_above(exit).to_numpy()
    rsi_below = rsi.rsi_below(entry).to_numpy()

    # Iterate over rows and columns
    for i in range(close.shape[0]):
        for j in range(close.shape[1]):
            if rsi_above[i, j] and ma_signal[i, j]:
                trend[i, j] = 1
            elif rsi_below[i, j] or not ma_signal[i, j]:
                trend[i, j] = -1
            else:
                trend[i, j] = 0
    return trend

momentumInd = vbt.IndicatorFactory(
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



