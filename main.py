import textract
import pdfplumber


PDF_PATH = 'C:\\Users\\Kayla.Rossi\\AzureDev\\pdfReader\\data\\3 - Milford Ashley Furniture - Site Plans 1.16.26.pdf'

## gather sequential page number and page size in width and height
def extract_pdf_info(pdf_path):
    pdf_info = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_number = page.page_number
            width = page.width
            height = page.height
            pdf_info.append((page_number, width, height))
    return pdf_info

print(extract_pdf_info(PDF_PATH))


def extract_cover_data(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        cover_page = pdf.pages[0]
        text = cover_page.extract_text()

    output = text.lower().find("site plan")
    # Look for site plan and words around it i.e. Proposed Site plan
    if output != -1:
        print("Site plan found on cover page.")
    else:
        print("Site plan not found on cover page.")
    return True

extract_cover_data(PDF_PATH)

def find_text_pages(pdf_path, search_term):
    with pdfplumber.open(pdf_path) as pdf:
        found_pages = []
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if text and search_term.lower() in text.lower():
                found_pages.append(i)
        if found_pages:
            print(f'"{search_term}" found on page(s): {found_pages}')
        else:
            print(f'"{search_term}" not found in PDF.')

find_text_pages(PDF_PATH, "site plan")

# site plan sheet have legend

# Visualize detected table cell boundaries using pdfplumber's find_tables()
# with pdfplumber.open(PDF_PATH) as pdf:
#     page = pdf.pages[0]
#     tables = page.find_tables()
#     im = page.to_image()
#     for table in tables:
#         for cell in table.cells:
#             im = im.draw_rect(cell, stroke="blue", fill=None)
#     im.save("table_debug.png")

# with pdfplumber.open(PDF_PATH) as pdf:
#     page = pdf.pages[0]
#     table = page.extract_tables(table_settings={"vertical_strategy": "text", "horizontal_strategy": "text"})
    
# print(table)
