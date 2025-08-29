from pathlib import Path

CLEAN_CONTRACTS = Path('data/clean_contracts.parquet')
TEMP_DIRECTORY = Path('temp')
ZIP_COUNTY = Path(r"C:\Users\mwine\3 Axis Advisors Dropbox\Matthew matt@3axisadvisors.com\datalake\assets\zip_county.csv")

settings = {
    'paths': {
        'clean_contracts': CLEAN_CONTRACTS,
        'temp_directory': TEMP_DIRECTORY
    }
}