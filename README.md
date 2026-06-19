# Formatters Service

Formatter service for multiple programming languages.

## Supported Languages

The service supports formatting for a wide range of programming languages, organized by priority level:

**High Priority**
C#, C++, Java, Go, Python, PHP, JavaScript, TypeScript, Kotlin, Swift, SQL, YAML, HTML, CSS

**Middle Priority**
Rust, C, Ruby, Dart, R, CLI, 1C

**Low Priority**
Objective-C, Fortran, COBOL, Pascal

## Features

- RESTful API built with FastAPI
- Rate limiting (5 requests per minute by default)
- Request timeout protection (10 seconds per formatting request)
- Line count limit (5000 lines maximum)
- Prometheus metrics instrumentation
- Docker support for easy deployment
- Support for 30+ programming languages and configuration formats

## Quick Start

### Using Docker Compose

```bash
docker-compose up --build
```

The service will be available at `http://localhost:8000`

### Using Docker directly

```bash
docker build -t formatters-service .
docker run -p 8000:8000 formatters-service
```

### Local Development

```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## API Documentation

Once the service is running, interactive API documentation is available at:

- Swagger UI: `http://localhost:8000/docs`

### Format Endpoint

**POST** `/format`

**Request Body**

```json
{
  "language": "python",
  "code": "def hello(): print('world')"
}
```

**Response**

```json
{
  "language": "python",
  "tool": "black",
  "formatted": "def hello():\n    print('world')\n"
}
```

### Supported Language Identifiers

| Language | Formatter Tool |
|----------|----------------|
| python | black |
| cpp | clang-format |
| csharp | csharpier |
| java | google-java-format |
| go | gofmt |
| php | php-cs-fixer |
| javascript | prettier |
| typescript | prettier |
| kotlin | ktlint |
| swift | swiftformat |
| sql | sqlformat |
| yaml | prettier |
| html | prettier |
| css | prettier |
| c | clang-format |
| rust | rustfmt |
| ruby | rubocop |
| dart | dart format |
| r | styler |
| cobol | cobolfmt |
| fortran | fprettify |
| pascal | fprettify |
| objective-c | clang-format |

## Configuration

The following settings can be adjusted in `app.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `FORMAT_TIMEOUT` | 10 | Timeout in seconds per formatting request |
| `MAX_LINES` | 5000 | Maximum number of lines allowed per request |
| `RATE_LIMIT` | "5/minute" | Rate limit per client IP |

## Monitoring

Prometheus metrics are exposed at `http://localhost:8000/metrics` by default.

## Project Structure

```
formatters_service/
├── app.py                 # FastAPI application entry point
├── dispatcher.py          # Language-to-formatter routing logic
├── high_formatters/       # High priority language formatters
├── middle_formatters/     # Middle priority language formatters
├── low_formatters/        # Low priority language formatters
├── Dockerfile             # Docker build configuration
├── docker-compose.yaml    # Docker Compose configuration
├── requirements.txt       # Python dependencies
└── test_api.py            # API tests
```

## Requirements

- Python 3.10+
- Docker (optional, for containerized deployment)

## Testing

```bash
pytest test_api.py
```

