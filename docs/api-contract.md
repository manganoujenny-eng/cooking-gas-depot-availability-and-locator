# Gas Depot Locator: API contract

**Base URL:** `http://localhost:8000/api/v1` · **Swagger:** `http://localhost:8000/docs`

Success: `{ "data": ... }`. Error: `{ "error": { "code": "...", "message": "..." } }`.

## Available now

| Method | Path | Who | Status codes |
|---|---|---|---|
| GET | /health | everyone | 200 |
| POST | /auth/register | everyone | 201 / 409 / 422 |
| POST | /auth/login | everyone | 200 / 401 / 422 |
| GET | /auth/me | logged in | 200 / 401 |
| PATCH | /users/{id}/role | admin | 200 / 401 / 403 / 404 / 409 / 422 |

- Register: `{"fullName":"Ada Example","email":"ada@example.com","password":"strong-demo-password"}`
- Change role: `{"role":"manager"}` (`admin`, `manager` or `customer`)

## Agreed between the two of us

- `productId` is `cylinder_types.id`: one brand with one size.
  `GET /gas-products` returns `{"data":[{"id":1,"brand":"Brand A","sizeKg":12.5}]}`
- `geocode(address, city)` in `app/services/nominatim.py` returns `{"latitude": 4.05, "longitude": 9.70}`, or `None` if nothing is found.
