from datetime import datetime, timezone
import pandas as pd

def transform_csv_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty():
        return df.copy()

    cleaned = df.dropna(how="all").copy()

    cleaned.columns = [
        str(col).strip().lower().replace(" ", "_") for col in cleaned.columns
    ]

    object_cols = cleaned.select_dtypes(include=["object", "string"]).columns
    for col in object_cols:
        cleaned[col] = cleaned[col].apply(
            lambda val: val.strip() if isinstance(val, str) else val
        )

    cleaned["processed_at_utc"] = datetime.now(timezone.utc).isoformat()
    return cleaned