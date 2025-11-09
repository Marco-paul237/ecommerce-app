from sqlalchemy.orm import Session
from database import Product, Order
import shutil

def create_product(db: Session, name: str, price: float, image_path: str):
    db_product = Product(name=name, price=price, image_path=image_path)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def get_products(db: Session):
    return db.query(Product).all()

def create_order(db: Session, product_id: int, quantity: int):
    order = Order(product_id=product_id, quantity=quantity)
    db.add(order)
    db.commit()
    return order

def get_sales_data(db: Session):
    return db.query(Order).all()