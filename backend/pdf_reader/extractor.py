import fitz  # PyMuPDF

def extrair_texto(pdf_bytes):
    """
    Extrai texto de um arquivo PDF recebido em bytes.
    """
    try:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            texto = ""
            for pagina in doc:
                texto += pagina.get_text()
        return texto
    except Exception as e:
        return f"Erro ao processar PDF: {str(e)}"