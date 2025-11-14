# E-commerce Mini Project

Small synthetic e-commerce dataset project built in Cursor.

## Contents

- `data_generation/generate_data.py`: creates five CSV datasets using Faker.
- `database/ingest_data.py`: creates an SQLite database (`ecom.db`) and ingests the CSVs.
- `queries/analysis.sql`: customer spending analytics query joining all tables.

## Quick Start

1. **Install dependencies**

   ```bash
   pip install faker
   ```

2. **Generate CSVs**

   ```bash
   python data_generation/generate_data.py
   ```

3. **Load SQLite database**

   ```bash
   python database/ingest_data.py
   ```

4. **Run analysis query**

   ```bash
   sqlite3 database/ecom.db < queries/analysis.sql
   ```

The query returns each customer's name, total orders placed, total amount spent, and their top purchased product, sorted by highest spenders.

