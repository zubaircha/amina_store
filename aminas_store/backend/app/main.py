from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routes import users, products, orders
from app.database import engine, Base
import os
from fastapi.middleware.cors import CORSMiddleware

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="My Shop API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000",  "http://192.168.100.4:3000"],
        # React dev server
    allow_credentials=True,
    allow_methods=["*"],                      # allow GET, POST, etc.
    allow_headers=["*"],                      # allow headers like Authorization
)

# Include routes
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(products.router, prefix="/products", tags=["Products"])
app.include_router(orders.router, prefix="/orders", tags=["Orders"])

# Ensure images folder exists
if not os.path.exists("images"):
    os.makedirs("images")

# Mount static files for product images
app.mount("/images", StaticFiles(directory="images"), name="images")

@app.get("/")
def root():
    return {"message": "Welcome to My Shop API"}
