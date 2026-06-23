import time
import random
import json
import psycopg2
import boto3
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

db_endpoint = os.getenv("DB_ENDPOINT")
db_name = os.getenv("DB_NAME")
region = os.getenv("AWS_REGION")
port = int(os.getenv("DB_PORT", 5432))
secret_name = os.getenv("DB_SECRET_NAME")


def get_secret():
    client = boto3.client("secretsmanager", region_name=region)
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response["SecretString"])


creds = get_secret()

conn = psycopg2.connect(
    host=db_endpoint,
    port=port,
    database=db_name,
    user=creds["username"],
    password=creds["password"]
)

cur = conn.cursor()


services = ["api", "auth", "db", "payments", "frontend"]

system_load = 30
incident_active = False
incident_timer = 0


def generate_event():
    global system_load, incident_active, incident_timer

    service = random.choice(services)

    system_load += random.randint(-2, 3)
    system_load = max(10, min(system_load, 70))

    deployment = random.random() < 0.05

    if not incident_active and random.random() < 0.08:
        incident_active = True
        incident_timer = random.randint(5, 12)

    if incident_active:
        incident_timer -= 1
        system_load += random.randint(20, 45)

        if incident_timer <= 0:
            incident_active = False

    cpu = system_load + random.randint(-5, 10)
    latency = 100 + int(cpu * random.uniform(4, 14))

    status = "normal"

    if incident_active:
        status = "incident"
    elif deployment:
        status = "deployment"

    payload = {
        "service": service,
        "cpu": max(5, min(cpu, 100)),
        "latency": latency,
        "deployment": deployment,
        "incident_active": incident_active,
        "timestamp": str(datetime.utcnow())
    }

    return status, payload


print("Starting INCIDENT PIPELINE...")

while True:
    status, payload = generate_event()

    cur.execute(
        "INSERT INTO event_table (status, payload) VALUES (%s, %s)",
        (status, json.dumps(payload))
    )

    conn.commit()

    print(f"[{status.upper()}] {payload['service']} CPU={payload['cpu']} LAT={payload['latency']}")

    time.sleep(random.uniform(1, 3))