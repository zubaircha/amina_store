from fastapi import APIRouter, UploadFile, File, Form, Depends, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app import models, schemas, database, crud
import shutil, os

router = APIRouter()


# Ensure images folder exists
if not os.path.exists("images"):
    os.makedirs("images")

# ---------------- CREATE PRODUCT ----------------
@router.post("/", response_model=schemas.ProductOut)
async def create_product(
    name: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    discount: float = Form(0),
    size_guide: str = Form(...),
    category: str = Form(...),
    s_stock: int = Form(0),
    m_stock: int = Form(0),
    l_stock: int = Form(0),
    xl_stock: int = Form(0),
    front_image: UploadFile = File(...),
    back_image: UploadFile = File(...),
    left_image: UploadFile = File(...),
    right_image: UploadFile = File(...),
    db: Session = Depends(database.get_db)
):
    product_data = schemas.ProductCreate(
        name=name,
        description=description,
        price=price,
        discount=discount,
        size_guide=size_guide,
        category=category,
        s_stock=s_stock,
        m_stock=m_stock,
        l_stock=l_stock,
        xl_stock=xl_stock
    )

    images = {
        "front": front_image,
        "back": back_image,
        "left": left_image,
        "right": right_image,
    }

    product = crud.create_product(db, product_data, images)
    return product



# ---------------- READ PRODUCTS ----------------
@router.get("/", response_model=list[schemas.ProductOut])
def read_products(
    skip: int = 0,
    limit: int = 10,
    category: str = Query(None),
    min_price: float = Query(None),
    max_price: float = Query(None),
    min_discount: float = Query(None),
    search: str = Query(None),
    sort_by: str = Query("id"),
    sort_order: str = Query("asc"),
    db: Session = Depends(database.get_db)
):
    products = crud.get_products(
        db=db,
        skip=skip,
        limit=limit,
        category=category,
        min_price=min_price,
        max_price=max_price,
        min_discount=min_discount,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order
    )

    # Sort images
    for product in products:
        product.images.sort(key=lambda x: ["front","back","left","right"].index(x.position) 
                            if x.position in ["front","back","left","right"] else 99)

    return products


# ---------------- SEARCH PRODUCTS ----------------
@router.get("/search/", response_model=list[schemas.ProductOut])
def search_products(
    query: str = Query(..., description="Search term for product name or description"),
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(database.get_db)
):
    products = db.query(models.Product).filter(
        or_(
            models.Product.name.ilike(f"%{query}%"),
            models.Product.description.ilike(f"%{query}%")
        )
    ).offset(skip).limit(limit).all()

    # Sort images only; discounted_price is property, no need to assign
    for product in products:
        product.images.sort(key=lambda x: ["front","back","left","right"].index(x.position) 
                            if x.position in ["front","back","left","right"] else 99)

    return products

@router.get("/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(database.get_db)):
    product = crud.get_product_by_id(db, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product