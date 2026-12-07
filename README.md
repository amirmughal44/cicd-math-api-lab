# Math API CI/CD Lab

[![CI](https://github.com/amirmughal44/cicd-math-api-lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/amirmughal44/cicd-math-api-lab/actions/workflows/ci.yml)

A small standard-library Python JSON API for the CI/CD labs, with a Windows quick start and predictable validation errors.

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
| `GET /subtract?a=9&b=5` | `{"result":4}` |

Arithmetic accepts one signed integer for each operand, up to 12 digits. Invalid input returns HTTP 400. Unknown routes return HTTP 404.

## Run the tests

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest -v
```
