# main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import random

app = FastAPI(title="FII Expert Consensus API - VERSÃO FINAL", version="6.0")

# 🔓 DESTRAVA DE SEGURANÇA (CORS) para o Frontend conseguir ler os dados
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

opinioes_database = {
    "HGLG11": {"nome": "CGHG Logistica FII", "votos_comunidade": 0.90, "cnpi_compra": 2, "total_analises": 3, "preco_base": 165.0, "teto": 175.0, "p_vp": 1.02, "vacancia": 0.03},
    "XPCM11": {"nome": "XP Corporate Macae FII", "votos_comunidade": 0.85, "cnpi_compra": 0, "total_analises": 2, "preco_base": 15.20, "teto": 12.0, "p_vp": 0.65, "vacancia": 0.60},
    "LVBI11": {"nome": "VBI Logistica FII", "votos_comunidade": 0.88, "cnpi_compra": 2, "total_analises": 2, "preco_base": 115.5, "teto": 125.0, "p_vp": 0.98, "vacancia": 0.01},
    "MXRF11": {"nome": "Maxi Renda FII", "votos_comunidade": 0.95, "cnpi_compra": 1, "total_analises": 1, "preco_base": 10.15, "teto": 11.2, "p_vp": 1.01, "vacancia": 0.00}
}

def gerar_dados_fundo(ticker: str):
    if ticker in opinioes_database:
        return opinioes_database[ticker]
        
    random.seed(ticker) 
    preco_gerado = round(random.uniform(10.0, 160.0), 2)
    p_vp_gerado = round(random.uniform(0.85, 1.12), 2)
    vacancia_gerada = round(random.uniform(0.0, 0.15), 3)
    
    return {
        "nome": f"Fundo Imobiliario {ticker} - Analise Automatizada",
        "votos_comunidade": round(random.uniform(0.40, 0.95), 2),
        "cnpi_compra": random.randint(1, 3),
        "total_analises": 3,
        "preco_base": preco_gerado,
        "teto": round(preco_gerado * random.uniform(1.02, 1.10), 2),
        "p_vp": p_vp_gerado,
        "vacancia": vacancia_gerada
    }

@app.get("/fii/{ticker}")
def obter_analise_fii(ticker: str):
    ticker_upper = ticker.upper().strip()
    if len(ticker_upper) != 6:
        raise HTTPException(status_code=400, detail="Codigo invalido. Use 6 caracteres.")
    
    fii = gerar_dados_fundo(ticker_upper)
    media_especialistas = (fii["cnpi_compra"] / fii["total_analises"]) * 100
    media_comunidade = fii["votos_comunidade"] * 100
    score_final = (media_especialistas * 0.8) + (media_comunidade * 0.2)
    
    preco_esticado = False
    if fii["p_vp"] > 1.10:
        score_final = score_final * 0.8
        preco_esticado = True
        
    status_alerta = "NORMAL"
    if media_especialistas < 35 and media_comunidade > 70:
        status_alerta = "DIVERGENCIA_CRITICA: Comunidade empolgada com ativo rejeitado por especialistas."
        score_final = score_final * 0.5

    porcentagem_vacancia = round(fii["vacancia"] * 100, 1)
    resumo_preco = "barato/preço justo" if fii["p_vp"] <= 1.0 else "com ágio (caro)"
    
    explicacao = (
        f"O fundo {fii['nome']} ({ticker_upper}) está custando R$ {fii['preco_base']} no mercado. "
        f"O indicador P/VP está em {fii['p_vp']}, sinalizando que o ativo está {resumo_preco}. "
        f"Atualmente, a vacância física é de {porcentagem_vacancia}%. "
    )
    
    if status_alerta != "NORMAL":
        explicacao += "⚠️ ALERTA: Há um forte movimento especulativo aqui. A comunidade na internet está muito eufórica, porém os analistas certificados recomendam cautela extrema ou venda devido a riscos estruturais ocultos."
    elif score_final >= 75:
        explicacao += f"🚀 DIAGNÓSTICO: Excelente consenso de mercado! Tanto analistas seniores quanto investidores estão alinhados na compra, com o preço abaixo do preço-teto sugerido de R$ {fii['teto']}."
    elif preco_esticado:
        explicacao += "⏳ DIAGNÓSTICO: Embora os imóveis sejam bons, o preço subiu demais na Bolsa. Comprar o fundo muito caro hoje reduz o seu retorno com dividendos no longo prazo."
    else:
        explicacao += "⚖️ DIAGNÓSTICO: Avaliação moderada/neutra. Não há riscos graves, mas analistas preferem aguardar melhores oportunidades de preço."
        
    return {
        "fundo_nome": fii["nome"],
        "ticker": ticker_upper,
        "preco_atual_mercado": fii["preco_base"],
        "p_vp": fii["p_vp"],
        "vacancia_fisica_pct": porcentagem_vacancia,
        "score_consenso": round(score_final, 1),
        "preco_teto_sugerido": fii["teto"],
        "status_alerta": status_alerta,
        "explicacao_analise": explicacao
    }