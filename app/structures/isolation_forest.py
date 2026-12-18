import pandas as pd

from sklearn.ensemble import IsolationForest

def detect_sales_anomalies(
    transactions: list[dict],
    n_estimators: int = 100,
    contamination: float = 0.01,
    seed: int = 42,
) -> dict:
    
    df = pd.DataFrame(transactions)
    x = df[["quantity", "total_amount", "gross_profit"]]

    model = IsolationForest(
        n_estimators = n_estimators,
        max_samples = 256,
        contamination = contamination,
        random_state = seed,
    )
    model.fit(x)

    df["anomaly_score"] = -model.score_samples(x)
    df["label"] = model.predict(x)

    top_df = df.sort_values("anomaly_score", ascending=False).head(10)
    top_records = top_df.round(2).to_dict(orient="records")

    return {
        "total_rows": len(df),
        "anomalies_count": int((df["label"] == -1).sum()),
        "threshold": round(float(-model.offset_), 4),
        "top_records": top_records,
        "chart_data": {
            "labels": [record["transaction_id"] for record in top_records],
            "values": [round(float(record["anomaly_score"]), 4) for record in top_records],
        },
    }
