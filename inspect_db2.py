"""Part 2: User lookup + billing object details."""
import bson
import json

# Load data
exec_docs = bson.decode_all(open('db/orchTest/executionInfo.bson','rb').read())
user_docs = bson.decode_all(open('db/VbUser/users.bson','rb').read())

# Eligible cases
both = [d for d in exec_docs 
        if d.get('invoiceGenerated') == True 
        and isinstance(d.get('billing'), dict) 
        and d.get('billing', {}).get('status') == 'approved']

print(f"Eligible cases: {len(both)}")

# User lookup
uids = set(str(d.get('userID', '')) for d in both)
print(f"\nUserIDs from eligible cases: {uids}")

for uid in uids:
    matching = [u for u in user_docs if str(u.get('RadiologistId', '')) == uid]
    if matching:
        u = matching[0]
        print(f"  UserID {uid} -> email={u.get('email')}, name={u.get('first_name')} {u.get('last_name')}")
    else:
        print(f"  UserID {uid} -> NO MATCH")

# Full billing object for each eligible case
print("\n\n--- Full billing objects for eligible cases ---")
for i, doc in enumerate(both):
    billing = doc.get('billing', {})
    print(f"\nCase {i+1}: patientID={doc.get('patientID')}, hospital={doc.get('hospital')}")
    print(f"  billing keys: {list(billing.keys())}")
    print(f"  gcsBillingFilePath: {billing.get('gcsBillingFilePath', 'NOT SET')}")
    print(f"  name: {billing.get('name', 'NOT SET')}")
    print(f"  billingUploadedOn: {billing.get('billingUploadedOn', 'NOT SET')}")
    print(f"  selectedType: {billing.get('selectedType', 'NOT SET')}")
    print(f"  status: {billing.get('status', 'NOT SET')}")

# Check invoiceGeneratedOn format variations
print("\n\n--- ALL invoiceGeneratedOn formats ---")
for doc in exec_docs:
    igd = doc.get('invoiceGeneratedOn')
    if igd:
        print(f"  {repr(igd)}")

# Check timespan.dataUpload format
print("\n\n--- timespan.dataUpload formats for eligible cases ---")
for doc in both:
    ts = doc.get('timespan', {})
    du = ts.get('dataUpload') if isinstance(ts, dict) else None
    print(f"  patientID={doc.get('patientID')}, dataUpload={repr(du)}")

# Check if any tenant has HospitalCode = same value (duplicate issue)
tenant_docs = bson.decode_all(open('db/Invoice/invoicingTenants.bson','rb').read())
print("\n\n--- TenantID to HospitalCode mapping ---")
for t in tenant_docs:
    print(f"  TenantID={t.get('TenantID')}, HospitalCode={t.get('HospitalCode')}, InvoiceNumber={t.get('InvoiceNumber')}")

# Check packageInfo for eligible hospital (9999)
print("\n\n--- PackageInfo for TenantID=9999 ---")
for t in tenant_docs:
    if t.get('TenantID') == '9999':
        pi = t.get('packageInfo', {})
        for pkg_id, info in pi.items():
            print(f"  packageID={pkg_id}: {info}")

# Check what packageIDs the eligible cases use
print("\n\n--- PackageIDs used by eligible cases ---")
for doc in both:
    pid = doc.get('packageID')
    pname = doc.get('packageName')
    print(f"  patientID={doc.get('patientID')}, packageID={pid}, packageName={pname}")
