import re
import sqlite3

# Read source file
with open("task1_d.json", "r", encoding="utf-8") as file:
    raw_data = file.read().strip()

# Extract Ruby-style objects
raw_records = re.findall(r"\{.*?}", raw_data)

books = []

for record in raw_records:
    id_match = re.search(r':id=>(\d+)', record)
    title_match = re.search(r':title=>"([^"]*)"', record)
    author_match = re.search(r':author=>"([^"]*)"', record)
    genre_match = re.search(r':genre=>"([^"]*)"', record)
    publisher_match = re.search(r':publisher=>"([^"]*)"', record)
    year_match = re.search(r':year=>(\d{4})', record)
    price_match = re.search(r':price=>"([€$])([\d.]+)"', record)

    if all([id_match, title_match, author_match, genre_match, publisher_match, year_match, price_match]):
        books.append((
            id_match.group(1),  # keep id as TEXT
            title_match.group(1).strip(),
            author_match.group(1).strip(),
            genre_match.group(1).strip(),
            publisher_match.group(1).strip(),
            int(year_match.group(1)),
            price_match.group(1),
            float(price_match.group(2))
        ))

print(f"Parsed {len(books)} books")

# Step 2: Create database

conn = sqlite3.connect("books.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS books")

cursor.execute("""
    CREATE TABLE books (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        genre TEXT NOT NULL,
        publisher TEXT NOT NULL,
        year INTEGER NOT NULL,
        currency TEXT NOT NULL,
        price REAL NOT NULL
    )
""")

cursor.executemany("""
    INSERT INTO books (id, title, author, genre, publisher, year, currency, price)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", books)

conn.commit()

row_count = cursor.execute("SELECT COUNT(*) FROM books").fetchone()[0]
print(f"Rows in books table: {row_count}")

sample_rows = cursor.execute("""
    SELECT id, title, year, currency, price
    FROM books
    LIMIT 3
""").fetchall()

for row in sample_rows:
    print(row)



# Step 3: Create summary table (transformation INSIDE database)
cursor.execute("DROP TABLE IF EXISTS summary")

cursor.execute("""
    CREATE TABLE summary AS
    SELECT
        year AS publication_year,
        COUNT(*) AS book_count,
        ROUND(
            AVG(
                CASE 
                    WHEN currency = '$' THEN price
                    WHEN currency = '€' THEN price * 1.2
                    ELSE price 
                END
            ), 2
        ) AS average_price_usd
    FROM books
    GROUP BY year
    ORDER BY publication_year
""")

summary_count = cursor.execute("SELECT COUNT(*) FROM summary").fetchone()[0]
print(f"Summary rows (unique years): {summary_count}")

# Show first few summary rows
print("\nFirst 5 summary rows:")
for row in cursor.execute("SELECT * FROM summary LIMIT 5"):
    print(row)

# Show last few (newest years)
print("\nLast 5 summary rows:")
for row in cursor.execute("SELECT * FROM summary ORDER BY publication_year DESC LIMIT 5"):
    print(row)

conn.close()