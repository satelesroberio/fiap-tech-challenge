"""Carregamento padronizado das tabelas do dataset Olist.

Convenções:
- Tipos de data convertidos automaticamente (parse_dates).
- IDs como string para evitar perda por inteiros longos.
- Cache em memória opcional via lru_cache se chamado várias vezes.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

DATE_COLS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items": ["shipping_limit_date"],
    "order_reviews": ["review_creation_date", "review_answer_timestamp"],
}

FILES = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}


def _load(name: str) -> pd.DataFrame:
    path = RAW_DIR / FILES[name]
    if not path.exists():
        raise FileNotFoundError(
            f"Arquivo {path} não encontrado. Rode scripts/download_data.sh primeiro."
        )
    parse_dates = DATE_COLS.get(name)
    df = pd.read_csv(path, parse_dates=parse_dates)
    return df


@lru_cache(maxsize=None)
def load(name: str) -> pd.DataFrame:
    """Retorna a tabela `name` (cacheada). Veja FILES para nomes válidos."""
    if name not in FILES:
        raise KeyError(f"Tabela desconhecida: {name}. Disponíveis: {list(FILES)}")
    return _load(name)


def load_all() -> dict[str, pd.DataFrame]:
    """Carrega todas as tabelas em um dicionário."""
    return {name: load(name) for name in FILES}


def build_master_orders() -> pd.DataFrame:
    """Junta orders + customers + payments agregados + items agregados + reviews.

    Retorna um DataFrame por order_id com colunas-chave para análise executiva.
    """
    orders = load("orders").copy()
    customers = load("customers")
    payments = load("payments")
    items = load("order_items")
    reviews = load("order_reviews")

    # Pagamento agregado por pedido
    pay_agg = (
        payments.groupby("order_id")
        .agg(
            payment_value=("payment_value", "sum"),
            payment_installments=("payment_installments", "max"),
            payment_type=("payment_type", lambda s: s.mode().iat[0] if not s.mode().empty else None),
            n_payments=("payment_sequential", "count"),
        )
        .reset_index()
    )

    # Itens agregados
    items_agg = (
        items.groupby("order_id")
        .agg(
            n_items=("order_item_id", "count"),
            total_price=("price", "sum"),
            total_freight=("freight_value", "sum"),
            n_sellers=("seller_id", "nunique"),
        )
        .reset_index()
    )

    # Review (1 por pedido — pega o último em caso de duplicidade)
    rev = (
        reviews.sort_values("review_answer_timestamp")
        .drop_duplicates("order_id", keep="last")[
            ["order_id", "review_score", "review_creation_date"]
        ]
    )

    df = (
        orders.merge(customers, on="customer_id", how="left")
        .merge(pay_agg, on="order_id", how="left")
        .merge(items_agg, on="order_id", how="left")
        .merge(rev, on="order_id", how="left")
    )

    # Métricas derivadas
    df["lead_time_total_days"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    df["lead_time_aprovacao_h"] = (
        df["order_approved_at"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 3600
    df["lead_time_postagem_dias"] = (
        df["order_delivered_carrier_date"] - df["order_approved_at"]
    ).dt.total_seconds() / 86400
    df["lead_time_transporte_dias"] = (
        df["order_delivered_customer_date"] - df["order_delivered_carrier_date"]
    ).dt.total_seconds() / 86400
    df["atraso_dias"] = (
        df["order_delivered_customer_date"] - df["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400
    df["entregue_no_prazo"] = df["atraso_dias"] <= 0

    df["ano_mes"] = df["order_purchase_timestamp"].dt.to_period("M").astype(str)
    df["ano"] = df["order_purchase_timestamp"].dt.year
    df["mes"] = df["order_purchase_timestamp"].dt.month
    df["dia_semana"] = df["order_purchase_timestamp"].dt.day_name()

    return df


def build_master_items() -> pd.DataFrame:
    """Itens enriquecidos com produto, categoria traduzida e seller."""
    items = load("order_items").copy()
    products = load("products")
    sellers = load("sellers")
    cat_tr = load("category_translation")

    products = products.merge(
        cat_tr, on="product_category_name", how="left"
    )

    df = (
        items.merge(products, on="product_id", how="left")
        .merge(sellers, on="seller_id", how="left", suffixes=("", "_seller"))
    )
    return df
