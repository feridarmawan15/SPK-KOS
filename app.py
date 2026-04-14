"""
SPK Pemilihan Lokasi Kos Mahasiswa Berbasis Web GIS + SAW
Flask Main Application
"""
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json

from config import (
    SECRET_KEY, DEBUG, MAP_CENTER_LAT, MAP_CENTER_LNG,
    MAP_ZOOM, DEFAULT_WEIGHTS, CRITERIA_TYPES, CLASSIFICATION
)
from models.database import init_db, seed_db, KAMPUS_DATA
from models.kos_model import (
    get_all_kos, get_kos_by_id, create_kos, update_kos, delete_kos,
    get_kos_nearby_haversine
)
from models.saw_model import calculate_saw, validate_weights
from ml.classifier import classify_batch, predict_class, train_model

app = Flask(__name__)
app.secret_key = SECRET_KEY
CORS(app)

# Initialize database on startup
init_db()
seed_db()


# ============ PAGE ROUTES ============

@app.route('/')
def index():
    """Dashboard utama dengan peta interaktif."""
    return render_template('index.html',
                           map_center_lat=MAP_CENTER_LAT,
                           map_center_lng=MAP_CENTER_LNG,
                           map_zoom=MAP_ZOOM)


@app.route('/input')
def input_page():
    """Halaman input preferensi bobot (Interaction)."""
    return render_template('input.html', default_weights=DEFAULT_WEIGHTS)


@app.route('/result')
def result_page():
    """Halaman hasil ranking SAW (Calculation)."""
    return render_template('result.html')


@app.route('/admin')
def admin_page():
    """Halaman admin CRUD data kos."""
    return render_template('admin.html')


# ============ API ROUTES ============

@app.route('/api/kampus', methods=['GET'])
def api_get_kampus():
    """Get daftar 100 kampus untuk search."""
    q = request.args.get('q', '').lower()
    kampus_list = []
    for (nama, kode, kota, lat, lng) in KAMPUS_DATA:
        if q and q not in nama.lower() and q not in kode.lower() and q not in kota.lower():
            continue
        kampus_list.append({
            'nama': nama, 'kode': kode, 'kota': kota,
            'lat': lat, 'lng': lng
        })
    return jsonify({'status': 'success', 'data': kampus_list, 'total': len(kampus_list)})


@app.route('/api/kos', methods=['GET'])
def api_get_all_kos():
    """Get data kos, optional using Haversine distance from lat/lng."""
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    
    if lat is not None and lng is not None:
        # Default radius to 10km
        kos_list = get_kos_nearby_haversine(lat, lng, radius_km=10)
    else:
        kos_list = get_all_kos()

    # Add ML classification and ensure distance exists
    for kos in kos_list:
        jarak = kos.get('jarak_kampus', 0)
        ml_result = predict_class(
            kos['harga_sewa'], jarak,
            kos['fasilitas_score'], kos['keamanan_score']
        )
        kos['ml_class'] = ml_result

    return jsonify({'status': 'success', 'data': kos_list, 'total': len(kos_list)})


@app.route('/api/kos/<int:kos_id>', methods=['GET'])
def api_get_kos(kos_id):
    """Get detail kos by ID."""
    kos = get_kos_by_id(kos_id)
    if kos:
        return jsonify({'status': 'success', 'data': kos})
    return jsonify({'status': 'error', 'message': 'Kos tidak ditemukan'}), 404


@app.route('/api/kos', methods=['POST'])
def api_create_kos():
    """Tambah data kos baru (Admin)."""
    data = request.get_json()
    required = ['nama', 'latitude', 'longitude', 'harga_sewa', 'jarak_kampus',
                'fasilitas_score', 'keamanan_score']
    for field in required:
        if field not in data:
            return jsonify({'status': 'error', 'message': f'Field {field} wajib diisi'}), 400

    new_id = create_kos(data)
    return jsonify({'status': 'success', 'message': 'Kos berhasil ditambahkan', 'id': new_id}), 201


@app.route('/api/kos/<int:kos_id>', methods=['PUT'])
def api_update_kos(kos_id):
    """Update data kos (Admin)."""
    data = request.get_json()
    success = update_kos(kos_id, data)
    if success:
        return jsonify({'status': 'success', 'message': 'Kos berhasil diperbarui'})
    return jsonify({'status': 'error', 'message': 'Gagal memperbarui kos'}), 400


@app.route('/api/kos/<int:kos_id>', methods=['DELETE'])
def api_delete_kos(kos_id):
    """Hapus data kos (Admin)."""
    success = delete_kos(kos_id)
    if success:
        return jsonify({'status': 'success', 'message': 'Kos berhasil dihapus'})
    return jsonify({'status': 'error', 'message': 'Gagal menghapus kos'}), 400


