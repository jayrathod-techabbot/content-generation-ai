import markdown
from xhtml2pdf import pisa
from io import BytesIO


def markdown_to_pdf(markdown_content: str) -> bytes:
    # Convert markdown to HTML first
    html_content = markdown.markdown(markdown_content)

    # We create a simple complete HTML doc with some basic styling
    full_html = f"""
    <html>
    <head>
        <style>
            @page {{
                size: a4 portrait;
                margin: 2cm;
            }}
            body {{
                font-family: Helvetica, Arial, sans-serif;
                font-size: 11pt;
            }}
            h1, h2, h3, h4 {{
                color: #2c3e50;
                margin-top: 15px;
                margin-bottom: 10px;
            }}
            code {{
                font-family: Courier, monospace;
                background-color: #f8f9fa;
                padding: 2px 4px;
                border-radius: 4px;
            }}
            pre code {{
                display: block;
                padding: 10px;
                white-space: pre-wrap;
            }}
            blockquote {{
                border-left: 4px solid #ccc;
                padding-left: 10px;
                color: #666;
            }}
        </style>
    </head>
    <body>
        <div style="text-align: right; color: #888; font-size: 10pt; margin-bottom: 20px;">
            Content Generation Engine Export
        </div>
        {html_content}
    </body>
    </html>
    """

    # Create PDF
    result = BytesIO()
    pisa_status = pisa.CreatePDF(src=full_html, dest=result)

    if pisa_status.err:
        raise Exception("Error rendering PDF")

    return result.getvalue()
