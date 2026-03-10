"""
Exporta casos de prueba a un archivo Excel formateado.
"""
import io
from datetime import datetime
from typing import List
from openpyxl import Workbook
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter


# ── Color palette ────────────────────────────────────────────────────────────
HEADER_BG   = "4F46E5"   # indigo
HEADER_FG   = "FFFFFF"

ROW_ODD     = "F5F3FF"
ROW_EVEN    = "FFFFFF"

PRIORITY_COLORS = {
    "high":   "FEE2E2",   # red-100
    "medium": "FEF9C3",   # yellow-100
    "low":    "F0FDF4",   # green-100
}
TYPE_COLORS = {
    "functional":  "DBEAFE",   # blue-100
    "edge_case":   "FEF3C7",   # amber-100
    "negative":    "FFE4E6",   # rose-100
    "performance": "D1FAE5",   # emerald-100
}

THIN_BORDER = Border(
    left=Side(style="thin", color="D1D5DB"),
    right=Side(style="thin", color="D1D5DB"),
    top=Side(style="thin", color="D1D5DB"),
    bottom=Side(style="thin", color="D1D5DB"),
)


def _fill(hex_color: str) -> PatternFill:
    return PatternFill(fill_type="solid", fgColor=hex_color)


def _font(bold=False, color="000000", size=10):
    return Font(bold=bold, color=color, size=size, name="Calibri")


def _center(wrap=False):
    return Alignment(horizontal="center", vertical="center", wrap_text=wrap)


def _left(wrap=True):
    return Alignment(horizontal="left", vertical="top", wrap_text=wrap)


COLUMNS = [
    ("ID",              "id",              18),
    ("Título",          "title",           35),
    ("Feature",         "feature",         20),
    ("Tipo",            "type",            14),
    ("Prioridad",       "priority",        12),
    ("Descripción",     "description",     40),
    ("Precondiciones",  "preconditions",   35),
    ("Pasos",           "steps",           50),
    ("Resultado esp.",  "expected_result", 45),
    ("Tags",            "tags",            25),
    ("Creado",          "created_at",      20),
]


def generate_excel(test_cases: List[dict]) -> bytes:
    """
    Recibe una lista de dicts de TestCase y devuelve los bytes del archivo .xlsx.
    """
    wb = Workbook()

    # ── Summary sheet ────────────────────────────────────────────────────────
    ws_summary = wb.active
    ws_summary.title = "Resumen"
    _build_summary(ws_summary, test_cases)

    # ── Cases sheet ──────────────────────────────────────────────────────────
    ws_cases = wb.create_sheet("Casos de Prueba")
    _build_cases_sheet(ws_cases, test_cases)

    # ── Per-feature sheets ───────────────────────────────────────────────────
    features = {}
    for tc in test_cases:
        feat = tc.get("feature", "Sin feature")
        features.setdefault(feat, []).append(tc)

    for feat, cases in features.items():
        safe_name = feat[:28].replace("/", "-").replace("\\", "-")
        ws_feat = wb.create_sheet(safe_name)
        _build_cases_sheet(ws_feat, cases)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()


def _build_summary(ws, test_cases: list):
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 18

    # Title
    ws.merge_cells("A1:B1")
    cell = ws["A1"]
    cell.value = "AgentQA — Resumen de Casos de Prueba"
    cell.font = Font(bold=True, size=14, color=HEADER_FG, name="Calibri")
    cell.fill = _fill(HEADER_BG)
    cell.alignment = _center()
    ws.row_dimensions[1].height = 30

    # Metadata
    ws["A2"] = "Generado"
    ws["B2"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    ws["A3"] = "Total casos"
    ws["B3"] = len(test_cases)

    # Stats by type
    ws["A5"] = "Por Tipo"
    ws["A5"].font = _font(bold=True)
    for i, t in enumerate(["functional", "edge_case", "negative", "performance"], start=6):
        count = sum(1 for tc in test_cases if tc.get("type") == t)
        ws[f"A{i}"] = t
        ws[f"B{i}"] = count
        ws[f"A{i}"].fill = _fill(TYPE_COLORS.get(t, "FFFFFF"))
        ws[f"B{i}"].alignment = _center()

    # Stats by priority
    row = 11
    ws[f"A{row}"] = "Por Prioridad"
    ws[f"A{row}"].font = _font(bold=True)
    for j, p in enumerate(["high", "medium", "low"], start=row + 1):
        count = sum(1 for tc in test_cases if tc.get("priority") == p)
        ws[f"A{j}"] = p
        ws[f"B{j}"] = count
        ws[f"A{j}"].fill = _fill(PRIORITY_COLORS.get(p, "FFFFFF"))
        ws[f"B{j}"].alignment = _center()

    # Features breakdown
    row = 16
    ws[f"A{row}"] = "Por Feature"
    ws[f"A{row}"].font = _font(bold=True)
    features = {}
    for tc in test_cases:
        feat = tc.get("feature", "Sin feature")
        features[feat] = features.get(feat, 0) + 1
    for feat, count in sorted(features.items()):
        row += 1
        ws[f"A{row}"] = feat
        ws[f"B{row}"] = count
        ws[f"B{row}"].alignment = _center()


def _build_cases_sheet(ws, test_cases: list):
    # Header row
    for col_idx, (header, _, width) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = _font(bold=True, color=HEADER_FG, size=10)
        cell.fill = _fill(HEADER_BG)
        cell.alignment = _center(wrap=True)
        cell.border = THIN_BORDER
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"

    # Data rows
    for row_idx, tc in enumerate(test_cases, start=2):
        is_odd = row_idx % 2 == 0
        row_bg = ROW_ODD if is_odd else ROW_EVEN

        for col_idx, (_, field, _) in enumerate(COLUMNS, start=1):
            val = tc.get(field, "")
            cell = ws.cell(row=row_idx, column=col_idx, value=str(val) if val else "")
            cell.border = THIN_BORDER

            # Base row color
            cell.fill = _fill(row_bg)

            # Override color for type/priority columns
            if field == "type":
                color = TYPE_COLORS.get(str(val), row_bg)
                cell.fill = _fill(color)
                cell.alignment = _center()
                cell.font = _font(bold=True, size=9)
            elif field == "priority":
                color = PRIORITY_COLORS.get(str(val), row_bg)
                cell.fill = _fill(color)
                cell.alignment = _center()
                cell.font = _font(bold=True, size=9)
            elif field in ("steps", "preconditions", "expected_result", "description"):
                cell.alignment = _left()
                cell.font = _font(size=9)
            else:
                cell.alignment = _left(wrap=False)
                cell.font = _font(size=9)

        # Auto-height hint for rows with long steps
        steps_len = len(str(tc.get("steps", "")))
        ws.row_dimensions[row_idx].height = min(max(15, steps_len // 6), 120)

    # Auto-filter
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}1"
