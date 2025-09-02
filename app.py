import dash_mantine_components as dmc
from dash import Dash, html, dcc, Input, Output, State, callback_context
import polars as pl
from figure import create_fips_fig, create_state_fig

app = Dash(__name__, suppress_callback_exceptions=True)

# App layout using Mantine AppShell
app.layout = dmc.MantineProvider([
    dmc.AppShell(
        children=[
            # Header with title
            dmc.AppShellHeader(
                dmc.Group(
                    children=[
                        dmc.Burger(
                            id="burger", 
                            size="sm", 
                            hiddenFrom="sm", 
                            opened=False
                        ),
                        dmc.Title(
                            "Contract Pharmacy Visualization", 
                            c="blue",
                            size="h3"
                        ),
                        dmc.Text(
                            id="title-subtitle",
                            children="Interactive visualization of contract pharmacy data across the United States",
                            c="gray",
                            size="sm"
                        )
                    ],
                    justify="space-between",
                    align="center",
                    h="100%",
                    px="md",
                )
            ),
            
            # Navigation sidebar with controls
            dmc.AppShellNavbar(
                id="navbar",
                children=[
                    dmc.Title("Controls", order=4, mb="md"),
                    
                    # Animation controls
                    dmc.Stack([
                        dmc.Text("Animation", fw="bold", size="sm"),
                        dmc.Group([
                            dmc.Button(
                                "▶ Start",
                                id="play-pause-button",
                                variant="filled",
                                size="sm",
                                n_clicks=0
                            ),
                            dmc.Button(
                                "⏹ Reset",
                                id="reset-button",
                                variant="outline",
                                size="sm",
                                n_clicks=0
                            )
                        ], gap="xs"),
                    ], gap="xs"),
                    
                    dmc.Divider(my="md"),
                    
                    # Speed control
                    dmc.Stack([
                        dmc.Text("Animation Speed", fw="bold", size="sm"),
                        html.Div([
                            dcc.Slider(
                                id='speed-slider',
                                min=100,
                                max=2000,
                                step=100,
                                value=500,
                                marks={
                                    100: {'label': 'Fast', 'style': {'fontSize': '10px'}},
                                    500: {'label': 'Normal', 'style': {'fontSize': '10px'}},
                                    1000: {'label': 'Slow', 'style': {'fontSize': '10px'}},
                                    2000: {'label': 'Very Slow', 'style': {'fontSize': '10px'}}
                                },
                                tooltip={"placement": "bottom", "always_visible": False}
                            )
                        ], style={'margin': '10px 0'})
                    ], gap="xs"),
                    
                    dmc.Divider(my="md"),
                    
                    # Year control
                    dmc.Stack([
                        dmc.Group([
                            dmc.Text("Year", fw="bold", size="sm"),
                            dmc.Badge(
                                id="current-year-badge",
                                children="1995",
                                variant="light",
                                size="sm"
                            )
                        ], justify="space-between"),
                        html.Div([
                            dcc.Slider(
                                id='year-slider',
                                min=1995,
                                max=2025,
                                step=1,
                                value=1995,
                                marks={
                                    i: {'label': str(i), 'style': {'fontSize': '10px'}} 
                                    for i in range(1995, 2026, 10)
                                },
                                tooltip={"placement": "bottom", "always_visible": False}
                            )
                        ], style={'margin': '10px 0'})
                    ], gap="xs"),
                    
                    dmc.Divider(my="md"),
                    
                    # Statistics
                    dmc.Stack([
                        dmc.Text("Quick Stats", fw="bold", size="sm"),
                        html.Div(id="stats-panel")
                    ], gap="xs")
                ],
                p="md",
            ),
            
            # Main content area
            dmc.AppShellMain([
                # Instruction banner
                dmc.Alert(
                    "👆 Use the controls in the sidebar to start animation or jump to a specific year. Click on any state to view county-level details.",
                    title="How to Use",
                    color="blue",
                    mb="md",
                    variant="light"
                ),
                
                # Main content container with maps
                dmc.Grid([
                    dmc.GridCol([
                        dmc.Paper([
                            dmc.Stack([
                                dmc.Group([
                                    dmc.Title("State Overview", order=4),
                                    dmc.Text("Click on any state to view county details →", 
                                           size="sm", c="gray")
                                ], justify="space-between", align="center"),
                                dcc.Graph(
                                    id='map',
                                    figure={},
                                    style={'height': '50vh'}
                                )
                            ], gap="xs")
                        ], p="md", shadow="sm", radius="md")
                    ], span=12),
                    
                    dmc.GridCol([
                        dmc.Paper([
                            dmc.Stack([
                                dmc.Group([
                                    dmc.Title(id="county-title", children="County Details", order=4),
                                    dmc.Text(id="county-subtitle", 
                                           children="Select a state to view county-level data",
                                           size="sm", c="gray")
                                ], justify="space-between", align="center"),
                                dcc.Graph(
                                    id='county-map',
                                    figure={},
                                    style={'height': '50vh'}
                                )
                            ], gap="xs")
                        ], p="md", shadow="sm", radius="md")
                    ], span=12)
                ], gutter="md"),
                
                # Hidden stores and interval
                dcc.Interval(
                    id='interval-component',
                    interval=500,
                    n_intervals=0,
                    disabled=True
                ),
                dcc.Store(id='animation-state', data={'running': False, 'current_year': 1995}),
                dcc.Store(id='selected-state', data={'state': None, 'year': 1995})
            ])
        ],
        header={"height": 70},
        navbar={
            "width": 300,
            "breakpoint": "sm", 
            "collapsed": {"mobile": True}
        },
        padding="md",
        id="appshell"
    )
])


