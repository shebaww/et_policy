from pathlib import Path
CURRENT_DIR = Path(__file__).resolve()
ROOT = CURRENT_DIR.parent
DATA = ROOT / "data"
MANIPULATION = ROOT / "manipulation"
RESULTS = DATA / "results"
PARSERS = ROOT / "parsers"
SCRAPERS = ROOT / "scrapers"
ETH_CSV = DATA / "ethiopian-tbills.csv"
ETH_FILE = DATA / "NBE.gov.html"
ETH_FX_FILE = DATA / "ethiopia_fx_rates.html"
ETH_FX_CSV = DATA / "ethiopia_fx_rates.csv"
INFLATION = DATA / "inflation_rate_pdfs"
ETH_INF_CSV = DATA / "ethiopian_inflation_rates.csv"
SUM_CSV = RESULTS / "summary.csv"
