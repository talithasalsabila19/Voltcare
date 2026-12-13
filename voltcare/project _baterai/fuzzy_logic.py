import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


# Variabel antecedent dan consequent.
temperature = ctrl.Antecedent(np.arange(20, 50.1, 0.1), "temperature")
battery_age = ctrl.Antecedent(np.arange(0, 5.01, 0.01), "battery_age")
usage_intensity = ctrl.Antecedent(np.arange(0, 100.1, 0.1), "usage_intensity")
charging_cycles = ctrl.Antecedent(np.arange(0, 1500.1, 1), "charging_cycles")
degradation = ctrl.Consequent(np.arange(0, 100.1, 0.1), "degradation")


# Spesifikasi fungsi keanggotaan triangular (trimf) untuk dokumentasi & visualisasi.
MEMBERSHIP_SPECS = {
    "temperature": {
        "label": "Suhu Baterai",
        "unit": "°C",
        "range": [20, 50],
        "terms": {
            "dingin": [20, 20, 27],
            "normal": [25, 31, 37],
            "panas": [35, 50, 50],
        },
    },
    "battery_age": {
        "label": "Usia Baterai",
        "unit": "tahun",
        "range": [0, 5],
        "terms": {
            "baru": [0, 0, 1.5],
            "sedang": [1, 2.25, 3.5],
            "lama": [3, 5, 5],
        },
    },
    "usage_intensity": {
        "label": "Intensitas Penggunaan",
        "unit": "%",
        "range": [0, 100],
        "terms": {
            "rendah": [0, 0, 40],
            "sedang": [30, 52.5, 75],
            "tinggi": [65, 100, 100],
        },
    },
    "charging_cycles": {
        "label": "Siklus Pengisian",
        "unit": "siklus",
        "range": [0, 1500],
        "terms": {
            "sedikit": [0, 0, 500],
            "sedang": [400, 700, 1000],
            "banyak": [900, 1500, 1500],
        },
    },
    "degradation": {
        "label": "Penurunan Kinerja",
        "unit": "%",
        "range": [0, 100],
        "terms": {
            "rendah": [0, 0, 40],
            "sedang": [30, 50, 70],
            "tinggi": [60, 100, 100],
        },
    },
}


# Fungsi keanggotaan suhu baterai.
for term_name, params in MEMBERSHIP_SPECS["temperature"]["terms"].items():
    temperature[term_name] = fuzz.trimf(temperature.universe, params)

# Fungsi keanggotaan usia baterai.
for term_name, params in MEMBERSHIP_SPECS["battery_age"]["terms"].items():
    battery_age[term_name] = fuzz.trimf(battery_age.universe, params)

# Fungsi keanggotaan intensitas penggunaan.
for term_name, params in MEMBERSHIP_SPECS["usage_intensity"]["terms"].items():
    usage_intensity[term_name] = fuzz.trimf(usage_intensity.universe, params)

# Fungsi keanggotaan jumlah siklus pengisian.
for term_name, params in MEMBERSHIP_SPECS["charging_cycles"]["terms"].items():
    charging_cycles[term_name] = fuzz.trimf(charging_cycles.universe, params)

# Fungsi keanggotaan output penurunan kinerja.
for term_name, params in MEMBERSHIP_SPECS["degradation"]["terms"].items():
    degradation[term_name] = fuzz.trimf(degradation.universe, params)
degradation.defuzzify_method = "centroid"


