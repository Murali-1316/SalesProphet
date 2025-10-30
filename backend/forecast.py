import sys
import json
import pandas as pd
from datetime import datetime
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX
from prophet import Prophet

def load_data():
    with open('cement_sales_data.json', 'r') as f:
        data = json.load(f)
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'], unit='ms')
    # Resample to monthly sales sum
    df.set_index('date', inplace=True)
    monthly_sales = df['sales'].resample('MS').sum().reset_index()
    return monthly_sales

def forecast_arima(data, months):
    model = ARIMA(data['sales'], order=(1,1,1))
    model_fit = model.fit()
    forecast = model_fit.forecast(steps=months)
    last_date = data['date'].max()
    dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=months, freq='MS')
    return forecast.tolist(), dates.strftime('%Y-%m').tolist()

def forecast_sarima(data, months):
    model = SARIMAX(data['sales'], order=(1,1,1), seasonal_order=(1,1,1,12))
    model_fit = model.fit(disp=False)
    forecast = model_fit.forecast(steps=months)
    last_date = data['date'].max()
    dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=months, freq='MS')
    return forecast.tolist(), dates.strftime('%Y-%m').tolist()

def forecast_prophet(data, months):
    prophet_df = data.rename(columns={'date': 'ds', 'sales': 'y'})
    model = Prophet()
    model.fit(prophet_df)
    future = model.make_future_dataframe(periods=months, freq='MS')
    forecast = model.predict(future)
    forecasted = forecast.tail(months)
    return forecasted['yhat'].tolist(), forecasted['ds'].dt.strftime('%Y-%m').tolist()

if __name__ == '__main__':
    model = sys.argv[1]
    months = int(sys.argv[2])
    data = load_data()

    try:
        if model == 'arima':
            values, dates = forecast_arima(data, months)
        elif model == 'sarima':
            values, dates = forecast_sarima(data, months)
        elif model == 'prophet':
            values, dates = forecast_prophet(data, months)
        else:
            print(json.dumps({'error': 'Invalid model'}))
            sys.exit(1)
        print(json.dumps({'values': values, 'dates': dates}))
    except Exception as e:
        print(json.dumps({'error': str(e)}))
        sys.exit(1)
