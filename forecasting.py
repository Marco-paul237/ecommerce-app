from prophet import Prophet
import pandas as pd
from sqlalchemy.orm import Session

def generate_forecast(db: Session, product_id: int = None, periods: int = 30):
    query = "SELECT order_date, SUM(quantity) as sales FROM orders"
    if product_id:
        query += f" WHERE product_id = {product_id}"
    query += " GROUP BY DATE(order_date)"
    
    df = pd.read_sql(query, db.bind)
    if df.empty:
        return None
    
    df.columns = ['ds', 'y']
    model = Prophet(yearly_seasonality=True, daily_seasonality=False)
    model.fit(df)
    
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(periods)