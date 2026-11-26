# 🎯 TalentMatch

Sistema de banco de talentos que compara **currículos** com a **descrição de uma vaga** usando processamento de texto (TF-IDF) e **similaridade do cosseno**, e mostra os candidatos ordenados por compatibilidade.

O projeto tem duas interfaces:

- **TalentMatch (FastAPI + site em HTML/CSS/JS)**: candidatos se cadastram enviando o currículo em PDF e o recrutador, com senha, busca os melhores talentos.
- **Comparador de Currículos (Streamlit)**: versão simples que compara currículos `.txt` da pasta `curriculos/`.

## ✨ Funcionalidades

**Para o candidato**
- Cadastro com nome, e-mail, telefone, área, nível, escolaridade e modalidade de trabalho
- Estado e cidade com lista de municípios do IBGE
- Upload do currículo em PDF (o texto é extraído automaticamente)

**Para o recrutador** (acesso protegido por senha)
- Ranking de candidatos por compatibilidade com a vaga, com medidor colorido (alta, média e baixa)
- Palavras da vaga encontradas em cada currículo
- Filtros por área e cidade e limite de resultados (Top 3, 5 ou 10)
- 📊 **Mapa dos currículos (PCA)**: projeta a vaga e os candidatos em 2 dimensões, com cores por área
- Painel com total de candidatos, novos na semana, áreas e cidades mais comuns
- Lista de cadastrados com opção de excluir
- Tema claro e escuro

## 🧠 Como funciona

1. O texto da vaga e dos currículos é transformado em vetores com **TF-IDF** (ignorando palavras comuns como "de", "para", "com").
2. A compatibilidade é a **similaridade do cosseno** entre o vetor da vaga e o de cada currículo (de 0 a 100%).
3. Para o mapa, os vetores são padronizados com `StandardScaler` e reduzidos a 2 componentes com **PCA** (`n_components=2`). Quanto mais perto da ★ (vaga), mais parecido o currículo. Os eixos mostram a variância explicada por cada componente.

O mapa PCA precisa de pelo menos 2 candidatos (além da vaga).

## 🛠️ Tecnologias

- Python
- FastAPI
- SQLAlchemy (SQLite por padrão, PostgreSQL opcional)
- scikit-learn (TF-IDF, cosseno, StandardScaler e PCA)
- pypdf
- Streamlit
- HTML, CSS e JavaScript puros

## 📁 Estrutura

```
resume-matcher-nlp/
├── main.py            # API FastAPI e rotas
├── comparador.py      # TF-IDF, cosseno, palavras em comum e PCA
├── database.py        # Modelo Candidato e conexão com o banco
├── opcoes.py          # Listas padronizadas (áreas, níveis, estados...)
├── app.py             # Versão Streamlit
├── static/
│   └── index.html     # Site do candidato e do recrutador
├── curriculos/        # Currículos .txt usados pela versão Streamlit
├── .streamlit/
│   └── config.toml    # Tema do Streamlit
└── requirements.txt
```

## 🚀 Como rodar

```bash
# 1. Clonar o repositório
git clone https://github.com/eduardopedrox/resume-matcher-nlp.git
cd resume-matcher-nlp

# 2. Instalar as dependências
pip install -r requirements.txt
```

**Site completo (FastAPI):**

```bash
uvicorn main:app --reload
```

Acesse http://localhost:8000.

**Versão Streamlit:**

```bash
streamlit run app.py
```

## ⚙️ Variáveis de ambiente

| Variável | Descrição | Padrão |
|---|---|---|
| `SENHA_RECRUTADOR` | Senha da área do recrutador | `talentmatch123` |
| `DATABASE_URL` | URL do banco de dados | `sqlite:///banco_talentos.db` |

> ⚠️ Troque a senha padrão antes de publicar o sistema.

## 🔌 Rotas da API

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| POST | `/candidatos` | Público | Cadastra candidato com currículo em PDF |
| GET | `/opcoes` | Público | Listas de áreas, níveis, escolaridades etc. |
| POST | `/login` | Recrutador | Valida a senha |
| POST | `/ranking` | Recrutador | Ranking de candidatos por compatibilidade |
| POST | `/pca` | Recrutador | Pontos do mapa PCA (vaga e candidatos) |
| GET | `/candidatos` | Recrutador | Lista os candidatos cadastrados |
| DELETE | `/candidatos/{id}` | Recrutador | Exclui um candidato |
| GET | `/estatisticas` | Recrutador | Dados do painel |

As rotas do recrutador exigem o cabeçalho `X-Senha`.

## 👤 Autor

**Eduardo Nogueira**
- GitHub: [@eduardopedrox](https://github.com/eduardopedrox)
- LinkedIn: [eduardo-nogueira-812588216](https://www.linkedin.com/in/eduardo-nogueira-812588216)
