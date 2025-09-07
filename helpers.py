import requests
import pandas as pd
from time import time

def get_options_data(symbol, date):
    while True:
        res = requests.get(
            f'https://www.alphavantage.co/query?function=HISTORICAL_OPTIONS&date={date}&symbol={symbol}&datatype=json&apikey=8FCG2UU0IWQHWH6G'
            ).json()
        if 'Information' in res.keys():
                # print(f"Rate limited by Alpha Vantage. Waiting 60 seconds before retrying for {symbol} on {date}...")
                time.sleep(60)
                continue
                
        if 'data' not in res.keys():
            print(f"Error: {res}")

        if len(res['data']) == 0:
            # print(f"No options data found for {symbol} on {date}.")
            return None
        
        return pd.DataFrame(res['data'])
    


def is_second_friday(dt_index):
    """
    Returns a boolean Series indicating whether each date in the DatetimeIndex is the 2nd Friday of its month.
    """
    # Ensure input is a DatetimeIndex
    if not isinstance(dt_index, pd.DatetimeIndex):
        dt_index = pd.to_datetime(dt_index)
    # Find all Fridays in each month
    fridays = dt_index[dt_index.weekday == 4]
    # Group by year and month, get the 2nd Friday for each group
    second_fridays = fridays.groupby([fridays.year, fridays.month]).nth(1)
    # Return boolean Series for input index
    return dt_index.isin(second_fridays)