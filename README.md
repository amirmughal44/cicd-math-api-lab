# Math API CI/CD Lab

A small Python JSON API that uses the standard library and returns predictable validation errors.
A small Python JSON API for the CI/CD labs, with a quick-start guide for running it on Windows.

## Run locally

```powershell
python app.py
```

Open `http://127.0.0.1:8080/` in your browser or call one of the routes below.

| Route | Example response |
| --- | --- |
| `GET /` | API name and supported routes |
| `GET /health` | `{"status":"ok"}` |
| `GET /add?a=5&b=7` | `{"result":12}` |
| `GET /multiply?a=6&b=7` | `{"result":42}` |

Arithmetic accepts one signed integer for each operand, up to 12 digits. Invalid input returns HTTP 400. Unknown routes return HTTP 404.
