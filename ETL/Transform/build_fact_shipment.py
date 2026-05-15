import pandas as pd
from ETL.Extract.read_raw import read_raw
from ETL.Load.save_dw import save_dw

def build_fact_shipment():
    shipment = read_raw("shipment.csv", parse_dates=["shipped_at", "delivered_at"])
    orders   = read_raw("sales_order.csv", parse_dates=["order_date"])

    dim_customer = pd.read_csv("Data Warehouse/dim_customer.csv")
    dim_time     = pd.read_csv("Data Warehouse/dim_time.csv")
    dim_address  = pd.read_csv("Data Warehouse/dim_address.csv")  

    df = shipment.merge(
        orders[[
            "order_id",
            "customer_id",
            "shipping_address_id",
            "billing_address_id"
        ]],
        on="order_id",
        how="left"
    )

    date_key = pd.Series(pd.NA, index=df.index, dtype="Int64")
    has_ship = df["shipped_at"].notna()
    has_del  = df["delivered_at"].notna()

    date_key.loc[has_ship] = df.loc[has_ship, "shipped_at"].dt.strftime("%Y%m%d")
    date_key.loc[~has_ship & has_del] = df.loc[~has_ship & has_del, "delivered_at"].dt.strftime("%Y%m%d")
    df["date_key"] = date_key.astype("Int64")

    df = df.merge(
        dim_time[["time_key", "date_key"]],
        on="date_key",
        how="left"
    )

    df = df.merge(
        dim_customer[["customer_key", "customer_id"]],
        on="customer_id",
        how="left"
    )

    df = df.merge(
        dim_address[["address_key", "address_id"]].rename(columns={"address_key": "ship_address_key"}),
        left_on="shipping_address_id",
        right_on="address_id",
        how="left"
    ).drop(columns=["address_id"])

    df = df.merge(
        dim_address[["address_key", "address_id"]].rename(columns={"address_key": "bill_address_key"}),
        left_on="billing_address_id",
        right_on="address_id",
        how="left"
    ).drop(columns=["address_id"])

    df["delivery_days"] = (df["delivered_at"] - df["shipped_at"]).dt.days.astype("Int64")

    fact_shipment = df[[
        "shipment_id",          
        "order_id",
        "customer_key",
        "ship_address_key",
        "bill_address_key",
        "time_key",
        "carrier",
        "status",
        "shipped_at",
        "delivered_at",
        "delivery_days"
    ]].copy()

    save_dw(fact_shipment, "fact_shipment.csv")
    print("✅ Guardado fact_shipment.csv en Data Warehouse/")

    return fact_shipment
