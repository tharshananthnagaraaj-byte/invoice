import os
import tempfile
from datetime import datetime
from xhtml2pdf import pisa
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio

# Supplier constants (as per artifact)
SUPPLIER_DETAILS = {
    "name": "BRAINSIGHT TECHNOLOGY INDIA PRIVATE LIMITED",
    "address": "NO 3, SRI RAMACHANDRA NAGAR, PORUR, CHENNAI, PIN: 620116.",
    "gstin": "33AAECB4842H1Z7",
    "pan": "AAECB4842H",
    "state": "TAMIL NADU",
    "state_code": "33",
    "bank_name": "ICICI BANK",
    "account_no": "000000000000",
    "ifsc": "ICIC0000000",
    "branch": "PORUR"
}

def parse_invoice_date(date_str):
    if not date_str: return datetime.now()
    formats = ["%d/%m/%Y, %I:%M:%S %p", "%d/%m/%Y"]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return datetime.now()

def parse_data_upload_date(val):
    if not val: return "N/A"
    if isinstance(val, dict): val = val.get("end", "")
    try:
        dt = parse_invoice_date(val)
        return dt.strftime("%d/%m/%y")
    except:
        return "N/A"

def calculate_line_item(pricing, quantity=1):
    rate = float(pricing.get("FinalPrice", 0))
    igst_pct = float(pricing.get("IGST", 0))
    cgst_pct = float(pricing.get("CGST", 0))
    sgst_pct = float(pricing.get("SGST", 0))
    
    amount = rate * quantity
    tax_type = "IGST" if igst_pct > 0 else "CGST_SGST"
    
    igst_amount = round(amount * igst_pct / 100, 2)
    cgst_amount = round(amount * cgst_pct / 100, 2)
    sgst_amount = round(amount * sgst_pct / 100, 2)
    
    total = round(amount + igst_amount + cgst_amount + sgst_amount, 2)
    
    return {
        "rate": rate,
        "amount": amount,
        "tax_type": tax_type,
        "igst_pct": igst_pct, "igst_amount": igst_amount,
        "cgst_pct": cgst_pct, "cgst_amount": cgst_amount,
        "sgst_pct": sgst_pct, "sgst_amount": sgst_amount,
        "total": total
    }

def generate_consolidated_invoice_pdf(hospital_data, cases, date_from, date_to):
    html_template = f"""
    <html>
    <head>
        <style>
            @page {{ size: A4; margin: 1cm; }}
            body {{ font-family: Helvetica, sans-serif; font-size: 10pt; color: #333; }}
            .header {{ text-align: center; margin-bottom: 20px; }}
            .section {{ margin-bottom: 20px; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 10px; }}
            th, td {{ border: 1px solid #ccc; padding: 6px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            .total-row {{ font-weight: bold; background-color: #eee; }}
            .footer {{ margin-top: 30px; font-size: 8pt; color: #666; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>TAX INVOICE</h1>
            <p>(Consolidated Monthly Invoice)</p>
        </div>
        
        <div class="section">
            <table>
                <tr>
                    <td width="50%"><strong>Supplier:</strong><br>{SUPPLIER_DETAILS['name']}<br>{SUPPLIER_DETAILS['address']}<br>GSTIN: {SUPPLIER_DETAILS['gstin']}</td>
                    <td width="50%"><strong>Billed To:</strong><br>{hospital_data.get('HospitalName')}<br>{hospital_data.get('Address')}<br>GSTIN: {hospital_data.get('GST_UIN', 'N/A')}</td>
                </tr>
                <tr>
                    <td><strong>Invoice No:</strong> {hospital_data.get('InvoiceNumber', 'N/A')}<br><strong>Date:</strong> {datetime.now().strftime('%d/%m/%Y')}</td>
                    <td><strong>Billing Period:</strong> {date_from} to {date_to}</td>
                </tr>
            </table>
        </div>

        <div class="section">
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Patient ID / Name</th>
                        <th>Scan Date</th>
                        <th>Package</th>
                        <th>Rate</th>
                        <th>Tax</th>
                        <th>Total</th>
                    </tr>
                </thead>
                <tbody>
    """
    
    grand_subtotal = 0
    grand_tax = 0
    grand_total = 0
    
    for i, case in enumerate(cases):
        pricing = hospital_data.get("packageInfo", {}).get(str(case.get("packageID")), {})
        calc = calculate_line_item(pricing)
        
        tax_str = ""
        tax_amt = 0
        if calc["tax_type"] == "IGST":
            tax_str = f"IGST {calc['igst_pct']}%"
            tax_amt = calc["igst_amount"]
        else:
            tax_str = f"CGST {calc['cgst_pct']}% + SGST {calc['sgst_pct']}%"
            tax_amt = calc["cgst_amount"] + calc["sgst_amount"]

        html_template += f"""
                    <tr>
                        <td>{i+1}</td>
                        <td>{case.get('patientID')}<br>{case.get('patientName', 'N/A')}</td>
                        <td>{parse_data_upload_date(case.get('dateOfUpload'))}</td>
                        <td>{case.get('packageName', 'N/A')}</td>
                        <td>{calc['rate']:.2f}</td>
                        <td>{tax_str} ({tax_amt:.2f})</td>
                        <td>{calc['total']:.2f}</td>
                    </tr>
        """
        grand_subtotal += calc["amount"]
        grand_tax += tax_amt
        grand_total += calc["total"]

    tds_amount = round(grand_subtotal * 0.02, 2)
    final_payable = round(grand_total - tds_amount, 2)

    html_template += f"""
                </tbody>
                <tfoot>
                    <tr class="total-row">
                        <td colspan="4">TOTAL</td>
                        <td>{grand_subtotal:.2f}</td>
                        <td>{grand_tax:.2f}</td>
                        <td>{grand_total:.2f}</td>
                    </tr>
                    <tr>
                        <td colspan="6" style="text-align:right">Less: TDS (2% on Subtotal)</td>
                        <td>-{tds_amount:.2f}</td>
                    </tr>
                    <tr class="total-row">
                        <td colspan="6" style="text-align:right">NET PAYABLE</td>
                        <td>{final_payable:.2f}</td>
                    </tr>
                </tfoot>
            </table>
        </div>

        <div class="section">
            <p><strong>Bank Details:</strong><br>
            Bank: {SUPPLIER_DETAILS['bank_name']} | A/c: {SUPPLIER_DETAILS['account_no']} | IFSC: {SUPPLIER_DETAILS['ifsc']}</p>
        </div>

        <div class="footer">
            <p>This is a computer-generated invoice and does not require a physical signature.</p>
        </div>
    </body>
    </html>
    """
    
    # Save to temp file
    temp_pdf = os.path.join(tempfile.gettempdir(), f"{hospital_data.get('TenantID')}_consolidated_invoice.pdf")
    with open(temp_pdf, "wb") as f:
        pisa.CreatePDF(html_template, dest=f)
    
    return temp_pdf
