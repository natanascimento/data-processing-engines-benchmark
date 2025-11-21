import os
import numpy as np
from faker import Faker

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_LAKE_DIR = os.path.join(BASE_DIR, ".datalake")
os.makedirs(DATA_LAKE_DIR, exist_ok=True)

RESULTS_FILE = os.path.join(DATA_LAKE_DIR, "experiment_results.csv")

SEED = 42
faker = Faker("pt_BR")
Faker.seed(SEED)
np.random.seed(SEED)

SCENARIOS = {
    "SMALL": 1_000_000,
    "MEDIUM": 10_000_000,
    "LARGE": 50_000_000,
}

