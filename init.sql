CREATE TABLE orders (
                        order_id VARCHAR(100) PRIMARY KEY,
                        user_id VARCHAR(100) NOT NULL,
                        items TEXT NOT NULL,
                        price_per_item DECIMAL(10, 2) NOT NULL,
                        total_cost DECIMAL(10, 2) NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Essential for fast "Get all orders per user" queries
CREATE INDEX idx_orders_user_id ON orders(user_id);