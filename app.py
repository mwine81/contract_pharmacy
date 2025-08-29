from dash.dependencies import Input, Output, State
from dash import html, dcc, callback, Dash, callback_context
from figure import create_fips_fig, create_state_fig

app = Dash(__name__)

app.layout = html.Div([
    html.H1(id='title', style={'text-align': 'center', 'margin-bottom': '10px'}),
    
    # User guidance message
    html.Div([
        html.P("👆 Click 'Start Animation' to begin the yearly progression, or use the year slider below to jump to a specific year.", 
               style={
                   'text-align': 'center', 
                   'font-size': '16px', 
                   'color': '#666',
                   'margin': '10px',
                   'padding': '10px',
                   'background-color': '#e9ecef',
                   'border-radius': '5px'
               })
    ]),
    
    # Control panel
    html.Div([
        html.Div([
            html.Button(
                'Start Animation', 
                id='play-pause-button', 
                n_clicks=0,
                style={
                    'margin': '5px', 
                    'padding': '10px 20px', 
                    'font-size': '16px',
                    'background-color': '#007bff',
                    'color': 'white',
                    'border': 'none',
                    'border-radius': '5px',
                    'cursor': 'pointer'
                }
            ),
            html.Button(
                'Reset to 1995', 
                id='reset-button', 
                n_clicks=0,
                style={
                    'margin': '5px', 
                    'padding': '10px 20px', 
                    'font-size': '16px',
                    'background-color': '#6c757d',
                    'color': 'white',
                    'border': 'none',
                    'border-radius': '5px',
                    'cursor': 'pointer'
                }
            )
        ], style={'display': 'flex', 'justify-content': 'center', 'margin': '10px'}),
        
        html.Div([
            html.Label('Animation Speed:', style={'margin-right': '10px', 'font-weight': 'bold'}),
            dcc.Slider(
                id='speed-slider',
                min=100,
                max=2000,
                step=100,
                value=500,
                marks={100: 'Fast', 500: 'Normal', 1000: 'Slow', 2000: 'Very Slow'},
                tooltip={"placement": "bottom", "always_visible": True}
            )
        ], style={'width': '400px', 'margin': '10px auto'}),
        
        html.Div([
            html.Label('Select Year:', style={'margin-right': '10px', 'font-weight': 'bold'}),
            dcc.Slider(
                id='year-slider',
                min=1995,
                max=2025,
                step=1,
                value=1995,
                marks={i: str(i) for i in range(1995, 2026, 5)},
                tooltip={"placement": "bottom", "always_visible": True}
            )
        ], style={'width': '600px', 'margin': '10px auto'})
    ], style={'background-color': '#f8f9fa', 'padding': '20px', 'border-radius': '10px', 'margin': '20px'}),
    
    dcc.Graph(id='map', style={'height': '70vh'}),
    
    # County-level drill-down section
    html.Div([
        html.H3(id='county-title', children='Click on a state above to view county-level data', 
                style={'text-align': 'center', 'color': '#666', 'margin': '20px'}),
        dcc.Graph(id='county-map', style={'height': '60vh', 'display': 'none'})
    ], id='county-section'),
    
    dcc.Interval(
        id='interval-component',
        interval=500,
        n_intervals=0,
        disabled=True
    ),
    dcc.Store(id='animation-state', data={'running': False, 'current_year': 1995}),
    dcc.Store(id='selected-state', data={'state': None, 'year': 1995})
])


@app.callback(
    Output('map', 'figure', allow_duplicate=True),
    Output('title', 'children', allow_duplicate=True),
    Input('map', 'id'),
    prevent_initial_call='initial_duplicate'
)
def load_initial_map(_):
    """Load the map with 1995 data on initial page load"""
    fig, total_ct = create_state_fig(1995)
    title = f'Contract Pharmacies by State - 1995 ({total_ct:,} Total Contract Pharmacies)'
    return fig, title

# Callback to control the play/pause button and interval
@app.callback(
    Output('interval-component', 'disabled'),
    Output('interval-component', 'interval'),
    Output('play-pause-button', 'children'),
    Output('animation-state', 'data'),
    [Input('play-pause-button', 'n_clicks'),
     Input('reset-button', 'n_clicks'),
     Input('speed-slider', 'value'),
     Input('year-slider', 'value')],
    [State('animation-state', 'data')]
)
def toggle_animation(play_clicks, reset_clicks, speed, slider_year, state):
    ctx = callback_context
    if not ctx.triggered:
        return True, speed, 'Start Animation', {'running': False, 'current_year': 1995}
    
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    if button_id == 'reset-button':
        return True, speed, 'Start Animation', {'running': False, 'current_year': 1995}
    elif button_id == 'year-slider':
        # When user manually changes year, update the stored year but keep running state
        current_running = state.get('running', False)
        button_text = 'Pause Animation' if current_running else 'Start Animation'
        return not current_running, speed, button_text, {'running': current_running, 'current_year': slider_year}
    elif button_id == 'speed-slider':
        return state.get('running', False) == False, speed, state.get('button_text', 'Start Animation'), state
    elif button_id == 'play-pause-button':
        current_year = state.get('current_year', 1995)
        if state.get('running', False):
            # Pausing - keep current year
            return True, speed, 'Start Animation', {'running': False, 'current_year': current_year}
        else:
            # Starting - use stored current year
            return False, speed, 'Pause Animation', {'running': True, 'current_year': current_year}
    
    return True, speed, 'Start Animation', {'running': False, 'current_year': 1995}

@app.callback(
    Output('map', 'figure'),
    Output('title', 'children'),
    Output('year-slider', 'value'),
    Output('animation-state', 'data', allow_duplicate=True),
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
    
    # Create figure and get statistics
    fig, total_ct = create_state_fig(current_year)
    
    title = f'Contract Pharmacies by State - {current_year} ({total_ct:,} Total Contract Pharmacies)'
    
    return fig, title, current_year, new_state

# Callback for state click drill-down to county level
@app.callback(
    Output('county-map', 'figure'),
    Output('county-map', 'style'),
    Output('county-title', 'children'),
    Output('selected-state', 'data'),
    [Input('map', 'clickData')],
    [State('animation-state', 'data')]
)
def update_county_map(click_data, animation_state):
    current_year = animation_state.get('current_year', 1995)
    
    if not click_data:
        return {}, {'height': '60vh', 'display': 'none'}, 'Click on a state above to view county-level data', {'state': None, 'year': current_year}
    
    # User clicked on a state
    try:
        clicked_state = click_data['points'][0]['location']
        
        # Create county-level figure for the clicked state at the time of click
        county_fig = create_fips_fig(current_year, clicked_state)
        
        # Update county figure layout for better display
        county_fig.update_layout(
            title=f'Contract Pharmacies by County in {clicked_state} - {current_year}',
            title_x=0.5,
            margin={"r":20,"t":50,"l":20,"b":20}
        )
        
        return (county_fig, 
                {'height': '60vh', 'display': 'block'}, 
                f'Contract Pharmacies by County in {clicked_state} - {current_year}',
                {'state': clicked_state, 'year': current_year})
    
    except (KeyError, IndexError, TypeError):
        # Error in processing click data
        return {}, {'height': '60vh', 'display': 'none'}, 'Click on a state above to view county-level data', {'state': None, 'year': current_year}

if __name__ == '__main__':
    app.run(debug=True)