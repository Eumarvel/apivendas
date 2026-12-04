from fastapi import APIRouter
from app.api.v1.endpoints import auth, customers, products, sales

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Autenticação"])
api_router.include_router(customers.router, prefix="/customers", tags=["Clientes"])
api_router.include_router(products.router, prefix="/products", tags=["Produtos"])
api_router.include_router(sales.router, prefix="/sales", tags=["Vendas"])
