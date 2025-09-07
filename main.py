import vectorbt as vbt
import numpy as np
import pandas as pd

from indicators.momentum import momentumInd
from indicators.max_pain import maxPainInd


symbols=["GOOGL", "AAPL"]
data_package = vbt.YFData.download(symbols,
        missing_index='drop',
        interval="1D",
        start="12 months ago"
        ).get('Close')

results = maxPainInd.run(data_package, data_package.index.to_numpy(), data_package.columns.to_numpy())

entries = results.ind == 1.0
exits = results.ind == -1.0

pf = vbt.Portfolio.from_signals(data_package, entries, exits, freq = "1D", fees=0.01)
print(pf.stats())