# Navbar toggle callback
@app.callback(
    Output("appshell", "navbar"),
    Input("burger", "opened"),
    State("appshell", "navbar"),
)
def navbar_toggle(opened, navbar):
    navbar["collapsed"] = {"mobile": not opened}
    return navbar


# Initial map load callback
@app.callback(
    [Output('map', 'figure'),
     Output('current-year-badge', 'children')],
    Input('map', 'id'),
    prevent_initial_call=False
)
def load_initial_map(_):
    """Load the initial map with 1995 data"""
    fig, total_ct = create_state_fig(1995)
    return fig, "1995"


# Animation control callback
@app.callback(
    [Output('interval-component', 'disabled'),
     Output('interval-component', 'interval'),
     Output('play-pause-button', 'children'),
     Output('animation-state', 'data')],
    [Input('play-pause-button', 'n_clicks'),
     Input('reset-button', 'n_clicks'),
     Input('speed-slider', 'value'),
     Input('year-slider', 'value')],
    [State('animation-state', 'data')]
)
def toggle_animation(play_clicks, reset_clicks, speed, slider_year, state):
    ctx = callback_context
    if not ctx.triggered:
        return True, speed, '▶ Start', {'running': False, 'current_year': 1995}
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if button_id == 'reset-button':
        return True, speed, '▶ Start', {'running': False, 'current_year': 1995}
    elif button_id == 'year-slider':
        current_running = state.get('running', False)
        button_text = '⏸ Pause' if current_running else '▶ Start'
        return not current_running, speed, button_text, {'running': current_running, 'current_year': slider_year}
    elif button_id == 'speed-slider':
        return state.get('running', False) == False, speed, state.get('button_text', '▶ Start'), state
    elif button_id == 'play-pause-button':
        current_year = state.get('current_year', 1995)
        if state.get('running', False):
            return True, speed, '▶ Start', {'running': False, 'current_year': current_year}
        else:
            return False, speed, '⏸ Pause', {'running': True, 'current_year': current_year}
    
    return True, speed, '▶ Start', {'running': False, 'current_year': 1995}


# Main map update callback
@app.callback(
    [Output('map', 'figure', allow_duplicate=True),
     Output('year-slider', 'value'),
     Output('current-year-badge', 'children', allow_duplicate=True),
     Output('animation-state', 'data', allow_duplicate=True)],
    [Input('interval-component', 'n_intervals'),
     Input('play-pause-button', 'n_clicks'),
     Input('reset-button', 'n_clicks'),
     Input('year-slider', 'value')],
    [State('animation-state', 'data')],
    prevent_initial_call=True
)
def update_map(n, play_clicks, reset_clicks, manual_year, state):
    ctx = callback_context
    years = list(range(1995, 2026))
    
    if not ctx.triggered:
        current_year = 1995
        new_state = {'running': False, 'current_year': 1995}
    else:
        trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
        
        if trigger_id == 'reset-button':
            current_year = 1995
            new_state = {'running': False, 'current_year': 1995}
        elif trigger_id == 'year-slider':
            current_year = manual_year
            new_state = {'running': state.get('running', False), 'current_year': manual_year}
        elif trigger_id == 'interval-component' and state.get('running', False):
            current_year_index = n % len(years)
            current_year = years[current_year_index]
            new_state = {'running': True, 'current_year': current_year}
        else:
            current_year = state.get('current_year', 1995)
            new_state = state
    
    fig, total_ct = create_state_fig(current_year)
    
    return fig, current_year, str(current_year), new_state


