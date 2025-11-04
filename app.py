from flask import Flask, jsonify, request, render_template, redirect, url_for
import json
import os

app = Flask(__name__)

DATA_FILE = 'entries.json'

# --- Fungsi untuk load dan save data JSON ---
def load_entries():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_entries(entries):
    with open(DATA_FILE, 'w') as f:
        json.dump(entries, f, indent=4)

# --- Data utama diambil dari file JSON ---
entries = load_entries()

# Halaman utama
@app.route('/')
def index():
    return render_template('index.html', entries=entries)

# Tambah data
@app.route('/add', methods=['POST'])
def add_entry():
    name = request.form['name']
    message = request.form['message']
    entry = {'id': len(entries) + 1, 'name': name, 'message': message}
    entries.append(entry)
    save_entries(entries)
    return redirect(url_for('index'))

# Hapus data
@app.route('/delete/<int:entry_id>')
def delete_entry(entry_id):
    global entries
    entries = [e for e in entries if e['id'] != entry_id]
    # Re-index biar ID urut lagi
    for i, e in enumerate(entries, start=1):
        e['id'] = i
    save_entries(entries)
    return redirect(url_for('index'))

# Edit data
@app.route('/edit/<int:entry_id>', methods=['GET', 'POST'])
def edit_entry(entry_id):
    entry = next((e for e in entries if e['id'] == entry_id), None)
    if not entry:
        return "Data tidak ditemukan", 404
    
    if request.method == 'POST':
        entry['name'] = request.form['name']
        entry['message'] = request.form['message']
        save_entries(entries)
        return redirect(url_for('index'))

    return render_template('edit.html', entry=entry)

# API: tampilkan data dalam format JSON
@app.route('/api/entries', methods=['GET'])
def get_entries():
    return jsonify(entries)

if __name__ == '__main__':
    app.run(debug=True, port=5001)
