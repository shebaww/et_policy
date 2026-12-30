import requests
from paths import DATA, ETH_FILE, ETH_FX_FILE


class WebScraper():
    def __init__(self):
        self.eth_link = "https://nbe.gov.et/treasury-bills/"
        self.eth_fx_link = "https://huggingface.co/datasets/shebaww/un-treasury-eastafrican-fx-rates/raw/main/ethiopia_rates.html"
    
    def run(self):
        print("Installing Pages....")
        if ETH_FILE.exists():
          print(f"File already exist at {ETH_FILE}")
          answer = input("Overwrite(y/N)?: ").strip().lower()
          if answer == "y":
            self.eth_scrape()
          else:
             print(f"Keeping existing {ETH_FILE}")
        else:
          self.eth_scrape()
       
    
        if ETH_FX_FILE.exists():
          print(f"File already exist at {ETH_FX_FILE}")
          answer = input("Overwrite(y/N)?: ").strip().lower()
          if answer == "y":
            self.eth_fx_scrape()
          else:
             print(f"Keeping existing {ETH_FX_FILE}")
        else:
          self.eth_fx_scrape()
       

    def eth_scrape(self):
        with open(ETH_FILE, "w") as file:
            response = requests.get(self.eth_link, timeout=100)
            response.raise_for_status()
            file.write(response.text)
            print(f"Saved file to {ETH_FILE}")

    def eth_fx_scrape(self):
        with open(ETH_FX_FILE, "w") as file:
            response = requests.get(self.eth_fx_link, timeout=100)
            response.raise_for_status()
            file.write(response.text)
            print(f"Saved file to {ETH_FX_FILE}")






