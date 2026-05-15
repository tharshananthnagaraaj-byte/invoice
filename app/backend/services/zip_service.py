import os
import zipfile
import tempfile
import requests
from datetime import datetime

DISABLE_GCS = os.getenv("DISABLE_GCS", "false").lower() == "true"

def generate_bills_zip(tenantID, cases):
    temp_zip = os.path.join(tempfile.gettempdir(), f"{tenantID}_bills.zip")
    
    with zipfile.ZipFile(temp_zip, 'w') as zf:
        if DISABLE_GCS:
            # Local Dev: Create dummy files since we can't access GCS
            for case in cases:
                patient_id = case.get("patientID", "unknown")
                execution_id = case.get("executionID", "unknown")
                filename = f"bill_{patient_id}_{execution_id}.pdf"
                zf.writestr(filename, f"Dummy bill content for {patient_id}")
            return temp_zip

        # Production Logic: Download from GCS
        for case in cases:
            billing = case.get("billing", {})
            gcs_path = billing.get("gcsBillingFilePath")
            
            if not gcs_path:
                continue
                
            try:
                # Assuming internal microservice/signed URL logic here
                # For this implementation, we'll assume a placeholder URL logic
                patient_id = case.get("patientID", "unknown")
                filename = f"bill_{patient_id}_{case.get('executionID')}.pdf"
                
                # Placeholder for real GCS download
                # response = requests.get(f"https://storage.googleapis.com/{gcs_path}")
                # zf.writestr(filename, response.content)
                
                # For now, let's just add a placeholder if real GCS fails
                zf.writestr(filename, f"Placeholder for GCS file: {gcs_path}")
                
            except Exception as e:
                print(f"Error downloading bill for {case.get('patientID')}: {e}")
                
    return temp_zip
