import plotly.express as px
import json 

import polars as pl
from polars import col as c
import polars.selectors as cs
from config import CLEAN_CONTRACTS, ZIP_COUNTY
# Cache the geojson data globally for better performance

def load_zip_to_county():
    return(
    pl.scan_csv(ZIP_COUNTY, infer_schema=False)
    .rename(lambda x: x.strip().lower())
    .with_columns(cs.matches('(?i)state').alias('state'))
    .unique('zip')
    .rename({'zip': 'zip','county':'fips'})
    .select(c.zip, c.fips)
    )

def load_data():
    return (
    pl.scan_parquet(CLEAN_CONTRACTS)
    .join(load_zip_to_county().rename({'fips':'pharmacy_fips'}), left_on=c.pharmacy_zip, right_on=c.zip, how='left')
    .join(load_zip_to_county().rename({'fips':'entity_fips'}), left_on=c.entity_zip, right_on=c.zip, how='left')
    )

_GEOJSON_CACHE = None
BASE_DATA = load_data()


def load_geojson():
    global _GEOJSON_CACHE
    if _GEOJSON_CACHE is None:
        with open('data/counties.json') as f:
            geojson_data = json.load(f)
            # Add FIPS codes by combining STATE + COUNTY
            for feature in geojson_data['features']:
                props = feature['properties']
                fips = props['STATE'] + props['COUNTY']
                props['FIPS'] = fips
            _GEOJSON_CACHE = geojson_data
    return _GEOJSON_CACHE

def base_filter(year):
    return(
    BASE_DATA
    .filter(c.pharmacy_begin_date.dt.year() <= int(year))
    .filter((c.pharmacy_end_date.dt.year() >= int(year)) | (c.pharmacy_end_date.is_null()))
    .unique(subset=['pharmacy_name','pharmacy_address'])
    )

def data_for_fips_chart(year,state):
    return (
    base_filter(year)
    .filter(c.pharmacy_state == state)
    .group_by(c.pharmacy_fips)
    .agg(pl.len().alias('ct'))
    .sort(by='ct')
    )

def create_fips_fig(year,state):
    df = data_for_fips_chart(year,state)
    collected_df = df.collect(engine='streaming')
    
    # Check if we have data for this state
    if collected_df.height == 0:
        # Create empty figure with message
        fig = px.choropleth(
            geojson=load_geojson(),
            locations=[],
            scope="usa",
            color_discrete_sequence=px.colors.sequential.Turbo,
            featureidkey="properties.FIPS"
        )
        fig.add_annotation(
            text=f"No contract pharmacy data available for {state} in {year}",
            x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False,
            font=dict(size=16, color="gray")
        )
    else:
        fig = px.choropleth(
            collected_df,
            geojson=load_geojson(),
            locations='pharmacy_fips',
            color='ct',
            hover_data=['ct'],
            labels={'ct': 'Pharmacy Count', 'pharmacy_fips': 'County'},
            scope="usa",
            color_continuous_scale=px.colors.sequential.Reds,
            featureidkey="properties.FIPS"
        )
        
        # Enhanced hover template
        fig.update_traces(
            hovertemplate='<b>County FIPS: %{location}</b><br>' +
                         '<b>Count: %{z:,}</b><br>' +
                         f'<b>State: {state}</b><br>' +
                         f'<b>Year: {year}</b><br>' +
                         '<extra></extra>'
        )
    
    # Improved layout with state boundaries and better styling
    fig.update_layout(
        transition_duration=300,
        margin={"r":20,"t":50,"l":20,"b":20},
        coloraxis_colorbar=dict(
            title="Pharmacy Count",
            len=0.7,
            x=1.02
        ),
        geo=dict(
            showframe=True,
            framecolor="lightgray",
            framewidth=1,
            showcoastlines=True,
            coastlinecolor="lightgray",
            showland=True,
            landcolor="white",
            showlakes=True,
            lakecolor="lightblue",
            showsubunits=True,  # Show state boundaries
            subunitcolor="gray",
            subunitwidth=2,
            projection_type='albers usa'
        )
    )
    
    # Fit bounds to show only the relevant state area
    fig.update_geos(fitbounds="locations", visible=True)
    
    return fig

def data_for_state_chart(year):
    return (
        base_filter(year)
        .group_by(c.pharmacy_state)
        .agg(pl.len().alias('ct'))
        .sort(by='ct')
        )

def create_state_fig(year):
    df = data_for_state_chart(year)
    collected_df = df.collect(engine='streaming')
    total_count = collected_df.select(c.ct.sum()).item()
    
    # Dynamic color range based on data
    # max_count = collected_df.select(c.ct.max()).item()
    
    # Create the choropleth base map
    fig = px.choropleth(
        collected_df,
        locationmode='USA-states',
        locations='pharmacy_state',
        color='ct',
        hover_data=['ct'],
        labels={'ct': 'Pharmacy Count', 'pharmacy_state': 'State'},
        scope="usa",
        color_continuous_scale=px.colors.sequential.Reds,
        range_color=(0,3000)  # Dynamic range with cap
    )
    
    # Add scatter plot with text to show counts on the map
    fig_text = px.scatter_geo(
        collected_df,
        locationmode='USA-states',
        locations='pharmacy_state',
        text='ct',
        scope="usa"
    )
    
    # Update text properties for better visibility
    fig_text.update_traces(
        mode='text',
        textfont=dict(size=16, color='lightgrey', family='Arial Black'),
        textposition='middle center',
        showlegend=False
    )
    
    # Add the text layer to the choropleth
    for trace in fig_text.data:
        fig.add_trace(trace)
    
    # Enhanced hover template
    fig.update_traces(
        hovertemplate='<b>%{location}</b><br>' +
                     '<b>Count: %{z:,}</b><br>' +
                     f'<b>Year: {year}</b><br>' +
                     '<extra></extra>',
        selector=dict(type='choropleth')
    )
    
    # Improved layout
    fig.update_layout(
        transition_duration=300,
        margin={"r":0,"t":30,"l":0,"b":0},
        coloraxis_colorbar=dict(
            title="Pharmacy Count",
            # tickmode="linear",
            # tick0=0,
            # dtick=max_count//5 if max_count > 0 else 100
        ),
        geo=dict(
            showframe=False,
            showcoastlines=True,
            projection_type='albers usa'
        )
    )
    
    return fig, total_count