# County drill-down callback
@app.callback(
    [Output('county-map', 'figure'),
     Output('county-title', 'children'),
     Output('county-subtitle', 'children'),
     Output('selected-state', 'data')],
    [Input('map', 'clickData')],
    [State('animation-state', 'data')]
)
def update_county_map(click_data, animation_state):
    current_year = animation_state.get('current_year', 1995)
    
    if not click_data:
        return {}, 'County Details', 'Select a state to view county-level data', {'state': None, 'year': current_year}
    
    try:
        clicked_state = click_data['points'][0]['location']
        county_fig = create_fips_fig(current_year, clicked_state)
        
        county_fig.update_layout(
            title=None,  # Remove title as we have it in the header
            margin={"r":20,"t":20,"l":20,"b":20}
        )
        
        return (county_fig, 
                f'{clicked_state} Counties',
                f'County-level data for {clicked_state} in {current_year}',
                {'state': clicked_state, 'year': current_year})
    
    except (KeyError, IndexError, TypeError):
        return {}, 'County Details', 'Select a state to view county-level data', {'state': None, 'year': current_year}


# Stats panel update callback
@app.callback(
    Output('stats-panel', 'children'),
    [Input('year-slider', 'value'),
     Input('selected-state', 'data')]
)
def update_stats_panel(year, selected_state):
    try:
        # Use the same data filtering approach as the figure functions
        from figure import base_filter, data_for_state_chart
        
        # Get data for the current year
        df_year = base_filter(year).collect()
        
        total_contracts = df_year.height
        total_states = df_year.select('pharmacy_state').n_unique()
        
        stats = [
            html.Div([
                html.Div([
                    html.Div(f"{total_contracts:,}", style={'font-weight': 'bold', 'font-size': '18px', 'text-align': 'center'}),
                    html.Div("Total Contracts", style={'font-size': '12px', 'color': 'gray', 'text-align': 'center'})
                ], style={'background': '#e3f2fd', 'padding': '10px', 'border-radius': '5px', 'margin': '2px'}),
                
                html.Div([
                    html.Div(f"{total_states}", style={'font-weight': 'bold', 'font-size': '18px', 'text-align': 'center'}),
                    html.Div("Active States", style={'font-size': '12px', 'color': 'gray', 'text-align': 'center'})
                ], style={'background': '#e8f5e8', 'padding': '10px', 'border-radius': '5px', 'margin': '2px'})
            ], style={'display': 'grid', 'grid-template-columns': '1fr 1fr', 'gap': '5px', 'margin-bottom': '10px'})
        ]
        
        if selected_state and selected_state.get('state'):
            # Get state-specific data
            state_name = selected_state['state']
            state_df = base_filter(year).filter(pl.col('pharmacy_state') == state_name).collect()
            state_contracts = state_df.height
            state_counties = state_df.select('pharmacy_fips').n_unique()
            
            stats.append(
                html.Div([
                    html.Div([
                        html.Div(f"{state_contracts:,}", style={'font-weight': 'bold', 'font-size': '18px', 'text-align': 'center'}),
                        html.Div(f"{state_name} Contracts", style={'font-size': '12px', 'color': 'gray', 'text-align': 'center'})
                    ], style={'background': '#fff3e0', 'padding': '10px', 'border-radius': '5px', 'margin': '2px'}),
                    
                    html.Div([
                        html.Div(f"{state_counties}", style={'font-weight': 'bold', 'font-size': '18px', 'text-align': 'center'}),
                        html.Div("Counties", style={'font-size': '12px', 'color': 'gray', 'text-align': 'center'})
                    ], style={'background': '#f3e5f5', 'padding': '10px', 'border-radius': '5px', 'margin': '2px'})
                ], style={'display': 'grid', 'grid-template-columns': '1fr 1fr', 'gap': '5px'})
            )
        
        return stats
    
    except Exception as e:
        # Return a fallback stats panel in case of error
        return html.Div([
            html.Div("Error loading stats", style={'text-align': 'center', 'color': 'red', 'padding': '10px'})
        ])


if __name__ == '__main__':
    app.run(debug=True)
