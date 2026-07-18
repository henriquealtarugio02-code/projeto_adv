import pdfplumber
import re
import streamlit as st

st.set_page_config(
    page_title="Leitor de Matrículas",
    page_icon="📄",
    layout="centered"
)

st.markdown("""
<style>
.stButton>button{
    width:100%;
    border-radius:10px;
    height:45px;
    font-size:18px;
}
</style>
""", unsafe_allow_html=True)

st.title("📄 Leitor de Matrículas")
st.write("Envie um arquivo PDF para extrair as informações.")

arquivo = st.file_uploader(
    "Selecione o PDF",
    type=["pdf"]
)

if arquivo:

    texto = ""

    with pdfplumber.open(arquivo) as pdf:
        for pagina in pdf.pages:
            conteudo = pagina.extract_text()
            if conteudo:
                texto += conteudo + "\n"

    texto = texto.lower()

    palavras_chave = {
        # Muito fortes
        "novo proprietário": 100,
        "novo proprietario": 100,
        "em favor de": 95,
        "registrado em nome de": 90,
        "passou a pertencer": 95,
        "passa a pertencer": 95,
        "fica pertencendo": 95,
        "vendeu a": 100,

        # Fortes
        "adquirente": 90,
        "venderam": 105,
        "vendido": 100,
        "vendeu": 95,
        "compra e venda": 100,
        "compra": 85,
        "alienou": 85,
        "transferiu": 85,
        "transfere": 85,
        "transmitiu": 85,
        "cedeu": 85,
        "cede": 85,
        "cessão": 85,
        "doou": 85,
        "doação": 85,
        "arrematação": 85,
        "adjudicação": 85,
        "partilha": 80,
        "inventário": 80,
        "herdeiro": 80,
        "herdeiros": 80,

        # Médias
        "proprietário": 65,
        "proprietaria": 70,
        "titular": 70,
        "domínio": 65,
        "usufruto": 60,
        "escritura pública": 60,

        # Fracas
        "transmitente": 20,
        "outorgado": 20,
        "outorgante": 15,
        "outorgaram": 15,
        "antigo proprietário": 10,
        "antigo proprietario": 10,
    }
    ocorrencias = []

    for palavra in palavras_chave:
        inicio = 0

        while True:
            indice = texto.find(palavra, inicio)

            if indice == -1:
                break

            ocorrencias.append((indice, palavra))
            inicio = indice + 1

    trecho = ""
    palavra_encontrada = "Nenhuma"

    if ocorrencias:
        ocorrencias.sort(key=lambda x: x[0])

        indice, palavra_encontrada = ocorrencias[-1]

        trecho = texto[indice:indice + 200]

    resultado = re.search(
        r"matr[ií]cula\s*(?:n[º°o.]*)?\s*([\d\.]+)",
        texto,
        re.IGNORECASE
    )

    matricula = ""

    if resultado:
        matricula = resultado.group(1)

    resultado = re.search(
        r"im[óo]vel:\s*(.*?)\.",
        texto,
        re.IGNORECASE | re.DOTALL
    )

    informacoes_imovel = ""

    if resultado:
        informacoes_imovel = resultado.group(1).strip()
        st.success("PDF processado com sucesso!")

    st.divider()

    st.subheader("📌 Última palavra-chave encontrada")
    st.info(palavra_encontrada)

    st.subheader("📄 Trecho encontrado")
    st.text_area(
        "Trecho",
        trecho,
        height=200
    )

    st.subheader("🔢 Matrícula")

    if matricula:
        st.code(matricula)
    else:
        st.error("Matrícula não encontrada.")

    st.subheader("🏠 Informações do imóvel")

    if informacoes_imovel:
        st.text_area(
            "Descrição",
            informacoes_imovel,
            height=180
        )
    else:
        st.error("Informações do imóvel não encontradas.")

    resultado_txt = f"""RELATÓRIO

Última palavra-chave:
{palavra_encontrada}

Matrícula:
{matricula}

Informações do imóvel:
{informacoes_imovel}

Trecho encontrado:
{trecho}
"""

    st.download_button(
        label="📥 Baixar relatório",
        data=resultado_txt,
        file_name="relatorio_matricula.txt",
        mime="text/plain"
    )