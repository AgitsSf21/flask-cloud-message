from flask import Flask, jsonify, request, render_template, redirect, url_for
import json
import os
from datetime import datetime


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

# Tambah data dengan waktu otomatis
@app.route('/add', methods=['POST'])
def add_entry():
    name = request.form['name']
    message = request.form['message']
    
    entry = {
        'id': len(entries) + 1,
        'name': name,
        'message': message,
        'time': datetime.now().strftime("%d %B %Y, %H:%M")  # ✅ waktu otomatis
    }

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
        entry['time'] = datetime.now().strftime("%d %B %Y, %H:%M")  # ✅ update waktu edit
        save_entries(entries)
        return redirect(url_for('index'))

    return render_template('edit.html', entry=entry)

# 🔍 Fitur pencarian tamu
@app.route('/search')
def search():
    q = request.args.get('q', '').lower()
    entries = load_entries()  # Ambil data terbaru dari file

    # Cari nama yang mengandung kata pencarian (tidak case sensitive)
    results = [e for e in entries if q in e['name'].lower()]

    if not results:
        return render_template('index.html', entries=[], message=f'Tamu "{q}" tidak ditemukan')

    return render_template('index.html', entries=results, message=f'Hasil pencarian untuk "{q}"')

# API: tampilkan data dalam format JSON
@app.route('/api/entries', methods=['GET'])
def get_entries():
    return jsonify(entries)

if __name__ == '__main__':
    app.run(debug=True, port=5001)
