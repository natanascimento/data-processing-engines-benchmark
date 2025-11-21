import os
import pandas as pd
import numpy as np
from .config import faker


def generate_fake_data(row_count: int, transactions_file: str, users_file: str) -> None:
    """
    Build synthetic financial transactions and user records and store them in the data lake.
    Uses vectorized NumPy operations for performance.
    """
    os.makedirs(os.path.dirname(transactions_file), exist_ok=True)
    os.makedirs(os.path.dirname(users_file), exist_ok=True)

    print(f"--- Generating dataset {transactions_file} with {row_count} rows ---")

    user_count = max(1000, int(row_count * 0.01))
    user_ids = np.arange(1, user_count + 1)

    categories = ["Food", "Transport", "Leisure", "Health", "Education", "Other"]

    users_df = pd.DataFrame(
        {
            "user_id": user_ids,
            "name": [faker.name() for _ in range(user_count)],
            "state": [faker.state_abbr() for _ in range(user_count)],
        }
    )
    users_df.to_csv(users_file, index=False)

    chunk_size = 500_000
    header = True

    if os.path.exists(transactions_file):
        os.remove(transactions_file)

    for start_index in range(0, row_count, chunk_size):
        chunk_length = min(chunk_size, row_count - start_index)
        data = {
            "transaction_id": np.arange(start_index, start_index + chunk_length),
            "user_id": np.random.choice(user_ids, chunk_length),
            "amount": np.random.uniform(1.0, 5000.0, chunk_length).round(2),
            "category": np.random.choice(categories, chunk_length),
            "transaction_date": [
                faker.date_between(start_date="-1y", end_date="today") for _ in range(chunk_length)
            ],
        }

        pd.DataFrame(data).to_csv(transactions_file, mode="a", header=header, index=False)
        header = False

