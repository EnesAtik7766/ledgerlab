from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI()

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


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/accounts", response_model=list[Account])
def list_accounts() -> list[Account]:
    return accounts


@app.post("/transfers", response_model=Transfer, status_code=201)
def create_transfer(request: TransferRequest) -> Transfer:
    if request.from_account_id == request.to_account_id:
        raise HTTPException(
            status_code=400,
            detail="Kaynak ve hedef hesap aynı olamaz.",
        )

    from_account = find_account(request.from_account_id)
    to_account = find_account(request.to_account_id)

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
        id=f"tr-{len(transfers) + 1:04d}",
        from_account_id=from_account.id,
        to_account_id=to_account.id,
        amount_kurus=request.amount_kurus,
        currency=from_account.currency,
        status="completed",
    )

    transfers.append(transfer)
    return transfer


@app.get("/transfers", response_model=list[Transfer])
def list_transfers() -> list[Transfer]:
    return transfers