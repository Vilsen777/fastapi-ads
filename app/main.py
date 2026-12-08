from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Base, engine, get_session
from app.models import Advertisement
from app.schemas import AdCreate, AdOut, AdUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Advertisements", lifespan=lifespan)


async def get_ad_or_404(advertisement_id: int, session: AsyncSession) -> Advertisement:
    ad = await session.get(Advertisement, advertisement_id)
    if ad is None:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return ad


@app.post("/advertisement", response_model=AdOut, status_code=201)
async def create_advertisement(
    data: AdCreate, session: AsyncSession = Depends(get_session)
):
    ad = Advertisement(**data.model_dump())
    session.add(ad)
    await session.commit()
    await session.refresh(ad)
    return ad


@app.get("/advertisement/{advertisement_id}", response_model=AdOut)
async def get_advertisement(
    advertisement_id: int, session: AsyncSession = Depends(get_session)
):
    return await get_ad_or_404(advertisement_id, session)


@app.get("/advertisement", response_model=list[AdOut])
async def search_advertisements(
    title: str | None = None,
    description: str | None = None,
    author: str | None = None,
    price: float | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    session: AsyncSession = Depends(get_session),
):
    query = select(Advertisement).order_by(Advertisement.id)
    if title:
        query = query.where(Advertisement.title.ilike(f"%{title}%"))
    if description:
        query = query.where(Advertisement.description.ilike(f"%{description}%"))
    if author:
        query = query.where(Advertisement.author.ilike(f"%{author}%"))
    if price is not None:
        query = query.where(Advertisement.price == price)
    if min_price is not None:
        query = query.where(Advertisement.price >= min_price)
    if max_price is not None:
        query = query.where(Advertisement.price <= max_price)
    result = await session.execute(query)
    return result.scalars().all()


@app.patch("/advertisement/{advertisement_id}", response_model=AdOut)
async def update_advertisement(
    advertisement_id: int,
    data: AdUpdate,
    session: AsyncSession = Depends(get_session),
):
    ad = await get_ad_or_404(advertisement_id, session)
    for key, value in data.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(ad, key, value)
    await session.commit()
    await session.refresh(ad)
    return ad


@app.delete("/advertisement/{advertisement_id}", status_code=204)
async def delete_advertisement(
    advertisement_id: int, session: AsyncSession = Depends(get_session)
):
    ad = await get_ad_or_404(advertisement_id, session)
    await session.delete(ad)
    await session.commit()
    return Response(status_code=204)