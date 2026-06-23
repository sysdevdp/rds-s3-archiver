import os
import json
import boto3
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DB_ENDPOINT = os.getenv("DB_ENDPOINT")
DB_NAME = os.getenv("DB_NAME")
AWS_REGION = os.getenv("AWS_REGION")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_SECRET_NAME = os.getenv("DB_SECRET_NAME")


def get_secret():
    """Retrieve database credentials from AWS Secrets Manager."""
    client = boto3.client("secretsmanager", region_name=AWS_REGION)

    response = client.get_secret_value(
        SecretId=DB_SECRET_NAME
    )

    return json.loads(response["SecretString"])


def main():
    creds = get_secret()

    conn = psycopg2.connect(
        host=DB_ENDPOINT,
        port=DB_PORT,
        database=DB_NAME,
        user=creds["username"],
        password=creds["password"]
    )

    try:
        cur = conn.cursor()

        # Get row count
        cur.execute("""
            SELECT COUNT(*)
            FROM event_table;
        """)

        row_count = cur.fetchone()[0]

        print("=" * 50)
        print(f"Total Rows in event_table: {row_count}")
        print("=" * 50)

        # Get all rows
        cur.execute("""
            SELECT *
            FROM event_table;
        """)

        rows = cur.fetchall()

        print("\nRows:")
        for row in rows:
            print(row)

        cur.close()

    finally:
        conn.close()


if __name__ == "__main__":
    main()