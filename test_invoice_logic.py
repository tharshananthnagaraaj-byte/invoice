"""
Quick unit tests for core invoice logic.
Tests date parsing and GST calculations with real DB values.
"""
import sys
sys.path.insert(0, ".")

from backend.services.invoice_service import (
    parse_invoice_date,
    parse_data_upload_date,
    calculate_line_item,
)

print("=" * 60)
print("  UNIT TESTS — Invoice Logic")
print("=" * 60)

# ---- Test 1: parse_invoice_date ----
print("\n[1] parse_invoice_date()")
cases = [
    ("20/02/2026, 09:22:11 PM", "2026-02-20"),   # real DB format
    ("17/02/2026, 05:25:55 AM", "2026-02-17"),   # real DB format
    ("16/02/2026, 12:00:32 PM", "2026-02-16"),   # real DB format
    ("04/03/2026",              "2026-03-04"),   # simple format
    ("01/02/2026",              "2026-02-01"),   # boundary start
    ("28/02/2026",              "2026-02-28"),   # boundary end
]
all_ok = True
for date_str, expected in cases:
    try:
        result = parse_invoice_date(date_str).strftime("%Y-%m-%d")
        status = "PASS" if result == expected else "FAIL"
        if status == "FAIL":
            all_ok = False
        print(f"  [{status}] '{date_str}' -> {result} (expected {expected})")
    except Exception as e:
        print(f"  [FAIL] '{date_str}' -> ERROR: {e}")
        all_ok = False

# ---- Test 2: parse_data_upload_date ----
print("\n[2] parse_data_upload_date()")
upload_cases = [
    ("6/2/2026, 12:51:34 pm",   "06/02/26"),    # non-zero-padded from real DB
    ("11/2/2026, 7:26:01 pm",   "11/02/26"),    # real DB
    ("11/2/2026, 7:39:14 pm",   "11/02/26"),    # real DB
    ({"end": "06/02/2026, 08:58:17 AM"}, "06/02/26"),  # dict format
    (None,                       "N/A"),
    ("",                         "N/A"),
]
for val, expected in upload_cases:
    result = parse_data_upload_date(val)
    status = "PASS" if result == expected else "FAIL"
    if status == "FAIL":
        all_ok = False
    print(f"  [{status}] {repr(val)[:40]} -> '{result}' (expected '{expected}')")

# ---- Test 3: calculate_line_item (CGST/SGST — hospital 9999) ----
print("\n[3] calculate_line_item() — CGST/SGST (hospital 9999)")
pricing_9999 = {"FinalPrice": 6780.0, "IGST": 0, "CGST": 9.0, "SGST": 9.0}
calc = calculate_line_item(pricing_9999)
expected_cgst  = 610.2
expected_sgst  = 610.2
expected_total = 8000.4

checks = [
    ("rate",         calc["rate"],         6780.0),
    ("cgst_pct",     calc["cgst_pct"],     9.0),
    ("cgst_amount",  calc["cgst_amount"],  expected_cgst),
    ("sgst_pct",     calc["sgst_pct"],     9.0),
    ("sgst_amount",  calc["sgst_amount"],  expected_sgst),
    ("total",        calc["total"],        expected_total),
    ("tax_type",     calc["tax_type"],     "CGST_SGST"),
]
for name, got, exp in checks:
    if isinstance(exp, float):
        status = "PASS" if abs(float(got) - float(exp)) < 0.01 else "FAIL"
    else:
        status = "PASS" if got == exp else "FAIL"
    if status == "FAIL":
        all_ok = False
    print(f"  [{status}] {name}: {got} (expected {exp})")

# ---- Test 4: calculate_line_item (IGST — AIG hospital) ----
print("\n[4] calculate_line_item() — IGST (AIG hospital)")
pricing_aig = {"FinalPrice": 7627.0, "IGST": 18.0, "CGST": 0, "SGST": 0}
calc = calculate_line_item(pricing_aig)
expected_igst  = round(7627 * 18 / 100, 2)   # 1372.86
expected_total = round(7627 + expected_igst, 2)

checks = [
    ("rate",        calc["rate"],        7627.0),
    ("igst_pct",    calc["igst_pct"],    18.0),
    ("igst_amount", calc["igst_amount"], expected_igst),
    ("total",       calc["total"],       expected_total),
    ("tax_type",    calc["tax_type"],    "IGST"),
]
for name, got, exp in checks:
    if isinstance(exp, float):
        status = "PASS" if abs(float(got) - float(exp)) < 0.01 else "FAIL"
    else:
        status = "PASS" if got == exp else "FAIL"
    if status == "FAIL":
        all_ok = False
    print(f"  [{status}] {name}: {got} (expected {exp})")

# ---- Test 5: TDS calculation ----
print("\n[5] TDS calculation (3 cases, CGST/SGST)")
cases_total_amount = 6780.0 * 3        # 20340
cases_subtotal_total = 8000.4 * 3     # 24001.2
expected_tds = round(cases_total_amount * 0.02, 2)   # 406.80
expected_grand_total = round(cases_subtotal_total - expected_tds, 2)  # 23594.4

print(f"  subtotal_amount:  {cases_total_amount}")
print(f"  subtotal_total:   {cases_subtotal_total}")
print(f"  TDS (2%):         {expected_tds}")
print(f"  Grand Total:      {expected_grand_total}")

# ---- Summary ----
print("\n" + "=" * 60)
print(f"  RESULT: {'ALL TESTS PASSED' if all_ok else 'SOME TESTS FAILED'}")
print("=" * 60)
