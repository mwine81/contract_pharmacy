import polars as pl
from polars import col as c
import polars.selectors as cs
from datetime import date    

def match_regex(pattern: str) -> pl.Expr:
    return cs.matches(f'(?i){pattern}')

def id_340b() -> pl.Expr:
    return match_regex('340b').alias('id_340b_entity')

def opais_id_ce() -> pl.Expr:
    return match_regex('ce_id').alias('opais_id_entity')

def program_type() -> pl.Expr:
    return match_regex('program').alias('entity_program_type')

def entity_name() -> pl.Expr:
    return match_regex('entity_name').alias('entity_name')

# def participating() -> pl.Expr:
#     return match_regex('participating').str.contains('(?i)true').alias('participating')

def entity_add_date() -> pl.Expr:
    return match_regex('ce.*add').str.to_date('%Y-%m-%d %H:%M:%S').alias('entity_add_date')

# def term_date_ce() -> pl.Expr:
#     return match_regex('ce.*term').str.to_date('%Y-%m-%d %H:%M:%S', strict=False).alias('term_date_ce')

def entity_address() -> pl.Expr:
    return match_regex('entity.*address.*1').alias('entity_address')

def entity_city() -> pl.Expr:
    return match_regex('entity.*city').alias('entity_city')

def entity_state() -> pl.Expr:
    return match_regex('entity.*state').alias('entity_state')
def entity_zip() -> pl.Expr:
    return match_regex('^entity_zip$').alias('entity_zip')

def pharmacy_begin_date() -> pl.Expr:
    return match_regex('contract.*begin').str.to_date('%Y-%m-%d %H:%M:%S', strict=False).alias('pharmacy_begin_date')   

def pharmacy_end_date() -> pl.Expr:
    return match_regex('contract.*term').str.to_date('%Y-%m-%d %H:%M:%S', strict=False).alias('pharmacy_end_date')

#pharmacy_name
def pharmacy_name() -> pl.Expr:
    return match_regex('pharmacy_name$').alias('pharmacy_name')

# pharmacy address
def pharmacy_address() -> pl.Expr:
    return match_regex('pharmacy.*address.*1').alias('pharmacy_address')

# pharmacy city
def pharmacy_city() -> pl.Expr:
    return match_regex('pharmacy.*city').alias('pharmacy_city')

# pharmacy state
def pharmacy_state() -> pl.Expr:
    return match_regex('pharmacy.*state').alias('pharmacy_state')

# pharmacy zip
def pharmacy_zip() -> pl.Expr:
    return match_regex('pharmacy_zip$').alias('pharmacy_zip')

def add_asof() -> pl.Expr:
    return pl.lit(date.today()).alias('as_of_date')

def clean_columns() -> list[pl.Expr]:
    return [
        id_340b(),
        opais_id_ce(),
        program_type(),
        entity_name(),
        #participating(),
        entity_add_date(),
        #term_date_ce(),
        entity_address(),
        entity_city(),
        entity_state(),
        entity_zip(),
        pharmacy_begin_date(),
        pharmacy_end_date(),
        pharmacy_name(),
        pharmacy_address(),
        pharmacy_city(),
        pharmacy_state(),
        pharmacy_zip(),
        add_asof()
    ]

