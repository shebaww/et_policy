import pandas as pd
import numpy as np
from paths import ETH_INF_CSV, ETH_FX_CSV, ETH_CSV, SUM_CSV


class Calc:
    TENORS = ["28", "91", "182", "364"]

    def __init__(self):
        self.df = pd.read_csv(ETH_CSV)
        self.master_inflation = pd.read_csv(ETH_INF_CSV, parse_dates=["date"])
        self.master_fx = pd.read_csv(ETH_FX_CSV, parse_dates=["date"])
        self.df["Issue Date"] = pd.to_datetime(self.df["Issue Date"], errors="coerce")
        self.df.sort_values("Issue Date", inplace=True)
        self.df.reset_index(drop=True, inplace=True)

        self.eth_tenors = {
            tenor: self.df.loc[(self.df["Tenor"] == f"{tenor} DAYS") & (self.df["Country"] == "Ethiopia")]
            for tenor in self.TENORS
        }

    def _monthly_yield(self):
        """Ethiopia monthly amount-weighted average yield per tenor.

        Returns a dict {tenor: Series} keyed by "28", "91", "182", "364",
        each indexed by month start (MS).
        """
        monthly = {}
        for tenor, frame in self.eth_tenors.items():
            sub = frame[["Weighted Average Yield (Annual in %)", "Issue Date", "Total Amount Accepted (Millions)"]].copy()
            sub = sub.dropna(subset=["Issue Date", "Weighted Average Yield (Annual in %)", "Total Amount Accepted (Millions)"])
            sub = sub.set_index("Issue Date").sort_index()

            y = sub["Weighted Average Yield (Annual in %)"]
            w = sub["Total Amount Accepted (Millions)"]

            monthly[tenor] = ((y * w).resample("MS").sum() / w.resample("MS").sum()).replace([np.inf, -np.inf], np.nan)

        return monthly

    def yield_spread(self):
        """Ethiopia term-structure spreads: each tenor minus the 28-day monthly yield."""
        monthly = self._monthly_yield()
        base = monthly["28"]
        return {
            tenor: self._turn_series_to_df([monthly[tenor] - base])[0]
            for tenor in self.TENORS[1:]
        }

    def local_real_yield(self):
        """Nominal monthly yield minus 3-month rolling annualized inflation, per tenor."""
        monthly = self._monthly_yield()
        ann_inf = self._annualizing_inflation(self.master_inflation)

        return {
            tenor: self._turn_series_to_df([series - ann_inf["Ethiopia 3MA"]])[0]
            for tenor, series in monthly.items()
        }

    def real_yield_fx(self):
        """Local real yield minus 3-month rolling annualized FX depreciation, per tenor."""
        local_real = self.local_real_yield()
        ann_fx = self._annualizing_fx_rates(self.master_fx)

        return {
            tenor: self._turn_series_to_df([
                frame.set_index("date")["Yield"] - ann_fx["Ethiopia 3MA"]
            ])[0]
            for tenor, frame in local_real.items()
        }

    @staticmethod
    def _turn_series_to_df(monthly_series):
        """Turns Series into DataFrames with 'date' (floored to the 1st) and 'Yield' columns,
        filtered to the study window."""
        df_list = []
        for series in monthly_series:
            series = series.dropna()
            series = series.reset_index()
            series.columns = (["date", "Yield"])
            series["date"] = pd.to_datetime(series["date"]).dt.to_period("M").dt.to_timestamp()
            series = series[~(series["date"] < "2024-08-01") & ~(series["date"] > "2026-05-01")]
            series.reset_index(inplace=True, drop=True)
            df_list.append(series)

        return df_list

    @staticmethod
    def _annualizing_fx_rates(df: pd.DataFrame) -> pd.DataFrame:
        ann_df = df.copy().set_index("date")
        ann_df["Ethiopia Annualized"] = ((ann_df["Ethiopia Rate"] / ann_df["Ethiopia Rate"].shift(1))**12 - 1) * 100
        ann_df["Ethiopia 3MA"] = ann_df["Ethiopia Annualized"].rolling(window=3).mean()
        return ann_df

    @staticmethod
    def _annualizing_inflation(df: pd.DataFrame) -> pd.DataFrame:
        ann_df = df.copy().set_index("date")
        monthly = ann_df["ethiopia"] / 100
        ann_df["Ethiopia Annualized"] = ((1 + monthly)**12 - 1) * 100
        ann_df["Ethiopia 3MA"] = ann_df["Ethiopia Annualized"].rolling(window=3).mean()
        return ann_df


class Summary:
    def __init__(self):
        self.eth_df = pd.read_csv(ETH_CSV)

    def run(self):
        eth_summary = self.eth_df.describe()

        rename_dict = {
            'Amount Offered (Millions)': 'Amount Offered',
            'Bids Received (Millions)': 'Bids Received',
            'Total Amount Accepted (Millions)': 'Accepted Amount',
            'Weighted Average Yield (Annual in %)': 'Yield (%)',
            'Weighted Average Price (Per 100)': 'Price (Per 100)'
        }
        eth_summary = eth_summary.rename(columns=rename_dict)
        if input("Print Summary?(y/N)").lower().strip() == "y":
            print(eth_summary)
        print(f"Writing treasury bill summary table to: {SUM_CSV}")
        eth_summary.to_csv(SUM_CSV)
        print(f"Finished writing summary table to: {SUM_CSV}")
