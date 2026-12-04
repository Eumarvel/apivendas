from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.customer import Customer
from app.models.product import Product
from app.models.sale import Sale, SaleItem
from app.models.user import User
from app.schemas.sale import SaleCreate, SaleOut

router = APIRouter()

@router.post("/", response_model=SaleOut, status_code=status.HTTP_201_CREATED)
def create_sale(data: SaleCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not db.get(Customer, data.customer_id):
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    # Consolida produtos repetidos no mesmo pedido.
    quantities: dict[int, int] = {}
    for item in data.items:
        quantities[item.product_id] = quantities.get(item.product_id, 0) + item.quantity

    try:
        total = Decimal("0.00")
        sale_items = []
        for product_id, quantity in quantities.items():
            # FOR UPDATE impede duas vendas simultâneas de consumirem o mesmo estoque.
            product = db.scalar(select(Product).where(Product.id == product_id).with_for_update())
            if not product or not product.is_active:
                raise HTTPException(status_code=404, detail=f"Produto {product_id} não encontrado ou inativo")
            if product.stock < quantity:
                raise HTTPException(status_code=409, detail=f"Estoque insuficiente para {product.name}")
            subtotal = product.price * quantity
            total += subtotal
            product.stock -= quantity
            sale_items.append(SaleItem(product_id=product.id, quantity=quantity,
                                       unit_price=product.price, subtotal=subtotal))

        sale = Sale(customer_id=data.customer_id, user_id=current_user.id, total=total, items=sale_items)
        db.add(sale)
        db.commit()
        db.refresh(sale)
        return db.scalar(select(Sale).options(selectinload(Sale.items)).where(Sale.id == sale.id))
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Não foi possível registrar a venda")

@router.get("/", response_model=list[SaleOut])
def list_sales(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    if skip < 0 or not 1 <= limit <= 100:
        raise HTTPException(status_code=400, detail="Paginação inválida")
    stmt = select(Sale).options(selectinload(Sale.items)).order_by(Sale.id.desc()).offset(skip).limit(limit)
    return db.scalars(stmt).all()

@router.get("/{sale_id}", response_model=SaleOut)
def get_sale(sale_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    stmt = select(Sale).options(selectinload(Sale.items)).where(Sale.id == sale_id)
    sale = db.scalar(stmt)
    if not sale:
        raise HTTPException(status_code=404, detail="Venda não encontrada")
    return sale
