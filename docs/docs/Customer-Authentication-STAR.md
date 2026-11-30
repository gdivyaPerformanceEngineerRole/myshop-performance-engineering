# MyShop - Customer Authentication and Authorization

## 1. Objective

Implement customer authentication using JWT and
ensure that customers can access only their own
order history.

## 2. Technologies Used

- Python
- FastAPI
- PostgreSQL
- JWT (JSON Web Token)
- Argon2id Password Hashing
- HTML and JavaScript

## 3. Authentication Flow

1. Customer enters username and password.
2. Frontend sends a POST request to /login.
3. Backend validates customer credentials.
4. Backend generates a JWT access token.
5. Frontend stores the access token in memory.
6. Protected API requests include the JWT token
   in the Authorization header.
7. Backend identifies the authenticated customer.

## 4. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /login | Customer authentication |
| POST | /cart | Add product to cart |
| GET | /cart | View shopping cart |
| POST | /checkout | Place an order |
| GET | /orders | View customer order history |

## 5. Functional Test Results

Test Date: November 30, 2026

| ID | Test Scenario | Status |
|---|---|---|
| TC01 | Customer1 successful login | PASS |
| TC02 | Customer2 successful login | PASS |
| TC03 | Add product to cart | PASS |
| TC04 | View shopping cart | PASS |
| TC05 | Successful checkout | PASS |
| TC06 | View order history | PASS |
| TC07 | Customer with no orders | PASS |
| TC08 | Customer-specific order isolation | PASS |
| TC09 | Access orders without JWT | PASS |
| TC10 | Checkout with empty cart | PASS |
| TC11 | Session cleared on page refresh | PASS |

## 6. Authorization Testing

Two customer accounts were used to validate
customer-specific order history.

### Customer1

- Order ID: 1
- Order ID: 2
- Customer2's order was not displayed.

### Customer2

- Initially displayed "No orders found".
- Successfully purchased a keyboard.
- Order ID: 3
- Order status: PLACED
- Customer1's orders were not displayed.

Result: PASS

## 7. Security Implementation

- Passwords are stored using Argon2id hashing.
- JWT-based authentication is implemented.
- Protected APIs require authentication.
- Order history is restricted to the
  authenticated customer.
- Unauthenticated order requests return HTTP 401.

## 8. Conclusion

The executed authentication, checkout and
order authorization scenarios passed.

Additional security testing is required for
invalid credentials, expired tokens, tampered
tokens and concurrent customer sessions.

## 9. Next Steps

- Playwright functional automation
- JMeter performance testing
- LoadRunner performance testing
- Splunk log monitoring
- Dynatrace application monitoring
- Docker containerization
- Kubernetes deployment
- CI/CD integration