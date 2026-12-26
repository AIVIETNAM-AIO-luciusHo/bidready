"""Unit conversion done by code, never by the model."""
_TO_BASE = {
    "mm": ("length", 1.0), "cm": ("length", 10.0), "m": ("length", 1000.0),
    "g": ("mass", 1.0), "kg": ("mass", 1000.0),
    "w": ("power", 1.0), "kw": ("power", 1000.0),
    "v": ("voltage", 1.0), "kv": ("voltage", 1000.0),
    "db": ("noise", 1.0), "°": ("angle", 1.0), "deg": ("angle", 1.0),
    "%": ("ratio", 1.0), "l": ("volume", 1.0), "ml": ("volume", 0.001),
}


def to_base(value: float, unit: str) -> tuple[float, str]:
    kind, k = _TO_BASE[unit.strip().lower()]
    return value * k, kind


def convert(value: float, unit: str, target_unit: str) -> float:
    v, k1 = to_base(value, unit)
    t, k2 = to_base(1.0, target_unit)
    if k1 != k2:
        raise ValueError(f"incompatible units {unit} vs {target_unit}")
    return v / t
