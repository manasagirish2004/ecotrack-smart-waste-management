"""
Rule-based intelligence layer for EcoTrack.

Everything here is plain, explainable, deterministic Python logic — no
external AI/ML service or API key is required. It powers:

  * bin collection priority scoring
  * pickup-request priority assignment
  * nearest-neighbour route-stop ordering (greedy TSP heuristic)
  * waste segregation tips
  * dashboard "insights" shown to residents / collectors / admins
"""
from __future__ import annotations

from math import asin, cos, radians, sin, sqrt


# ---------------------------------------------------------------------------
# Bin priority
# ---------------------------------------------------------------------------
def bin_priority_score(bin_obj) -> int:
    """Return an integer urgency score (higher = collect sooner)."""
    score = bin_obj.current_fill_level  # 0-100 baseline

    if bin_obj.category.is_hazardous:
        score += 25

    days = bin_obj.days_since_collection
    if days is not None:
        score += min(days * 2, 20)
    else:
        score += 10  # never collected -> nudge it up

    if bin_obj.status != bin_obj.Status.ACTIVE:
        score = 0  # inactive/maintenance bins are excluded from routing

    return score


def bins_needing_attention(queryset, threshold: int = 60):
    """Return bins ordered by urgency, above a score threshold."""
    scored = [(bin_priority_score(b), b) for b in queryset]
    scored = [(s, b) for s, b in scored if s >= threshold]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [b for _, b in scored]


# ---------------------------------------------------------------------------
# Pickup request priority
# ---------------------------------------------------------------------------
def compute_pickup_priority(category, preferred_date, today) -> str:
    """Rule-based priority: hazardous waste or near-term dates rank higher."""
    days_until = (preferred_date - today).days if preferred_date and today else 999

    if category.is_hazardous:
        return 'high'
    if days_until <= 1:
        return 'high'
    if days_until <= 4:
        return 'medium'
    return 'low'


# ---------------------------------------------------------------------------
# Route optimisation (simple greedy nearest-neighbour heuristic)
# ---------------------------------------------------------------------------
def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    lat1, lon1, lat2, lon2 = map(radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * 6371 * asin(sqrt(a))


def optimize_stop_order(bins, start_lat=12.9716, start_lon=77.5946):
    """Greedy nearest-neighbour ordering of bins, weighted by urgency.

    Returns a list of bins in the suggested visiting order. This keeps the
    system dependency-free (no external routing API / key needed) while
    still producing a sensible route for a city ward.
    """
    remaining = list(bins)
    ordered = []
    cur_lat, cur_lon = start_lat, start_lon

    while remaining:
        best = None
        best_score = None
        for b in remaining:
            distance = _haversine_km(cur_lat, cur_lon, b.latitude, b.longitude)
            urgency = bin_priority_score(b)
            # lower travel_cost is better; higher urgency should offset distance
            travel_cost = distance - (urgency / 20.0)
            if best_score is None or travel_cost < best_score:
                best_score = travel_cost
                best = b
        ordered.append(best)
        remaining.remove(best)
        cur_lat, cur_lon = best.latitude, best.longitude

    return ordered


# ---------------------------------------------------------------------------
# Segregation tips
# ---------------------------------------------------------------------------
DEFAULT_TIPS = {
    'organic': 'Keep wet/organic waste separate in a lidded bin. Compost at home where possible.',
    'recyclable': 'Rinse containers before disposal. Flatten cartons and boxes to save space.',
    'hazardous': 'Never mix with regular waste. Seal batteries, chemicals and e-waste separately '
                 'and drop off at a certified recycling center.',
    'e-waste': 'Do not break or burn electronics. Remove batteries first and hand over to an '
               'authorised e-waste recycler.',
    'general': 'Reduce first — reuse what you can, and only send non-recyclable items here.',
}


def segregation_tip(category) -> str:
    if category.segregation_tips:
        return category.segregation_tips
    key = category.code.lower()
    for k, tip in DEFAULT_TIPS.items():
        if k in key or k in category.name.lower():
            return tip
    return 'Segregate waste at source and dispose of it in the correct color-coded bin.'


# ---------------------------------------------------------------------------
# Dashboard insights
# ---------------------------------------------------------------------------
def build_admin_insights(bins_qs, requests_qs, complaints_qs):
    urgent = bins_needing_attention(bins_qs)
    pending_requests = requests_qs.filter(status='pending').count()
    open_complaints = complaints_qs.filter(status='open').count()

    hotspot_area = None
    area_counts = {}
    for c in complaints_qs:
        if c.location:
            area_counts[c.location] = area_counts.get(c.location, 0) + 1
    if area_counts:
        hotspot_area = max(area_counts, key=area_counts.get)

    return {
        'urgent_bin_count': len(urgent),
        'urgent_bins': urgent[:5],
        'pending_requests': pending_requests,
        'open_complaints': open_complaints,
        'hotspot_area': hotspot_area,
    }
