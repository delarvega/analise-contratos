import json
import os
import sys

def analisar_clausulas(texto):
    # Ajusta o caminho para ser compatível com PyInstaller
    if hasattr(sys, '_MEIPASS'):
        json_path = os.path.join(sys._MEIPASS, "database", "clausulas.json")
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        json_path = os.path.join(base_path, "database", "clausulas.json")
    
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            clausulas = json.load(f)
    except Exception as e:
        return [{"termo": "Erro", "descricao": f"Não foi possível carregar a base de dados: {str(e)}"}]

    alertas = []
    texto_lower = texto.lower()
    
    for item in clausulas:
        if item["termo"].lower() in texto_lower:
            alertas.append({
                "termo": item["termo"],
                "descricao": item["descricao"]
            })
            
    return alertas