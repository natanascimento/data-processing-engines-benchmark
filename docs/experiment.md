# First Experiment

Spark standalone (non distributed), just driver

```docker
services:

  spark:
    image: jupyter/pyspark-notebook:x86_64-spark-3.5.0
    container_name: apache-spark
    hostname: apache-spark
    user: root
    environment:
      - JUPYTER_ENABLE_LAB=yes
      - SPARK_LOCAL_HOSTNAME=localhost
      - NB_GID=100
      - GRANT_SUDO=yes
      - PYSPARK_SUBMIT_ARGS=--packages io.delta:delta-core_2.12:1.0.0 pyspark-shell
    ports:
      - "8888:8888"
      - "4040-4080:4040-4080"
    volumes:
      - ./src:/home/jovyan/src
```

# Second Experiment

Spark distributed, with driver and executors (non optimized)

```docker
services:
  spark-driver:
    image: spark:3.5.0-python3
    container_name: spark-driver
    hostname: spark-driver
    command: /opt/spark/bin/spark-class org.apache.spark.deploy.master.Master
    environment:
      - SPARK_MASTER_HOST=spark-driver
      - SPARK_MASTER_PORT=7077
      - SPARK_MASTER_WEBUI_PORT=8080
      - SPARK_LOCAL_IP=spark-driver
      - SPARK_PUBLIC_DNS=spark-driver
    ports:
      - "7077:7077"
      - "8080:8080"
    networks:
      - spark-network
    volumes:
      - ./src:/home/src

  spark-executor-1:
    image: spark:3.5.0-python3
    container_name: spark-executor-1
    hostname: spark-executor-1
    command: /opt/spark/bin/spark-class org.apache.spark.deploy.worker.Worker spark://spark-driver:7077
    environment:
      - SPARK_WORKER_CORES=2
      - SPARK_WORKER_MEMORY=2g
      - SPARK_WORKER_WEBUI_PORT=8081
      - SPARK_LOCAL_IP=spark-executor-1
      - SPARK_PUBLIC_DNS=spark-executor-1
    ports:
      - "8081:8081"
    networks:
      - spark-network
    depends_on:
      - spark-driver
    volumes:
      - ./src:/home/src

  spark-executor-2:
    image: spark:3.5.0-python3
    container_name: spark-executor-2
    hostname: spark-executor-2
    command: /opt/spark/bin/spark-class org.apache.spark.deploy.worker.Worker spark://spark-driver:7077
    environment:
      - SPARK_WORKER_CORES=2
      - SPARK_WORKER_MEMORY=2g
      - SPARK_WORKER_WEBUI_PORT=8082
      - SPARK_LOCAL_IP=spark-executor-2
      - SPARK_PUBLIC_DNS=spark-executor-2
    ports:
      - "8082:8082"
    networks:
      - spark-network
    depends_on:
      - spark-driver
    volumes:
      - ./src:/home/src

  spark:
    image: jupyter/pyspark-notebook:x86_64-spark-3.5.0
    container_name: apache-spark
    hostname: apache-spark
    user: root
    environment:
      - JUPYTER_ENABLE_LAB=yes
      - SPARK_LOCAL_HOSTNAME=apache-spark
      - SPARK_LOCAL_IP=apache-spark
      - SPARK_PUBLIC_DNS=apache-spark
      - NB_GID=100
      - GRANT_SUDO=yes
      - PYSPARK_SUBMIT_ARGS=--master spark://spark-driver:7077 --conf spark.driver.host=apache-spark --conf spark.driver.bindAddress=0.0.0.0 --packages io.delta:delta-core_2.12:1.0.0 pyspark-shell
      - PYSPARK_PYTHON=python
      - PYSPARK_DRIVER_PYTHON=jupyter
      - PYSPARK_DRIVER_PYTHON_OPTS=notebook --no-browser --ip=0.0.0.0 --NotebookApp.token=''
      - SPARK_MASTER=spark://spark-driver:7077
    ports:
      - "8888:8888"
      - "4040-4080:4040-4080"
    networks:
      - spark-network
    volumes:
      - ./src:/home/src  # Mesmo caminho que os executors
      - ./src:/home/jovyan/src  # Mantém compatibilidade com Jupyter
    working_dir: /home/src
    depends_on:
      - spark-driver

networks:
  spark-network:
    driver: bridge
```