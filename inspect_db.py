"""Quick script to inspect BSON dump files for consolidated invoice planning."""
import bson
import json
from datetime import datetime

def inspect_collection(path, label, max_docs=3):
    print(f"\n{'='*80}")
    print(f"  {label}")
    print(f"{'='*80}")
    with open(path, 'rb') as f:
        data = f.read()
    docs = bson.decode_all(data)
    print(f"Total documents: {len(docs)}\n")
    
    for i, doc in enumerate(docs[:max_docs]):
        print(f"--- Document {i+1} ---")
        for k, v in doc.items():
            if k == '_id':
                print(f"  {k}: {v}")
            else:
                val_str = repr(v)
                if len(val_str) > 200:
                    val_str = val_str[:200] + "..."
                print(f"  {k}: {val_str}")
        print()

# 1. orchTest.executionInfo — look for invoiceGenerated + billing.status cases
print("\n" + "#"*80)
print("# LOOKING FOR CASES WITH invoiceGenerated=True AND billing.status=approved")
print("#"*80)
with open('db/orchTest/executionInfo.bson', 'rb') as f:
    exec_docs = bson.decode_all(f.read())

print(f"\nTotal executionInfo documents: {len(exec_docs)}")

# Count by invoiceGenerated status
has_invoice = [d for d in exec_docs if d.get('invoiceGenerated') == True]
print(f"Documents with invoiceGenerated=True: {len(has_invoice)}")

# Count by billing status
has_billing = [d for d in exec_docs if isinstance(d.get('billing'), dict)]
print(f"Documents with billing field: {len(has_billing)}")

approved = [d for d in exec_docs if isinstance(d.get('billing'), dict) and d.get('billing', {}).get('status') == 'approved']
print(f"Documents with billing.status=approved: {len(approved)}")

# Find cases that are BOTH invoiceGenerated=True AND billing.status=approved
both = [d for d in exec_docs if d.get('invoiceGenerated') == True and isinstance(d.get('billing'), dict) and d.get('billing', {}).get('status') == 'approved']
print(f"Documents with BOTH invoiceGenerated=True AND billing.status=approved: {len(both)}")

# Show distinct hospitals for eligible cases
if both:
    hospitals = set(d.get('hospital', 'UNKNOWN') for d in both)
    print(f"\nDistinct hospitals with eligible cases: {hospitals}")
    
    # Show 2 sample eligible docs
    print("\n--- Sample eligible documents ---")
    for i, doc in enumerate(both[:2]):
        print(f"\n  Document {i+1}:")
        for k in ['patientID', 'executionID', 'hospitalPatientID', 'institutionName', 
                   'hospital', 'userID', 'packageID', 'packageName', 'disorder',
                   'invoiceGenerated', 'invoiceGeneratedOn', 'gcsInvoicePath', 
                   'invoiceNumber', 'billing', 'timespan', 'dateOfUpload']:
            v = doc.get(k)
            if v is not None:
                val_str = repr(v)
                if len(val_str) > 300:
                    val_str = val_str[:300] + "..."
                print(f"    {k}: {val_str}")

# Show invoiceGeneratedOn date formats
print("\n\n--- invoiceGeneratedOn date formats (sample) ---")
for doc in has_invoice[:10]:
    igd = doc.get('invoiceGeneratedOn')
    if igd:
        print(f"  hospital={doc.get('hospital')}, invoiceGeneratedOn={repr(igd)}")

# 2. Invoice.invoicingTenants
inspect_collection('db/Invoice/invoicingTenants.bson', 'Invoice.invoicingTenants', max_docs=5)

# 3. VbUser.users — look at structure for user lookup
print("\n" + "="*80)
print("  VbUser.users — Sample documents (for user email lookup)")
print("="*80)
with open('db/VbUser/users.bson', 'rb') as f:
    user_docs = bson.decode_all(f.read())
print(f"Total user documents: {len(user_docs)}")

# Show first 3 users with relevant fields
for i, doc in enumerate(user_docs[:3]):
    print(f"\n  User {i+1}:")
    for k in ['RadiologistId', 'email', 'first_name', 'last_name', 'roleID', 'tenantID']:
        v = doc.get(k)
        if v is not None:
            print(f"    {k}: {repr(v)}")

# Check if any user has RadiologistId matching userIDs from eligible cases
if both:
    sample_user_ids = set(str(d.get('userID', '')) for d in both[:5])
    print(f"\n  Sample userIDs from eligible cases: {sample_user_ids}")
    for uid in sample_user_ids:
        matching = [u for u in user_docs if str(u.get('RadiologistId', '')) == uid]
        if matching:
            u = matching[0]
            print(f"  UserID {uid} → email={u.get('email')}, name={u.get('first_name')} {u.get('last_name')}")
        else:
            print(f"  UserID {uid} → NO MATCH in VbUser.users")

# 4. Check billing.gcsBillingFilePath patterns
print("\n\n--- gcsBillingFilePath patterns (for ZIP download) ---")
for doc in both[:5]:
    billing = doc.get('billing', {})
    gcs_path = billing.get('gcsBillingFilePath', 'NOT SET')
    bill_name = billing.get('name', 'NOT SET')
    print(f"  hospital={doc.get('hospital')}, patientID={doc.get('patientID')}, "
          f"gcsBillingFilePath={repr(gcs_path)}, name={repr(bill_name)}")
