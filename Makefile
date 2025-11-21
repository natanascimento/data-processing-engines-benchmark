SPARK_VERSION=3.5.0

download-spark:
	echo "Downloading Apache Spark to .dev/ path"
	wget -q https://archive.apache.org/dist/spark/spark-$(SPARK_VERSION)/spark-$(SPARK_VERSION)-bin-hadoop3.tgz -P .dev/

extract-spark:
	echo "Extracting Apache Spark to .dev/ path"
	tar -xvzf .dev/spark-$(SPARK_VERSION)-bin-hadoop3.tgz -C .dev/

setup-local-spark: download-spark extract-spark
	echo "Apache Spark installed locally"

up:
	docker compose up -d 