@app.route('/api/saw/calculate', methods=['POST'])
def api_calculate_saw():
    """
    Hitung SAW berdasarkan bobot dari pengguna dan haversine distance.
    """
    data = request.get_json()

    # Get weights from user input
    weights = {
        'harga_sewa': float(data.get('harga_sewa', DEFAULT_WEIGHTS['harga_sewa'])),
        'jarak_kampus': float(data.get('jarak_kampus', DEFAULT_WEIGHTS['jarak_kampus'])),
        'fasilitas': float(data.get('fasilitas', DEFAULT_WEIGHTS['fasilitas'])),
        'keamanan': float(data.get('keamanan', DEFAULT_WEIGHTS['keamanan']))
    }

    lat = data.get('lat')
    lng = data.get('lng')

    # Validate weights sum to 1.0
    valid, msg = validate_weights(weights)
    if not valid:
        return jsonify({'status': 'error', 'message': msg}), 400

    if lat is None or lng is None:
        return jsonify({'status': 'error', 'message': 'Kampus belum dipilih. Pilih kampus di dashboard.'}), 400

    # Get kos data for SAW dynamically
    full_data = get_kos_nearby_haversine(float(lat), float(lng), radius_km=10)
    
    saw_data = []
    for kos in full_data:
        saw_data.append({
            'id': kos['id'], 'nama': kos['nama'],
            'harga_sewa': kos['harga_sewa'],
            'jarak_kampus': float(kos['jarak_kampus']),
            'fasilitas': kos['fasilitas_score'],
            'keamanan': kos['keamanan_score']
        })

    if not saw_data:
        return jsonify({'status': 'error', 'message': 'Tidak ada data kos untuk kampus ini'}), 400

    # Calculate SAW
    result = calculate_saw(saw_data, weights, CRITERIA_TYPES)

    # Merge full data with ranking
    kos_lookup = {k['id']: k for k in full_data}
    for r in result['ranking']:
        kos_detail = kos_lookup.get(r['id'], {})
        r['detail'] = {
            'alamat': kos_detail.get('alamat', ''),
            'kelurahan': kos_detail.get('kelurahan', ''),
            'kecamatan': kos_detail.get('kecamatan', ''),
            'kota': kos_detail.get('kota', ''),
            'latitude': kos_detail.get('latitude', 0),
            'longitude': kos_detail.get('longitude', 0),
            'harga_sewa': kos_detail.get('harga_sewa', 0),
            'jarak_kampus': kos_detail.get('jarak_kampus', 0),
            'fasilitas_score': kos_detail.get('fasilitas_score', 0),
            'keamanan_score': kos_detail.get('keamanan_score', 0),
            'wifi': kos_detail.get('wifi', 0),
            'ac': kos_detail.get('ac', 0),
            'parkir': kos_detail.get('parkir', 0),
        }

    return jsonify({'status': 'success', 'result': result})


@app.route('/api/ml/classify', methods=['POST'])
def api_ml_classify():
    """Klasifikasi ML untuk semua kos."""
    kos_list = get_all_kos()
    results = classify_batch(kos_list)
    return jsonify({'status': 'success', 'data': results})


@app.route('/api/ml/retrain', methods=['POST'])
def api_ml_retrain():
    """Re-train ML model."""
    success = train_model()
    if success:
        return jsonify({'status': 'success', 'message': 'Model ML berhasil di-train ulang'})
    return jsonify({'status': 'error', 'message': 'Gagal train model ML'}), 500


@app.route('/api/geojson/wilayah')
def api_geojson():
    """Get GeoJSON data for wilayah polygons."""
    geojson_path = os.path.join(app.root_path, 'data', 'geojson', 'wilayah.geojson')
    if os.path.exists(geojson_path):
        with open(geojson_path, 'r') as f:
            data = json.load(f)
        return jsonify(data)
    return jsonify({'type': 'FeatureCollection', 'features': []})


@app.route('/api/config')
def api_config():
    """Get application configuration."""
    return jsonify({
        'map_center': {'lat': MAP_CENTER_LAT, 'lng': MAP_CENTER_LNG},
        'map_zoom': MAP_ZOOM,
        'default_weights': DEFAULT_WEIGHTS,
        'criteria_types': CRITERIA_TYPES,
        'classification': CLASSIFICATION
    })


if __name__ == '__main__':
    app.run(debug=DEBUG, host='0.0.0.0', port=5000)
