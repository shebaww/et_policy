import re
import csv
import pandas as pd
from bs4 import BeautifulSoup
import pdfplumber
import os
import sys; from pathlib import Path
from paths import PARSERS, ETH_CSV, INFLATION, ETH_INF_CSV, ETH_FX_FILE, ETH_FX_CSV
from parsers import eth_methods
from scrapers.inflation_rates import get 


class Parser():
    class fx_rates():
        def run(self):
            self.ethiopia()

        def ethiopia(self):
            print("Parsing Ethiopia FX Rates")
            with open(ETH_FX_FILE, "r") as file:
                content = file.read()
                soup = BeautifulSoup(content, "lxml")
                section = soup.find("table")
                my_section = section.find_all("tr")

                fx = []

                for row in my_section:
                  value = row.text
                  value.strip()
                  value = value.split("\n")
                  for i in value:
                    if i == "" or i == None:
                      continue
                  fx.append(value)

                df = pd.DataFrame(fx)
                df = df.iloc[:,[2, 3]]
                df.columns = ["Ethiopia Rate", "date"]
                df["Ethiopia Rate"] = pd.to_numeric(
                    df["Ethiopia Rate"].astype(str).str.strip(), errors="coerce"
                )
                df["date"] = pd.to_datetime(
                    df["date"].astype(str).str.strip(), errors="coerce"
                )
                df = df.dropna(subset=["Ethiopia Rate", "date"])
                df.dropna(axis=1, how='all', inplace=True)
                df = self._convert_to_monthly_rates(df)
                df = df[(df["date"].dt.day == 1) & (df["date"] >= "2024-08-01") & (df["date"] <= "2026-05-01")]
                df.reset_index(drop=True, inplace=True)
                df.to_csv(ETH_FX_CSV)
                print(f"Finished Parsing Ethiopia Fx Rates Saved to: {ETH_FX_CSV}")
        

        @staticmethod
        def _convert_to_monthly_rates(df: pd.DataFrame) -> pd.DataFrame:
          """Takes a multi-frequency FX rate DataFrame, aggregates it to 1 rate per month,

          and sets the Effective Date to the 1st of each month (YYYY-MM-01).
          """
          df = df.copy()
          df["date"] = pd.to_datetime(df["date"])
          df = df.sort_values("date")
          df = df.set_index("date")
          # 5. Resample to Month Start ('MS')
          # 'MS' automatically changes all dates in a month to the 1st (e.g., 2026-10-01)
          # .mean() averages out the bi-monthly/tri-monthly rates for that month.
          # (You can swap .mean() for .first() if you prefer picking the first rate of the month)
          monthly_df = df.resample("MS").mean().reset_index()

          return monthly_df


    class inflation():
        def run(self):
            self.ethiopia()

        MONTHS = {
            'jan': 1, 'feb': 2, 'mar': 3, 'march': 3, 'apr': 4, 'april': 4,
            'may': 5, 'jun': 6, 'june': 6, 'jul': 7, 'july': 7,
            'aug': 8, 'august': 8, 'sep': 9, 'sept': 9, 'september': 9,
            'oct': 10, 'october': 10, 'nov': 11, 'november': 11,
            'dec': 12, 'december': 12,
        }

        def __init__(self):
            self.eth_pdfs = ["0.pdf", "1.pdf", "2.pdf", "3.pdf"]

        @classmethod
        def _month_num(cls, label):
            s = re.sub(r'efy\s*\d{4}', '', label.lower()).strip(' _-')
            for name in sorted(cls.MONTHS, key=len, reverse=True):
                if s.startswith(name):
                    return cls.MONTHS[name]
            return None

        @staticmethod
        def _parse_block(table):
            block = []
            for row in table:
                if not row or not row[0]:
                    continue
                label = row[0].strip()
                if re.search(r"issue no|was|^month", label, re.I):
                    continue
                try:
                    value = float(row[1])
                except (TypeError, ValueError, IndexError):
                    continue
                block.append((label, value))
            return block

        @classmethod
        def _assign_dates(cls, block):
            # Drop spurious first row: anchor followed by same-month row
            if len(block) > 1 and "EFY" in block[0][0]:
                if cls._month_num(block[0][0]) == cls._month_num(block[1][0]):
                    block = block[1:]

            anchor_label = block[-1][0]
            if re.search(r'EFY\s*(\d{4})', anchor_label).group(1) == None:
               raise ValueError("Error: Ciuld not find EFY Year for anchor date")
            efy_year = int(re.search(r'EFY\s*(\d{4})', anchor_label).group(1))
            month = cls._month_num(anchor_label)
            anchor_date = pd.Timestamp(year=efy_year + 8, month=month, day=1)

            n = len(block)
            return [
                (anchor_date + pd.DateOffset(months=i - (n - 1)), value)
                for i, (_, value) in enumerate(block)
            ]

        def ethiopia(self):
            records = []
            for pdf in self.eth_pdfs:
                with pdfplumber.open(INFLATION / pdf) as file:
                    tables = file.pages[4].extract_tables()
                for table in tables:
                    block = self._parse_block(table)
                    if block:
                        records.extend(self._assign_dates(block))

            df = (pd.DataFrame(records, columns=["date", "ethiopia"])
                    .drop_duplicates("date", keep="last")
                    .sort_values("date")
                    .reset_index(drop=True))

            df = df[(df["date"] >= "2024-08-01") & (df["date"] <= "2026-05-31")]
            df = df[["date", "ethiopia"]]
            df.to_csv(ETH_INF_CSV, index=False)
            print(f"File written at {ETH_INF_CSV}") 

    

    class tbills():
        def __init__(self):
            self.Write = Write_tocsv()


        def ethiopia(self):
            print("Parsing Ethiopian T-Bills....")
            EPM = eth_methods.EthiopianParserMethods()
            ETH_CSV.unlink(missing_ok=True)
            print(f"Automatically Re-populating {ETH_CSV}")
            print("-"*60)
            self.Write.html(EPM.scrape())
       

class Write_tocsv():
    def html(self, clean_table):
        eth_exists = os.path.exists(ETH_CSV)
        for df in clean_table:
          df.to_csv(
                    ETH_CSV,
                    index=False,
                    mode="a",
                    header=not eth_exists,
                    )
          eth_exists = True

    

