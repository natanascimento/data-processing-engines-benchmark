import time
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg


class SparkExperiment:
    def __init__(self, spark: SparkSession, file_main: str, file_dim: str):
        self.spark = spark
        self.file_main = file_main
        self.file_dim = file_dim
        self.df = None
        self.df_dim = None

    def run_load(self) -> float:
        start = time.time()
        self.df = self.spark.read.csv(self.file_main, header=True, inferSchema=True)
        self.df_dim = self.spark.read.csv(self.file_dim, header=True, inferSchema=True)
        self.df.cache()
        self.df.count()
        return time.time() - start

    def run_filter(self) -> float:
        start = time.time()
        self.df.filter((col("amount") > 100) & (col("category") == "Leisure")).count()
        return time.time() - start

    def run_groupby(self) -> float:
        start = time.time()
        self.df.groupBy("category").agg(avg("amount")).collect()
        return time.time() - start

    def run_join(self) -> float:
        start = time.time()
        self.df.join(self.df_dim, "user_id", "inner").count()
        return time.time() - start

    def cleanup(self) -> None:
        if self.df:
            self.df.unpersist()
        self.spark.catalog.clearCache()

