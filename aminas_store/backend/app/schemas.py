from pydantic import BaseModel
from typing import List, Optional

# ---------------- USERS ----------------
class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    class Config:
        model_config = {"from_attributes": True}

# ---------------- PRODUCT SIZES ----------------
class ProductSizeBase(BaseModel):
    size: str
    stock: int

class ProductSizeCreate(ProductSizeBase):
    pass

class ProductSizeOut(ProductSizeBase):
    id: int
    class Config:
        model_config = {"from_attributes": True}

# ---------------- PRODUCT IMAGES ----------------
class ProductImageOut(BaseModel):
    id: int
    image_url: str
    position: str
    class Config:
        model_config = {"from_attributes": True}

# ---------------- PRODUCTS ----------------
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    discount: Optional[float] = 0
    size_guide: Optional[str] = None
    category: Optional[str] = None

class ProductCreate(ProductBase):
    s_stock: int = 0
    m_stock: int = 0
    l_stock: int = 0
    xl_stock: int = 0

class ProductOut(ProductBase):
    id: int
    images: List[ProductImageOut] = []
    sizes: List[ProductSizeOut] = []   # ✅ sizes included

    class Config:
        model_config = {"from_attributes": True}

# ---------------- ORDERS ----------------
class OrderItemBase(BaseModel):
    product_id: int
    quantity: int
    size: str

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemOut(OrderItemBase):
    id: int
    price: float
    class Config:
        model_config = {"from_attributes": True}

class OrderCreate(BaseModel):
    user_id: int
    items: List[OrderItemCreate]
    shipping_address: str
    city: str
    phone: str

class OrderOut(BaseModel):
    id: int
    status: str
    total_price: float
    items: List[OrderItemOut]
    class Config:
        model_config = {"from_attributes": True}
