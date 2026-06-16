# Here we handle the API calls and execute the query

import concurrent.futures
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

from config import NUM_SHARDS
from pool import db_manager
from router import get_shard_id, generate_sharded_id, extract_shard_from_id
from models import OrderCreate

@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup phase
    db_manager.initialize_pools()
    yield
    # shutdown phase
    db_manager.close_pools()

app = FastAPI(lifespan=lifespan)

@app.post("/orders")
def create_order(order: OrderCreate):
    order_id, shard_id = generate_sharded_id(order.user_id)

    query = "INSERT INTO orders (order_id, user_id, items, price_per_item, total_cost) VALUES (%s, %s, %s, %s, %s) RETURNING *"
    params = (order_id, order.user_id, order.items, order.price_per_item, order.total_cost)

    result = db_manager.execute_query(shard_id, query, params, fetch=True)
    return {"message": "Order created", "shard": shard_id, "data": result[0]}

@app.get("/orders/{order_id}")
def get_specific_order(order_id: str):
    try:
        shard_id = extract_shard_from_id(order_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    query = "SELECT * FROM orders WHERE order_id = %s"
    result = db_manager.execute_query(shard_id, query, (order_id,), fetch=True)

    if not result:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"shard": shard_id, "data": result[0]}

@app.get("/users/{user_id}/orders")
def get_user_orders(user_id: str):
    shard_id = get_shard_id(user_id)
    query = "SELECT * FROM orders WHERE user_id = %s"
    result = db_manager.execute_query(shard_id, query, (user_id,), fetch=True)
    return {"shard": shard_id, "count": len(result), "data": result}

@app.get("/orders")
def get_all_orders():
    query = "SELECT * FROM orders"
    all_results = []

    # Scatter-Gather: Execute on all shards in parallel
    with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_SHARDS) as executor:
        futures = {executor.submit(db_manager.execute_query, i, query, (), True): i for i in range(NUM_SHARDS)}
        for future in concurrent.futures.as_completed(futures):
            shard_id = futures[future]
            try:
                shard_data = future.result()
                for row in shard_data:
                    row['_source_shard'] = shard_id
                all_results.extend(shard_data)
            except Exception as e:
                print(f"Failed to query shard {shard_id}: {e}")

    return {"total_count": len(all_results), "data": all_results}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
