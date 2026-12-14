# AI Database Assistant

An AI-powered database assistant that allows users to interact with a PostgreSQL database using natural language instead of writing SQL queries manually.

The application uses Google Gemini to generate SQL queries, validates them using SQLGlot, executes authorized queries, and converts database results into human-readable responses.

## Features

- Natural language to SQL conversion
- PostgreSQL database integration
- AI-generated human-readable responses
- Schema-aware SQL generation
- SQL validation and security
- Restricted read-only database access
- Context-aware follow-up questions
- Persistent conversation memory using SQLite
- Multiple conversation sessions
- Conversation history and deletion
- FastAPI REST API
- Interactive web interface
- Automated testing using Pytest

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend programming |
| Google Gemini | Large language model |
| PostgreSQL 17 | Primary database |
| Psycopg 3 | Database connectivity |
| FastAPI | REST API framework |
| SQLGlot | SQL parsing and validation |
| SQLite | Persistent conversation memory |
| Pydantic | Data validation |
| Pytest | Automated testing |
| HTML, CSS, JavaScript | Frontend |

## System Architecture

```text
User Interface
      |
FastAPI Backend
      |
Question Rewriter
      |
Schema Loader
      |
Prompt Builder
      |
Gemini SQL Generator
      |
SQL Validator
      |
SQL Executor
      |
PostgreSQL Database
      |
Response Generator
      |
Final User Response
```

SQLite provides persistent conversation storage and supports context-aware follow-up questions.

## Database Schema

Database name: `ecommerce_db`

The application works with four primary tables:

- customers
- products
- orders
- order_items

These tables represent an e-commerce database containing customer information, products, orders and order details.

## SQL Security

The application implements a defense-in-depth security approach.

### Application-Level Security

- SQL parsing using SQLGlot
- Only authorized SELECT queries are permitted
- Unauthorized write operations are rejected
- Multiple SQL statements are rejected
- Queries are validated before execution

### Database-Level Security

- Restricted PostgreSQL user: `ai_reader`
- Read-only database access
- Restricted column-level permissions
- Principle of least privilege

These security layers reduce the risk of unauthorized database operations.

## Installation and Setup

### 1. Prerequisites

- Python 3.12
- PostgreSQL 17
- Google Gemini API key
- Git

### 2. Create a Virtual Environment

```powershell
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Configure the Gemini API key and PostgreSQL connection settings according to the application's configuration.

Never commit API keys, database passwords or other credentials to GitHub.

### 5. Configure PostgreSQL

Create the `ecommerce_db` database, configure the required tables and create the restricted `ai_reader` database role with appropriate read permissions.

### 6. Start the Backend

```powershell
uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

### 7. Start the Frontend

Open a separate terminal:

```powershell
cd frontend
python -m http.server 5500
```

Open the application:

http://127.0.0.1:5500

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Application health check |
| GET | /sessions | Retrieve conversation sessions |
| POST | /sessions | Create a conversation session |
| POST | /chat | Process a natural language question |
| GET | /sessions/{session_id}/history | Retrieve conversation history |
| DELETE | /sessions/{session_id} | Delete a conversation session |

## Example Questions

- Show all customers.
- Show customers from Pune.
- What are the available products?
- How many orders have been placed?
- Which customer spent the most money?
- What is the total revenue?

### Context-Aware Conversation Example

User: Show customers from Delhi.

User: How much did they spend?

The application uses conversation history to understand the context of the follow-up question.

## Automated Testing

Run the test suite:

```powershell
python -m pytest tests -v
```

## Engineering Concepts Demonstrated

- Natural Language to SQL (Text-to-SQL)
- Large language model integration
- Prompt engineering
- Schema grounding
- Context-aware question rewriting
- SQL parsing and validation
- Defense in depth
- Principle of least privilege
- REST API development
- Persistent conversation memory
- Modular backend architecture
- Automated testing
- Frontend and backend integration

## Future Enhancements

- User authentication and authorization
- Query result visualization
- Query performance monitoring
- Advanced observability and logging
- Support for multiple databases
- Production deployment
- Continuous integration and automated testing

## Author

**Parshwanath Takmoge**

Generative AI Engineering Project — AI Database Assistant
