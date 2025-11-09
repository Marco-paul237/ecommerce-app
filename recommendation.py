import pandas as pd
from sklearn.neighbors import NearestNeighbors
import numpy as np

def train_recommendation_model(db):
    orders = pd.read_sql("SELECT product_id, COUNT(*) as sales FROM orders GROUP BY product_id", db.bind)
    products = pd.read_sql("SELECT id, name FROM products", db.bind)
    if orders.empty:
        return None, products
    
    # Create simple item similarity based on purchase patterns
    data = orders.set_index('product_id').reindex(products['id'], fill_value=0)
    model = NearestNeighbors(n_neighbors=3, metric='cosine')
    model.fit(data)
    return model, products

def get_recommendations(db, product_id: int, top_n: int = 3):
    model, products = train_recommendation_model(db)
    if model is None:
        return []
    
    try:
        idx = products[products['id'] == product_id].index[0]
        distances, indices = model.kneighbors([[0]*len(products)], n_neighbors=top_n+1)
        recs = products.iloc[indices[0][1:]]['id'].tolist()
        return recs
    except:
        return []