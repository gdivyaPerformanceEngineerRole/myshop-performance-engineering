import logging
from fastapi.encoders import jsonable_encoder
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from pydantic import BaseModel, Field
from psycopg_pool import ConnectionPool
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi.responses import FileResponse
from pathlib import Path
from pwdlib import PasswordHash
import jwt
import redis
import json
from datetime import datetime, timedelta, timezone
import time
from fastapi import Request

load_dotenv()
JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

password_hasher = PasswordHash.recommended()
security = HTTPBearer(auto_error=False)

BASE_DIR = Path(__file__).resolve().parent
# Application logging configuration
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "myshop.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger("myshop")

# Database connection pool
pool = ConnectionPool(
    kwargs={
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD")
    },
    min_size=2,
    max_size=10,
    timeout=30,
    open=False
)
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2
)

# Application startup and shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open()
    logger.info("MyShop application starting")
    try:
        pool.wait()
        logger.info("Database connection pool initialized successfully")
        yield
    finally:
        pool.close()

app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()

    response = await call_next(request)

    duration = (time.perf_counter() - start_time) * 1000

    logger.info(
        f"method={request.method} "
        f"endpoint={request.url.path} "
        f"status_code={response.status_code} "
        f"response_time_ms={duration:.2f}"
    )

    return response

# Borrow a database connection
def get_db_connection():
    return pool.connection()
def get_current_customer(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub"]}
        )

        customer_id = int(payload["sub"])

        return customer_id

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token has expired"
        )

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )
@app.get("/")
def home():
    return {"message": "Welcome to MyShop"}

@app.get("/test-db")
def test_db():
    with get_db_connection() as conn:
        return {"message": "PostgreSQL connected successfully"}

@app.get("/products")
def get_products():
    cache_key = "products:all"

    # Step 1: Check Redis cache
    try:
        cached_data = redis_client.get(cache_key)

        if cached_data is not None:
            return json.loads(cached_data)

    except redis.RedisError:
        pass

    # Step 2: Retrieve data from PostgreSQL
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM products")
            rows = cur.fetchall()
            columns = [desc.name for desc in cur.description]
            products = [dict(zip(columns, row)) for row in rows]

    # Step 3: Store data in Redis
    try:
        redis_client.setex(
            cache_key,
            300,
            json.dumps(jsonable_encoder(products))
        )
    except redis.RedisError:
        pass

    # Step 4: Return product data
    return products

@app.get("/products/{product_id}")
def get_product_by_id(product_id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM products WHERE product_id = %s",
                (product_id,)
            )
            row = cur.fetchone()
            if row is None:
                raise HTTPException(
                    status_code=404,
                    detail="Product not found"
                )
            columns = [desc.name for desc in cur.description]
            return dict(zip(columns, row))

@app.get("/search")
def search_products(keyword: str):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM products WHERE name ILIKE %s",
                (f"%{keyword}%",)
            )

            rows = cur.fetchall()

            columns = [desc.name for desc in cur.description]

            return [dict(zip(columns, row)) for row in rows]
        
class CartItem(BaseModel):
    product_id: int
    quantity: int = Field(default=1, gt=0)


@app.post("/cart")
def add_to_cart(
    item: CartItem,
    customer_id: int = Depends(get_current_customer)
):
    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                "SELECT product_id FROM products WHERE product_id = %s",
                (item.product_id,)
            )

            if cur.fetchone() is None:
                raise HTTPException(
                    status_code=404,
                    detail="Product not found"
                )

            cur.execute("""
                INSERT INTO cart
                (customer_id, product_id, quantity)
                VALUES (%s, %s, %s)
                ON CONFLICT (customer_id, product_id)
                DO UPDATE SET
                quantity = cart.quantity + EXCLUDED.quantity
                RETURNING cart_id, quantity
            """, (
                customer_id,
                item.product_id,
                item.quantity
            ))

            row = cur.fetchone()
            conn.commit()

            return {
                "message": "Product added to cart",
                "cart_id": row[0],
                "quantity": row[1]
            }
@app.get("/cart")
def view_cart(
    customer_id: int = Depends(get_current_customer)
):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    cart.cart_id,
                    cart.customer_id,
                    products.name,
                    products.price,
                    cart.quantity,
                    products.price * cart.quantity AS subtotal
                FROM cart
                INNER JOIN products
                ON cart.product_id = products.product_id
                WHERE cart.customer_id = %s
            """, (customer_id,))

            rows = cur.fetchall()
            columns = [desc.name for desc in cur.description]

            return [dict(zip(columns, row)) for row in rows]
            
    
@app.get("/shop")
def shop():
    return FileResponse(
        BASE_DIR / "Frontend" / "index.html"
    )
    
class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/login")
def login(user: LoginRequest):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT customer_id, password_hash
                FROM customers
                WHERE username = %s
            """, (user.username,))

            customer = cur.fetchone()

    if customer is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    customer_id = customer[0]
    stored_hash = customer[1]

    if not password_hasher.verify(
        user.password, stored_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    expiry = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token = jwt.encode(
        {
            "sub": str(customer_id),
            "exp": expiry
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer"
    }
    
    
@app.post("/checkout")
def checkout(
    customer_id: int = Depends(get_current_customer)
):
    with get_db_connection() as conn:
        with conn.cursor() as cur:

            # 1. Retrieve and lock cart items
            cur.execute("""
                SELECT c.product_id, c.quantity, p.price
                FROM cart c
                JOIN products p
                ON c.product_id = p.product_id
                WHERE c.customer_id = %s
                FOR UPDATE OF c
            """, (customer_id,))

            items = cur.fetchall()

            # 2. Validate cart
            if not items:
                raise HTTPException(
                    status_code=400,
                    detail="Cart is empty"
                )

            # 3. Calculate total amount
            total_amount = sum(
                item[1] * item[2] for item in items
            )

            # 4. Create order
            cur.execute("""
                INSERT INTO orders
                (customer_id, total_amount)
                VALUES (%s, %s)
                RETURNING order_id
            """, (customer_id, total_amount))

            order_id = cur.fetchone()[0]

            # 5. Insert order items
            for product_id, quantity, price in items:
                cur.execute("""
                    INSERT INTO order_items
                    (order_id, product_id,
                     quantity, unit_price)
                    VALUES (%s, %s, %s, %s)
                """, (
                    order_id,
                    product_id,
                    quantity,
                    price
                ))

            # 6. Clear purchased cart items
            for product_id, quantity, price in items:
                cur.execute("""
                    DELETE FROM cart
                    WHERE customer_id = %s
                    AND product_id = %s
                """, (customer_id, product_id))

            conn.commit()

            return {
                "message": "Order placed successfully",
                "order_id": order_id,
                "total_amount": total_amount,
                "order_status": "PLACED"
            }
            
# Order History API
@app.get("/orders")
def get_orders(
    customer_id: int = Depends(get_current_customer)
):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT order_id,
                       total_amount,
                       order_status,
                       created_at
                FROM orders
                WHERE customer_id = %s
                ORDER BY created_at DESC
            """, (customer_id,))

            rows = cur.fetchall()
            columns = [
                desc.name for desc in cur.description
            ]

            return [
                dict(zip(columns, row))
                for row in rows
            ]