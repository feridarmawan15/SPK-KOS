"""
KOS CRUD Model - MySQL Database operations for kos data.
"""
import sys
import os
from decimal import Decimal

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.database import get_db, get_cursor


def _row_to_dict(row):
    """Convert Decimal values to float for JSON serialization."""
    if row is None:
        return None
    result = {}
    for key, value in row.items():
        if isinstance(value, Decimal):
            result[key] = float(value)
        else:
            result[key] = value
    # Format jarak_kampus securely if it exists from haversine
    if 'jarak_kampus' in result:
        result['jarak_kampus'] = round(result['jarak_kampus'], 2)
    return result


def get_all_kos():
    """Get all kos data (No dynamic distance)."""
    conn = get_db()
    cursor = get_cursor(conn)
    cursor.execute("SELECT * FROM kos ORDER BY nama")
    rows = cursor.fetchall()
    result = [_row_to_dict(row) for row in rows]
    cursor.close()
    conn.close()
    return result


def get_kos_nearby_haversine(lat, lng, radius_km=10):
    """
    Get kos data within a specific radius from a lat/lng point using the Haversine formula.
    Haversine formula in SQL calculates the great-circle distance between two points on a sphere.
    Earth's radius is approximately 6371 km.
    """
    conn = get_db()
    cursor = get_cursor(conn)
    
    query = """
    SELECT *, 
        (6371 * acos(
            cos(radians(%s)) * cos(radians(latitude)) * 
            cos(radians(longitude) - radians(%s)) + 
            sin(radians(%s)) * sin(radians(latitude))
        )) AS jarak_kampus
    FROM kos
    HAVING jarak_kampus < %s
    ORDER BY jarak_kampus ASC
    """
    
    cursor.execute(query, (lat, lng, lat, radius_km))
    rows = cursor.fetchall()
    result = [_row_to_dict(row) for row in rows]
    cursor.close()
    conn.close()
    return result


def get_kos_by_id(kos_id):
    """Get single kos by ID."""
    conn = get_db()
    cursor = get_cursor(conn)
    cursor.execute("SELECT * FROM kos WHERE id = %s", (kos_id,))
    row = cursor.fetchone()
    result = _row_to_dict(row)
    cursor.close()
    conn.close()
    return result


def create_kos(data):
    """Create new kos record."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO kos (nama, alamat, kelurahan, kecamatan, kota,
                         latitude, longitude, harga_sewa,
                         fasilitas_score, keamanan_score, wifi, ac, parkir)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ''', (
        data['nama'], data.get('alamat', ''), data.get('kelurahan', ''),
        data.get('kecamatan', ''), data.get('kota', ''),
        data['latitude'], data['longitude'],
        data['harga_sewa'], data['fasilitas_score'],
        data['keamanan_score'], data.get('wifi', 0), data.get('ac', 0),
        data.get('parkir', 0)
    ))
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_kos(kos_id, data):
    """Update kos record."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE kos SET nama=%s, alamat=%s, kelurahan=%s, kecamatan=%s, kota=%s,
                       latitude=%s, longitude=%s, harga_sewa=%s,
                       fasilitas_score=%s, keamanan_score=%s,
                       wifi=%s, ac=%s, parkir=%s
        WHERE id=%s
    ''', (
        data['nama'], data.get('alamat', ''), data.get('kelurahan', ''),
        data.get('kecamatan', ''), data.get('kota', ''),
        data['latitude'], data['longitude'],
        data['harga_sewa'], data['fasilitas_score'],
        data['keamanan_score'], data.get('wifi', 0), data.get('ac', 0),
        data.get('parkir', 0), kos_id
    ))
    conn.commit()
    affected = cursor.rowcount
    cursor.close()
    conn.close()
    return affected > 0


def delete_kos(kos_id):
    """Delete kos record."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM kos WHERE id = %s", (kos_id,))
    conn.commit()
    affected = cursor.rowcount
    cursor.close()
    conn.close()
    return affected > 0
