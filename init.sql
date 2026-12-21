CREATE TABLE IF NOT EXISTS sales (
    sequence_id BIGINT GENERATED ALWAYS AS IDENTITY UNIQUE,
    order_id TEXT PRIMARY KEY,
    city TEXT NOT NULL,
    product TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 1000),
    unit_price_inr INTEGER NOT NULL CHECK (unit_price_inr BETWEEN 1 AND 1000000),
    total_inr INTEGER NOT NULL CHECK (total_inr = quantity * unit_price_inr)
);
-- Runs once, when PostgreSQL initializes the new volume.
COPY sales (order_id,city,product,quantity,unit_price_inr,total_inr)
FROM '/seed/sales.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
