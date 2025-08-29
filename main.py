#%%
from contract_data.clean_contract_file import clean_and_save_contract_file, convert_to_csv
import polars as pl
from polars import col as c
import polars.selectors as cs
from config import settings, CLEAN_CONTRACTS
from zip import load_zip_to_county
# Clean and save the contract file
#clean_and_save_contract_file()
from console import console

def load_data():
    return (
    pl.scan_parquet(CLEAN_CONTRACTS)
    .join(load_zip_to_county().rename({'fips':'pharmacy_fips'}), left_on=c.pharmacy_zip, right_on=c.zip, how='left')
    .join(load_zip_to_county().rename({'fips':'entity_fips'}), left_on=c.entity_zip, right_on=c.zip, how='left')
    )

def categorize_pharmacies() -> pl.Expr:
    return (c.ct.cut([1,2,3,5,10,20,100,200,500], labels=['1','2','3','5','10','20','100','200','500','500+']).alias('cat'))


