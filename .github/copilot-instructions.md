# Copilot Instructions for AI Agents

## Project Overview
This project is a Dash web application for visualizing contract pharmacy data by county and year. It uses Polars for data processing and Plotly for map visualization. The codebase is organized for modular data loading, transformation, and visualization.

## Architecture & Data Flow
- **Data Loading:**
  - `main.py` provides `load_data()` (reads `data/clean_contracts.parquet` and joins ZIP-to-county data) and `categorize_pharmacies()` (categorizes by count).
  - `zip.py` provides `load_zip_to_county()` (reads ZIP-to-county mapping from a CSV defined in `config.py`).
- **Visualization:**
  - `figure.py` defines `create_fig(df)` which builds a Plotly choropleth using a GeoJSON file (`data/counties.json`).
- **App Entrypoint:**
  - `app.py` wires everything together: loads and filters data by year, categorizes, and renders the map in a Dash app. The year is animated via an interval component.

## Key Files & Directories
- `app.py`: Dash app, callbacks, and main loop
- `main.py`: Data loading and transformation logic
- `zip.py`: ZIP-to-county mapping logic
- `figure.py`: Plotly figure creation
- `contract_data/`: Data cleaning and ETL scripts
- `data/`: Contains input data files (parquet, json)
- `config.py`: Centralized file paths and settings

## Patterns & Conventions
- **DataFrames:** Use Polars LazyFrames for efficient, chainable data transformations.
- **Geo Data:** All county-level mapping uses FIPS codes as keys.
- **Categorization:** Pharmacy counts are binned using `categorize_pharmacies()` in `main.py`.
- **File Paths:** All paths are managed via `config.py` constants.
- **No hardcoded paths** in logic—always use config.

## Developer Workflows
- **Run the app:**
  ```bash
  uv run app.py
  # or
  python app.py
  ```
- **Data refresh:**
  - Update `data/clean_contracts.parquet` and `data/counties.json` as needed.
  - ZIP-to-county mapping is sourced from the path in `config.py`.
- **Debugging:**
  - Check for missing or mismatched FIPS codes if the map is blank.
  - Ensure all required data files exist and are up to date.

## Integration Points
- **Dash/Plotly:** For interactive web UI and map rendering.
- **Polars:** For all data processing (not pandas).
- **External Data:**
  - `data/clean_contracts.parquet` (main data)
  - `data/counties.json` (GeoJSON for map)
  - ZIP-to-county CSV (see `config.py`)

## Example: Adding a New Data Field
1. Update `main.py` to include the new field in `load_data()`.
2. Adjust `figure.py` to use the new field in `create_fig()` if needed.
3. Update Dash callbacks in `app.py` to pass the new data.

---

**If you are unsure about a workflow or data dependency, check `config.py` and the referenced data files first.**
