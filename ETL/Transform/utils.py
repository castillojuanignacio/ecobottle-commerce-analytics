from pathlib import Path
import pandas as pd

def add_surrogate_key(df: pd.DataFrame, key_name: str):
    """
    Agrega una surrogate key incremental como primera columna.
    """
    df.insert(0, key_name, range(1, len(df) + 1))
    return df
