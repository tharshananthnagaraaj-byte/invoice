"""
Field-by-field verification: Can we retrieve ALL invoice data from the DB?
Maps every field on the invoice PDF to its database source.
"""
import bson
from datetime import datetime

# Load all collections
exec_docs = bson.decode_all(open('db/orchTest/executionInfo.bson', 'rb').read())
tenant_docs = bson.decode_all(open('db/Invoice/invoicingTenants.bson', 'rb').read())
user_docs = bson.decode_all(open('db/VbUser/users.bson', 'rb').read())

# Get eligible cases
eligible = [d for d in exec_docs 
            if d.get('invoiceGenerated') == True 
            and isinstance(d.get('billing'), dict) 
            and d.get('billing', {}).get('status') == 'approved']

print(f"Eligible cases: {len(eligible)}")
print(f"All from hospital: {set(d.get('hospital') for d in eligible)}")
print()

# Get tenant info for hospital 9999
tenant = next((t for t in tenant_docs if t.get('TenantID') == '9999'), None)

print("=" * 90)
print("  INVOICE FIELD-BY-FIELD DATA AVAILABILITY CHECK")
print("=" * 90)

# ---- SECTION 1: Invoice Header ----
print("\n[SECTION 1: INVOICE HEADER]")
print(f"  Invoice # components:")
print(f"    HospitalCode:    {tenant.get('HospitalCode', '???')} <-- invoicingTenants.HospitalCode")
print(f"    InvoiceNumber:   {tenant.get('InvoiceNumber', '???')} <-- invoicingTenants.InvoiceNumber")
print(f"    Financial Year:  (computed from date at runtime)")
print(f"    Result:          {tenant.get('HospitalCode')}_(fy)_B_{tenant.get('InvoiceNumber')}")
print(f"  Date:              (generated at runtime - today)")
print(f"  Due Date:          (today + 15 days)")
print(f"  Place of supply:   'Karnataka' (hardcoded)")

# ---- SECTION 2: Supplier / Bill To ----
print("\n[SECTION 2: SUPPLIER / BILL TO]")
print(f"  Supplier: All hardcoded -- OK")
print(f"  Bill To:")
print(f"    HospitalName:    {tenant.get('HospitalName', '???')}")
print(f"    Address:         {tenant.get('Address', '???')}")
print(f"    GST_UIN:         {tenant.get('GST_UIN', '???')}")
print(f"    PAN_IT_NO:       {tenant.get('PAN_IT_NO', '???')}")

# ---- SECTION 3: Line Items ----
print("\n[SECTION 3: LINE ITEMS - per case]")
print("-" * 90)

