"""Constrói a apresentação executiva em PowerPoint com design moderno.

Uso: python3.11 src/build_pptx.py

Saída: docs/apresentacao_executiva.pptx (16:9, paleta corporativa)
"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
OUT = ROOT / "docs" / "apresentacao_executiva.pptx"
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(0x0E, 0x2A, 0x47)
TEAL = RGBColor(0x1F, 0x77, 0xB4)
ORANGE = RGBColor(0xED, 0x7D, 0x31)
GREEN = RGBColor(0x4C, 0xAF, 0x50)
RED = RGBColor(0xC0, 0x00, 0x00)
GRAY = RGBColor(0x59, 0x59, 0x59)
LIGHT_GRAY = RGBColor(0xE6, 0xE6, 0xE6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG = RGBColor(0xF5, 0xF7, 0xFA)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def add_bg(slide, color=WHITE):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    bg.shadow.inherit = False
    return bg


def add_rect(slide, x, y, w, h, color, line=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if not line:
        shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def add_text(slide, x, y, w, h, text, *, size=18, bold=False, color=NAVY,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Calibri"):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def add_header(slide, title, subtitle=None, accent_color=TEAL):
    add_rect(slide, 0, 0, SW, Inches(0.06), accent_color)
    add_rect(slide, 0, Inches(0.06), Inches(0.4), Inches(0.6), accent_color)
    add_text(slide, Inches(0.6), Inches(0.18), Inches(12), Inches(0.5),
             title, size=22, bold=True, color=NAVY)
    if subtitle:
        add_text(slide, Inches(0.6), Inches(0.65), Inches(12), Inches(0.35),
                 subtitle, size=12, color=GRAY)
    add_rect(slide, Inches(0.6), Inches(1.05), Inches(12), Emu(15240), LIGHT_GRAY)


def add_footer(slide, page, total):
    add_text(slide, Inches(0.4), Inches(7.15), Inches(8), Inches(0.3),
             "Tech Challenge Fase 1 case Olist E commerce",
             size=9, color=GRAY)
    add_text(slide, Inches(11.5), Inches(7.15), Inches(1.5), Inches(0.3),
             f"{page} de {total}", size=9, color=GRAY, align=PP_ALIGN.RIGHT)


def slide_capa():
    s = prs.slides.add_slide(BLANK)
    add_bg(s, NAVY)
    add_rect(s, 0, Inches(3.4), SW, Inches(0.05), TEAL)
    add_rect(s, Inches(0.6), Inches(2.0), Inches(0.5), Inches(2.0), TEAL)
    add_text(s, Inches(1.4), Inches(1.6), Inches(11), Inches(0.5),
             "POSTECH TECH CHALLENGE FASE 1", size=14, bold=True, color=TEAL)
    add_text(s, Inches(1.4), Inches(2.1), Inches(11), Inches(1.4),
             "Olist E commerce", size=54, bold=True, color=WHITE)
    add_text(s, Inches(1.4), Inches(3.0), Inches(11), Inches(0.7),
             "Análise para investidores e acionistas", size=24, color=WHITE)
    add_text(s, Inches(1.4), Inches(4.6), Inches(11), Inches(0.4),
             "Apresentação executiva", size=18, color=TEAL)
    add_text(s, Inches(1.4), Inches(5.1), Inches(11), Inches(0.4),
             "Robério da Cruz Sá Teles RM374030", size=16, color=WHITE)
    add_text(s, Inches(1.4), Inches(5.5), Inches(11), Inches(0.4),
             "POSTECH Data Analytics", size=14, color=LIGHT_GRAY)


def slide_agenda():
    s = prs.slides.add_slide(BLANK)
    add_bg(s, WHITE)
    add_header(s, "Agenda", "O que vamos cobrir nos próximos 5 minutos")
    items = [
        ("01", "A tese", "três frases que resumem o negócio"),
        ("02", "Crescimento e Receita", "tração, mix, concentração"),
        ("03", "Logística e SLA", "o gargalo que cobra preço"),
        ("04", "Satisfação e Retenção", "o cliente volta?"),
        ("05", "Recomendações", "cinco ações priorizadas"),
        ("06", "Projeção de impacto", "o retorno em 12 meses"),
    ]
    y = Inches(1.6)
    for code, title, sub in items:
        add_rect(s, Inches(0.8), y, Inches(0.9), Inches(0.7), TEAL)
        add_text(s, Inches(0.8), y, Inches(0.9), Inches(0.7),
                 code, size=22, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(2.0), y + Inches(0.05), Inches(10), Inches(0.4),
                 title, size=18, bold=True, color=NAVY)
        add_text(s, Inches(2.0), y + Inches(0.4), Inches(10), Inches(0.3),
                 sub, size=12, color=GRAY)
        y += Inches(0.85)


def slide_tese():
    s = prs.slides.add_slide(BLANK)
    add_bg(s, BG)
    add_header(s, "A tese em três frases", "Resumo executivo da análise")
    cards = [
        ("01", "Tração comprovada",
         "A Olist saiu de operação artesanal a marketplace de escala em 18 meses, com Black Friday provando capacidade de absorver picos.",
         TEAL),
        ("02", "Operação cobra preço",
         "O crescimento de volume começa a deteriorar o SLA. Atrasos derrubam o review em quase 1,7 ponto e penalizam a satisfação.",
         ORANGE),
        ("03", "Cliente subaproveitado",
         "Apenas 3% dos clientes voltam a comprar. É a maior alavanca de upside do negócio, endereçável com baixo capex.",
         GREEN),
    ]
    x = Inches(0.6)
    w = Inches(4.0)
    h = Inches(4.5)
    y = Inches(1.6)
    for code, title, body, color in cards:
        add_rect(s, x, y, w, h, WHITE)
        add_rect(s, x, y, w, Inches(0.15), color)
        add_text(s, x + Inches(0.3), y + Inches(0.4), w - Inches(0.6), Inches(0.5),
                 code, size=42, bold=True, color=color)
        add_text(s, x + Inches(0.3), y + Inches(1.1), w - Inches(0.6), Inches(0.5),
                 title, size=20, bold=True, color=NAVY)
        add_text(s, x + Inches(0.3), y + Inches(1.7), w - Inches(0.6), Inches(2.5),
                 body, size=14, color=GRAY)
        x += w + Inches(0.2)


def slide_kpis():
    s = prs.slides.add_slide(BLANK)
    add_bg(s, WHITE)
    add_header(s, "Painel executivo", "Janela de análise setembro 2016 até outubro 2018")
    kpis = [
        ("99.441", "Pedidos no período", TEAL),
        ("R$ 15,4M", "Receita acumulada", GREEN),
        ("93.358", "Clientes únicos", TEAL),
        ("R$ 159,86", "Ticket médio", NAVY),
        ("12,5 dias", "Lead time médio", ORANGE),
        ("91,9%", "Entregas no prazo", ORANGE),
        ("4,16", "Review médio (de 5)", GREEN),
        ("+46,4", "NPS proxy", GREEN),
        ("3,0%", "Taxa de recompra", RED),
    ]
    cols = 3
    rows = 3
    x0 = Inches(0.7)
    y0 = Inches(1.6)
    cw = Inches(4.0)
    ch = Inches(1.7)
    gap = Inches(0.1)
    for i, (val, lbl, color) in enumerate(kpis):
        r, c = divmod(i, cols)
        x = x0 + c * (cw + gap)
        y = y0 + r * (ch + gap)
        add_rect(s, x, y, cw, ch, BG)
        add_rect(s, x, y, Inches(0.12), ch, color)
        add_text(s, x + Inches(0.3), y + Inches(0.2), cw - Inches(0.5), Inches(0.7),
                 val, size=30, bold=True, color=color)
        add_text(s, x + Inches(0.3), y + Inches(1.0), cw - Inches(0.5), Inches(0.5),
                 lbl, size=13, color=GRAY)


def slide_grafico(title, subtitle, image_path, takeaway, color=TEAL):
    s = prs.slides.add_slide(BLANK)
    add_bg(s, WHITE)
    add_header(s, title, subtitle, accent_color=color)
    pic = s.shapes.add_picture(str(image_path), Inches(0.6), Inches(1.45),
                               width=Inches(8.5))
    if pic.height > Inches(5.5):
        s.shapes._spTree.remove(pic._element)
        pic = s.shapes.add_picture(str(image_path), Inches(0.6), Inches(1.45),
                                   height=Inches(5.5))
    add_rect(s, Inches(9.5), Inches(1.45), Inches(3.3), Inches(5.5), BG)
    add_rect(s, Inches(9.5), Inches(1.45), Inches(0.12), Inches(5.5), color)
    add_text(s, Inches(9.7), Inches(1.6), Inches(3.0), Inches(0.4),
             "TAKEAWAY", size=11, bold=True, color=color)
    add_text(s, Inches(9.7), Inches(2.0), Inches(3.0), Inches(4.8),
             takeaway, size=13, color=NAVY)


def slide_recomendacoes():
    s = prs.slides.add_slide(BLANK)
    add_bg(s, WHITE)
    add_header(s, "Cinco recomendações priorizadas", "Por impacto e esforço")
    recs = [
        ("R1", "Reduzir lead time de postagem", "Impacto alto Esforço baixo",
         "SLA contratual com sellers para postar em até 2 dias úteis.", GREEN),
        ("R2", "CD secundário Nordeste ou Norte", "Impacto alto Esforço alto",
         "Reduz lead time e frete em rotas críticas (AL, PA, MA).", TEAL),
        ("R3", "Fidelização Campeões e Leais", "Impacto alto Esforço médio",
         "Frete grátis recorrente e recomendação personalizada.", NAVY),
        ("R4", "Diversificação de sellers", "Impacto médio Esforço médio",
         "Programa de aceleração para sellers de cauda média.", ORANGE),
        ("R5", "Resposta proativa a reviews 1 e 2", "Impacto médio Esforço baixo",
         "Workflow automatizado com cupom de recompra em 24h.", RED),
    ]
    y = Inches(1.45)
    for code, title, eff, desc, color in recs:
        add_rect(s, Inches(0.6), y, Inches(0.9), Inches(0.95), color)
        add_text(s, Inches(0.6), y, Inches(0.9), Inches(0.95),
                 code, size=24, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_rect(s, Inches(1.55), y, Inches(11.3), Inches(0.95), BG)
        add_text(s, Inches(1.75), y + Inches(0.08), Inches(7.5), Inches(0.4),
                 title, size=15, bold=True, color=NAVY)
        add_text(s, Inches(1.75), y + Inches(0.5), Inches(7.5), Inches(0.4),
                 desc, size=11, color=GRAY)
        add_text(s, Inches(9.4), y + Inches(0.3), Inches(3.3), Inches(0.4),
                 eff, size=11, bold=True, color=color, align=PP_ALIGN.RIGHT)
        y += Inches(1.05)


def slide_projecao():
    s = prs.slides.add_slide(BLANK)
    add_bg(s, BG)
    add_header(s, "Projeção de impacto em 12 meses", "Cenário base assumindo execução de R1, R2 e R3")
    headers = ["Métrica", "Atual", "Meta 12 meses", "Delta"]
    rows = [
        ("Entregas no prazo", "91,9%", "96,0%", "+4,1 pp", GREEN),
        ("Review médio", "4,16", "4,35", "+0,19", GREEN),
        ("Recompra", "3,0%", "6,0%", "+3,0 pp", GREEN),
        ("NPS proxy", "+46,4", "+56,0", "+9,6", GREEN),
        ("Receita anual estimada", "base", "+10 a 12%", "sem novo CAC", GREEN),
    ]
    x0 = Inches(0.8)
    y0 = Inches(1.7)
    col_w = [Inches(4.5), Inches(2.3), Inches(2.6), Inches(2.5)]
    rh = Inches(0.6)
    x = x0
    for i, h in enumerate(headers):
        add_rect(s, x, y0, col_w[i], rh, NAVY)
        add_text(s, x, y0, col_w[i], rh, h, size=14, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        x += col_w[i]
    y = y0 + rh
    for i, (a, b, c, d, color) in enumerate(rows):
        bg = WHITE if i % 2 == 0 else BG
        x = x0
        for txt, w, col_color, bold in [
            (a, col_w[0], NAVY, True),
            (b, col_w[1], GRAY, False),
            (c, col_w[2], NAVY, True),
            (d, col_w[3], color, True),
        ]:
            add_rect(s, x, y, w, rh, bg)
            add_text(s, x, y, w, rh, txt, size=13, bold=bold, color=col_color,
                     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            x += w
        y += rh
    add_rect(s, Inches(0.8), y + Inches(0.3), Inches(11.9), Inches(1.0), TEAL)
    add_text(s, Inches(1.0), y + Inches(0.45), Inches(11.5), Inches(0.7),
             "Mantida a base de aquisição atual e elevada a recompra para 6%, a receita anual cresce 10 a 12% sem custo de aquisição adicional.",
             size=14, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)


def slide_proximos_passos():
    s = prs.slides.add_slide(BLANK)
    add_bg(s, WHITE)
    add_header(s, "Próximos passos analíticos", "Quatro frentes para a próxima fase")
    items = [
        ("Modelagem preditiva de churn",
         "Score acionável combinando comportamento, reviews e tempo desde a última compra."),
        ("Roteirização logística",
         "Simulação de impacto de centros de distribuição usando dados de geolocalização."),
        ("Análise textual de reviews",
         "Text mining em review_comment_text para identificar temas dominantes além do prazo."),
        ("A B test de retenção",
         "Campanhas de e-mail em coortes específicas para medir uplift real."),
    ]
    y = Inches(1.6)
    for i, (title, desc) in enumerate(items):
        x = Inches(0.6) + (i % 2) * Inches(6.4)
        if i % 2 == 0 and i > 0:
            y += Inches(2.4)
        ry = y if i < 2 else y
        add_rect(s, x, ry, Inches(6.0), Inches(2.2), BG)
        add_rect(s, x, ry, Inches(0.12), Inches(2.2), TEAL)
        add_text(s, x + Inches(0.3), ry + Inches(0.3), Inches(5.5), Inches(0.5),
                 title, size=17, bold=True, color=NAVY)
        add_text(s, x + Inches(0.3), ry + Inches(0.9), Inches(5.5), Inches(1.2),
                 desc, size=13, color=GRAY)


def slide_obrigado():
    s = prs.slides.add_slide(BLANK)
    add_bg(s, NAVY)
    add_rect(s, 0, Inches(3.7), SW, Inches(0.05), TEAL)
    add_text(s, 0, Inches(2.5), SW, Inches(1.0),
             "Obrigado.", size=64, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER)
    add_text(s, 0, Inches(3.9), SW, Inches(0.5),
             "Repositório, código e relatório completo em",
             size=16, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
    add_text(s, 0, Inches(4.4), SW, Inches(0.5),
             "github.com/satelesroberio/fiap-tech-challenge",
             size=20, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
    add_text(s, 0, Inches(5.6), SW, Inches(0.4),
             "Robério da Cruz Sá Teles RM374030", size=14, color=WHITE,
             align=PP_ALIGN.CENTER)
    add_text(s, 0, Inches(6.0), SW, Inches(0.4),
             "POSTECH Data Analytics Tech Challenge Fase 1", size=12, color=LIGHT_GRAY,
             align=PP_ALIGN.CENTER)


slide_capa()
slide_agenda()
slide_tese()
slide_kpis()
slide_grafico(
    "Crescimento e Receita",
    "Evolução mensal pedidos, receita, ticket e clientes",
    FIG / "02_evolucao_mensal.png",
    "Volume mensal multiplicou em 18 meses. Ticket estável em R$ 160 mostra crescimento por aquisição, não inflação. Pico em Nov 2017 (Black Friday) prova capacidade de absorver picos.",
    color=TEAL,
)
slide_grafico(
    "Concentração geográfica e de sellers",
    "Onde está o risco de fornecedor",
    FIG / "02_pareto_sellers.png",
    "533 sellers (17,8%) geram 80% da receita. SP responde por 37,3%. Concentração é risco e ao mesmo tempo alavanca para programa de fidelização de elite.",
    color=ORANGE,
)
slide_grafico(
    "Logística e SLA",
    "O custo de um atraso na satisfação",
    FIG / "03_atraso_vs_review.png",
    "Pedido no prazo recebe nota 4,29. Atrasado cai para 2,56. Atrasos acima de 10 dias derrubam o score para zona de churn imediato.",
    color=ORANGE,
)
slide_grafico(
    "Mapa de calor por UF",
    "Onde está o gargalo logístico",
    FIG / "03_desempenho_uf.png",
    "AL, PA e MA com lead time 50% acima da média e SLA abaixo de 90%. Norte e Nordeste limitam crescimento orgânico nessas regiões.",
    color=RED,
)
slide_grafico(
    "Drivers de satisfação",
    "Regressão logística sobre reviews 1 e 2",
    FIG / "04_drivers_satisfacao.png",
    "Atraso é o maior preditor isolado de baixo review. Operação manda na satisfação, fator comercial é secundário.",
    color=NAVY,
)
slide_grafico(
    "Segmentação RFM e retenção",
    "Recompra e segmentos de valor",
    FIG / "04_rfm_segmentos.png",
    "Apenas 3% dos clientes voltam. Maior alavanca de upside do negócio: dobrar a recompra para 6 a 8% gera dois dígitos de receita sem CAC novo.",
    color=GREEN,
)
slide_recomendacoes()
slide_projecao()
slide_proximos_passos()
slide_obrigado()

total = len(prs.slides)
for i, slide in enumerate(prs.slides):
    if i in (0, total - 1):
        continue
    add_footer(slide, i + 1, total)

prs.save(OUT)
print(f"Apresentação salva em {OUT} ({total} slides)")
