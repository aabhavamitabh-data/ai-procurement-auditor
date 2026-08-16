import os
import time
from typing import List

from dotenv import load_dotenv
from google import genai


from pydantic import BaseModel


class InvoiceItemExtraction(BaseModel):
    description: str
    quantity: float
    unit_price: float


class InvoiceExtraction(BaseModel):
    invoice_number: str
    supplier_name: str
    purchase_order_number: str | None
    invoice_date: str | None
    total_amount: float
    items: List[InvoiceItemExtraction]


load_dotenv()


client = genai.Client(
    vertexai=True,
    project=os.getenv("GOOGLE_CLOUD_PROJECT"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION"),
)


def extract_invoice_from_pdf(pdf_path: str) -> InvoiceExtraction:
    """
    Extract structured invoice data from an uploaded PDF.

    This function is intentionally separate from the audit agent.
    The extractor only extracts information present in the document.
    It does not make audit decisions.
    """

    start_time = time.perf_counter()

    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                {
                    "inline_data": {
                        "mime_type": "application/pdf",
                        "data": pdf_bytes,
                    }
                },
                """
                Extract the information from this invoice.

                Return only information that is actually present
                in the document.

                Do not invent missing values.

                Extract:
                - invoice number
                - supplier name
                - purchase order number
                - invoice date
                - total amount
                - every invoice line item
                - quantity
                - unit price
                """,
            ],
            config={
                "response_mime_type": "application/json",
                "response_schema": InvoiceExtraction,
            },
        )

        extraction = InvoiceExtraction.model_validate_json(
            response.text
        )

    except Exception as exc:
        raise RuntimeError(
            f"Invoice extraction failed: {exc}"
        ) from exc

    latency = time.perf_counter() - start_time

    print(
        f"[EXTRACTION] Completed in "
        f"{latency:.3f}s"
    )

    return extraction