# Rule base Mamdani: (id, suhu, usia, penggunaan, siklus, output)
RULE_SPECS = [
    (1, "dingin", "baru", "rendah", "sedikit", "rendah"),
    (2, "normal", "baru", "rendah", "sedikit", "rendah"),
    (3, "normal", "baru", "sedang", "sedikit", "rendah"),
    (4, "dingin", "sedang", "rendah", "sedang", "sedang"),
    (5, "normal", "sedang", "sedang", "sedang", "sedang"),
    (6, "normal", "sedang", "tinggi", "sedang", "sedang"),
    (7, "normal", "lama", "rendah", "sedang", "sedang"),
    (8, "normal", "lama", "sedang", "sedang", "sedang"),
    (9, "dingin", "sedang", "tinggi", "sedikit", "sedang"),
    (10, "panas", "baru", "tinggi", "sedang", "sedang"),
    (11, "panas", "sedang", "sedang", "sedang", "sedang"),
    (12, "panas", "sedang", "tinggi", "sedang", "tinggi"),
    (13, "panas", "lama", "tinggi", "banyak", "tinggi"),
    (14, "normal", "lama", "tinggi", "banyak", "tinggi"),
    (15, "panas", "lama", "sedang", "banyak", "tinggi"),
    (16, "panas", "sedang", "sedang", "banyak", "tinggi"),
    (17, "panas", "baru", "tinggi", "banyak", "tinggi"),
    (18, "panas", "lama", "rendah", "banyak", "tinggi"),
    (19, "normal", "lama", "rendah", "banyak", "sedang"),
    (20, "normal", "baru", "rendah", "sedang", "rendah"),
]


# Rule base Mamdani: minimal AND menggunakan operator minimum.
RULES = [
    ctrl.Rule(
        temperature[t] & battery_age[a] & usage_intensity[u] & charging_cycles[c],
        degradation[out],
    )
    for _, t, a, u, c, out in RULE_SPECS
]


DEGRADATION_CONTROL = ctrl.ControlSystem(RULES)


def validate_input(temperature_value, battery_age_value, usage_value, cycles_value):
    limits = [
        (temperature_value, 20, 50, "Suhu baterai harus berada pada rentang 20-50\u00b0C."),
        (battery_age_value, 0, 5, "Usia baterai harus berada pada rentang 0-5 tahun."),
        (usage_value, 0, 100, "Intensitas penggunaan harus berada pada rentang 0-100%."),
        (cycles_value, 0, 1500, "Jumlah siklus pengisian harus berada pada rentang 0-1500 siklus."),
    ]
    for value, minimum, maximum, message in limits:
        if not np.isfinite(value) or value < minimum or value > maximum:
            return message
    return None


def get_memberships(variable, value):
    memberships = {}
    for name, membership in variable.terms.items():
        memberships[name] = float(fuzz.interp_membership(
            variable.universe,
            membership.mf,
            value,
        ))
    return memberships


def round_memberships(memberships):
    return {
        name: round(float(value), 2)
        for name, value in memberships.items()
    }


def identify_factors(memberships):
    factors = []

    if memberships["panas"] >= 0.5:
        factors.append(
            "Suhu baterai tergolong tinggi dan berpotensi berkontribusi terhadap penurunan kinerja baterai."
        )
    if memberships["lama"] >= 0.5:
        factors.append(
            "Usia baterai tergolong lama dan berpotensi berkontribusi terhadap penurunan kinerja."
        )
    if memberships["tinggi"] >= 0.5:
        factors.append(
            "Intensitas penggunaan tergolong tinggi dan berpotensi meningkatkan beban penggunaan baterai."
        )
    if memberships["banyak"] >= 0.5:
        factors.append(
            "Jumlah siklus pengisian tergolong tinggi dan berpotensi memengaruhi kondisi baterai."
        )

    if not factors:
        factors.append(
            "Tidak ada faktor utama yang kuat teridentifikasi dari kondisi input saat ini."
        )
    return factors


