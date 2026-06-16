import requests
import time

BASE_URL = "http://localhost:8000"

def run_tests():
    print("--- 1. Creating Orders for Users ---")
    users = ["alice_123", "bob_456", "charlie_789", "diana_012"]
    created_orders = []

    for idx, user in enumerate(users):
        payload = {
            "user_id": user,
            "items": f"Item_{idx}",
            "price_per_item": 50.0 + idx,
            "total_cost": (50.0 + idx) * 2
        }
        res = requests.post(f"{BASE_URL}/orders", json=payload)
        data = res.json()
        print(f"Created: {data['data']['order_id']} (Routed to Shard {data['shard']})")
        created_orders.append(data['data']['order_id'])

    time.sleep(1) # Brief pause before reads

    print("\n--- 2. Getting a Specific Order (O(1) Lookup) ---")
    target_order = created_orders[0]
    res = requests.get(f"{BASE_URL}/orders/{target_order}")
    print(f"Looking up {target_order}:")
    print(res.json())

    print("\n--- 3. Getting All Orders for a Specific User ---")
    target_user = "bob_456"
    res = requests.get(f"{BASE_URL}/users/{target_user}/orders")
    print(f"Orders for {target_user}:")
    print(res.json())

    print("\n--- 4. Getting ALL Orders Across All Users (Scatter-Gather) ---")
    res = requests.get(f"{BASE_URL}/orders")
    data = res.json()
    print(f"Total Orders Found Globally: {data['total_count']}")

    # Print out where each order came from to prove the scatter-gather worked
    for order in data['data']:
        print(f"Order: {order['order_id']} | User: {order['user_id']} | Found on Shard: {order['_source_shard']}")

if __name__ == "__main__":
    try:
        requests.get(BASE_URL)
        run_tests()
    except requests.exceptions.ConnectionError:
        print("Error: Ensure your FastAPI server (main.py) is running on port 8000.")