import polars as pl
from polars import col as c
import polars.selectors as cs
from pathlib import Path
from datetime import date
from pathlib import Path
from config import CLEAN_CONTRACTS, settings
from .expressions import pharmacy_parent, clean_columns


def convert_to_csv():
    pl.read_excel(
        settings['paths']['temp_directory'] / "*.xlsx",
        read_options={'skip_rows': 2}
    ).write_csv(settings['paths']['temp_directory'] / 'contracts.csv', include_header=False)


def read_raw_csv() -> pl.LazyFrame:
    return pl.scan_csv(settings['paths']['temp_directory'] / 'contracts.csv', infer_schema=False)

# function to remove all data from temporary directory and remove the temporary directory itself
def remove_temp_directory() -> None:
    temp_dir = settings['paths']['temp_directory']
    for file in temp_dir.glob("*"):
        file.unlink()
    temp_dir.rmdir()

def clean_and_save_contract_file(clean_temp_directory = False) -> None:
    (
        read_raw_csv()
        .rename(lambda x: x.replace(' ', '_').lower())
        .select(*clean_columns())
        .with_columns(
            pharmacy_parent()
        )
        .sink_parquet(settings['paths']['clean_contracts'] )
    )
    print("Cleaned contract file saved to data/clean_contracts.parquet")
    if clean_temp_directory:
        remove_temp_directory()

if __name__ == "__main__":
    pl.scan_parquet(settings['paths']['clean_contracts']).collect(engine='streaming').glimpse()