def pharmacy_parent() -> pl.Expr:

    return (
        pl.when(c.pharmacy_name.str.contains('(?i)cvs|longs|procare|caremark|hook|omnicare|advanced.*care|coram|aetna|us.*bioservices'))
        .then(pl.lit('CVS'))
        .when(c.pharmacy_name.str.contains('(?i)walg|bond.*drug|duane|option.*care|happy.*harr|cystic.*fibrosis.*services'))
        .then(pl.lit('WAG'))
        .when(c.pharmacy_name.str.contains('(?i)accredo|express.*scripts|esi|prime'))
        .then(pl.lit('ESI'))
        .when(c.pharmacy_name.str.contains('(?i)bioplus|raina|santa.*barbara.*spec|river.*medical.*pharmacy'))
        .then(pl.lit('CARELON'))
        .when(c.pharmacy_name.str.contains('(?i)wal-?mart'))
        .then(pl.lit('WALMART'))
        .when(c.pharmacy_name.str.contains('(?i)genoa|optum|optum.*rx|diplomat|avella|briovarx'))
        .then(pl.lit('UHC'))
        .when(c.pharmacy_name.str.contains('(?i)albertson|safeway|albertsons|acme|randalls|tom thumb|vons|united.*pharmacy'))
        .then(pl.lit('ALBERTSONS'))
        .when(c.pharmacy_name.str.contains('(?i)pharmacy4|aids.*foun|ahf'))
        .then(pl.lit('AIDS FOUNDATION'))
        .when(c.pharmacy_name.str.contains('(?i)publix'))
        .then(pl.lit('PUBLIX'))
        .when(c.pharmacy_name.str.contains('(?i)sina|oncomed|sorkin|amerita'))
        .then(pl.lit('PHARMERICA'))
        .when(c.pharmacy_name.str.contains('(?i)rite.*aid|eckerd|maxi|thrift.*drug.*inc|thrifty.*payless'))
        .then(pl.lit('RITE AID'))
        .when(c.pharmacy_name.str.contains('(?i)kph'))
        .then(pl.lit('KINNEY DRUGS'))
        .when(c.pharmacy_name.str.contains('(?i)humana|centerwell'))
        .then(pl.lit('HUMANA'))
        .when(c.pharmacy_name.str.contains('(?i)curant'))
        .then(pl.lit('CURANT HEALTH'))
        .when(c.pharmacy_name.str.contains('(?i)kroger|ralphs.*grocery|smiths.*food|fred.*meyer|king.*soopers|city.*market|dillons|bakers|fry\'s|qfc|food.*4.*less'))
        .then(pl.lit('KROGER'))
        .when(c.pharmacy_name.str.contains('(?i)rx.*e.*fill'))
        .then(pl.lit('CARDINAL HEALTH'))
        .when(c.pharmacy_name.str.contains('(?i)avita'))
        .then(pl.lit('PMQ INVESTORS'))
        .when(c.pharmacy_name.str.contains('(?i)pillpack|amazon'))
        .then(pl.lit('AMAZON'))
        .when(c.pharmacy_name.str.contains('(?i)aspcares'))
        .then(pl.lit('AMERICAN SPECIALTY PHARMACY'))
        .when(c.pharmacy_name.str.contains('(?i)coordinated.*care|centene'))
        .then(pl.lit('CENTENE'))
        .when(c.pharmacy_name.str.contains('(?i)allina'))
        .then(pl.lit('ALLINA HEALTH'))
        .when(c.pharmacy_name.str.contains('(?i)HEB|h-e-b'))
        .then(pl.lit('HEB'))
        .when(c.pharmacy_name.str.contains('(?i)hy.*vee'))
        .then(pl.lit('HY-VEE'))
        .when(c.pharmacy_name.str.contains('(?i)giant.*eagle'))
        .then(pl.lit('GIANT EAGLE'))
        .when(c.pharmacy_name.str.contains('(?i)wegmans'))
        .then(pl.lit('WEGMANS'))
        .when(c.pharmacy_name.str.contains('(?i)meijer'))
        .then(pl.lit('MEIJER'))
        .when(c.pharmacy_name.str.contains('(?i)winn.*dixie|harveys|fresco'))
        .then(pl.lit('SOUTHEASTERN GROCERIES'))
        .when(c.pharmacy_name.str.contains('(?i)white.*drug'))
        .then(pl.lit('WHITE DRUG'))
        .when(c.pharmacy_name.str.contains('(?i)upmc'))
        .then(pl.lit('UPMC'))
        .when(c.pharmacy_name.str.contains('(?i)south.*broward'))
        .then(pl.lit('MEMORIAL HEALTHCARE SYSTEM'))
        .when(c.pharmacy_name.str.contains('(?i)western.*pharmacy'))
        .then(pl.lit('WESTERN PHARMACY GROUP'))
        .when(c.pharmacy_name.str.contains('(?i)DOGWOOD'))
        .then(pl.lit('DOGWOOD PHARMACY'))
        .otherwise(pl.lit('OTHER'))
        .alias('pharmacy_parent')
    )