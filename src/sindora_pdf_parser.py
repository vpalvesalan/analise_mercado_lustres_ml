import re
import pdfplumber
import pandas as pd
import os


# -----------------------------
# REGEX HELPERS
# -----------------------------
def parse_money(value):
    if not value:
        return None
    value = value.replace("R$", "").replace(".", "").replace(",", ".").strip()
    try:
        return float(value)
    except:
        return None


def extract_numeric(text):
    match = re.search(r"(\d+)", text)
    return int(match.group(1)) if match else None


def extract_ipi(text):
    match = re.search(r"(\d+,\d+)%", text)
    return float(match.group(1).replace(",", ".")) if match else None


def extract_measures(description):
    """Extrai Φ, CM, W, LM, E14, G9 etc."""
    match = re.search(r"(Φ[^ \n]+.*)", description)
    return match.group(1).strip() if match else None


# -----------------------------
# PARSE DE UM BLOCO INDIVIDUAL
# -----------------------------
def parse_item_block(block):
    lines = [l.strip() for l in block.split("\n") if l.strip()]

    # Nº + Código (ex: "1 DCD06637")
    header = lines[0]
    code = header.split(" ")[1].strip()

    # Descrição geral + medidas
    desc_lines = []
    price_line = None
    for ln in lines[1:]:
        if "R$" in ln:
            price_line = ln
            break
        desc_lines.append(ln)

    descricao = " ".join(desc_lines)
    peso = extract_measures(descricao)

    # Preços
    custo = parse_money(re.search(r"R\$ ?[\d\.,]+", price_line).group())
    preco_final = parse_money(re.findall(r"R\$ ?[\d\.,]+", price_line)[1])
    ipi = extract_ipi(price_line)

    # Estoque → sempre o último número do bloco
    estoque = extract_numeric(lines[-1])

    return {
        "codigo": code,
        "descricao": descricao,
        "peso_detalhe": peso,
        "custo": custo,
        "ipi": ipi,
        "preco": preco_final,
        "estoque": estoque,
    }


# -----------------------------
# PARSE COMPLETO DO PDF
# -----------------------------
def extrair_tabela_pdf(caminho_pdf):
    print(f"\n🔍 Lendo PDF: {caminho_pdf}")

    with pdfplumber.open(caminho_pdf) as pdf:
        print(f" - Páginas detectadas: {len(pdf.pages)}")
        texto = "\n".join(page.extract_text() for page in pdf.pages)

    print(" - PDF convertido para texto.")

    # Quebra por itens numerados (1 xxx ... 2 yyy ...)
    blocos = re.split(r"\n(?=\d+ [A-Z0-9]{5,})", texto)
    print(f" - Blocos identificados: {len(blocos)}")

    resultados = []
    for i, bloco in enumerate(blocos, start=1):
        if re.match(r"^\d+ [A-Z0-9]{5,}", bloco.strip()):
            print(f"   > Processando item {i}")
            resultados.append(parse_item_block(bloco))
        else:
            print(f"   - Ignorado bloco {i} (não contém item válido)")

    print(" - Extração concluída.\n")
    return pd.DataFrame(resultados)


def main():
    caminho_pdf = "data/tabela_sindora.pdf"
    caminho_saida = "data/tabela_sindora.xlsx"

    print("\n🚀 Iniciando extração da tabela Sindora...")
    print(f"📂 PDF de entrada: {caminho_pdf}")
    print(f"📄 Saída esperada: {caminho_saida}\n")

    df = extrair_tabela_pdf(caminho_pdf)

    print("💾 Salvando arquivo Excel...")
    df.to_excel(caminho_saida, index=False)

    print(f"\n✅ Arquivo gerado com sucesso em: {caminho_saida}")
    print(f"🔢 Linhas extraídas: {len(df)}")


if __name__ == "__main__":
    print("\n📌 Working Directory:")
    print(os.getcwd())
    main()
