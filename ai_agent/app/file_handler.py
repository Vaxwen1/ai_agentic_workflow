import io
import base64
from pypdf import PdfReader
import pandas as pd



async def decode_file(files):

    document_texts = []
    # image_payloads = []

    for f in files:
        file_bytes = await f.read();

        print(file_bytes)
    
        # A. Handle Plain Text, CSV, JSON, Code files
        if f.content_type.startswith("text/") or f.filename.endswith((".txt", ".csv", ".json", ".md", ".py")):
            try:
                text_content = file_bytes.decode("utf-8")
                document_texts.append(f"--- ATTACHED FILE: {f.filename} ---\n{text_content}\n--- END OF FILE ---")
            except UnicodeDecodeError:
                print(f"Could not decode text file: {f.filename}")

        elif f.filename.endswith((".xls", ".xlsx")):
            try:
                df = pd.read_excel(io.BytesIO(file_bytes))
                document_texts.append(f"--- ATTACHED: {f.filename} ---\n{df.to_markdown(index=False)}\n--- END OF FILE ---")
            except UnicodeDecodeError:
                print(f"Could not decode text file: {f.filename}")

        # B. Handle PDF Documents
        elif f.content_type == "application/pdf" or f.filename.endswith(".pdf"):
            try:
                pdf_reader = PdfReader(io.BytesIO(file_bytes))
                extracted_pdf_text = "\n".join([page.extract_text() for page in pdf_reader.pages if page.extract_text()])
                document_texts.append(f"--- ATTACHED PDF: {f.filename} ---\n{extracted_pdf_text}\n--- END OF PDF ---")
            except Exception as e:
                print(f"Error parsing PDF {f.filename}: {e}")

        # # C. Handle Images (for Vision LLMs)
        # elif f.content_type.startswith("image/"):
        #     b64_image = base64.b64encode(file_bytes).decode("utf-8")
        #     image_payloads.append({
        #         "type": "image_url",
        #         "image_url": {"url": f"data:{f.content_type};base64,{b64_image}"}
        #     })
    
    if not document_texts:
        return

    combined_context = "\n\n".join(document_texts)
    
    return combined_context

