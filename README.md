# Bank Statement Converter

Converting bank statements from PDF to Excel format

## Features

- Parse PDF bank statements from multiple banks (HDFC, ICICI, SBI, and generic formats)
- Extract transaction data with date, description, amount, and balance
- Categorize transactions automatically (Salary, Transfer, Food, Shopping, etc.)
- Generate Excel files with transaction data and summary
- REST API for programmatic access

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Running the API Server

```bash
cd backend
python app.py
```

The server will start on `http://localhost:5000`

### API Endpoints

#### Health Check
```bash
GET /health
```

#### Convert PDF to Excel
```bash
POST /api/convert
Content-Type: multipart/form-data

file: <pdf_file>
```

Returns an Excel file download.

#### Preview Data
```bash
POST /api/preview
Content-Type: multipart/form-data

file: <pdf_file>
```

Returns JSON with extracted transaction data (first 10 transactions) and summary.

### Example using curl

```bash
# Convert PDF to Excel
curl -X POST -F "file=@statement.pdf" http://localhost:5000/api/convert -o output.xlsx

# Preview data
curl -X POST -F "file=@statement.pdf" http://localhost:5000/api/preview
```

## Running Tests

```bash
python -m pytest backend/tests/
# or
python -m unittest backend.tests.test_utils
```

## Project Structure

```
/workspace
├── backend/
│   ├── app.py              # Flask API application
│   ├── utils/
│   │   ├── pdf_parser.py       # PDF parsing logic
│   │   ├── data_processor.py   # Transaction processing
│   │   └── excel_generator.py  # Excel file generation
│   └── tests/
│       └── test_utils.py       # Unit tests
├── frontend/               # Frontend (to be implemented)
├── requirements.txt        # Python dependencies
└── README.md
```

## Supported Banks

- HDFC Bank
- ICICI Bank
- SBI (State Bank of India)
- Generic format (for other banks)

## Transaction Categories

The system automatically categorizes transactions into:
- Salary
- Transfer (NEFT, RTGS, IMPS)
- Withdrawal (ATM, Cash)
- Deposit
- Utility Bills
- Food & Dining
- Entertainment
- Healthcare
- Shopping
- Transport
- Subscriptions
- Other
