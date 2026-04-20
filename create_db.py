import sqlite3

# เชื่อมต่อฐานข้อมูล (จะสร้างไฟล์ถ้ายังไม่มี)
conn = sqlite3.connect('flowers_store.db')
cursor = conn.cursor()

# สร้างตาราง Categories
cursor.execute('''
CREATE TABLE IF NOT EXISTS Categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
)
''')

# สร้างตาราง Flowers
cursor.execute('''
CREATE TABLE IF NOT EXISTS Flowers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL,
    category_id INTEGER,
    FOREIGN KEY (category_id) REFERENCES Categories(id)
)
''')

# เพิ่มข้อมูลตัวอย่างใน Categories
categories = [
    ('Rose',),
    ('Lily',),
    ('Tulip',),
    ('Sunflower',)
]
cursor.executemany('INSERT INTO Categories (name) VALUES (?)', categories)

# เพิ่มข้อมูลตัวอย่างใน Flowers
flowers = [
    ('Red Rose', 10.99, 1),
    ('White Lily', 15.50, 2),
    ('Yellow Tulip', 8.75, 3),
    ('Giant Sunflower', 12.00, 4),
    ('Pink Rose', 11.25, 1)
]
cursor.executemany('INSERT INTO Flowers (name, price, category_id) VALUES (?, ?, ?)', flowers)

# บันทึกและปิด
conn.commit()
conn.close()

print("Database created successfully!")