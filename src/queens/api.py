"""The A2 FastAPI app, extended with /predict (A5 Part 4).

    uv run uvicorn queens.api:app --reload
    curl -X POST localhost:8000/predict -H 'content-type: application/json' \
         -d '{"address": "70-03 Woodside Ave, Queens, NY 11377", "proposed_sale_date": "2025-03-15"}'

Errors (A5.md Part 1): 404 no lot, 409 several lots, 422 bad date / not a home /
too few comparison sales.
"""

import re
from contextlib import asynccontextmanager
from datetime import date

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator

from queens.serving import (AmbiguousAddress, LotNotFound, NotAHome, Server,
                            TooFewComparisonSales)

# Sales cover 2024-25, so a 12-month Comparison window is full from 2025-01-01. After
# 2026-06-30 the window would hold under half a year of sales.
FIRST_DATE, LAST_DATE = date(2025, 1, 1), date(2026, 6, 30)


class PredictRequest(BaseModel):
    address: str | None = Field(None, examples=["70-03 Woodside Ave, Queens, NY 11377"])
    bbl: str | None = Field(None, examples=["4013100090"])
    proposed_sale_date: date = Field(examples=["2025-03-15"])

    @field_validator("proposed_sale_date", mode="before")
    @classmethod
    def real_date(cls, v):
        if isinstance(v, date):
            return v
        try:
            if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
                raise ValueError
            return date.fromisoformat(v)
        except ValueError:
            raise ValueError("proposed_sale_date must be a real date as YYYY-MM-DD.") from None

    @field_validator("proposed_sale_date")
    @classmethod
    def in_range(cls, v: date):
        if not FIRST_DATE <= v <= LAST_DATE:
            raise ValueError(f"proposed_sale_date must be between {FIRST_DATE} and {LAST_DATE}: "
                             "outside that, there are too few past sales to compare with.")
        return v

    @field_validator("bbl")
    @classmethod
    def queens_bbl(cls, v):
        if v is not None and not re.fullmatch(r"4\d{9}", v):
            raise ValueError("bbl must be 10 digits starting with 4 (Queens), e.g. 4013100090.")
        return v

    @model_validator(mode="after")
    def one_of(self):
        if (self.address is None) == (self.bbl is None):
            raise ValueError("Send exactly one of address or bbl.")
        if self.address is not None and not self.address.strip():
            raise ValueError("address is empty.")
        return self


class PredictResponse(BaseModel):
    bbl: str
    address: str | None
    zip: str
    zip_median_price: float
    comparison_sales: int
    prob_above_median: float
    class_: int = Field(serialization_alias="class")
    model_version: str
    pluto_version: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.server = Server()
    yield


app = FastAPI(title="Queens sale above ZIP median", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    """One readable sentence per problem instead of Pydantic's nested list."""
    msgs = []
    for e in exc.errors():
        err = e.get("ctx", {}).get("error")
        msg = str(err) if err else e["msg"]
        if e["type"] == "missing":
            msg = f"{e['loc'][-1]} is required."
        msgs.append(msg)
    return JSONResponse(status_code=422, content={"detail": " ".join(msgs)})


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.post("/predict", response_model=PredictResponse, response_model_by_alias=True)
def predict(req: PredictRequest):
    server: Server = app.state.server
    try:
        lot = server.lot_by_bbl(req.bbl) if req.bbl else server.find_lot(req.address)
        p = server.predict(lot, req.proposed_sale_date)
    except LotNotFound as e:
        raise HTTPException(404, str(e))
    except AmbiguousAddress as e:
        raise HTTPException(409, str(e))
    except (NotAHome, TooFewComparisonSales) as e:
        raise HTTPException(422, str(e))
    return PredictResponse(**{**p.__dict__, "prob_above_median": round(p.prob_above_median, 4)})
