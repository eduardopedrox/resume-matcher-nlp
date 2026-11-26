import io
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from pypdf import PdfReader

from database import SessionLocal, Candidato
from comparador import comparar, palavras_em_comum, projetar_pca

import os
import secrets
from fastapi import Depends, Header

from collections import Counter
from datetime import datetime, timedelta

from opcoes import AREAS, NIVEIS, ESCOLARIDADES, MODALIDADES, ESTADOS
from dataset_uci import projetar_pca_uci


app = FastAPI(title="TalentMatch")

SENHA_RECRUTADOR = os.getenv("SENHA_RECRUTADOR", "talentmatch123")


def exigir_senha(x_senha: str = Header(default="")):
    if not secrets.compare_digest(x_senha.encode(), SENHA_RECRUTADOR.encode()):
        raise HTTPException(401, "Senha incorreta.")


@app.post("/login", dependencies=[Depends(exigir_senha)])
def login():
    return {"ok": True}


def ler_pdf(conteudo: bytes) -> str:
    leitor = PdfReader(io.BytesIO(conteudo))
    return "\n".join((pagina.extract_text() or "") for pagina in leitor.pages).strip()


@app.post("/candidatos")
async def cadastrar(
    nome: str = Form(...),
    email: str = Form(...),
    telefone: str = Form(""),
    estado: str = Form(...),
    cidade: str = Form(...),
    area: str = Form(...),
    nivel: str = Form(...),
    escolaridade: str = Form(...),
    modalidade: str = Form(...),
    curriculo: UploadFile = File(...),
):
    if (area not in AREAS or nivel not in NIVEIS or escolaridade not in ESCOLARIDADES
            or modalidade not in MODALIDADES or estado not in ESTADOS or not cidade.strip()):
        raise HTTPException(400, "Escolha as opções das listas em todos os campos.")

    if not curriculo.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Envie o currículo em PDF.")

    texto = ler_pdf(await curriculo.read())
    if not texto:
        raise HTTPException(400, "Não consegui ler texto desse PDF (pode ser imagem escaneada).")

    db = SessionLocal()
    try:
        candidato = Candidato(
            nome=nome, email=email, telefone=telefone,
            estado=estado, cidade=cidade.strip(), area=area,
            nivel=nivel, escolaridade=escolaridade, modalidade=modalidade,
            texto_curriculo=texto,
        )
        db.add(candidato)
        db.commit()
        return {"id": candidato.id, "mensagem": "Cadastro realizado!"}
    finally:
        db.close()

def filtrar(candidatos, area, cidade):
    if area.strip():
        candidatos = [c for c in candidatos if area.strip().lower() in (c.area or "").lower()]
    if cidade.strip():
        candidatos = [c for c in candidatos if cidade.strip().lower() in (c.cidade or "").lower()]
    return candidatos

@app.post("/ranking", dependencies=[Depends(exigir_senha)])
def ranking(
    vaga: str = Form(...),
    area: str = Form(""),
    cidade: str = Form(""),
    limite: int = Form(0),
):
    db = SessionLocal()
    try:
        candidatos = filtrar(db.query(Candidato).all(), area, cidade)

        if not candidatos:
            return []

        por_id = {c.id: c for c in candidatos}
        textos = {c.id: c.texto_curriculo for c in candidatos}
        resultado = comparar(vaga, textos)  # cosseno

        if limite > 0:
            resultado = resultado[:limite]

        return [
            {
                "id": i,
                "nome": por_id[i].nome,
                "area": por_id[i].area,
                "cidade": por_id[i].cidade,
                "email": por_id[i].email,
                "telefone": por_id[i].telefone,
                "score": score,
                "palavras": palavras_em_comum(vaga, por_id[i].texto_curriculo),
                "trecho": por_id[i].texto_curriculo[:500],
            }
            for i, score in resultado
        ]
    finally:
        db.close()

@app.post("/pca", dependencies=[Depends(exigir_senha)])
def pca(vaga: str = Form(...), area: str = Form(""), cidade: str = Form("")):
    db = SessionLocal()
    try:
        candidatos = filtrar(db.query(Candidato).all(), area, cidade)
        por_id = {c.id: c for c in candidatos}
        resultado = projetar_pca(vaga, {c.id: c.texto_curriculo for c in candidatos})
        if not resultado:
            return None

        for p in resultado["candidatos"]:
            c = por_id[p["id"]]
            p["nome"] = c.nome
            p["area"] = c.area
        return resultado
    finally:
        db.close()

@app.get("/candidatos", dependencies=[Depends(exigir_senha)])
def listar():
    db = SessionLocal()
    try:
        candidatos = db.query(Candidato).order_by(Candidato.criado_em.desc()).all()
        return [
            {
                "id": c.id,
                "nome": c.nome,
                "email": c.email,
                "telefone": c.telefone,
                "cidade": c.cidade,
                "area": c.area,
                "criado_em": c.criado_em.strftime("%d/%m/%Y"),
            }
            for c in candidatos
        ]
    finally:
        db.close()


@app.delete("/candidatos/{candidato_id}", dependencies=[Depends(exigir_senha)])
def excluir(candidato_id: int):
    db = SessionLocal()
    try:
        candidato = db.get(Candidato, candidato_id)
        if not candidato:
            raise HTTPException(404, "Candidato não encontrado.")
        db.delete(candidato)
        db.commit()
        return {"mensagem": "Candidato excluído."}
    finally:
        db.close()

@app.get("/estatisticas", dependencies=[Depends(exigir_senha)])
def estatisticas():
    db = SessionLocal()
    try:
        candidatos = db.query(Candidato).all()

        areas = Counter(c.area for c in candidatos if c.area)
        cidades = Counter(f"{c.cidade} - {c.estado}" for c in candidatos if c.cidade and c.estado)

        semana = datetime.utcnow() - timedelta(days=7)
        novos = sum(1 for c in candidatos if c.criado_em and c.criado_em >= semana)

        return {
            "total": len(candidatos),
            "novos_semana": novos,
            "total_areas": len(areas),
            "total_cidades": len(cidades),
            "areas": [{"nome": n, "qtd": q} for n, q in areas.most_common(5)],
            "cidades": [{"nome": n, "qtd": q} for n, q in cidades.most_common(5)],
        }
    finally:
        db.close()
        
@app.get("/pca-uci", dependencies=[Depends(exigir_senha)])
def pca_uci():
    return projetar_pca_uci()

@app.get("/opcoes")
def opcoes():
    return {
        "areas": AREAS,
        "niveis": NIVEIS,
        "escolaridades": ESCOLARIDADES,
        "modalidades": MODALIDADES,
        "estados": ESTADOS,
    }
app.mount("/", StaticFiles(directory="static", html=True), name="static")