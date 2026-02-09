from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from flask_bcrypt import Bcrypt
import uuid

app = Flask(__name__)
app.secret_key = "rahasia_rifqi_apotek_2026"
bcrypt = Bcrypt(app)

# --- KONFIGURASI DATABASE ---
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'db_apotekresep_rifqi'
}

def get_db():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    return conn, cursor

# HELPER: Generate ID Unik dengan Prefix
def generate_rifqi_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"

# ================= 1. AUTHENTICATION =================

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username_rifqi']
        password = request.form['password_rifqi']

        conn, cursor = get_db()
        cursor.execute("SELECT * FROM users_rifqi WHERE username_rifqi=%s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            try:
                # Verifikasi password Bcrypt (kolom indeks 3)
                if bcrypt.check_password_hash(user[3], password):
                    session['id_user_rifqi'] = user[0]
                    session['nama_user_rifqi'] = user[1]
                    session['role_rifqi'] = user[4]
                    
                    dest = {'admin': '/admin', 'apoteker': '/apoteker', 'dokter': '/dokter', 'customer': '/customer'}
                    return redirect(dest.get(user[4], '/'))
                else:
                    flash("Password salah!", "danger")
            except ValueError:
                # Fallback untuk akun lama tanpa hash (seperti Faeyza)
                if user[3] == password:
                    flash("Akun lama terdeteksi. Harap daftar ulang demi keamanan!", "warning")
                else:
                    flash("Login gagal!", "danger")
        else:
            flash("Username tidak ditemukan!", "danger")
    return render_template('login_rifqi.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        id_baru = generate_rifqi_id("USR")
        nama = request.form['nama_user_rifqi']
        username = request.form['username_rifqi']
        pw_polos = request.form['password_rifqi']
        role = request.form['role_rifqi']
        kode_input = request.form.get('kode_verifikasi_rifqi')

        # Proteksi Role Staff
        KODE_RAHASIA = "APOTEK_RIFQI11#"
        if role in ['admin', 'apoteker', 'dokter'] and kode_input != KODE_RAHASIA:
            flash("KODE VERIFIKASI SALAH!", "danger")
            return redirect('/register')

        hashed_pw = bcrypt.generate_password_hash(pw_polos).decode('utf-8')

        conn, cur = get_db()
        try:
            cur.execute(
                "INSERT INTO users_rifqi (id_user_rifqi, nama_user_rifqi, username_rifqi, password_rifqi, role_rifqi) VALUES (%s, %s, %s, %s, %s)",
                (id_baru, nama, username, hashed_pw, role)
            )
            conn.commit()
            flash(f"Berhasil! ID Anda: {id_baru}", "success")
            return redirect('/')
        except Exception as e:
            flash(f"Gagal Simpan: {e}", "danger")
        finally:
            cur.close()
            conn.close()
    return render_template('register_rifqi.html')

# ================= 2. DASHBOARD ROUTES =================

@app.route('/admin')
def admin_dashboard():
    # Proteksi keamanan role
    if 'role_rifqi' not in session or session['role_rifqi'] != 'admin':
        return redirect(url_for('login'))

    # Gunakan fungsi get_db yang sudah kamu buat di bagian atas
    conn, cursor = get_db()

    try:
        # 1. Hitung Total Pengguna
        cursor.execute("SELECT COUNT(*) FROM users_rifqi")
        total_pengguna = cursor.fetchone()[0]

        # 2. Hitung Total Data Obat
        cursor.execute("SELECT COUNT(*) FROM obat_rifqi")
        total_obat = cursor.fetchone()[0]

        # 3. Hitung Aktivitas Hari Ini (Transaksi berdasarkan tanggal hari ini)
        cursor.execute("SELECT COUNT(*) FROM transaksi_rifqi WHERE tgl_transaksi_rifqi = CURDATE()")
        aktivitas_hari_ini = cursor.fetchone()[0]
    except Exception as e:
        print(f"Error saat mengambil data dashboard: {e}")
        total_pengguna = total_obat = aktivitas_hari_ini = 0
    finally:
        cursor.close()
        conn.close()

    # Mengirim data ke template HTML
    return render_template('dashboard_admin_rifqi.html', 
                           total_user=total_pengguna, 
                           total_obat=total_obat, 
                           total_log=aktivitas_hari_ini)

@app.route('/apoteker')
def apoteker():
    if session.get('role_rifqi') != 'apoteker': return redirect('/')
    return render_template('dashboard_apoteker_rifqi.html')

@app.route('/dokter')
def dokter():
    if session.get('role_rifqi') != 'dokter': return redirect('/')
    return render_template('dashboard_dokter_rifqi.html')

@app.route('/customer')
def customer():
    if session.get('role_rifqi') != 'customer': 
        return redirect('/')
    
    conn, cur = get_db()
    cur.execute("SELECT * FROM obat_rifqi")
    data_obat = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('dashboard_customer_rifqi.html', data_obat=data_obat)

# ================= 3. CRUD USERS (ADMIN) =================

# ================= MANAJEMEN USER (ADMIN) =================
@app.route('/admin/users')
def users_manage():
    if session.get('role_rifqi') != 'admin': return redirect('/')
    conn, cur = get_db()
    cur.execute("SELECT id_user_rifqi, nama_user_rifqi, username_rifqi, role_rifqi FROM users_rifqi")
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('users_manage_rifqi.html', data=data)

@app.route('/admin/users/hapus/<string:id_user>')
def hapus_user(id_user):
    if session.get('role_rifqi') == 'admin':
        conn, cur = get_db()
        try:
            # Hapus data terkait di tabel lain dulu (Foreign Key)
            cur.execute("DELETE FROM keranjang_rifqi WHERE id_user_rifqi=%s", (id_user,))
            cur.execute("DELETE FROM rating_app_rifqi WHERE id_user_rifqi=%s", (id_user,))
            cur.execute("DELETE FROM users_rifqi WHERE id_user_rifqi=%s", (id_user,))
            conn.commit()
            flash(f"User {id_user} berhasil dihapus!", "success")
        except Exception as e:
            flash(f"Gagal menghapus: {e}", "danger")
        finally:
            cur.close()
            conn.close()
    return redirect('/admin/users')

# ================= CRUD OBAT (ADMIN & APOTEKER) =================
@app.route('/obat')
def obat():
    if session.get('role_rifqi') not in ['admin', 'apoteker']: return redirect('/')
    conn, cur = get_db()
    cur.execute("SELECT * FROM obat_rifqi")
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('obat_rifqi.html', data=data)

@app.route('/obat/tambah', methods=['POST'])
def tambah_obat():
    id_obt = generate_rifqi_id("OBT")
    conn, cur = get_db()
    cur.execute("INSERT INTO obat_rifqi VALUES (%s, %s, %s, %s, %s)",
                (id_obt, request.form['nama'], request.form['jenis'], request.form['stok'], request.form['harga']))
    conn.commit()
    cur.close()
    conn.close()
    flash("Obat berhasil ditambah!", "success")
    return redirect('/obat')

@app.route('/obat/edit/<string:id_obat>', methods=['POST'])
def edit_obat(id_obat):
    conn, cur = get_db()
    cur.execute("UPDATE obat_rifqi SET nama_obat_rifqi=%s, jenis_obat_rifqi=%s, stok_rifqi=%s, harga_rifqi=%s WHERE id_obat_rifqi=%s",
                (request.form['nama'], request.form['jenis'], request.form['stok'], request.form['harga'], id_obat))
    conn.commit()
    cur.close()
    conn.close()
    flash("Data obat diperbarui!", "success")
    return redirect('/obat')

@app.route('/obat/hapus/<string:id_obat>')
def hapus_obat(id_obat):
    conn, cur = get_db()
    cur.execute("DELETE FROM obat_rifqi WHERE id_obat_rifqi=%s", (id_obat,))
    conn.commit()
    cur.close()
    conn.close()
    flash("Obat berhasil dihapus!", "warning")
    return redirect('/obat')

# ================= MANAJEMEN RESEP (KHUSUS DOKTER) =================
@app.route('/resep')
def resep():
    if session.get('role_rifqi') not in ['dokter', 'admin']: return redirect('/')
    conn, cur = get_db()
    # Menampilkan data resep beserta nama pasien dan dokter
    query = """
        SELECT r.id_resep_rifqi, p.nama_user_rifqi as pasien, d.nama_user_rifqi as dokter, 
               r.tanggal_resep_rifqi, r.keterangan_rifqi 
        FROM resep_rifqi r
        JOIN users_rifqi p ON r.id_pasien_rifqi = p.id_user_rifqi
        JOIN users_rifqi d ON r.id_dokter_rifqi = d.id_user_rifqi
    """
    cur.execute(query)
    data = cur.fetchall()
    
    # Ambil daftar pasien untuk dropdown di form tambah resep
    cur.execute("SELECT id_user_rifqi, nama_user_rifqi FROM users_rifqi WHERE role_rifqi='customer'")
    pasien_list = cur.fetchall()
    
    cur.close()
    conn.close()
    return render_template('resep_rifqi.html', data=data, pasien_list=pasien_list)

@app.route('/resep/tambah', methods=['POST'])
def tambah_resep():
    if session.get('role_rifqi') != 'dokter': return redirect('/')
    
    id_rsp = generate_rifqi_id("RSP")
    id_pasien = request.form['id_pasien_rifqi']
    id_dokter = session.get('id_user_rifqi')
    keterangan = request.form['keterangan_rifqi']
    
    conn, cur = get_db()
    try:
        cur.execute("""
            INSERT INTO resep_rifqi (id_resep_rifqi, id_pasien_rifqi, id_dokter_rifqi, tanggal_resep_rifqi, keterangan_rifqi) 
            VALUES (%s, %s, %s, CURDATE(), %s)
        """, (id_rsp, id_pasien, id_dokter, keterangan))
        conn.commit()
        flash(f"Resep {id_rsp} berhasil dibuat!", "success")
    except Exception as e:
        flash(f"Gagal membuat resep: {e}", "danger")
    finally:
        cur.close()
        conn.close()
    return redirect('/resep')

@app.route('/resep/hapus/<string:id_resep>')
def hapus_resep(id_resep):
    if session.get('role_rifqi') not in ['dokter', 'admin']: return redirect('/')
    conn, cur = get_db()
    cur.execute("DELETE FROM resep_rifqi WHERE id_resep_rifqi=%s", (id_resep,))
    conn.commit()
    cur.close()
    conn.close()
    flash("Resep berhasil dihapus!", "warning")
    return redirect('/resep')

@app.route('/obat_customer')
def obat_customer():
    id_user = session.get('id_user_rifqi')
    if not id_user: 
        return redirect('/')

    keyword = request.args.get('cari', '')
    conn, cursor = get_db()

    # Mengambil kolom secara spesifik agar tidak salah urutan/indeks
    if keyword:
        # Mencari berdasarkan inisial nama ATAU jenis obat
        query = """
            SELECT id_obat_rifqi, nama_obat_rifqi, jenis_obat_rifqi, stok_rifqi, harga_obat_rifqi 
            FROM obat_rifqi 
            WHERE nama_obat_rifqi LIKE %s 
            OR jenis_obat_rifqi LIKE %s
        """
        val = ('%' + keyword + '%', '%' + keyword + '%')
        cursor.execute(query, val)
    else:
        # Menampilkan semua data jika tidak ada pencarian
        cursor.execute("SELECT id_obat_rifqi, nama_obat_rifqi, jenis_obat_rifqi, stok_rifqi, harga_obat_rifqi FROM obat_rifqi")
    
    data_obat = cursor.fetchall()
    
    # --- Statistik ---
    cursor.execute("SELECT SUM(jumlah_rifqi) FROM keranjang_rifqi WHERE id_user_rifqi = %s", (id_user,))
    total_keranjang = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT COUNT(*) FROM transaksi_rifqi WHERE id_user_rifqi = %s", (id_user,))
    total_transaksi = cursor.fetchone()[0] or 0
    
    cursor.close()
    conn.close()
    
    return render_template('dashboard_customer_rifqi.html', 
                           data_obat=data_obat, 
                           total_keranjang=total_keranjang, 
                           total_transaksi=total_transaksi)
# ================= RESEP SAYA (KHUSUS CUSTOMER) =================

@app.route('/customer/resep')
def customer_resep():
    if session.get('role_rifqi') != 'customer': 
        return redirect('/')
    
    id_user = session.get('id_user_rifqi')
    conn, cur = get_db()
    
    # Query untuk mengambil resep khusus untuk user yang sedang login
    query = """
        SELECT r.id_resep_rifqi, d.nama_user_rifqi as dokter, 
               r.tanggal_resep_rifqi, r.keterangan_rifqi 
        FROM resep_rifqi r
        JOIN users_rifqi d ON r.id_dokter_rifqi = d.id_user_rifqi
        WHERE r.id_pasien_rifqi = %s
        ORDER BY r.tanggal_resep_rifqi DESC
    """
    cur.execute(query, (id_user,))
    data_resep = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('resepobat_rifqi.html', data=data_resep)

# ================= FITUR KERANJANG (CUSTOMER) =================

@app.route('/tambah_keranjang', methods=['POST'])
def tambah_keranjang():
    # Ambil ID User dari session
    id_user = session.get('id_user_rifqi') 
    id_obat = request.form.get('id_obat')
    
    if not id_user:
        return "Gagal: Sesi habis, silakan login ulang", 401

    conn, cursor = get_db()
    try:
        # Cek apakah obat ini sudah ada di keranjang user tersebut
        cursor.execute("SELECT id_keranjang_rifqi, jumlah_rifqi FROM keranjang_rifqi WHERE id_user_rifqi = %s AND id_obat_rifqi = %s", (id_user, id_obat))
        item = cursor.fetchone()

        if item:
            # Jika sudah ada, tambah jumlahnya +1
            new_qty = item[1] + 1
            cursor.execute("UPDATE keranjang_rifqi SET jumlah_rifqi = %s WHERE id_keranjang_rifqi = %s", (new_qty, item[0]))
        else:
            # Jika belum ada, masukkan data baru dengan jumlah 1
            cursor.execute("INSERT INTO keranjang_rifqi (id_user_rifqi, id_obat_rifqi, jumlah_rifqi) VALUES (%s, %s, 1)", (id_user, id_obat))
        
        conn.commit() # SANGAT PENTING agar data tersimpan
    except Exception as e:
        print(f"Error Database: {e}")
        return "Gagal menyimpan ke database", 500
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('obat_customer'))


# ================= FITUR CHECKOUT & TRANSAKSI (AKHIR) =================

@app.route('/customer/checkout', methods=['POST'])
def checkout():
    if session.get('role_rifqi') != 'customer': return redirect('/')
    
    id_user = session['id_user_rifqi']
    id_trx = generate_rifqi_id("TRX")
    metode = request.form['metode_pembayaran']
    
    conn, cur = get_db()
    try:
        # 1. Ambil semua item di keranjang
        cur.execute("SELECT id_obat_rifqi, jumlah_rifqi FROM keranjang_rifqi WHERE id_user_rifqi = %s", (id_user,))
        items = cur.fetchall()
        
        if not items:
            flash("Keranjang Anda kosong!", "warning")
            return redirect('/keranjang') # KETERANGAN: Diubah dari /customer/keranjang ke /keranjang agar sesuai route kamu

        # 2. Hitung Total Harga
        cur.execute("""
            SELECT SUM(k.jumlah_rifqi * o.harga_rifqi) 
            FROM keranjang_rifqi k 
            JOIN obat_rifqi o ON k.id_obat_rifqi = o.id_obat_rifqi 
            WHERE k.id_user_rifqi = %s
        """, (id_user,))
        total_harga = cur.fetchone()[0]

        # 3. INSERT ke Transaksi
        # KETERANGAN: Menambahkan kolom id_user_rifqi, id_obat_rifqi, dan jumlah_obat_rifqi agar tabel tidak kosong
        # Untuk checkout massal, id_obat dan jumlah diisi 'Banyak Item' atau logika loop
        cur.execute("""
            INSERT INTO transaksi_rifqi 
            (id_transaksi_rifqi, id_user_rifqi, id_obat_rifqi, jumlah_obat_rifqi, total_harga_rifqi, tanggal_transaksi_rifqi, metode_pembayaran_rifqi, status_pesanan_rifqi) 
            VALUES (%s, %s, 'Checkout Massal', 0, %s, NOW(), %s, 'Diproses')
        """, (id_trx, id_user, total_harga, metode))

        # 4. Potong stok obat
        for item in items:
            cur.execute("UPDATE obat_rifqi SET stok_rifqi = stok_rifqi - %s WHERE id_obat_rifqi = %s", (item[1], item[0]))
        

        
        conn.commit()
        flash(f"Checkout Berhasil! ID: {id_trx}", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Terjadi kesalahan checkout: {e}", "danger")
    finally:
        cur.close()
        conn.close()
    return redirect('/customer')

@app.route('/kosongkan_keranjang')
def kosongkan_keranjang():
    id_user = session.get('id_user_rifqi')
    if not id_user:
        return redirect('/')

    conn, cur = get_db()
    try:
        # Menghapus semua item di keranjang berdasarkan ID User
        cur.execute("DELETE FROM keranjang_rifqi WHERE id_user_rifqi = %s", (id_user,))
        conn.commit()
        flash("Keranjang berhasil dikosongkan!", "info")
    except Exception as e:
        conn.rollback()
        flash(f"Gagal mengosongkan keranjang: {e}", "danger")
    finally:
        cur.close()
        conn.close()
    
    return redirect('/keranjang')

@app.route('/proses_checkout', methods=['POST'])
def proses_beli():
    id_user = session.get('id_user_rifqi')
    id_obat = request.form.get('id_obat')
    jumlah = request.form.get('jumlah')
    alamat = request.form.get('alamat')
    metode = request.form.get('metode_bayar')

    if not id_user: return redirect(url_for('login'))

    id_trx = generate_rifqi_id("TRX")
    conn, cursor = get_db()
    try:
        # PERBAIKAN DI SINI: Ganti harga_rifqi menjadi harga_obat_rifqi
        cursor.execute("SELECT harga_obat_rifqi FROM obat_rifqi WHERE id_obat_rifqi = %s", (id_obat,))
        result = cursor.fetchone()
        
        if result:
            harga_satuan = result[0]
            total_harga = float(harga_satuan) * int(jumlah)

            # Pastikan nama kolom tanggal & harga sesuai (tanggal_transaksi_rifqi)
            query = """
                INSERT INTO transaksi_rifqi 
                (id_transaksi_rifqi, id_user_rifqi, id_obat_rifqi, jumlah_obat_rifqi, total_harga_rifqi, tanggal_transaksi_rifqi, alamat_pengiriman_rifqi, metode_pembayaran_rifqi, status_pesanan_rifqi)
                VALUES (%s, %s, %s, %s, %s, NOW(), %s, %s, 'Diproses')
            """
            cursor.execute(query, (id_trx, id_user, id_obat, jumlah, total_harga, alamat, metode))
            
            # Potong stok
            cursor.execute("UPDATE obat_rifqi SET stok_rifqi = stok_rifqi - %s WHERE id_obat_rifqi = %s", (jumlah, id_obat))
            
            conn.commit()
            return f"<script>alert('Pembelian Berhasil!'); window.location.href='/obat_customer';</script>"
        else:
            return "Obat tidak ditemukan!"

    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
        return f"Terjadi kesalahan: {e}"
    finally:
        cursor.close()
        conn.close()

# ================= FITUR KERANJANG & CHECKOUT (VERSI TERBARU) =================

@app.route('/keranjang')
def keranjang():
    id_user = session.get('id_user_rifqi')
    if not id_user:
        return redirect(url_for('login'))

    conn, cursor = get_db()
    
    # Ambil isi keranjang dengan JOIN ke tabel obat
    query = """
        SELECT k.id_keranjang_rifqi, o.nama_obat_rifqi, o.harga_obat_rifqi, k.jumlah_rifqi, 
               (o.harga_obat_rifqi * k.jumlah_rifqi) AS subtotal, o.id_obat_rifqi
        FROM keranjang_rifqi k
        JOIN obat_rifqi o ON k.id_obat_rifqi = o.id_obat_rifqi
        WHERE k.id_user_rifqi = %s
    """
    cursor.execute(query, (id_user,))
    isi_keranjang = cursor.fetchall()
    
    # Hitung total belanja keseluruhan
    cursor.execute("""
        SELECT SUM(o.harga_obat_rifqi * k.jumlah_rifqi) 
        FROM keranjang_rifqi k 
        JOIN obat_rifqi o ON k.id_obat_rifqi = o.id_obat_rifqi 
        WHERE k.id_user_rifqi = %s
    """, (id_user,))
    total_bayar = cursor.fetchone()[0] or 0

    cursor.close()
    conn.close()
    
    return render_template('keranjang_rifqi.html', items=isi_keranjang, total=total_bayar)

@app.route('/checkout_keranjang', methods=['POST'])
def checkout_keranjang():
    id_user = session.get('id_user_rifqi')
    if not id_user: return redirect('/')

    conn, cur = get_db()
    try:
        # 1. Ambil data keranjang
        cur.execute("""
            SELECT k.id_obat_rifqi, k.jumlah_rifqi, o.harga_obat_rifqi 
            FROM keranjang_rifqi k
            JOIN obat_rifqi o ON k.id_obat_rifqi = o.id_obat_rifqi
            WHERE k.id_user_rifqi = %s
        """, (id_user,))
        items = cur.fetchall()

        if not items:
            flash("Keranjang kosong!", "warning")
            return redirect('/keranjang')

        # 2. Proses pemindahan data ke tabel transaksi
        for item in items:
            id_obat = item[0]
            qty = item[1]
            harga = item[2]
            total = qty * harga
            id_transaksi = generate_rifqi_id("TRX") # Menggunakan helper ID unik kamu

            # Simpan ke tabel transaksi_rifqi
            cur.execute("""
                INSERT INTO transaksi_rifqi 
                (id_transaksi_rifqi, id_user_rifqi, id_obat_rifqi, jumlah_obat_rifqi, total_harga_rifqi, tanggal_transaksi_rifqi, status_pesanan_rifqi)
                VALUES (%s, %s, %s, %s, %s, NOW(), 'Diproses')
            """, (id_transaksi, id_user, id_obat, qty, total))

            # 3. Potong Stok Obat secara otomatis
            cur.execute("UPDATE obat_rifqi SET stok_rifqi = stok_rifqi - %s WHERE id_obat_rifqi = %s", (qty, id_obat))

        
        conn.commit()
        # Redirect ke halaman sukses (Halaman baru yang kita buat)
        return redirect(url_for('checkout_success'))

    except Exception as e:
        conn.rollback()
        print(f"Error Detail: {e}")
        flash(f"Gagal Checkout: {e}", "danger")
        return redirect('/keranjang')
    finally:
        cur.close()
        conn.close()

# ROUTE BARU: Halaman tampilan sukses setelah checkout
@app.route('/checkout_success')
def checkout_success():
    if 'id_user_rifqi' not in session:
        return redirect('/')
    return render_template('checkout_sukses_rifqi.html')

@app.route('/riwayat_transaksi')
def riwayat_transaksi():
    id_user = session.get('id_user_rifqi')
    if not id_user: return redirect('/')

    conn, cur = get_db()
    # PERBAIKAN: Nama kolom disesuaikan (tanggal_transaksi_rifqi)
    query = """
        SELECT t.tanggal_transaksi_rifqi, o.nama_obat_rifqi, t.jumlah_obat_rifqi, 
               t.total_harga_rifqi, t.status_pesanan_rifqi 
        FROM transaksi_rifqi t
        JOIN obat_rifqi o ON t.id_obat_rifqi = o.id_obat_rifqi
        WHERE t.id_user_rifqi = %s
        ORDER BY t.tanggal_transaksi_rifqi DESC
    """
    cur.execute(query, (id_user,))
    riwayat = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('riwayat_transaksi_rifqi.html', riwayat=riwayat)
# ================= 7. FITUR RATING (CUSTOMER) =================

@app.route('/rating', methods=['GET', 'POST'])
def rating():
    # Pastikan hanya customer yang bisa memberi rating
    if session.get('role_rifqi') != 'customer': 
        return redirect('/')
    
    conn, cur = get_db()
    
    if request.method == 'POST':
        id_rate = generate_rifqi_id("RTG")
        id_user = session['id_user_rifqi']
        skor = request.form['skor_rifqi'] # Nilai 1-5
        ulasan = request.form['ulasan_rifqi']
        
        try:
            cur.execute("""
                INSERT INTO rating_app_rifqi (id_rating_rifqi, id_user_rifqi, skor_rifqi, ulasan_rifqi, tgl_rating_rifqi) 
                VALUES (%s, %s, %s, %s, CURDATE())
            """, (id_rate, id_user, skor, ulasan))
            conn.commit()
            flash("Terima kasih atas rating Anda!", "success")
            return redirect('/customer')
        except Exception as e:
            flash(f"Gagal mengirim rating: {e}", "danger")
    
    # Jika GET, tampilkan riwayat rating atau form
    cur.execute("SELECT * FROM rating_app_rifqi WHERE id_user_rifqi=%s", (session['id_user_rifqi'],))
    my_rating = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('rating_rifqi.html', my_rating=my_rating)

# Route untuk Admin melihat semua rating
@app.route('/admin/rating')
def view_all_rating():
    if session.get('role_rifqi') != 'admin': return redirect('/')
    
    conn, cur = get_db()
    cur.execute("""
        SELECT r.skor_rifqi, r.ulasan_rifqi, u.nama_user_rifqi, r.tgl_rating_rifqi 
        FROM rating_app_rifqi r 
        JOIN users_rifqi u ON r.id_user_rifqi = u.id_user_rifqi
    """)
    all_ratings = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('admin_rating_rifqi.html', ratings=all_ratings)

@app.route('/profil')
def profil():
    if 'id_user_rifqi' not in session:
        return redirect('/')
    
    conn, cur = get_db()
    # Mengambil data lengkap user berdasarkan session ID
    cur.execute("SELECT id_user_rifqi, nama_user_rifqi, username_rifqi, role_rifqi FROM users_rifqi WHERE id_user_rifqi = %s", (session['id_user_rifqi'],))
    user_data = cur.fetchone()
    cur.close()
    conn.close()
    
    return render_template('profil_rifqi.html', user_data=user_data)

# ================= 6. LOGOUT =================

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)