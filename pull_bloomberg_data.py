import datetime
from xbbg import blp
import pandas as pd


def create_dataframe(
    ticker, start_date, end_date, min_interval=None, intraday: bool = False
):
    if intraday:
        dates = pd.bdate_range(start=start_date, end=end_date)
        dfs = []
        for date in dates:
            df = blp.bdib(ticker=ticker, dt=date, interval=min_interval)
            if df.empty:
                continue
            df.columns = df.columns.get_level_values(1)  # Flatten multi-index
            dfs.append(df)
        if not dfs:
            raise ValueError("No intraday data found for the given period.")
        df_main = pd.concat(dfs)

    else:
        df_main = blp.bdh(
            tickers=ticker, flds=["PX_LAST"], start_date=start_date, end_date=end_date
        )

        if isinstance(df_main.columns, pd.MultiIndex):
            df_main.columns = df_main.columns.get_level_values(1)
        # df_main.columns = df_main.columns.get_level_values(1)  # Flatten for consistency

    # Set datetime index and sort
    df_main.index = pd.to_datetime(df_main.index)
    df_main.sort_index(inplace=True)
    # Rename columns for compatibility
    df_main.rename(
        columns={
            "open": "OPEN",
            "high": "HIGH",
            "low": "LOW",
            "close": "FINAL",
            "volume": "VOLUME",
            "PX_OPEN": "OPEN",
            "PX_HIGH": "HIGH",
            "PX_LOW": "LOW",
            "PX_LAST": "PRICE",
            "VOLUME": "VOLUME",
        },
        inplace=True,
    )

    return df_main


# tickers = {
#         "LMAHDS03 Comdty": "ALUMINIUM_LME",
#         "LMCADS03 Comdty": "COPPER_LME",
#         "LMPBDS03 Comdty": "LEAD_LME",
#         "LMNIDS03 Comdty": "NICKEL_LME",
#         "LMSNDS03 Comdty": "TIN_LME",
#         "LMZSDS03 Comdty": "ZINC_LME",
#     }

tickers = {
    "LA3 Comdty": "ALUMINIUM_LME",
    "LP3 Comdty": "COPPER_LME",
    "LL3 Comdty": "LEAD_LME",
    "LN3 Comdty": "NICKEL_LME",
    "LT3 Comdty": "TIN_LME",
    "LX3 Comdty": "ZINC_LME",
}

date = datetime.datetime.now()
print("test")


if __name__ == "__main__":
    start_date = datetime.datetime(1990, 1, 1)
    end_date = datetime.datetime(2025, 1, 1)

    for ticker in tickers.items():
        ohlc = create_dataframe(ticker[0], start_date, end_date)
        ohlc["DATETIME"] = ohlc.index  # take index as a column
        ohlc = ohlc[["DATETIME", "price"]]
        ohlc.to_csv(
            f"W:\\QMM\\Oscar\\PycharmProjects\\pysystemtrade\\data\\bloomberg\\adjusted_prices_csv\\third_wednesdays\\{ticker[1]}.csv",
            index=False,
        )
