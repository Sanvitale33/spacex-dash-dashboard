# Import required libraries
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the airline data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Create a dash application
app = dash.Dash(__name__)

# ---------------- Layout ----------------
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'font-size': 40}),

    dcc.Dropdown(
        id='site-dropdown',
        options=[
            {'label': 'All Sites', 'value': 'ALL'},
            {'label': 'CCAFS LC-40', 'value': 'CCAFS LC-40'},
            {'label': 'VAFB SLC-4E', 'value': 'VAFB SLC-4E'},
            {'label': 'KSC LC-39A', 'value': 'KSC LC-39A'},
            {'label': 'CCAFS SLC-40', 'value': 'CCAFS SLC-40'}
        ],
        value='ALL',
        placeholder="Select a Launch Site here",
        searchable=True
    ),

    html.Br(),
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),

    html.P("Payload range (Kg):"),
    dcc.RangeSlider(
        id='payload-slider',
        min=min_payload,
        max=max_payload,
        step=1000,
        marks={
            int(min_payload): str(int(min_payload)),
            int((min_payload + max_payload) / 4): str(int((min_payload + max_payload) / 4)),
            int((min_payload + max_payload) / 2): str(int((min_payload + max_payload) / 2)),
            int((3 * (min_payload + max_payload) / 4)): str(int((3 * (min_payload + max_payload) / 4))),
            int(max_payload): str(int(max_payload)),
        },
        value=[min_payload, max_payload],
    ),

    html.Br(),
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

# ---------------- Callbacks ----------------

# TASK 2: Pie chart callback
@app.callback(
    Output('success-pie-chart', 'figure'),
    Input('site-dropdown', 'value')
)
def update_success_pie(selected_site):
    if selected_site == 'ALL':
        df_all = spacex_df.groupby('Launch Site')['class'].sum().reset_index()
        fig = px.pie(
            df_all, values='class', names='Launch Site',
            title='Total Successful Launches by Site'
        )
        return fig

    site_df = spacex_df[spacex_df['Launch Site'] == selected_site]
    outcome_counts = (
        site_df['class']
        .replace({1: 'Success', 0: 'Failure'})
        .value_counts()
        .reset_index()
        .rename(columns={'index': 'Outcome', 'class': 'Count'})
    )
    fig = px.pie(
        outcome_counts, values='Count', names='Outcome',
        title=f'Launch Outcomes for {selected_site}'
    )
    return fig

# TASK 4: Scatter callback (dropdown + slider)
@app.callback(
    Output('success-payload-scatter-chart', 'figure'),
    Input('site-dropdown', 'value'),
    Input('payload-slider', 'value')
)
def update_scatter(selected_site, payload_range):
    low, high = payload_range
    d = spacex_df[(spacex_df['Payload Mass (kg)'] >= low) &
                  (spacex_df['Payload Mass (kg)'] <= high)].copy()
    if selected_site != 'ALL':
        d = d[d['Launch Site'] == selected_site]

    fig = px.scatter(
        d,
        x='Payload Mass (kg)',
        y='class',
        color='Booster Version Category',
        hover_data=['Launch Site', 'Payload Mass (kg)', 'class'],
        title=('Correlation between Payload and Success'
               if selected_site == 'ALL'
               else f'Payload vs Success for {selected_site}')
    )
    fig.update_yaxes(title='Launch Outcome (1 = Success, 0 = Failure)', tickmode='linear')
    fig.update_layout(legend_title_text='Booster Version Category')
    return fig

# ---------------- Run ----------------
if __name__ == '__main__':
    app.run()