from datetime import datetime
import os
import json
import boto3
from dotenv import load_dotenv
import psycopg2

load_dotenv()

db_endpoint = os.getenv("DB_ENDPOINT")
db_name = os.getenv("DB_NAME")
region = os.getenv("AWS_REGION")
port = int(os.getenv("DB_PORT", 5432))
secret_name = os.getenv("DB_SECRET_NAME")

print("Starting DB connection test...")
print(f"Endpoint: {db_endpoint}")
print(f"DB Name: {db_name}")
print(f"Region: {region}")
print(f"Port: {port}")
print("Fetching secret...")


def get_secret():
    client = boto3.client("secretsmanager", region_name=region)
    response = client.get_secret_value(SecretId=secret_name)
    secret = json.loads(response["SecretString"])
    print("Secret retrieved successfully")
    return secret

creds = get_secret()

print("Connecting to PostgreSQL...")

conn = psycopg2.connect(
    host=db_endpoint,
    port=port,
    database=db_name,
    user=creds["username"],
    password=creds["password"]
)

print("Connection object created (no errors)")

cur = conn.cursor()

print("Creating table...")

ddl = """
CREATE TABLE IF NOT EXISTS event_table (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL,
    payload JSONB
);
"""

cur.execute(ddl)
conn.commit()

print("Table created / verified successfully")

print("Running validation queries...")
cur.execute("SELECT 1;")
print("Test Query 1 Result:", cur.fetchone())



cur.execute("SELECT now();")
print("DB Time:", cur.fetchone())

cur.execute("SELECT current_database();")
print("Connected DB:", cur.fetchone())

print("SUCCESS: FULL DATABASE CONNECTION CONFIRMED")

conn.close()

print("Connection closed safely")