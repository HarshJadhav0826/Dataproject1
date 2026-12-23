CREATE TABLE sales (
    order_id    TEXT PRIMARY KEY,
    order_date  TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    region      TEXT NOT NULL,
    city        TEXT NOT NULL,
    category    TEXT NOT NULL,
    product     TEXT NOT NULL,
    quantity    INTEGER CHECK (quantity > 0),
    unit_price  REAL,
    discount    REAL,
    unit_cost   REAL,
    sales       REAL,
    cost        REAL,
    profit      REAL
);
