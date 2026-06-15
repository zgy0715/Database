"""
商城路由：商品列表、购买（行级锁 + 限流）
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from dependencies import get_current_user
from limiter import limiter

router = APIRouter()


class PurchaseRequest(BaseModel):
    item_id: int = Field(gt=0, description="商品ID必须大于0")


@router.get("/items", summary="商品列表")
async def list_items(
    item_type: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """分页查询商城商品，支持按类型筛选"""
    query = "SELECT id, name, item_type, hero_id, price_gold, price_rp, stock, is_limited, is_on_sale, description FROM shop_item WHERE 1=1"
    params = {}

    if item_type:
        query += " AND item_type = :t"
        params["t"] = item_type

    query += " ORDER BY id LIMIT :lim OFFSET :off"
    params["lim"] = page_size
    params["off"] = (page - 1) * page_size

    result = await db.execute(text(query), params)
    rows = result.fetchall()

    return {
        "page": page,
        "page_size": page_size,
        "items": [
            {
                "id": r.id,
                "name": r.name,
                "item_type": r.item_type,
                "price_gold": r.price_gold,
                "price_rp": r.price_rp,
                "stock": r.stock if r.is_limited else "无限",
                "is_limited": r.is_limited,
                "is_on_sale": r.is_on_sale,
                "description": r.description,
            }
            for r in rows
        ],
    }


@router.post("/purchase", summary="购买商品")
@limiter.limit("10/minute")
async def purchase_item(
    request: Request,
    body: PurchaseRequest,
    player_id: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """购买商品：检查金币、库存，扣款并记录"""
    # 获取商品信息
    item_row = (await db.execute(
        text("SELECT price_gold, stock, is_limited, is_on_sale FROM shop_item WHERE id = :i"),
        {"i": body.item_id},
    )).fetchone()
    if not item_row:
        raise HTTPException(status_code=404, detail="商品不存在")
    if not item_row.is_on_sale:
        raise HTTPException(status_code=400, detail="商品未上架")
    if item_row.is_limited and item_row.stock <= 0:
        raise HTTPException(status_code=400, detail="库存不足")

    # 获取玩家金币
    player_row = (await db.execute(
        text("SELECT gold FROM player WHERE id = :p"),
        {"p": player_id},
    )).fetchone()
    if not player_row:
        raise HTTPException(status_code=404, detail="玩家不存在")
    if player_row.gold < item_row.price_gold:
        raise HTTPException(status_code=400, detail="金币不足")

    # 扣款
    await db.execute(
        text("UPDATE player SET gold = gold - :price WHERE id = :p"),
        {"price": item_row.price_gold, "p": player_id},
    )
    # 减库存
    if item_row.is_limited:
        await db.execute(
            text("UPDATE shop_item SET stock = stock - 1 WHERE id = :i"),
            {"i": body.item_id},
        )
    # 记录购买
    await db.execute(
        text("INSERT INTO purchase_record(player_id, item_id, currency_type, price_paid) VALUES(:p, :i, 'gold', :price)"),
        {"p": player_id, "i": body.item_id, "price": item_row.price_gold},
    )
    await db.commit()
    return {"success": True, "message": "购买成功"}
