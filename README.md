# MathLite Interpreter — Backend

REST API for the **MathLite** interpreter: a domain-specific language for elementary mathematical computation. Built with Python 3.13 + FastAPI, deployed on AWS Lambda via Mangum, and backed by MongoDB Atlas.

---

## Project structure

```
.
├── app/
│   ├── main.py                          # FastAPI app, CORS, router registration
│   ├── lexer/
│   │   ├── lexer.py                     # Hand-coded DFA lexer with error recovery
│   │   └── tokens.py                    # Token type definitions
│   ├── parser/
│   │   ├── parser.py                    # LL(1) recursive-descent parser entry point
│   │   ├── grammar/
│   │   │   ├── expressions.py           # Expression grammar (precedence layers)
│   │   │   └── statements.py           # Statement grammar (let, def, if, while…)
│   │   ├── ast/
│   │   │   ├── base.py                  # Base AST node (stores line/column)
│   │   │   ├── expressions.py           # Expression nodes (BinOpNode, FuncCallNode…)
│   │   │   ├── statements.py            # Statement nodes (AssignNode, IfNode…)
│   │   │   └── utils.py                 # AST printer / serializer
│   │   ├── errors.py                    # Syntactic error types
│   │   └── exceptions.py               # Parser exceptions
│   ├── semantic/
│   │   ├── analyzer.py                  # Single-pass AST traversal
│   │   ├── symbol_table.py              # Scoped environment chain
│   │   ├── types.py                     # Type lattice (Int, Real, Bool, String, Void, Any)
│   │   ├── visitors.py                  # Visitor dispatch for semantic phase
│   │   └── errors.py                    # SE-01 … SE-06 error definitions
│   ├── interpreter/
│   │   ├── interpreter.py               # Tree-walking evaluator
│   │   ├── environment.py               # Runtime environment (call-by-value scopes)
│   │   ├── builtins.py                  # Built-in math functions (sqrt, abs, …)
│   │   ├── signals.py                   # ReturnSignal for non-local return
│   │   └── errors.py                    # Runtime error types
│   └── dataConfigure/
│       ├── core/
│       │   ├── config.py                # Env vars: MONGO_URI, DB_NAME, COLLECTION, ALLOWED_ORIGINS
│       │   └── database.py              # Lazy Motor client (reused across Lambda invocations)
│       ├── models/
│       │   └── schemas.py               # Pydantic request / response schemas
│       ├── pipeline/
│       │   ├── orchestrator.py          # run_mathlite(): four-phase pipeline coordinator
│       │   ├── result.py                # MathLiteResult accumulator
│       │   ├── repl.py                  # REPL session logic
│       │   └── phases/
│       │       ├── lexical.py           # Phase 1 – tokenization
│       │       ├── syntactic.py         # Phase 2 – parsing → AST
│       │       ├── semantic.py          # Phase 3 – type inference & static checks
│       │       └── execution.py         # Phase 4 – tree-walk evaluation
│       ├── routes/
│       │   ├── run.py                   # POST /run
│       │   ├── tests.py                 # POST/GET/DELETE /tests
│       │   ├── repl.py                  # POST /repl
│       │   └── utils.py                 # GET /health
│       └── services/
│           └── repl_service.py          # Stateful REPL session manager
├── tests/
│   ├── base.py                          # Test runner / reporter
│   ├── helpers.py                       # Assertion helpers
│   └── tests/
│       ├── valid.py                     # 10 end-to-end valid programs
│       ├── lexical.py                   # 4 lexical error cases
│       ├── syntactic.py                 # 5 syntactic error cases
│       ├── semantic.py                  # 4 semantic error cases (SE-01 … SE-06)
│       ├── ast.py                       # 2 AST shape / construction cases
│       └── runtime.py                   # 2 runtime error cases (div-by-zero, undef fn)
├── lambda_function.py                   # AWS Lambda entry point (Mangum ASGI adapter)
├── requirements.txt
└── .env                                 # Local env vars (never commit to git)
```

---

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Service health check |
| `POST` | `/run` | Execute a MathLite program; result stored in MongoDB |
| `POST` | `/tests` | Save a named test case and its execution result |
| `GET` | `/tests` | List saved test cases (optional `?category=` filter) |
| `GET` | `/tests/{id}` | Retrieve a single test case by ID |
| `DELETE` | `/tests/{id}` | Delete a test case |
| `POST` | `/repl` | Execute a line in a stateful REPL session |

---

## Processing pipeline

```
Source text
    │
    ▼
[1] Lexical   (DFA lexer)         → token stream + lex errors
    │
    ▼
[2] Syntactic (LL(1) parser)      → AST + parse errors
    │
    ▼
[3] Semantic  (scoped analyzer)   → typed AST + SE-01…SE-06 errors
    │
    ▼
[4] Execution (tree-walk eval)    → output + runtime errors
```

The pipeline **short-circuits**: a syntactic error prevents the semantic phase, and any semantic error blocks execution. All errors from every phase are collected in a single `MathLiteResult` object that the API returns.

---

## Environment variables

Create a `.env` file at the project root (see `.env` for the required keys):

```env
MONGO_URI=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/
DB_NAME=mathlite
COLLECTION=test_cases
ALLOWED_ORIGINS=http://localhost:3000,https://your-frontend.com
```

> **Never commit `.env` to version control.** Add it to `.gitignore`.

---

## Local setup

```bash
# 1. Clone the repo
git clone <repo-url>
cd <repo-folder>

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env               # then fill in your values

# 5. Run the development server
uvicorn app.main:app --reload --port 8000
```

Interactive docs available at `http://localhost:8000/docs`.

---

## Running the test suite

```bash
python -m tests.base
```

The suite contains **27 cases** across 6 categories and asserts both the content of each diagnostic and the phase in which it is reported.

---

## Deployment (AWS Lambda)

The app is wrapped with **Mangum** so the standard ASGI app runs inside an AWS Lambda function:

```
lambda_function.py  →  Mangum(app)  →  FastAPI
```

Package the contents of the repository (excluding `.git`, `__pycache__`, and `.env`) and upload to Lambda, or use a CI/CD pipeline. Set all environment variables as Lambda environment variables in the AWS Console.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `fastapi` | Web framework |
| `mangum` | ASGI → AWS Lambda adapter |
| `motor` / `pymongo` | Async MongoDB driver |
| `pydantic` | Request / response validation |
| `python-dotenv` | Local env var loading |
| `uvicorn` *(dev)* | ASGI development server |