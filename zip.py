from config import ZIP_COUNTY
import polars as pl
from polars import col as c
import polars.selectors as cs

def load_zip_to_county():
    return(
    pl.scan_csv(ZIP_COUNTY, infer_schema=False)
    .rename(lambda x: x.strip().lower())
    .with_columns(cs.matches('(?i)state').alias('state'))
    .unique('zip')
    .rename({'zip': 'zip','county':'fips'})
    .select(c.zip, c.fips)
    )