all_ok = True
for i, case in enumerate(eligible):
    pid = case.get('patientID')
    eid = case.get('executionID')
    uid = case.get('userID')
    pkg_id = str(case.get('packageID', ''))
    hospital = case.get('hospital', '')
    
    print(f"\n  Case {i+1}: {pid}_{eid}")
    
    # VB ID
    vb_id = f"{uid}-{pid}_{eid}"
    print(f"    VB ID:                {vb_id} <-- userID + patientID + executionID")
    has_vb_id = uid is not None and pid and eid
    
    # Hospital Patient ID
    hpid = case.get('hospitalPatientID')
    print(f"    Hospital Patient ID:  {hpid or '??? MISSING'}")
    
    # Package Name
    pkg_name = case.get('packageName')
    print(f"    Package Name:         {pkg_name or '??? MISSING'}")
    
    # HSN (packageID)
    print(f"    HSN (packageID):      {pkg_id or '??? MISSING'}")
    
    # Date Received (from timespan.dataUpload)
    ts = case.get('timespan', {})
    data_upload = ts.get('dataUpload') if isinstance(ts, dict) else None
    
    # Check if dataUpload is a string or dict
    if isinstance(data_upload, dict):
        date_received = data_upload.get('end', '??? MISSING')
        print(f"    Date Received:        {date_received} <-- timespan.dataUpload.end (DICT format)")
    elif isinstance(data_upload, str):
        date_received = data_upload
        print(f"    Date Received:        {date_received} <-- timespan.dataUpload (STRING format)")
    else:
        date_received = None
        print(f"    Date Received:        ??? MISSING (dataUpload is {type(data_upload)})")
        all_ok = False
    
    # Date Sent (invoiceGeneratedOn)
    date_sent = case.get('invoiceGeneratedOn')
    print(f"    Date Sent:            {date_sent or '??? MISSING'}")
    
    # Pricing from tenant
    pkg_info = tenant.get('packageInfo', {}).get(pkg_id)
    if pkg_info:
        fp = pkg_info.get('FinalPrice', 0)
        igst = pkg_info.get('IGST', 0)
        cgst = pkg_info.get('CGST', 0)
        sgst = pkg_info.get('SGST', 0)
        
        if igst > 0:
            tax_amt = fp * igst / 100
            total = fp + tax_amt
            print(f"    Rate/Amount:          {fp}")
            print(f"    IGST ({igst}%):           {tax_amt}")
            print(f"    Total:                {total}")
        else:
            cgst_amt = fp * cgst / 100
            sgst_amt = fp * sgst / 100
            total = fp + cgst_amt + sgst_amt
            print(f"    Rate/Amount:          {fp}")
            print(f"    CGST ({cgst}%):           {cgst_amt}")
            print(f"    SGST ({sgst}%):           {sgst_amt}")
            print(f"    Total:                {total}")
    else:
        print(f"    PRICING:              ??? MISSING - packageID '{pkg_id}' not in tenant packageInfo!")
        all_ok = False
    
    # User email lookup
    user_match = [u for u in user_docs if u.get('RadiologistId') == uid]
    if user_match:
        u = user_match[0]
        print(f"    User Email (TO):      {u.get('email')} <-- VbUser.users")
        print(f"    User Name:            {u.get('first_name', '')} {u.get('last_name', '')}")
    else:
        # Try string match
        user_match2 = [u for u in user_docs if str(u.get('RadiologistId', '')) == str(uid)]
        if user_match2:
            u = user_match2[0]
            print(f"    User Email (TO):      {u.get('email')} <-- VbUser.users (string match)")
        else:
            print(f"    User Email (TO):      ??? MISSING - RadiologistId={uid} not found!")
            all_ok = False

# ---- SECTION 4: Bill files for ZIP ----
print("\n\n[SECTION 4: BILL FILES FOR ZIP]")
print("-" * 90)
for i, case in enumerate(eligible):
    billing = case.get('billing', {})
    gcs_path = billing.get('gcsBillingFilePath', '')
    bill_name = billing.get('name', '')
    print(f"  Case {i+1} ({case.get('patientID')}):")
    print(f"    gcsBillingFilePath: {gcs_path or '??? MISSING'}")
    print(f"    Original filename:  {bill_name or '??? MISSING'}")
    if gcs_path:
        ext = bill_name.rsplit('.', 1)[-1] if '.' in bill_name else 'unknown'
        zip_name = f"{case.get('patientID')}_{case.get('executionID')}_bill.{ext}"
        print(f"    ZIP entry name:     {zip_name}")
    else:
        all_ok = False

# ---- SECTION 5: Finance Config (NEW collection) ----
print("\n\n[SECTION 5: FINANCE CONFIG]")
print("-" * 90)
print("  Invoice.financeConfig: NEW collection - does not exist yet")
print("  Will create with defaults: { sendOnDay: 28, sendTime: '23:59', financeTeamEmails: [] }")

# ---- SECTION 6: Bank Details ----
print("\n\n[SECTION 6: BANK DETAILS]")
print("  All hardcoded in SUPPLIER dict -- OK")

# ---- SUMMARY ----
print("\n\n" + "=" * 90)
print("  SUMMARY: DATA AVAILABILITY")
print("=" * 90)

