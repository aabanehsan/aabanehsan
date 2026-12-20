import sys
from datetime import date, timedelta
from pathlib import Path
from xml.dom import minidom

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import gen_heatmap as h  # noqa: E402


def days(pattern, end=date(2026, 12, 19)):
    start = end - timedelta(days=len(pattern) - 1)
    return [{"date": (start + timedelta(days=i)).isoformat(), "count": c} for i, c in enumerate(pattern)]


def test_level_buckets():
    assert h.level(0, 10) == 0
    assert h.level(1, 3) == 1 and h.level(3, 3) == 3
    assert h.level(10, 40) == 1 and h.level(40, 40) == 4


def test_streaks():
    end = date(2026, 12, 19)
    counts = {date.fromisoformat(d["date"]): d["count"] for d in days([1, 1, 0, 2, 3, 1])}
    assert h.current_streak(counts, end) == 3
    assert h.longest_streak(counts) == 3
    # today empty: streak counts back from yesterday
    counts[end] = 0
    assert h.current_streak(counts, end) == 2


def test_render_is_valid_svg_and_counts_cells():
    pattern = [0, 3, 1, 0, 5, 2, 0] * 20
    svg = h.render(days(pattern), date(2026, 12, 19))
    doc = minidom.parseString(svg)
    rects = [r for r in doc.getElementsByTagName("rect") if r.getElementsByTagName("title")]
    assert len(rects) == len(pattern)
    assert "active days" in svg


def test_render_rejects_empty():
    try:
        h.render([], date(2026, 12, 19))
    except ValueError:
        return
    raise AssertionError("expected ValueError")
