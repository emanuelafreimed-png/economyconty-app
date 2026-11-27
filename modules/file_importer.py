import pandas as pd
import io
from typing import Optional

def load_file(uploaded_file) -> Optional[pd.DataFrame]:
    """Carrega um arquivo enviado via Streamlit e devolve um DataFrame normalizado.

    Suporta os formatos mais comuns usados para extratos bancários:
    - CSV (qualquer separador `;`, `,` ou `\t`)
    - Excel (`.xlsx`, `.xls`)
    - JSON (lista de objetos ou orientação "records")

    Estratégia de leitura:
    1. Detecta a extensão do nome do arquivo.
    2. Para CSV/TSV tenta diferentes combinações de codificação e separador,
       pulando até duas linhas de cabeçalho caso exista metadata.
    3. Normaliza nomes de colunas para lower‑case e remove espaços.
    4. Converte valores monetários que utilizam vírgula decimal para ponto decimal.
    5. Converte a coluna de data (se existir) para ``datetime`` via ``pd.to_datetime``.
    Caso nenhuma estratégia funcione, retorna ``None``.
    """
    name = uploaded_file.name.lower()
    # Leitura de arquivos Excel
    if name.endswith(('.xlsx', '.xls')):
        try:
            df = pd.read_excel(uploaded_file)
            return _normalize_dataframe(df)
        except Exception as e:
            print(f"Erro ao ler Excel: {e}")
            return None
    # Leitura de JSON
    if name.endswith('.json'):
        try:
            df = pd.read_json(uploaded_file)
            return _normalize_dataframe(df)
        except Exception as e:
            print(f"Erro ao ler JSON: {e}")
            return None
    # Tratamento genérico para CSV / texto
    try:
        content_bytes = uploaded_file.getvalue()
    except Exception:
        # Se o objeto já for um caminho ou buffer
        content_bytes = uploaded_file.read()
    # Tentativas de encodificação e separador
    for enc in ['utf-8-sig', 'latin-1', 'cp1252', 'utf-8', 'iso-8859-1']:
        for sep in [';', ',', '\t']:
            for skip in [0, 1, 2]:
                try:
                    df = pd.read_csv(
                        io.BytesIO(content_bytes),
                        sep=sep,
                        encoding=enc,
                        skiprows=skip,
                        engine='python'
                    )
                    if len(df.columns) >= 2 and len(df) > 0:
                        cols = " ".join([str(c).lower() for c in df.columns])
                        if any(k in cols for k in ['data', 'lan', 'desc', 'valor', 'r$']):
                            return _normalize_dataframe(df)
                except Exception:
                    continue
    # Último fallback: deixar pandas tentar adivinhar
    try:
        df = pd.read_csv(io.BytesIO(content_bytes), engine='python')
        return _normalize_dataframe(df)
    except Exception as e:
        print(f"Falha genérica ao ler CSV: {e}")
        return None

def _normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza nomes de colunas e tipos de dados.
    - Colunas são convertidas para lower‑case e espaços/underscores são removidos.
    - Valores monetários com vírgula são trocados por ponto.
    - Coluna de data (se encontrada) é convertida para ``datetime``.
    """
    df.columns = [str(c).strip().lower().replace(' ', '_') for c in df.columns]
    for col in df.select_dtypes(include=['object']).columns:
        if df[col].astype(str).str.contains(r'\d+[.,]\d{2}').any():
            df[col] = df[col].astype(str).str.replace('.', '', regex=False)
            df[col] = df[col].astype(str).str.replace(',', '.', regex=False)
            try:
                df[col] = pd.to_numeric(df[col], errors='ignore')
            except Exception:
                pass
    for col in df.columns:
        if 'data' in col:
            try:
                df[col] = pd.to_datetime(df[col], dayfirst=True, errors='coerce')
            except Exception:
                pass
    return df