checks = {
    "Invoice # (HospitalCode)":         tenant.get('HospitalCode') is not None,
    "Invoice # (InvoiceNumber)":        tenant.get('InvoiceNumber') is not None,
    "Bill To (HospitalName)":           tenant.get('HospitalName') is not None,
    "Bill To (Address)":                tenant.get('Address') is not None,
    "Bill To (GST_UIN)":                tenant.get('GST_UIN') is not None,
    "Bill To (PAN_IT_NO)":              tenant.get('PAN_IT_NO') is not None,
    "Line Item (patientID)":            all(d.get('patientID') for d in eligible),
    "Line Item (executionID)":          all(d.get('executionID') for d in eligible),
    "Line Item (userID)":               all(d.get('userID') for d in eligible),
    "Line Item (hospitalPatientID)":    all(d.get('hospitalPatientID') for d in eligible),
    "Line Item (packageID / HSN)":      all(d.get('packageID') for d in eligible),
    "Line Item (packageName)":          all(d.get('packageName') for d in eligible),
    "Line Item (invoiceGeneratedOn)":   all(d.get('invoiceGeneratedOn') for d in eligible),
    "Line Item (timespan.dataUpload)":  all(d.get('timespan') for d in eligible),
    "Pricing (packageInfo match)":      all(tenant.get('packageInfo', {}).get(str(d.get('packageID', ''))) for d in eligible),
    "User Email (VbUser lookup)":       all(any(u.get('RadiologistId') == d.get('userID') for u in user_docs) for d in eligible),
    "Bill File (gcsBillingFilePath)":   all(d.get('billing', {}).get('gcsBillingFilePath') for d in eligible),
    "Supplier Info":                    True,
    "Bank Details":                     True,
    "Payment Terms":                    True,
    "Data Rights":                      True,
}

for field, available in checks.items():
    status = "OK" if available else "MISSING"
    icon = "+" if available else "X"
    print(f"  [{icon}] {field}: {status}")

missing = [f for f, a in checks.items() if not a]
print(f"\n  Total fields checked: {len(checks)}")
print(f"  Available: {len(checks) - len(missing)}")
print(f"  Missing: {len(missing)}")

if missing:
    print(f"\n  MISSING FIELDS: {missing}")
else:
    print(f"\n  ALL DATA IS AVAILABLE IN THE DATABASE!")

# ---- Check for edge cases ----
print("\n\n" + "=" * 90)
print("  EDGE CASES & WARNINGS")
print("=" * 90)

# dataUpload format inconsistency
print("\n  [1] timespan.dataUpload format check:")
for doc in eligible:
    ts = doc.get('timespan', {})
    du = ts.get('dataUpload') if isinstance(ts, dict) else None
    dtype = type(du).__name__
    print(f"      patientID={doc.get('patientID')}: type={dtype}, value={repr(du)[:100]}")

# Check ALL executionInfo docs for dataUpload format
str_count = 0
dict_count = 0
none_count = 0
for doc in exec_docs:
    ts = doc.get('timespan', {})
    if isinstance(ts, dict):
        du = ts.get('dataUpload')
        if isinstance(du, str):
            str_count += 1
        elif isinstance(du, dict):
            dict_count += 1
        else:
            none_count += 1
    else:
        none_count += 1

print(f"\n      Across ALL {len(exec_docs)} docs:")
print(f"        dataUpload as STRING: {str_count}")
print(f"        dataUpload as DICT:   {dict_count}")
print(f"        dataUpload missing:   {none_count}")

# invoiceNumber field in executionInfo
print("\n  [2] invoiceNumber in executionInfo:")
has_inv_num = [d for d in exec_docs if d.get('invoiceNumber') is not None]
print(f"      Documents with invoiceNumber field: {len(has_inv_num)}")
if has_inv_num:
    for d in has_inv_num[:3]:
        print(f"        patientID={d.get('patientID')}, invoiceNumber={d.get('invoiceNumber')}")
