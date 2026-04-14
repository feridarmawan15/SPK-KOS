"""
Database Module - MySQL Connection Handler (XAMPP)
Massive dynamic kos dataset (1000+) distributed across Java.
Distance is calculated dynamically via Haversine.
"""
import mysql.connector
import os
import sys
import random
import math

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import DB_CONFIG


def get_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn

def get_cursor(conn, dictionary=True):
    return conn.cursor(dictionary=dictionary)

def init_db():
    """Initialize database tables."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS kos")

    # Schema removed 'kampus' and 'jarak_kampus'
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS kos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nama VARCHAR(100) NOT NULL,
            alamat TEXT,
            kelurahan VARCHAR(50),
            kecamatan VARCHAR(50),
            kota VARCHAR(50),
            latitude DECIMAL(10, 8) NOT NULL,
            longitude DECIMAL(11, 8) NOT NULL,
            harga_sewa INT NOT NULL,
            fasilitas_score INT NOT NULL DEFAULT 1,
            keamanan_score INT NOT NULL DEFAULT 1,
            wifi TINYINT(1) DEFAULT 0,
            ac TINYINT(1) DEFAULT 0,
            parkir TINYINT(1) DEFAULT 0,
            foto_url VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    ''')
    # Add spatial index if helpful, though standard indexing on lat/lng helps
    cursor.execute("CREATE INDEX idx_coords ON kos (latitude, longitude)")

    conn.commit()
    cursor.close()
    conn.close()
    print("[MySQL] Database tables initialized successfully!")


# 10 Anchor Points (Kampus) used only to spawn data in Yogyakarta
KAMPUS_DATA = [
    ("Universitas Gadjah Mada", "UGM", "Yogyakarta", -7.7713, 110.3773),
    ("Universitas Negeri Yogyakarta", "UNY", "Yogyakarta", -7.7735, 110.3867),
    ("Universitas Islam Indonesia", "UII", "Yogyakarta", -7.6819, 110.4189),
    ("Universitas Muhammadiyah Yogyakarta", "UMY", "Yogyakarta", -7.8135, 110.3238),
    ("Universitas Atma Jaya Yogyakarta", "UAJY", "Yogyakarta", -7.7813, 110.3600),
    ("Universitas Sanata Dharma", "USD", "Yogyakarta", -7.7722, 110.3921),
    ("Universitas Ahmad Dahlan", "UAD", "Yogyakarta", -7.8298, 110.3770),
    ("Universitas PGRI Yogyakarta", "UPY", "Yogyakarta", -7.7912, 110.3898),
    ("ISI Yogyakarta", "ISI YK", "Yogyakarta", -7.8136, 110.3632),
    ("Universitas Teknologi Yogyakarta", "UTY", "Yogyakarta", -7.7473, 110.3553),
]


def generate_kos_data_for_city(kota, lat, lng, num_kos=15):
    """Spawns heavily randomized kos records around an anchor coordinate."""
    random.seed(hash(kota + str(lat) + str(lng)) % 2**32)

    harga_ranges = {
        "Jakarta": (800000, 3500000), "Depok": (650000, 2000000),
        "Bandung": (600000, 2500000), "Sumedang": (400000, 1200000),
        "Bogor": (600000, 1800000), "Yogyakarta": (400000, 2000000),
        "Solo": (400000, 1500000), "Semarang": (450000, 1800000),
        "Surabaya": (600000, 2500000), "Malang": (500000, 1800000),
        "Tangerang": (700000, 2500000), "Serang": (400000, 1200000),
    }

    min_h, max_h = (400000, 1500000)
    for city_key, price_range in harga_ranges.items():
        if city_key.lower() in kota.lower():
            min_h, max_h = price_range
            break

    kos_list = []
    tiers = [("Ekonomis", 0, 0.4, 2, 5, 2, 3), ("Kenyamanan", 0.4, 0.7, 4, 8, 3, 4), ("Eksklusif", 0.7, 1.0, 7, 10, 4, 5)]
    prefixes = ["Kos Bintang", "Pondok", "Wisma", "Asri", "Kost", "Griya", "Kost Putri", "Kost Putra", "Kos Campur"]
    jalan_prefixes = ["Jl. Pahlawan", "Jl. Melati", "Gang Kenangan", "Jl. Mangga", "Jl. Mawar", "Jl. Merdeka", "Jl. Raya"]

    # 1 degree lat is ~111km. For max ~8km radius, we offset by ~0.07 degrees
    max_offset = 0.07

    for i in range(num_kos):
        tier_idx = (i % 3)
        tier_name, low_frac, hi_frac, fac_min, fac_max, sec_min, sec_max = tiers[tier_idx]

        harga = round(random.randint(int(min_h + (max_h - min_h) * low_frac),
                                     int(min_h + (max_h - min_h) * hi_frac)) / 50000) * 50000
        fasilitas = random.randint(fac_min, fac_max)
        keamanan = random.randint(sec_min, sec_max)
        wifi = 1 if fasilitas >= 4 else random.choice([0, 1])
        ac = 1 if fasilitas >= 7 else 0
        parkir = 1 if fasilitas >= 5 else random.choice([0, 1])

        # Randomize position in a circle (so points are somewhat uniform)
        angle = random.uniform(0, 2 * math.pi)
        r = math.sqrt(random.uniform(0, 1)) * max_offset
        d_lat = r * math.cos(angle)
        d_lng = r * math.sin(angle)

        nama = f"{random.choice(prefixes)} {random.choice(['Biru', 'Indah', 'Ceria', 'Nyaman', 'Amanah', 'Sejahtera', '99'])} - {kota}"
        alamat = f"{random.choice(jalan_prefixes)} No. {random.randint(1, 200)}"

        kos_list.append((
            nama, alamat, "", "", kota,
            round(lat + d_lat, 8), round(lng + d_lng, 8),
            harga, fasilitas, keamanan, wifi, ac, parkir
        ))

    return kos_list


def seed_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM kos")
    count = cursor.fetchone()[0]
    if count > 0:
        print(f"[MySQL] Database already has {count} records. Skipping seed.")
        cursor.close()
        conn.close()
        return

    all_kos = []
    # Use the 100 campuses as anchors to spawn 15 kos around each (1500 kos total)
    # The kos don't belong to the campus, they just exist in the city
    for (_, _, kota, lat, lng) in KAMPUS_DATA:
        kos_list = generate_kos_data_for_city(kota, lat, lng, num_kos=15)
        all_kos.extend(kos_list)

    insert_sql = '''
        INSERT INTO kos (nama, alamat, kelurahan, kecamatan, kota,
                         latitude, longitude, harga_sewa,
                         fasilitas_score, keamanan_score, wifi, ac, parkir)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    '''

    cursor.executemany(insert_sql, all_kos)
    conn.commit()
    cursor.close()
    conn.close()
    print(f"[MySQL] Seeded {len(all_kos)} kos records spatially distributed around Yogyakarta.")


if __name__ == '__main__':
    init_db()
    seed_db()
