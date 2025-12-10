# Open Library Edition Discovery System - API Documentation

## Base URL
```
http://localhost:5001/api
```

## Endpoints

### 1. Health Check
**GET** `/health`

Check API and database connectivity.

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "total_editions": 10000
}
```

---

### 2. Search Books (Feature 1)
**GET** `/search`

Multi-criteria book search.

**Query Parameters:**
- `title` (string): Book title (partial match, case-insensitive)
- `isbn` (string): ISBN (exact match)
- `publisher` (string): Publisher name (partial match)
- `year_min` (int): Minimum publication year
- `year_max` (int): Maximum publication year
- `format` (string): Physical format (exact match)
- `page` (int): Page number (default: 1)
- `per_page` (int): Results per page (default: 50, max: 100)

**Example:**
```
GET /search?title=microsoft&year_min=1990&format=Paperback&per_page=10
```

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "edition_id": "/books/OL1000103M",
      "title": "Microsoft Outlook 97 step by step",
      "subtitle": null,
      "publish_year": 1997,
      "physical_format": "Paperback",
      "number_of_pages": 336,
      "publishers": ["Microsoft Press"],
      "isbns": ["157231382X"]
    }
  ],
  "page": 1,
  "per_page": 10,
  "count": 1
}
```

---

### 3. ISBN Lookup (Feature 2)
**GET** `/isbn/<isbn>`

Look up book by ISBN and get all editions of the same work.

**Path Parameters:**
- `isbn`: ISBN-10 or ISBN-13

**Example:**
```
GET /isbn/9780110330488
```

**Response:**
```json
{
  "success": true,
  "isbn": "9780110330488",
  "work_id": "/works/OL28221114W",
  "edition_count": 1,
  "editions": [
    {
      "edition_id": "/books/OL10008350M",
      "title": "The Public Service Vehicles...",
      "publish_year": 1993,
      "physical_format": "Paperback",
      "publishers": ["Stationery Office Books"],
      "isbns": ["011033048X", "9780110330488"]
    }
  ]
}
```

**Error Response (404):**
```json
{
  "success": false,
  "error": "ISBN not found"
}
```

---

### 4. Publisher Analytics (Feature 3)
**GET** `/analytics/publishers`

Get publisher statistics and rankings.

**Query Parameters:**
- `min_editions` (int): Minimum editions (default: 10)
- `limit` (int): Max results (default: 50, max: 100)

**Example:**
```
GET /analytics/publishers?min_editions=50&limit=10
```

**Response:**
```json
{
  "success": true,
  "count": 10,
  "publishers": [
    {
      "publisher_id": 639,
      "publisher": "Kessinger Publishing, LLC",
      "total_editions": 285,
      "unique_works": 284,
      "avg_pages": 283,
      "first_year": 2005,
      "latest_year": 2007,
      "format_count": 2
    }
  ]
}
```

---

### 5. Format Distribution (Feature 3b)
**GET** `/analytics/formats`

Get distribution of physical formats.

**Example:**
```
GET /analytics/formats
```

**Response:**
```json
{
  "success": true,
  "formats": [
    {
      "physical_format": "Paperback",
      "count": 5205,
      "percentage": 57.13
    },
    {
      "physical_format": "Hardcover",
      "count": 2090,
      "percentage": 22.94
    }
  ]
}
```

---

### 6. Subject Analytics (Feature 4)
**GET** `/analytics/subjects`

Get subject/genre statistics.

**Query Parameters:**
- `min_books` (int): Minimum books (default: 100)
- `limit` (int): Max results (default: 50, max: 100)

**Example:**
```
GET /analytics/subjects?min_books=200&limit=10
```

**Response:**
```json
{
  "success": true,
  "count": 10,
  "subjects": [
    {
      "subject_id": 83,
      "subject": "General",
      "edition_count": 1188,
      "work_count": 1186,
      "avg_pages": 207,
      "earliest_year": 1920,
      "latest_year": 2009
    }
  ]
}
```

---

### 7. Books by Subject (Feature 4b)
**GET** `/subjects/<subject_id>/books`

Get books for a specific subject.

**Path Parameters:**
- `subject_id` (int): Subject ID

**Query Parameters:**
- `page` (int): Page number (default: 1)
- `per_page` (int): Results per page (default: 50, max: 100)

**Example:**
```
GET /subjects/83/books?page=1&per_page=10
```

**Response:**
```json
{
  "success": true,
  "subject": "General",
  "subject_id": 83,
  "page": 1,
  "per_page": 10,
  "count": 10,
  "books": [
    {
      "edition_id": "/books/OL123M",
      "title": "Book Title",
      "publish_year": 2000,
      "physical_format": "Paperback",
      "publishers": ["Publisher Name"]
    }
  ]
}
```

---

### 8. Edition Comparison (Feature 5)
**GET** `/works/<work_id>/editions`

Compare all editions of a work.

**Path Parameters:**
- `work_id`: Work ID (e.g., /works/OL262758W)

**Example:**
```
GET /works//works/OL28221114W/editions
```

**Response:**
```json
{
  "success": true,
  "work_id": "/works/OL28221114W",
  "summary": {
    "total_editions": 3,
    "year_range": [1990, 2005],
    "avg_pages": 250,
    "formats": ["Hardcover", "Paperback"],
    "languages": ["English", "Spanish"],
    "representative_title": "Book Title"
  },
  "editions": [
    {
      "edition_id": "/books/OL123M",
      "title": "Book Title",
      "subtitle": null,
      "publish_year": 2005,
      "physical_format": "Hardcover",
      "number_of_pages": 300,
      "edition_name": "Second Edition",
      "publishers": ["Publisher A"],
      "languages": ["English"],
      "isbns": ["9780123456789"]
    }
  ]
}
```

---

## Error Handling

All endpoints return consistent error format:
```json
{
  "success": false,
  "error": "Error message here"
}
```

**HTTP Status Codes:**
- `200 OK`: Success
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

---

## CORS

CORS is enabled for all origins in development mode.

---

## Performance

**Query Performance (10K records):**
- Simple lookups: < 1ms
- Complex JOINs: < 10ms
- Aggregations: < 10ms

**Scaling Notes:**
- Tested with 10,000 records
- Designed to scale to 30M+ records
- All queries use indexed columns

---

## Example Use Cases

### Find all Paperback books about Microsoft published after 2000
```
GET /search?title=microsoft&year_min=2000&format=Paperback
```

### Get all editions of a book by ISBN
```
GET /isbn/9780547928227
```

### Find top 20 publishers with at least 50 books
```
GET /analytics/publishers?min_editions=50&limit=20
```

### Browse Fiction books
```
# First, get Fiction subject_id from /analytics/subjects
GET /subjects/446/books?per_page=20
```

### Compare different editions of Lord of the Rings
```
GET /works//works/OL262758W/editions
```

---

## Testing with curl
```bash
# Health check
curl http://localhost:5001/api/health

# Search
curl "http://localhost:5001/api/search?title=hobbit"

# ISBN lookup
curl http://localhost:5001/api/isbn/9780547928227

# Publisher analytics
curl "http://localhost:5001/api/analytics/publishers?limit=10"

# Subject analytics
curl "http://localhost:5001/api/analytics/subjects?limit=10"
```

---

## Rate Limiting

Currently no rate limiting in development.  
Production should implement rate limiting (e.g., 100 requests/minute per IP).

---

**API Version:** 1.0  
**Last Updated:** November 2, 2025  
**Base URL:** http://localhost:5001/api
