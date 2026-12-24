from pathlib import Path
import os
from contextlib import asynccontextmanager
from uuid import uuid4
from sqlalchemy import select
from sqlalchemy.orm import Session
from prometheus_fastapi_instrumentator import Instrumentator
from app.models import AccountRow, Base, TransferRow

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

DATABASE_URL = os.getenv("DATABASE_URL")

engine = (
    create_engine(DATABASE_URL, pool_pre_ping=True)
    if DATABASE_URL
    else None
)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

def initialize_database() -> None:
    if engine is None:
        return

    Base.metadata.create_all(engine)

    with Session(engine) as session:
        first_account = session.scalar(
            select(AccountRow.id).limit(1)
        )

        if first_account is None:
            session.add_all(
                [
                    AccountRow(
                        id="demo-001",
                        name="Demo A",
                        balance_kurus=250000,
                        currency="TRY",
                    ),
                    AccountRow(
                        id="demo-002",
                        name="Demo B",
                        balance_kurus=180000,
                        currency="TRY",
                    ),
                ]
            )
            session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield

app = FastAPI(lifespan=lifespan)

Instrumentator().instrument(app).expose(
    app,
    endpoint="/metrics",
    include_in_schema=False,
)

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)


class Account(BaseModel):
    id: str
    name: str
    balance_kurus: int
    currency: str


class TransferRequest(BaseModel):
    from_account_id: str
    to_account_id: str
    amount_kurus: int = Field(gt=0)


class Transfer(BaseModel):
    id: str
    from_account_id: str
    to_account_id: str
    amount_kurus: int
    currency: str
    status: str


accounts = [
    Account(
        id="demo-001",
        name="Demo A",
        balance_kurus=250000,
        currency="TRY",
    ),
    Account(
        id="demo-002",
        name="Demo B",
        balance_kurus=180000,
        currency="TRY",
    ),
]

transfers: list[Transfer] = []


def find_account(account_id: str) -> Account | None:
    for account in accounts:
        if account.id == account_id:
            return account

    return None

@app.get("/db-health")
def db_health() -> dict[str, str]:
    if engine is None:
        raise HTTPException(
            status_code=503,
            detail="DATABASE_URL is not configured.",
        )

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable.",
        ) from exc

    return {"status": "ok", "database": "connected"}

@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/accounts", response_model=list[Account])
def list_accounts() -> list[Account]:
    if engine is None:
        return accounts

    with Session(engine) as session:
        rows = session.scalars(
            select(AccountRow).order_by(AccountRow.id)
        ).all()

        return [
            Account(
                id=row.id,
                name=row.name,
                balance_kurus=row.balance_kurus,
                currency=row.currency,
            )
            for row in rows
        ]


@app.post("/transfers", response_model=Transfer, status_code=201)
def create_transfer(request: TransferRequest) -> Transfer:
    if request.from_account_id == request.to_account_id:
        raise HTTPException(
            status_code=400,
            detail="Kaynak ve hedef hesap aynı olamaz.",
        )

    if engine is None:
        from_account = find_account(request.from_account_id)
        to_account = find_account(request.to_account_id)

        if from_account is None or to_account is None:
            raise HTTPException(status_code=404, detail="Hesap bulunamadı.")

        if from_account.currency != to_account.currency:
            raise HTTPException(
                status_code=400,
                detail="Hesap para birimleri aynı olmalı.",
            )

        if from_account.balance_kurus < request.amount_kurus:
            raise HTTPException(status_code=400, detail="Yetersiz bakiye.")

        from_account.balance_kurus -= request.amount_kurus
        to_account.balance_kurus += request.amount_kurus

        transfer = Transfer(
            id=f"tr-{len(transfers) + 1:04d}",
            from_account_id=from_account.id,
            to_account_id=to_account.id,
            amount_kurus=request.amount_kurus,
            currency=from_account.currency,
            status="completed",
        )
        transfers.append(transfer)
        return transfer

    with Session(engine) as session:
        with session.begin():
            rows = session.scalars(
                select(AccountRow)
                .where(
                    AccountRow.id.in_(
                        [
                            request.from_account_id,
                            request.to_account_id,
                        ]
                    )
                )
                .order_by(AccountRow.id)
                .with_for_update()
            ).all()

            account_by_id = {row.id: row for row in rows}
            from_account = account_by_id.get(request.from_account_id)
            to_account = account_by_id.get(request.to_account_id)

            if from_account is None or to_account is None:
                raise HTTPException(
                    status_code=404,
                    detail="Hesap bulunamadı.",
                )

            if from_account.currency != to_account.currency:
                raise HTTPException(
                    status_code=400,
                    detail="Hesap para birimleri aynı olmalı.",
                )

            if from_account.balance_kurus < request.amount_kurus:
                raise HTTPException(
                    status_code=400,
                    detail="Yetersiz bakiye.",
                )

            from_account.balance_kurus -= request.amount_kurus
            to_account.balance_kurus += request.amount_kurus

            transfer = Transfer(
                id=f"tr-{uuid4().hex[:12]}",
                from_account_id=from_account.id,
                to_account_id=to_account.id,
                amount_kurus=request.amount_kurus,
                currency=from_account.currency,
                status="completed",
            )

            session.add(
                TransferRow(
                    id=transfer.id,
                    from_account_id=transfer.from_account_id,
                    to_account_id=transfer.to_account_id,
                    amount_kurus=transfer.amount_kurus,
                    currency=transfer.currency,
                    status=transfer.status,
                )
            )

    return transfer



@app.get("/transfers", response_model=list[Transfer])
def list_transfers() -> list[Transfer]:
    if engine is None:
        return transfers

    with Session(engine) as session:
        rows = session.scalars(
            select(TransferRow).order_by(TransferRow.id)
        ).all()

        return [
            Transfer(
                id=row.id,
                from_account_id=row.from_account_id,
                to_account_id=row.to_account_id,
                amount_kurus=row.amount_kurus,
                currency=row.currency,
                status=row.status,
            )
            for row in rows
        ]
