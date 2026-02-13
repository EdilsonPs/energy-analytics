from fastapi import FastAPI
from prophet import Prophet
from pydantic import BaseModel
from sklearn.metrics import mean_absolute_error
import numpy as np
import pandas as pd

app = FastAPI()


@app.get("/")
def root():
    return {"status": "API rodando"}


@app.get("/items/{id}")
def item(id: int):
    return {"item_id": id}


@app.get("/search")
def search(q: str, limit: int = 10):
    return {"query": q, "limit": limit}


@app.get("/consumo")
def consumo(classe: str):
    df = pd.read_csv("../data/consumo_clean.csv", encoding="utf-8-sig")

    resultado = df[df["classe"] == classe]

    if resultado.empty:
        return {"erro": "classe não encontrada"}

    return resultado.to_dict("records")


class ForecastRequest(BaseModel):
    classe: str
    anos: int


@app.post("/forecast")
def forecast(req: ForecastRequest):

    df = pd.read_csv("../data/consumo_clean.csv", encoding="utf-8")
    df = df[df["classe"] == req.classe].sort_values("ano")

    if df.empty:
        return {"erro": "classe não encontrada"}

    # preparar Prophet
    df_prophet = df.rename(columns={
        "ano": "ds",
        "consumo": "y"
    })

    df_prophet["ds"] = pd.to_datetime(df_prophet["ds"], format="%Y")

    # ---------------------------
    # SPLIT TEMPORAL
    # ---------------------------

    split = int(len(df_prophet) * 0.8)
    train = df_prophet.iloc[:split]
    test = df_prophet.iloc[split:]

    # ---------------------------
    # MODELO PARA VALIDAÇÃO
    # ---------------------------

    model_val = Prophet(yearly_seasonality=False)
    model_val.fit(train)

    future_test = model_val.make_future_dataframe(
        periods=len(test),
        freq="Y"
    )

    forecast_test = model_val.predict(future_test)
    pred_test = forecast_test.tail(len(test))
    test = test.reset_index(drop=True)
    pred_test = pred_test.reset_index(drop=True)

    mae = mean_absolute_error(
        test["y"],
        pred_test["yhat"]
    )

    mask = test["y"] != 0

    mape = (
    abs((test.loc[mask, "y"] - pred_test.loc[mask, "yhat"])
        / test.loc[mask, "y"])
    ).mean() * 100

    # ---------------------------
    # MODELO FINAL PARA FORECAST
    # ---------------------------

    model_final = Prophet(yearly_seasonality=False)
    model_final.fit(df_prophet)

    futuro = model_final.make_future_dataframe(
        periods=req.anos,
        freq="Y"
    )

    forecast = model_final.predict(futuro)
    previsao = forecast.tail(req.anos)

    resultado = [
        {
            "ano": int(row.ds.year),
            "previsao": float(row.yhat)
        }
        for _, row in previsao.iterrows()
    ]

    return {
        "forecast": resultado,
        "metricas": {
            "MAE": float(mae),
            "MAPE": float(mape)
        }
    }

