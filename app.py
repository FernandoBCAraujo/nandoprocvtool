import streamlit as st
import pandas as pd
import io

# Configuração da página
st.set_page_config(page_title="NandoTools - PROCV Web", layout="wide")

st.title("📂 PROCV Web Personalizado")
st.markdown("""
Esta ferramenta realiza o cruzamento de dois arquivos (CSV ou Excel) de forma manual, 
simulando o PROCV/VLOOKUP, mas com maior flexibilidade.
""")

# Colunas para organizar os uploads
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("1. Tabela Principal")
    file1 = st.file_uploader("Arquivo base (onde os dados entrarão)", type=['csv', 'xlsx', 'xls'], key="file1")

with col_b:
    st.subheader("2. Tabela de Referência")
    file2 = st.file_uploader("Arquivo de busca (onde os dados estão)", type=['csv', 'xlsx', 'xls'], key="file2")

def load_data(file):
    if file.name.endswith('.csv'):
        return pd.read_csv(file)
    else:
        return pd.read_excel(file)

if file1 and file2:
    # Carregamento dos dados
    df_main = load_data(file1)
    df_ref = load_data(file2)

    st.divider()
    
    # Interface para escolha das chaves
    st.subheader("🔗 Mapeamento de Colunas")
    c1, c2 = st.columns(2)
    
    with c1:
        key_main = st.selectbox("Identificador na Tabela Principal:", df_main.columns)
    with c2:
        key_ref = st.selectbox("Identificador na Tabela de Referência:", df_ref.columns)

    # Escolha de quais colunas da tabela de referência o usuário quer trazer
    cols_to_bring = st.multiselect(
        "Selecione as colunas da Referência que deseja adicionar à Principal:",
        [c for c in df_ref.columns if c != key_ref]
    )

    if st.button("Executar Cruzamento de dados"):
        if not cols_to_bring:
            st.warning("Selecione pelo menos uma coluna para trazer da tabela de referência.")
        else:
            # Selecionamos apenas a chave e as colunas desejadas da tabela de referência
            df_ref_filtered = df_ref[[key_ref] + cols_to_bring]
            
            # O 'left join' preserva tudo da principal e traz o que encontrar na referência
            resultado = pd.merge(
                df_main, 
                df_ref_filtered, 
                left_on=key_main, 
                right_on=key_ref, 
                how='left'
            )

            # Se as chaves tiverem nomes diferentes, o pandas mantém ambas. 
            # Podemos remover a chave duplicada da referência para limpar o df.
            if key_main != key_ref:
                resultado = resultado.drop(columns=[key_ref])

            st.success("Cruzamento concluído com sucesso!")
            # Criamos uma cópia para exibição com o índice ajustado
            df_exibicao = resultado.head(10).copy()
            df_exibicao.index = df_exibicao.index + 1

            st.dataframe(df_exibicao)

            st.divider()
            st.subheader("📥 Baixar Resultado")
            
            # Criamos duas colunas para os botões de download
            btn_col1, btn_col2 = st.columns(2)

            with btn_col1:
                # Preparação para Excel
                output_excel = io.BytesIO()
                with pd.ExcelWriter(output_excel, engine='openpyxl') as writer:
                    resultado.to_excel(writer, index=False)
                
                st.download_button(
                    label="Baixar em Excel (.xlsx)",
                    data=output_excel.getvalue(),
                    file_name="resultado_procv.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

            with btn_col2:
                # Preparação para CSV
                # O parâmetro index=False evita que o pandas crie uma coluna extra com os números das linhas
                output_csv = resultado.to_csv(index=False).encode('utf-8-sig') # utf-8-sig garante compatibilidade com Excel
                
                st.download_button(
                    label="Baixar em CSV (.csv)",
                    data=output_csv,
                    file_name="resultado_procv.csv",
                    mime="text/csv",
                    use_container_width=True
                
            )