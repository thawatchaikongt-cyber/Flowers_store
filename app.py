from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'bu_flower_secret_key'

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flowers_store.db')


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def load_flower_data():
    conn = get_db_connection()
    flowers = conn.execute(
        'SELECT f.*, c.name as category_name FROM Flowers f LEFT JOIN Categories c ON f.category_id = c.id'
    ).fetchall()
    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()
    return flowers, categories


@app.route('/')
def index():
    flowers, categories = load_flower_data()
    return render_template('index.html', view='home', flowers=flowers, categories=categories)


@app.route('/categories')
def categories():
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()
    return render_template('index.html', view='categories', categories=categories)


@app.route('/add_flower', methods=['GET', 'POST'])
def add_flower():
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()

    if request.method == 'POST':
        name = request.form['name'].strip()
        price = request.form['price']
        category_id = request.form['category_id']

        if not name or not price or not category_id:
            flash('กรุณากรอกข้อมูลให้ครบถ้วน')
            return render_template('index.html', view='add_flower', categories=categories)

        conn = get_db_connection()
        conn.execute(
            'INSERT INTO Flowers (name, price, category_id) VALUES (?, ?, ?)',
            (name, float(price), int(category_id))
        )
        conn.commit()
        conn.close()
        flash('เพิ่มสินค้าสำเร็จแล้ว')
        return redirect(url_for('index'))

    return render_template('index.html', view='add_flower', categories=categories)


@app.route('/edit_flower/<int:id>', methods=['GET', 'POST'])
def edit_flower(id):
    conn = get_db_connection()
    flower = conn.execute('SELECT * FROM Flowers WHERE id = ?', (id,)).fetchone()
    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()

    if flower is None:
        flash('ไม่พบสินค้าที่ต้องการแก้ไข')
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form['name'].strip()
        price = request.form['price']
        category_id = request.form['category_id']

        if not name or not price or not category_id:
            flash('กรุณากรอกข้อมูลให้ครบถ้วน')
            return render_template('index.html', view='edit_flower', flower=flower, categories=categories)

        conn = get_db_connection()
        conn.execute(
            'UPDATE Flowers SET name = ?, price = ?, category_id = ? WHERE id = ?',
            (name, float(price), int(category_id), id)
        )
        conn.commit()
        conn.close()
        flash('แก้ไขสินค้าสำเร็จแล้ว')
        return redirect(url_for('index'))

    return render_template('index.html', view='edit_flower', flower=flower, categories=categories)


@app.route('/delete_flower/<int:id>')
def delete_flower(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Flowers WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('ลบสินค้าสำเร็จแล้ว')
    return redirect(url_for('index'))


@app.route('/add_category', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form['name'].strip()
        if not name:
            flash('กรุณากรอกชื่อหมวดหมู่')
            return render_template('index.html', view='add_category')

        conn = get_db_connection()
        conn.execute('INSERT INTO Categories (name) VALUES (?)', (name,))
        conn.commit()
        conn.close()
        flash('เพิ่มหมวดหมู่สำเร็จแล้ว')
        return redirect(url_for('categories'))

    return render_template('index.html', view='add_category')


@app.route('/edit_category/<int:id>', methods=['GET', 'POST'])
def edit_category(id):
    conn = get_db_connection()
    category = conn.execute('SELECT * FROM Categories WHERE id = ?', (id,)).fetchone()
    conn.close()

    if category is None:
        flash('ไม่พบหมวดหมู่ที่ต้องการแก้ไข')
        return redirect(url_for('categories'))

    if request.method == 'POST':
        name = request.form['name'].strip()
        if not name:
            flash('กรุณากรอกชื่อหมวดหมู่')
            return render_template('index.html', view='edit_category', category=category)

        conn = get_db_connection()
        conn.execute('UPDATE Categories SET name = ? WHERE id = ?', (name, id))
        conn.commit()
        conn.close()
        flash('แก้ไขหมวดหมู่สำเร็จแล้ว')
        return redirect(url_for('categories'))

    return render_template('index.html', view='edit_category', category=category)


@app.route('/delete_category/<int:id>')
def delete_category(id):
    conn = get_db_connection()
    related = conn.execute('SELECT COUNT(*) AS count FROM Flowers WHERE category_id = ?', (id,)).fetchone()
    if related['count'] > 0:
        conn.close()
        flash('ไม่สามารถลบหมวดหมู่นี้ได้ เนื่องจากมีสินค้าผูกอยู่')
        return redirect(url_for('categories'))

    conn.execute('DELETE FROM Categories WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('ลบหมวดหมู่สำเร็จแล้ว')
    return redirect(url_for('categories'))


if __name__ == '__main__':
    app.run(debug=True)
