from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')

# Check all databases for user/auth data
for db_name in ['orchTest', 'uatconfig', 'bsaiTest5', 'bsaiTest6']:
    db = client[db_name]
    cols = db.list_collection_names()
    
    # Look for user-related collections
    for col in cols:
        if 'user' in col.lower() or 'auth' in col.lower() or 'login' in col.lower():
            doc = db[col].find_one()
            if doc:
                print(f'✓ Found {db_name}.{col}:')
                print(f'  {doc}')
                print()

print('Checking for any email fields in all collections...')
for col in ['unified_testing', 'executionInfo', 'draft']:
    db = client['orchTest']
    if col in db.list_collection_names():
        doc = db[col].find_one({'email': {'$exists': True}})
        if doc:
            print(f'✓ Found email in {col}: {doc.get("email")}')