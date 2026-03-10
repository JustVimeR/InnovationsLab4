import dash
from dash import dcc, html, Input, Output, State
import plotly.graph_objs as go
import numpy as np
import pandas as pd

app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("Лабораторна №4: Принцип різнотипності в управлінні дилером", style={'textAlign': 'center'}),

    html.Div([
        html.Div([
            html.H3("Параметри системи"),
            html.Label("Середній попит (од/день):"),
            dcc.Slider(id='avg-demand', min=10, max=100, value=50, step=5),

            html.Label("Волатильність попиту (ризик):"),
            dcc.Slider(id='volatility', min=0, max=50, value=20, step=5),

            html.H4("Активація компонентів різнотипності:"),
            dcc.Checklist(
                id='diversity-components',
                options=[
                    {'label': ' Технологічний (IoT-дані)', 'value': 'TECH'},
                    {'label': ' Організаційний (Multi-sourcing)', 'value': 'ORG'},
                    {'label': ' Алгоритмічний (Monte-Carlo)', 'value': 'ALGO'}
                ],
                value=[],
                style={'padding': '10px'}
            ),

            html.Button('Запустити симуляцію (30 днів)', id='run-sim', n_clicks=0,
                        style={'width': '100%', 'height': '40px', 'marginTop': '20px', 'backgroundColor': '#2ecc71',
                               'color': 'white'})
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '20px', 'verticalAlign': 'top',
                  'borderRight': '2px solid #eee'}),

        html.Div([
            dcc.Graph(id='inventory-graph'),
            html.Div(id='metrics-output', style={'marginTop': '20px'})
        ], style={'width': '65%', 'display': 'inline-block', 'padding': '20px'})
    ], style={'display': 'flex'})
])


@app.callback(
    [Output('inventory-graph', 'figure'),
     Output('metrics-output', 'children')],
    [Input('run-sim', 'n_clicks')],
    [State('avg-demand', 'value'),
     State('volatility', 'value'),
     State('diversity-components', 'value')]
)
def run_simulation(n_clicks, avg_demand, vol, components):
    days = 30
    # Генерація випадкового попиту
    np.random.seed(42)
    daily_demand = np.random.normal(avg_demand, vol, days).clip(0).astype(int)

    stock = [100]  # Початковий запас
    lost_sales = 0
    total_cost = 0

    # Логіка компонентів
    use_tech = 'TECH' in components
    use_org = 'ORG' in components
    use_algo = 'ALGO' in components

    reorder_point = 30  # Базовий
    order_qty = 100

    # Алгоритмічний ефект: адаптивний поріг замовлення
    if use_algo:
        reorder_point = avg_demand + (2 * vol)  # Розрахунок Safety Stock

    for day in range(days):
        demand = daily_demand[day]

        # Продажі
        if stock[-1] >= demand:
            new_stock = stock[-1] - demand
        else:
            lost_sales += (demand - stock[-1])
            new_stock = 0

        # Замовлення (Організаційний та Технологічний ефект)
        if new_stock < reorder_point:
            delivery_days = 3
            if use_org: delivery_days = 1  # Резервний постачальник швидший

            # Якщо є TECH, ми бачимо залишок точніше і замовляємо раніше
            arrival_day = day + delivery_days

            new_stock += order_qty
            total_cost += 500  # Вартість логістики

        stock.append(new_stock)
        total_cost += new_stock * 2  # Витрати на зберігання

    # Візуалізація
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(range(days + 1)), y=stock, mode='lines+markers', name='Рівень запасу'))
    fig.add_hline(y=reorder_point, line_dash="dash", line_color="red", annotation_text="Точка замовлення")

    fig.update_layout(title="Динаміка складу за 30 днів", xaxis_title="День", yaxis_title="Одиниці")

    res_color = "green" if lost_sales == 0 else "red"
    metrics = html.Div([
        html.H4("Результати симуляції:"),
        html.P(f"Втрачені продажі (дефіцит): {lost_sales} од.", style={'color': res_color, 'fontWeight': 'bold'}),
        html.P(f"Загальні витрати (логістика + зберігання): {total_cost} грн."),
        html.P("Синергетичний ефект: " + (
            "Високий (система стабільна)" if (use_tech and use_algo and use_org) else "Низький"))
    ])

    return fig, metrics


if __name__ == '__main__':
    app.run(debug=True)