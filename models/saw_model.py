"""
SAW (Simple Additive Weighting) Calculation Model
Implements the 4 mathematical operators: Addition, Subtraction, Multiplication, Division
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import CRITERIA_TYPES, CLASSIFICATION


def normalize_matrix(data, criteria_types):
    """
    Normalisasi matriks keputusan menggunakan Division (÷).

    Benefit: rij = xij / max(xij)
    Cost:    rij = min(xij) / xij
    """
    if not data:
        return []

    criteria_keys = list(criteria_types.keys())
    normalized = []

    # Find min and max for each criterion
    min_vals = {}
    max_vals = {}
    for key in criteria_keys:
        values = [d[key] for d in data]
        min_vals[key] = min(values)
        max_vals[key] = max(values)

    for item in data:
        norm_item = {'id': item['id'], 'nama': item['nama']}
        for key in criteria_keys:
            if criteria_types[key] == 'benefit':
                # Benefit: rij = xij / max(xij) — Division (÷)
                if max_vals[key] != 0:
                    norm_item[key] = item[key] / max_vals[key]
                else:
                    norm_item[key] = 0
            else:
                # Cost: rij = min(xij) / xij — Division (÷)
                # Uses Subtraction (-) concept: smaller is better
                if item[key] != 0:
                    norm_item[key] = min_vals[key] / item[key]
                else:
                    norm_item[key] = 0
        normalized.append(norm_item)

    return normalized, min_vals, max_vals


def calculate_saw(data, weights, criteria_types=None):
    """
    Hitung SAW (Simple Additive Weighting).

    Steps:
    1. Division (÷): Normalisasi matriks keputusan
    2. Multiplication (×): Perkalian bobot × nilai ternormalisasi
    3. Addition (+): Penjumlahan semua hasil perkalian → Vi
    4. Sort ranking berdasarkan Vi tertinggi

    Parameters:
        data: list of dict, each containing criteria values
        weights: dict of criteria weights (must sum to 1.0)
        criteria_types: dict of criteria types ('cost' or 'benefit')

    Returns:
        dict with ranking results, normalized matrix, and calculation details
    """
    if criteria_types is None:
        criteria_types = CRITERIA_TYPES

    criteria_keys = list(criteria_types.keys())

    # Step 1: NORMALIZATION using Division (÷)
    normalized, min_vals, max_vals = normalize_matrix(data, criteria_types)

    # Step 2 & 3: MULTIPLICATION (×) and ADDITION (+)
    results = []
    for norm_item in normalized:
        calculation_detail = {}
        vi = 0  # Nilai preferensi

        for key in criteria_keys:
            # Multiplication (×): Wj × rij
            weighted_value = weights[key] * norm_item[key]
            calculation_detail[key] = {
                'normalized': round(norm_item[key], 4),
                'weight': weights[key],
                'weighted': round(weighted_value, 4)
            }
            # Addition (+): Vi = Σ (Wj × rij)
            vi += weighted_value

        vi = round(vi, 4)

        # Classify based on SAW score
        classification = classify_score(vi)

        results.append({
            'id': norm_item['id'],
            'nama': norm_item['nama'],
            'vi': vi,
            'calculation': calculation_detail,
            'classification': classification
        })

    # Sort by Vi descending (ranking)
    results.sort(key=lambda x: x['vi'], reverse=True)

    # Add rank number
    for i, r in enumerate(results):
        r['rank'] = i + 1

    return {
        'ranking': results,
        'weights_used': weights,
        'criteria_types': criteria_types,
        'min_values': min_vals,
        'max_values': max_vals,
        'total_alternatives': len(data)
    }


def classify_score(score):
    """
    Klasifikasi skor SAW ke dalam 5 tingkatan dengan colouring.
    """
    for key, cls in CLASSIFICATION.items():
        if cls['min'] <= score <= cls['max']:
            return {
                'class': key,
                'label': cls['label'],
                'color': cls['color'],
                'score': score
            }

    # Default fallback
    return {
        'class': 'tidak_sesuai',
        'label': 'Tidak Sesuai',
        'color': '#FF0000',
        'score': score
    }


def validate_weights(weights):
    """Validate that weights sum to 1.0 (100%)."""
    total = sum(weights.values())
    if abs(total - 1.0) > 0.01:
        return False, f"Total bobot harus 100% (sekarang: {total*100:.1f}%)"
    return True, "OK"
