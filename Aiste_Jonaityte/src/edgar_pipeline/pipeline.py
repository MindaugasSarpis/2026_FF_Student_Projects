import sys

from edgar_pipeline.extract import extract
from edgar_pipeline.load import load_all
from edgar_pipeline.transform import transform

DEFAULT_TICKERS = ["AAPL", "MSFT", "JPM"]


def run(tickers):
    print("1/3 Extract")
    extract(tickers)
    print("2/3 Load")
    load_all()
    print("3/3 Transform")
    transform()
    print("Done")


if __name__ == "__main__":
    tickers = sys.argv[1:] or DEFAULT_TICKERS
    run(tickers)
