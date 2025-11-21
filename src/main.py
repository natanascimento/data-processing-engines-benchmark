import os
from typing import Dict, List, Tuple

import pandas as pd
from pyspark.sql import SparkSession

from config import DATA_LAKE_DIR, RESULTS_FILE, SCENARIOS
from data_generation import generate_fake_data
from experiments.pandas_runner import PandasExperiment
from experiments.spark_runner import SparkExperiment
from utils.system import get_process_memory

ExperimentResult = Dict[str, object]

DEFAULT_SPARK_MASTER = os.getenv("SPARK_MASTER", "spark://localhost:7077")
DEFAULT_SPARK_DRIVER_HOST = os.getenv("SPARK_DRIVER_HOST", "apache-spark")
DEFAULT_SPARK_DRIVER_MEMORY = os.getenv("SPARK_DRIVER_MEMORY", "4g")


def build_spark_session() -> SparkSession:
    """Configure and return the SparkSession used in the experiments."""
    return (
        SparkSession.builder
        .appName("DataProcessingBenchmark")
        .config("spark.master", DEFAULT_SPARK_MASTER)
        .config("spark.driver.host", DEFAULT_SPARK_DRIVER_HOST)
        .config("spark.driver.bindAddress", "0.0.0.0")
        .config("spark.driver.memory", DEFAULT_SPARK_DRIVER_MEMORY)
        .getOrCreate()
    )


def prepare_datasets(dataset_name: str, row_count: int) -> Tuple[str, str]:
    """Ensure dataset files exist and return their paths."""
    transactions_file = os.path.join(DATA_LAKE_DIR, f"dataset_{dataset_name}_transactions.csv")
    users_file = os.path.join(DATA_LAKE_DIR, f"dataset_{dataset_name}_users.csv")

    if os.path.exists(transactions_file) and os.path.exists(users_file):
        print(f"--- Datasets {dataset_name} already exist. Skipping generation. ---")
    else:
        generate_fake_data(row_count, transactions_file, users_file)

    return transactions_file, users_file


def run_pandas_stage(
    dataset_name: str,
    row_count: int,
    transactions_file: str,
    users_file: str,
) -> ExperimentResult:
    """Run the Pandas pipeline and return the metrics dictionary."""
    pandas_experiment = PandasExperiment(transactions_file, users_file)

    try:
        mem_before = get_process_memory()
        t_load = pandas_experiment.run_load()
        t_filter = pandas_experiment.run_filter()
        t_group = pandas_experiment.run_groupby()
        t_join = pandas_experiment.run_join()
        mem_after = get_process_memory()

        result_entry = {
            "Dataset": dataset_name,
            "Rows": row_count,
            "Framework": "Pandas",
            "Load(s)": round(t_load, 4),
            "Filter(s)": round(t_filter, 4),
            "GroupBy(s)": round(t_group, 4),
            "Join(s)": round(t_join, 4),
            "Memory_Delta(MB)": round(mem_after - mem_before, 2),
        }
        print(f"[{dataset_name}] Pandas completed. Load: {t_load:.2f}s")
    except Exception as exc:
        print(f"Pandas error (possibly Out of Memory): {exc}")
        result_entry = {
            "Dataset": dataset_name,
            "Rows": row_count,
            "Framework": "Pandas",
            "Load(s)": "FAILED",
        }
    finally:
        pandas_experiment.cleanup()

    return result_entry


def run_spark_stage(
    spark: SparkSession,
    dataset_name: str,
    row_count: int,
    transactions_file: str,
    users_file: str,
) -> ExperimentResult:
    """Run the Spark pipeline and return the metrics dictionary."""
    spark_experiment = SparkExperiment(spark, transactions_file, users_file)

    try:
        t_load = spark_experiment.run_load()
        t_filter = spark_experiment.run_filter()
        t_group = spark_experiment.run_groupby()
        t_join = spark_experiment.run_join()

        result_entry = {
            "Dataset": dataset_name,
            "Rows": row_count,
            "Framework": "Spark",
            "Load(s)": round(t_load, 4),
            "Filter(s)": round(t_filter, 4),
            "GroupBy(s)": round(t_group, 4),
            "Join(s)": round(t_join, 4),
            "Memory_Delta(MB)": "See Spark UI",
        }
        print(f"[{dataset_name}] Spark completed. Load: {t_load:.2f}s")
    except Exception as exc:
        print(f"Spark error: {exc}")
        result_entry = {
            "Dataset": dataset_name,
            "Rows": row_count,
            "Framework": "Spark",
            "Load(s)": "FAILED",
        }
    finally:
        spark_experiment.cleanup()

    return result_entry


def persist_results(results: List[ExperimentResult]) -> None:
    """Persist and display the consolidated results."""
    df_res = pd.DataFrame(results)
    df_res.to_csv(RESULTS_FILE, index=False)

    print("\n--- EXPERIMENT FINISHED ---")
    if df_res.empty:
        print("No results were recorded.")
    else:
        print(df_res)
    print(f"Results saved to {RESULTS_FILE}")


def main() -> None:
    results: List[ExperimentResult] = []
    spark = build_spark_session()
    spark.sparkContext.setLogLevel("ERROR")

    try:
        for dataset_name, row_count in SCENARIOS.items():
            transactions_file, users_file = prepare_datasets(dataset_name, row_count)

            results.append(run_pandas_stage(dataset_name, row_count, transactions_file, users_file))
            results.append(run_spark_stage(spark, dataset_name, row_count, transactions_file, users_file))
        finally:
    spark.stop()
    
    persist_results(results)


if __name__ == "__main__":
    main()
