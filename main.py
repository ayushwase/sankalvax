from gmail_service import get_po_email_and_pdf
from pdf_parser import extract_text_from_pdf
from openai_service import generate_so_from_po
from netsuite_service import NetSuiteService  # ✅ add this

def main():
    print("🚀 Starting PO → SO Flow...")

    # Step 1: Fetch email + PDF
    email_body, pdf_data = get_po_email_and_pdf()
    if not email_body or not pdf_data:
        print("❌ Failed to get email or PDF.")
        return

    # Step 2: Extract text from PDF
    pdf_text = extract_text_from_pdf(pdf_data)
    print("📄 Extracted PDF Text:\n", pdf_text[:500])  # Preview

    # Step 3: Call OpenAI API
    sales_order_json = generate_so_from_po(email_body, pdf_text)
    if not sales_order_json:
        print("❌ OpenAI did not return a valid Sales Order.")
        return

    print("✅ Transformed SO JSON:\n", sales_order_json)

    # Step 4: Send to NetSuite
    try:
        netSuite = NetSuiteService()
        netSuite.create_sales_order(sales_order_json)
    except Exception as e:
        print("❌ NetSuite push failed:")
        print(e)

if __name__ == "__main__":
    main()
