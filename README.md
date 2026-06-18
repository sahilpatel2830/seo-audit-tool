# Technical SEO Audit Tool

This is my submission for the Backend Developer take-home assignment. I chose to build this using **Python (FastAPI)** because its native `asyncio` support makes it incredibly efficient for concurrent web crawling, and Pydantic makes data validation seamless.

The goal of this tool is to simulate a core diagnostic workflow: crawl a website's main navigation, analyze the pages for technical SEO signals, and present the results clearly.

---

## 🚀 How to Run the Project

The entire stack is containerized. You do not need installed locally.

**Prerequisites:**
- Docker Desktop installed and running.

**1. Start the application:**
```bash
docker compose up --build
```

**2. Access the services:**
- **Frontend UI:** `http://localhost:3000`
- **Backend API:** `http://localhost:8000`
- **API Documentation (Swagger):** `http://localhost:8000/docs`

---

## 🧠 Architectural Decisions

Given the estimated effort of 5–7 hours, I opted for a **Scalable Monolith** architecture. While a microservices approach with message queues (like Celery/Redis) is ideal for an enterprise crawler, it would be over-engineering for this scope. Instead, I focused on a clean, layered directory structure that can be easily split into microservices later if needed.

### Backend Structure
- `api/`: HTTP layer (routes). No business logic lives here.
- `services/`: The core business logic (crawling, auditing).
- `models/ & schemas/`: Strict separation of internal database models vs. external API schemas using Pydantic.
- `db/`: A repository pattern. Currently saving audits as JSON files in a local `/data` directory to keep the Docker setup simple and stateless, but this abstraction makes it trivial to swap in PostgreSQL later.

### Asynchronous Design
Crawling is I/O bound. I used FastAPI's `BackgroundTasks` to immediately return an `audit_id` to the client, preventing HTTP timeouts. The actual crawling uses `httpx.AsyncClient` and `asyncio.gather()` to fetch multiple pages concurrently rather than sequentially.

---

## 🗺️ How "Main Navigation" is Detected

To find the main navigation, I used BeautifulSoup and a simple 3-step approach.
1. First, I look for `<nav>` tags because they are the standard way to define navigation in HTML.
2. If no `<nav> tag is found, I look for elements with `role="navigation"`.
3. If that also fails, I search for common navigation-related class names and IDs `<div>`, `<ul>`, and `<header>` tags for common CSS naming conventions (e.g., `nav`, `main-nav`, `navbar`, `menu`).

Once the container is identified, the crawler extracts all `href` attributes, resolves relative links to absolute URLs, filters out external domains, and deduplicates them. This successfully ignores footer links and in-content body links.

---

## 📊 SEO Checks Performed

For every page discovered in the navigation, the auditor evaluates:
1. **Title Tag:** Existence and length (30-65 chars).
2. **Meta Description:** Existence and length (70-160 chars).
3. **H1 Tag:** Ensures exactly one H1 exists.
4. **Canonical Tag:** Checks for presence.
5. **Indexability:** Scans the robots meta tag for `noindex`.
6. **HTTP Status:** Validates a `200 OK` response.
7. **Page Size:** Flags if the HTML payload exceeds 2MB.
8. **Internal Links:** Counts all internal anchor tags on the page.

All threshold values are decoupled from the code and live in `core/config.py` (loaded via `.env`).


## 📈 Evolution into a Full SEO Crawler

If I were to evolve this into an enterprise-grade product like Zensor's actual tool, I would implement:

1. **Distributed Task Queue:** Move from FastAPI `BackgroundTasks` to **Celery + Redis/RabbitMQ** to distribute crawling jobs across multiple worker nodes.
2. **Headless Scraping:** Integrate Playwright to execute JavaScript and audit the fully rendered DOM.
3. **Deep Crawling:** Move beyond just the main navigation and implement a recursive crawler (like Scrapy) with configurable depth limits.
4. **Relational Database:** Migrate to **PostgreSQL** to store historical audits, track SEO metrics over time, and manage user accounts.
5. **Advanced Checks:** Add validation for Core Web Vitals, Schema.org structured data, and hreflang tags.
