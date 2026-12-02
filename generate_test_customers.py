import os
import csv
import secrets
import psycopg

from dotenv import load_dotenv
from pwdlib import PasswordHash

load_dotenv()

password_hasher = PasswordHash.recommended()
conn = psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT", "5432"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

print("Database connected successfully")
products = [
    ("Laptop", 1, "Laptop", 1),
    ("Mouse", 2, "Mouse", 1),
    ("Keyboard", 3, "Keyboard", 1)
]

csv_rows = []
for i in range(1, 6):
    username = f"loadtest_user_{i:03d}"
    email = f"{username}@example.com"
    password = secrets.token_urlsafe(16)
    password_hash = password_hasher.hash(password)

    conn.execute(
        """
        INSERT INTO customers
        (username, password_hash, email)
        VALUES (%s, %s, %s)
        """,
        (username, password_hash, email)
    )

    keyword, product_id, product_name, quantity = products[
        (i - 1) % len(products)
    ]

    csv_rows.append([
        username,
        password,
        keyword,
        product_id,
        product_name,
        quantity
    ])

    print(f"Created customer: {username}")

with open("loadtest_customers.csv", "x",
          newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "username",
        "password",
        "keyword",
        "expected_product_id",
        "product_name",
        "quantity"
    ])

    writer.writerows(csv_rows)

conn.commit()
conn.close()

print("Customers saved successfully")
print("CSV file generated successfully")