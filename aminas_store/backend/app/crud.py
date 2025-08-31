from sqlalchemy.orm import Session
from sqlalchemy import or_
from passlib.context import CryptContext
import shutil, os
from app import models, schemas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------- USERS ----------------
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = pwd_context.hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_users(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.User).offset(skip).limit(limit).all()

def get_product_by_id(db: Session, product_id: int):
    return db.query(models.Product).filter(models.Product.id == product_id).first()

# ---------------- PRODUCTS ----------------
def create_product(db: Session, product: schemas.ProductCreate, images: dict):
    # Create base product
    db_product = models.Product(
        name=product.name,
        description=product.description,
        price=product.price,
        discount=product.discount,
        size_guide=product.size_guide,
        category=product.category
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    # Add sizes
    sizes = {
        "S": product.s_stock,
        "M": product.m_stock,
        "L": product.l_stock,
        "XL": product.xl_stock,
    }
    for size, stock in sizes.items():
        if stock > 0:
            db_size = models.ProductSize(product_id=db_product.id, size=size, stock=stock)
            db.add(db_size)

    # Save images
    for position, file in images.items():
        if file:
            filename = f"{db_product.id}_{position}_{file.filename}"
            file_path = os.path.join("images", filename)

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            db_image = models.ProductImage(
                product_id=db_product.id,
                image_url=f"/images/{filename}",
                position=position,
            )
            db.add(db_image)

    db.commit()
    db.refresh(db_product)
    return db_product

def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    category: str = None,
    min_price: float = None,
    max_price: float = None,
    min_discount: float = None,
    search: str = None,
    sort_by: str = "id",
    sort_order: str = "asc"
):
    query = db.query(models.Product)

    if category:
        query = query.filter(models.Product.category.ilike(category))
    if min_price is not None:
        query = query.filter(models.Product.price >= min_price)
    if max_price is not None:
        query = query.filter(models.Product.price <= max_price)
    if min_discount is not None:
        query = query.filter(models.Product.discount >= min_discount)
    if search:
        query = query.filter(or_(
            models.Product.name.ilike(f"%{search}%"),
            models.Product.description.ilike(f"%{search}%")
        ))

    # Sorting
    if sort_by not in ["id", "price", "discount"]:
        sort_by = "id"
    sort_column = getattr(models.Product, sort_by)
    sort_column = sort_column.desc() if sort_order == "desc" else sort_column.asc()
    query = query.order_by(sort_column)

    return query.offset(skip).limit(limit).all()

# ---------------- ORDERS ----------------
def create_order(db: Session, order: schemas.OrderCreate):
    db_order = models.Order(
        user_id=order.user_id,
        status="pending",
        total_price=0
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    total = 0
    for item in order.items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        if not product:
            raise ValueError(f"Product {item.product_id} not found")

        # pick price with discount applied
        final_price = product.price - (product.price * product.discount / 100)

        db_item = models.OrderItem(
            order_id=db_order.id,
            product_id=item.product_id,
            size=item.size,
            quantity=item.quantity,
            price=final_price * item.quantity,
        )
        total += db_item.price
        db.add(db_item)

    db_order.total_price = total
    db.commit()
    db.refresh(db_order)
    return db_order

def get_orders(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.Order).offset(skip).limit(limit).all()
