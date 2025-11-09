#FastAPI Backend
from fastapi import FastAPI, File, UploadFile, Depends, HTTPException
from sqlalchemy.orm import Session
import shutil, os
from database import SessionLocal
from crud import *
from recommendation import get_recommendations
from forecasting import generate_forecast
from schemas import ProductResponse

app = FastAPI()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.post("/products", response_model=ProductResponse)
async def add_product(name: str, price: float, file: UploadFile = File(...), db: Session = Depends(get_db)):
    image_path = f"static/uploads/{file.filename}"
    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return create_product(db, name, price, image_path)

@app.get("/products")
def list_products(db: Session = Depends(get_db)):
    return get_products(db)

@app.post("/orders")
def add_order(product_id: int, quantity: int, db: Session = Depends(get_db)):
    return create_order(db, product_id, quantity)

@app.get("/recommendations/{product_id}")
def recs(product_id: int, db: Session = Depends(get_db)):
    return {"recommendations": get_recommendations(db, product_id)}

@app.get("/forecast/{product_id}")
def forecast(product_id: int, db: Session = Depends(get_db)):
    return generate_forecast(db, product_id).to_dict('records')

#Frontend Streamlit
import streamlit as st
import requests
import pandas as pd
from PIL import Image

API_URL = "http://localhost:8000"

st.title("E-Commerce Store")

# Add Product
with st.form("add_product"):
    name = st.text_input("Name")
    price = st.number_input("Price", min_value=0.0)
    image = st.file_uploader("Image", type=['png', 'jpg'])
    if st.form_submit_button("Add Product"):
        files = {'file': image}
        response = requests.post(f"{API_URL}/products", data={"name": name, "price": price}, files=files)
        st.success("Added!")

# Show Products
products = requests.get(f"{API_URL}/products").json()
for p in products:
    col1, col2 = st.columns([1, 3])
    with col1:
        try: st.image(Image.open(p['image_path']), width=100)
        except: pass
    with col2:
        st.write(f"**{p['name']}** - ${p['price']}")
        if st.button(f"Buy {p['id']}"):
            requests.post(f"{API_URL}/orders", params={"product_id": p['id'], "quantity": 1})
            st.success("Ordered!")
        
        # Show recommendations
        if st.button(f"Recommendations for {p['id']}"):
            recs = requests.get(f"{API_URL}/recommendations/{p['id']}").json()
            st.write("Recommended:", recs['recommendations'])

# Forecasting
if st.button("Show Sales Forecast"):
    forecast = pd.DataFrame(requests.get(f"{API_URL}/forecast/1").json())
    st.line_chart(forecast.set_index('ds')['yhat'])