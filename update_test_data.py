import pymongo
from bson import ObjectId

client = pymongo.MongoClient('mongodb://localhost:27017/')
db = client['orchTest']
col = db['executionInfo']

# Find cases for 9999
cursor = col.find({'hospital': '9999'}).limit(5)
ids = [d['_id'] for d in cursor]

if not ids:
    print("No cases found for 9999")
else:
    print(f"Found {len(ids)} cases. Updating...")
    res = col.update_many(
        {'_id': {'$in': ids}},
        {'$set': {
            'invoiceGenerated': True,
            'billing.status': 'approved',
            'billing.gcsBillingFilePath': 'billing/9999/2026/02/01/test_bill.pdf',
            'invoiceGeneratedOn': '01/02/2026, 10:00:00 AM',
            'consolidatedEmailSent': False
        }}
    )
    print(f"Matched: {res.matched_count}, Modified: {res.modified_count}")
