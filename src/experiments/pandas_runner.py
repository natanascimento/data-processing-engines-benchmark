import gc
import time
import pandas as pd


class PandasExperiment:
    def __init__(self, file_main: str, file_dim: str):
        self.file_main = file_main
        self.file_dim = file_dim
        self.df = None
        self.df_dim = None

    def run_load(self) -> float:
        start = time.time()
        self.df = pd.read_csv(self.file_main)
        self.df_dim = pd.read_csv(self.file_dim)
        return time.time() - start

    def run_filter(self) -> float:
        start = time.time()
        _ = self.df[(self.df["amount"] > 100) & (self.df["category"] == "Leisure")]
        return time.time() - start

    def run_groupby(self) -> float:
        start = time.time()
        _ = self.df.groupby("category")["amount"].mean()
        return time.time() - start

    def run_join(self) -> float:
        start = time.time()
        _ = self.df.merge(self.df_dim, on="user_id", how="inner")
        return time.time() - start

    def cleanup(self) -> None:
        del self.df
        del self.df_dim
        gc.collect()

