import vectorbt as vbt
import numpy as np
import pandas as pd
from helpers import get_options_data

def max_pain(price_data: np.ndarray, symbols, dates: pd.Series):
    """
    DF Requirements:
    - Min Daily frequency
    """
    print("Dates: ", type(dates))
    print(dates)
    print("Symbols: ", type(symbols))
    print(symbols)
    signals = np.zeros(price_data.shape)

    def get_second_fridays(dates):
        months = dates.to_period("M")
        fridays = dates[dates.weekday == 4]  # weekday 4 is Friday
        second_fridays = fridays.groupby(months[fridays]).nth(1)  # nth(1) = second Friday
        return second_fridays
    second_fridays = get_second_fridays(dates)

    # --- Boolean mask for second Fridays ---
    mask = price_data.index.isin(second_fridays)
    price_subset = price_data.mask(mask)

    def signal_func(df): return np.full(df.shape, True)

    signal_subset = signal_func(price_subset)
    signals[mask] = signal_subset

    return signals
    # for i, date in enumerate(price_data.index):
    #     if date in second_fridays:
    #         trend[second_fridays] = 1
    #         options_df: pd.DataFrame = get_options_data(symbol, date)

    #         option_df['strike'] = pd.to_numeric(option_df['strike'], errors='coerce')
    #         option_df['open_interest'] = pd.to_numeric(option_df['open_interest'], errors='coerce')
    #         strikes = np.sort(option_df['strike'].unique())
    #         pain = []
    #         for s in strikes:
    #             s_call = option_df[option_df['type'] == 'call']
    #             call_pain = ((s_call['strike'] - s).clip(lower=0) * s_call['open_interest']).sum()

    #             s_put = option_df[option_df['type'] == 'put']
    #             put_pain = ((s - s_put['strike']).clip(lower=0) * s_put['open_interest']).sum()
    #             total_pain = call_pain + put_pain
    #             pain.append((s, total_pain))
            
    #         pain_df = pd.DataFrame(pain, columns=['strike', 'pain'])
    # max_pain_strike = pain_df.loc[pain_df['pain'].idxmin(), 'strike']
    # max_pain_value = pain_df.loc[pain_df['pain'].idxmin(), 'pain']

    # for col in range(close.shape[1]):
    #     for row in range(close.shape[0]):
    #         if rsi_above[row, col] and ma_signal[row, col]:
    #             trend[row, col] = 1
    #         elif rsi_below[row, col] or not ma_signal[row, col]:
    #             trend[row, col] = -1
    #         else:
    #             trend[row, col] = 0
    # return trend


maxPainInd = vbt.IndicatorFactory(
        class_name="Combination",
        short_name="comb",
        input_names=["price_data"],
        param_names=["symbols", "dates"],
        output_names=["ind"]
    ).from_apply_func(
        max_pain,
        symbols = [],
        dates = []
    )