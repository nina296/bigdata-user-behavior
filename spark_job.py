# -*- coding: utf-8 -*-
import os
os.environ["JAVA_HOME"] = "/usr/lib/jvm/java-17-openjdk-amd64"

# === Bucket MinIO ===
print(" Vérification du bucket MinIO...")
try:
    from minio import Minio
    client = Minio("minio:9000", access_key="minioadmin", secret_key="minioadmin", secure=False)
    bucket_name = "data-lake"
    if not client.bucket_exists(bucket_name):
        client.make_bucket(bucket_name)
        print(f" Bucket '{bucket_name}' créé.")
except:
    pass

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, udf
from pyspark.sql.types import StringType

print(" Démarrage de Spark...")
spark = SparkSession.builder \
    .appName("IntrusionDetectionPrep") \
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000") \
    .config("spark.hadoop.fs.s3a.access.key", "minioadmin") \
    .config("spark.hadoop.fs.s3a.secret.key", "minioadmin") \
    .config("spark.hadoop.fs.s3a.path.style.access", "true") \
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
    .config("spark.jars.packages", "org.apache.hadoop:hadoop-aws:3.3.4") \
    .getOrCreate()

# Charger les données (1000 lignes)
print(" Chargement des données (1000 lignes)...")
network_logs = spark.read.option("header", "true").csv("intrusion-detection/Network_logs.csv").limit(1000)

# === Fonction SIMPLIFIÉE : IP → pays (rapide) ===
def get_country_simple(ip_str):
    if not ip_str or ip_str.strip() == "":
        return "ZZ"
    try:
        first_octet = int(ip_str.strip().split('.')[0])
        if 1 <= first_octet <= 126:
            return "US"
        elif 128 <= first_octet <= 191:
            return "EU"
        else:
            return "AS"
    except:
        return "ZZ"

ip_udf = udf(get_country_simple, StringType())

# Appliquer
df = network_logs \
    .withColumn("source_country", ip_udf(col("Source_IP"))) \
    .withColumn("dest_country", ip_udf(col("Destination_IP")))

final_df = df.select(
    "Port",
    "Request_Type",
    "Protocol",
    "Payload_Size",
    "User_Agent",
    "source_country",
    "dest_country",
    "Intrusion"
)

# Sauvegarder
print(" Écriture dans MinIO...")
final_df.write.mode("overwrite").parquet("s3a://data-lake/features/network_logs_prepared")

print(" Job terminé avec succès !")
spark.stop()