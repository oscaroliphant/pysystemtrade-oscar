import datetime
import pandas as pd
from dateutil.relativedelta import relativedelta
from pull_bloomberg_data import create_dataframe


class PromptMonthCalculator:
    def __init__(self, prompt_calendar: pd.DataFrame):
        self.prompt_calendar = prompt_calendar

    def get_prompt_month(self, trade_date: str, type: str) -> str:
        trade_date = pd.to_datetime(trade_date)
        trade_month = trade_date.month
        trade_year = trade_date.year

        # Find third Wednesday with same month and year
        match = self.prompt_calendar[
            (self.prompt_calendar["Prompt Month"].dt.month == trade_month)
            & (self.prompt_calendar["Prompt Month"].dt.year == trade_year)
        ]

        if match.empty:
            raise ValueError(f"No prompt found for {trade_month}/{trade_year}")

        prompt_date = match.iloc[0]["Prompt Month"]
        is_before = trade_date < prompt_date

        # Apply logic based on type
        if type == "second_month":
            offset = 1 if is_before else 2
        elif type == "forward_month":
            offset = 2 if is_before else 3
        else:
            raise ValueError("Invalid type. Use 'third_month' or 'forward_month'.")

        result_date = trade_date + relativedelta(months=offset)
        return result_date.strftime("%Y%m") + "00"


def create_multiple_prices(
    ticker: str, start_date: str, end_date: str, asset_class: str
) -> pd.DataFrame:
    contract_month = create_dataframe(f"{ticker}2 {asset_class}", start_date, end_date)
    forward = create_dataframe(f"{ticker}3 {asset_class}", start_date, end_date)

    contract_month["DATETIME"] = contract_month.index.strftime("%Y-%m-%d %H:%M:%S")

    contract_month["CARRY"] = forward["PRICE"]
    contract_month["FORWARD"] = forward["PRICE"]

    prompt_calendar = pd.read_csv(f"prompt_calendars/{ticker}_prompt_dates.csv")
    prompt_calendar["Prompt Month"] = pd.to_datetime(
        prompt_calendar["3rd Wednesday"], dayfirst=True
    )  ###### CHANGE 3RD WEDNESDAY TO GENERIC COLUMN HEADING ######
    calc = PromptMonthCalculator(prompt_calendar)
    contract_month["CARRY_CONTRACT"] = contract_month["DATETIME"].apply(
        lambda d: calc.get_prompt_month(d, "forward_month")
    )
    contract_month["PRICE_CONTRACT"] = contract_month["DATETIME"].apply(
        lambda d: calc.get_prompt_month(d, "second_month")
    )
    contract_month["FORWARD_CONTRACT"] = contract_month["CARRY_CONTRACT"]

    multiple_price_df = contract_month[
        [
            "DATETIME",
            "CARRY",
            "CARRY_CONTRACT",
            "PRICE",
            "PRICE_CONTRACT",
            "FORWARD",
            "FORWARD_CONTRACT",
        ]
    ]

    return multiple_price_df


if __name__ == "__main__":
    start_date = datetime.datetime(1997, 1, 1)
    end_date = datetime.datetime(2025, 11, 1)

    tickers_base = {
        "LA": "ALUMINIUM_LME",
        "LP": "COPPER_LME",
        "LL": "LEAD_LME",
        "LN": "NICKEL_LME",
        "LT": "TIN_LME",
        "LX": "ZINC_LME",
    }

    tickers_precious = {"GC": "GOLD", "SI": "SILVER", "PL": "PLAT", "PA": "PALLAD"}

    tickers_ags = {"CT": "COTTON2", "KC": "COFFEE", "CC": "COCOA", "C ": "CORN"}

    tickers = tickers_base

    data_store = []
    update_prices = input(
        "update_multiple prices to parquet and create adjusted prices? (y/n)"
    )

    for ticker in tickers.items():
        data = create_multiple_prices(ticker[0], start_date, end_date, "Comdty")
        data_store.append(data)
        if update_prices == "y":
            data.to_csv(
                f"data\\bloomberg\\multiple_prices_csv\\{ticker[1]}.csv", index=False
            )  # writes multiple prices to "data/bloomberg/multiple_prices_csv"

    if update_prices == "y":
        from sysdata.csv.csv_multiple_prices import csvFuturesMultiplePricesData
        from sysdata.parquet.parquet_access import ParquetAccess
        from sysdata.parquet.parquet_multiple_prices import (
            parquetFuturesMultiplePricesData,
        )
        from sysproduction.data.prices import diagPrices
        from sysobjects.adjusted_prices import futuresAdjustedPrices
        from sysdata.csv.csv_adjusted_prices import csvFuturesAdjustedPricesData

        csv_data = csvFuturesMultiplePricesData(
            "data/bloomberg/multiple_prices_csv"
        )  # reads multiple prices from "data/bloomberg/multiple_prices_csv"
        parquet_access = ParquetAccess("data/parquet")
        parquet_data = parquetFuturesMultiplePricesData(parquet_access)

        for symbol, instrument_code in tickers.items():
            print(f"Adding multiple prices for {instrument_code} to Parquet")
            multiple_prices = csv_data.get_multiple_prices(instrument_code)
            parquet_data.add_multiple_prices(
                instrument_code, multiple_prices, ignore_duplication=True
            )  # writes multiple data to "data\parquet\futures_multiple_prices"

        diag_prices = diagPrices()
        parquet_multiple = diag_prices.db_futures_multiple_prices_data

        csv_adjusted = csvFuturesAdjustedPricesData(
            "data/bloomberg/stitched_adjusted_prices_csv"
        )  # create csvFuturesAdjustedPricesData object with path to store adjusted prices

        for symbol, instrument_code in tickers.items():
            print(f"Stitching and writing adjusted prices for {instrument_code}")
            multiple_prices = parquet_multiple.get_multiple_prices(instrument_code)
            adjusted_prices = futuresAdjustedPrices.stitch_multiple_prices(
                multiple_prices, forward_fill=True
            )  # stitch multiple prices
            csv_adjusted.add_adjusted_prices(
                instrument_code, adjusted_prices, ignore_duplication=True
            )  # write csv files for stitched prices to "data/bloomberg/stitched_adjusted_prices_csv"

print("test")

"""
PALLAD,HMUZ, -30,1,HMUZ,26
PLAT,FJNV,-30,1,FJNV,26
GOLD,GJMQVZ,-30,1,GJMQVZ,26
SILVER,HKNUZ,-45,-1,FGHJKMNQUVXZ,26

COTTON2,Cotton #2,500,USD,Ags,2.97,0,0,US
COFFEE,HKNUZ,-50,-1,HKNUZ,19
COCOA,HKNUZ,-50,-1,HKNUZ,13
CORN,Z,-60,-1,HKNUZ,14

example:
PALLAD,HMUZ,-30,1,HMUZ,26
Instrument: PALLAD
Current contract: HMUZ (likely a synthetic code for eligible months)
Roll 30 days before expiry
Roll forward to next contract
Only roll into HMUZ months (e.g. March, June, September, December)
26 months spacing (i.e. every 2 years — unusual, possibly placeholder)
"""
