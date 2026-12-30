import argparse

from scrapers import web_scraper, inflation_rates
from parsers import modules
from manipulation import graphs, analysis

BANNER = r"""
 _____ _____   ____       _ _            
| ____|_   _| |  _ \ ___ | (_) ___ _   _ 
|  _|   | |   | |_) / _ \| | |/ __| | | |
| |___  | |   |  __/ (_) | | | (__| |_| |
|_____| |_|   |_|   \___/|_|_|\___|\__, |
                                   |___/   
  Ethiopian Treasury Bill & Policy Analysis
======================================================================
"""


def main():
    print(BANNER)
    print("Tip: Run 'python main.py --help' to view available command options.\n")

    arger = argparse.ArgumentParser(description="Scrape and Analyze Ethiopian Treasury Bill Data")
    arger.add_argument("-r", "--run", action="store_true",
                       help="Scrape HTML files from the National Bank of Ethiopia and Ethiopia FX rates from the Hugging Face data source")
    arger.add_argument("--ethiopia", action="store_true",
                       help="Parse Ethiopian T-Bills from scraped HTML into CSV")
    arger.add_argument("--inflation", action="store_true",
                       help="Download Ethiopian inflation rate PDFs and parse them into a CSV file")
    arger.add_argument("--fx", action="store_true",
                       help="Parse the Ethiopia FX rate HTML file into a CSV file")
    arger.add_argument("--graphs", action="store_true",
                       help="Generate all yield, real yield, inflation and FX charts")
    arger.add_argument("-s", "--summary", action="store_true",
                       help="Generate the Ethiopian T-Bill summary statistics table")

    args = arger.parse_args()

    if args.run:
        WebScraper = web_scraper.WebScraper()
        WebScraper.run()

    if args.ethiopia:
        TbillParser = modules.Parser.tbills()
        TbillParser.ethiopia()

    if args.inflation:
        InflationScraper = inflation_rates.get()
        InflationScraper.run()
        InflationParser = modules.Parser.inflation()
        InflationParser.run()

    if args.fx:
        FXParser = modules.Parser.fx_rates()
        FXParser.run()

    if args.graphs:
        Illustrate = graphs.Illustrate()
        Illustrate.run()

    if args.summary:
        Summary = analysis.Summary()
        Summary.run()


if __name__ == "__main__":
    main()
