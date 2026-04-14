import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# MySQL Database Configuration (XAMPP)
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'spk_kos',
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci',
    'autocommit': True
}

# Flask Config
SECRET_KEY = 'spk-kos-mahasiswa-2025'
DEBUG = True

# Koordinat Pusat Peta (Yogyakarta)
MAP_CENTER_LAT = -7.7956
MAP_CENTER_LNG = 110.3695
MAP_ZOOM = 11

# Bobot Default Kriteria SAW
DEFAULT_WEIGHTS = {
    'harga_sewa': 0.30,      # Cost (30%)
    'jarak_kampus': 0.30,     # Cost (30%)
    'fasilitas': 0.25,        # Benefit (25%)
    'keamanan': 0.15          # Benefit (15%)
}

# Kriteria Types
CRITERIA_TYPES = {
    'harga_sewa': 'cost',
    'jarak_kampus': 'cost',
    'fasilitas': 'benefit',
    'keamanan': 'benefit'
}

# Klasifikasi Kesesuaian (Colouring)
CLASSIFICATION = {
    'sangat_sesuai': {'min': 0.80, 'max': 1.00, 'color': '#006400', 'label': 'Sangat Sesuai'},
    'sesuai':        {'min': 0.60, 'max': 0.79, 'color': '#90EE90', 'label': 'Sesuai'},
    'cukup':         {'min': 0.40, 'max': 0.59, 'color': '#FFD700', 'label': 'Cukup Sesuai'},
    'kurang':        {'min': 0.20, 'max': 0.39, 'color': '#FFA500', 'label': 'Kurang Sesuai'},
    'tidak_sesuai':  {'min': 0.00, 'max': 0.19, 'color': '#FF0000', 'label': 'Tidak Sesuai'}
}
