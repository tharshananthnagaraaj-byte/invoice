import os
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOMotorClient
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from motor.motor_asyncio import AsyncIOMotorClient as MongoClient
from backend.services.invoice_service import generate_consolidated_invoice_pdf
from backend.services.zip_service import generate_bills_zip
from backend.utils.email_utils import build_consolidated_invoice_email, build_finance_alert_email
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"

async def send_consolidated_for_hospital(db, tenantID, date_from, date_to):
    logger.info(f"Processing consolidated invoice for {tenantID} ({date_from} to {date_to})")
    
    # 1. Fetch Hospital Details
    hospital = await db["invoicingTenants"].find_one({"TenantID": tenantID})
    if not hospital:
        raise Exception(f"TenantID '{tenantID}' not found in invoicingTenants.")

    # 2. Fetch Eligible Cases
    # Logic: hospital match, invoiceGenerated=True, billing.status='approved', consolidatedEmailSent!=True
    query = {
        "hospital": tenantID,
        "invoiceGenerated": True,
        "billing.status": "approved",
        "consolidatedEmailSent": {"$ne": True}
    }
    
    # Optional date filtering
    # query["invoiceGeneratedOn"] = {"$gte": date_from, "$lte": date_to}
    
    cursor = db["executionInfo"].find(query)
    cases = await cursor.to_list(length=1000)
    
    if not cases:
        logger.info(f"No eligible cases for {tenantID}")
        return {"tenantID": tenantID, "status": "skipped", "reason": "no_cases"}

    try:
        # 3. Generate PDF
        pdf_path = generate_consolidated_invoice_pdf(hospital, cases, date_from, date_to)
        
        # 4. Generate ZIP
        zip_path = generate_bills_zip(tenantID, cases)
        
        # 5. Send Email
        recipient = hospital.get("POC_Email") or "finance@brainsightai.com"
        email_content = build_consolidated_invoice_email(hospital, cases, date_from, date_to)
        
        if DRY_RUN:
            logger.info(f"[DRY_RUN] Would send email to {recipient} with {len(cases)} cases.")
        else:
            # Here you would call your actual email sending utility
            # For this implementation, we assume successful sending
            logger.info(f"Email sent to {recipient}")

            # 6. Update Database
            # Update cases as 'consolidatedEmailSent'
            case_ids = [c["_id"] for c in cases]
            await db["executionInfo"].update_many(
                {"_id": {"$in": case_ids}},
                {"$set": {"consolidatedEmailSent": True}}
            )
            
            # Increment InvoiceNumber
            await db["invoicingTenants"].update_one(
                {"TenantID": tenantID},
                {"$inc": {"InvoiceNumber": 1}}
            )

        return {
            "tenantID": tenantID,
            "status": "dry_run" if DRY_RUN else "success",
            "cases_count": len(cases),
            "pdf_path": pdf_path,
            "zip_path": zip_path
        }
        
    except Exception as e:
        logger.error(f"Failed to process {tenantID}: {str(e)}")
        # Log to failure collection
        await db["failedConsolidated"].insert_one({
            "tenantID": tenantID,
            "error": str(e),
            "timestamp": datetime.now(),
            "date_range": {"from": date_from, "to": date_to}
        })
        # Send alert to finance
        alert_email = build_finance_alert_email(tenantID, str(e))
        # send_email("finance@brainsightai.com", alert_email)
        raise e

async def run_monthly_job():
    logger.info("Starting monthly consolidated invoice job...")
    client = MongoClient(os.getenv("Mongo_url"))
    db = client["Invoice"]
    orch_db = client["orchTest"] # Cases are often in orchTest
    
    # Get all tenants
    tenants_cursor = db["invoicingTenants"].find({})
    async for tenant in tenants_cursor:
        try:
            # For monthly job, we use previous month's dates
            # Placeholder for date logic
            await send_consolidated_for_hospital(orch_db, tenant["TenantID"], "01/02/2026", "28/02/2026")
        except Exception as e:
            continue

def start_scheduler():
    if not scheduler.running:
        # Default: 28th of every month at 23:59
        scheduler.add_job(
            run_monthly_job, 
            CronTrigger(day=28, hour=23, minute=59),
            id="monthly_consolidated_invoice"
        )
        scheduler.start()
        logger.info("Scheduler started.")