def create_recommendations(factors, memberships):
    recommendations = []

    if memberships["panas"] >= 0.5:
        recommendations.extend([
            "Hindari penggunaan aplikasi berat saat suhu baterai terlalu panas.",
            "Hindari penggunaan smartphone pada lingkungan bersuhu tinggi.",
        ])
    if memberships["lama"] >= 0.5:
        recommendations.extend([
            "Periksa kesehatan baterai melalui pengaturan atau aplikasi resmi produsen.",
            "Pertimbangkan pemeriksaan atau penggantian baterai oleh teknisi resmi jika diperlukan.",
        ])
    if memberships["tinggi"] >= 0.5:
        recommendations.extend([
            "Kurangi penggunaan aplikasi yang membutuhkan daya besar dalam waktu lama.",
            "Periksa aplikasi yang menggunakan baterai paling banyak.",
        ])
    if memberships["banyak"] >= 0.5:
        recommendations.extend([
            "Pantau kondisi kesehatan baterai secara berkala.",
            "Ikuti kebiasaan pengisian baterai yang direkomendasikan produsen.",
        ])

    if not recommendations:
        recommendations.append(
            "Pertahankan kebiasaan penggunaan dan pengisian yang aman serta pantau suhu baterai secara berkala."
        )
    return recommendations


def get_category(value):
    if value <= 40:
        return "Rendah"
    if value <= 70:
        return "Sedang"
    return "Tinggi"


def compute_active_rules(temp_m, age_m, usage_m, cycles_m):
    """Menghitung alpha-predikat (operator MIN) untuk setiap aturan yang aktif (> 0)."""
    active = []
    for rule_id, t_term, a_term, u_term, c_term, out_term in RULE_SPECS:
        alpha = min(
            temp_m[t_term],
            age_m[a_term],
            usage_m[u_term],
            cycles_m[c_term],
        )
        if alpha > 0:
            active.append({
                "id": rule_id,
                "temperature": t_term,
                "battery_age": a_term,
                "usage_intensity": u_term,
                "charging_cycles": c_term,
                "output": out_term,
                "alpha": round(float(alpha), 3),
            })
    active.sort(key=lambda item: item["alpha"], reverse=True)
    return active


def analyze_battery(temperature_value, battery_age_value, usage_value, cycles_value):
    validation_error = validate_input(
        temperature_value,
        battery_age_value,
        usage_value,
        cycles_value,
    )
    if validation_error:
        raise ValueError(validation_error)

    temperature_memberships = get_memberships(temperature, temperature_value)
    age_memberships = get_memberships(battery_age, battery_age_value)
    usage_memberships = get_memberships(usage_intensity, usage_value)
    cycles_memberships = get_memberships(charging_cycles, cycles_value)

    simulation = ctrl.ControlSystemSimulation(DEGRADATION_CONTROL)
    simulation.input["temperature"] = temperature_value
    simulation.input["battery_age"] = battery_age_value
    simulation.input["usage_intensity"] = usage_value
    simulation.input["charging_cycles"] = cycles_value
    simulation.compute()

    output_value = float(simulation.output["degradation"])
    category = get_category(output_value)

    factors = identify_factors({
        "panas": temperature_memberships["panas"],
        "lama": age_memberships["lama"],
        "tinggi": usage_memberships["tinggi"],
        "banyak": cycles_memberships["banyak"],
    })
    recommendations = create_recommendations(
        factors,
        {
            "panas": temperature_memberships["panas"],
            "lama": age_memberships["lama"],
            "tinggi": usage_memberships["tinggi"],
            "banyak": cycles_memberships["banyak"],
        },
    )

    active_rules = compute_active_rules(
        temperature_memberships,
        age_memberships,
        usage_memberships,
        cycles_memberships,
    )

    return {
        "output_value": round(output_value, 2),
        "category": category,
        "memberships": {
            "temperature": round_memberships(temperature_memberships),
            "battery_age": round_memberships(age_memberships),
            "usage_intensity": round_memberships(usage_memberships),
            "charging_cycles": round_memberships(cycles_memberships),
        },
        "factors": factors,
        "recommendations": recommendations,
        "inputs": {
            "temperature": temperature_value,
            "battery_age": battery_age_value,
            "usage_intensity": usage_value,
            "charging_cycles": cycles_value,
        },
        "rule_count": len(RULES),
        "active_rules": active_rules,
        "active_rule_count": len(active_rules),
    }
