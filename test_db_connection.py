"""
Database Connection Test Script
Tests MongoDB connectivity and collection access
"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Load environment variables
env_path = os.path.join(os.path.dirname(__file__), "app", "backend", ".env")
load_dotenv(dotenv_path=env_path)

async def test_connection():
    """Test MongoDB connection"""
    print("=" * 60)
    print("DATABASE CONNECTION TEST")
    print("=" * 60)
    
    # Get MongoDB URL
    mongo_url = os.getenv("Mongo_url", "mongodb://localhost:27017/")
    print(f"\n✓ MongoDB URL: {mongo_url}")
    
    # Get database and collection names
    config_db_name = os.getenv("config_db_name", "uatconfig")
    print(f"✓ Config DB: {config_db_name}")
    print(f"✓ Working DB: orchTest")
    print(f"✓ Collection: executionInfo")
    
    try:
        # Create client
        print("\n[1/5] Creating MongoDB client...")
        client = AsyncIOMotorClient(mongo_url, serverSelectionTimeoutMS=5000)
        print("      ✓ Client created")
        
        # Test connection with server info
        print("\n[2/5] Testing server connection...")
        server_info = await client.server_info()
        print(f"      ✓ Connected to MongoDB version {server_info.get('version', 'unknown')}")
        
        # List databases
        print("\n[3/5] Listing available databases...")
        admin_db = client.admin
        databases = await admin_db.command("listDatabases")
        db_names = [db['name'] for db in databases['databases']]
        print(f"      ✓ Found {len(db_names)} databases")
        for db_name in sorted(db_names)[:10]:  # Show first 10
            print(f"         - {db_name}")
        if len(db_names) > 10:
            print(f"         ... and {len(db_names) - 10} more")
        
        # Check for orchTest database
        print("\n[4/5] Checking target database (orchTest)...")
        if "orchTest" in db_names:
            db = client.orchTest
            collections = await db.list_collection_names()
            print(f"      ✓ orchTest database found")
            print(f"      ✓ Collections: {collections}")
            
            # Check executionInfo collection
            if "executionInfo" in collections:
                execution_info = db.executionInfo
                doc_count = await execution_info.count_documents({})
                print(f"      ✓ executionInfo collection found ({doc_count} documents)")
            else:
                print(f"      ⚠ executionInfo collection NOT found")
        else:
            print(f"      ⚠ orchTest database NOT found")
        
        # Sample query
        print("\n[5/5] Testing sample query...")
        try:
            execution_info = client.orchTest.executionInfo
            sample = await execution_info.find_one()
            if sample:
                print(f"      ✓ Sample document retrieved")
                print(f"      ✓ Fields: {list(sample.keys())[:5]}...")
            else:
                print(f"      ✓ Collection is empty (no documents)")
        except Exception as e:
            print(f"      ✗ Query failed: {e}")
        
        # Close connection
        client.close()
        
        print("\n" + "=" * 60)
        print("✓ DATABASE CONNECTION SUCCESSFUL")
        print("=" * 60)
        return True
        
    except ConnectionError as e:
        print(f"\n✗ CONNECTION ERROR: {e}")
        print("\nTroubleshooting:")
        print("  1. Ensure MongoDB is running: mongod")
        print("  2. Check MongoDB is listening on localhost:27017")
        print("  3. If using MongoDB Atlas, ensure your IP is whitelisted")
        return False
    except Exception as e:
        print(f"\n✗ ERROR: {type(e).__name__}: {e}")
        print(f"\nFull error: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_connection())
    exit(0 if result else 1)
