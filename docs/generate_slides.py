"""
Gera a apresentacao 'Cursor vs GitHub Copilot' em formato .pptx.

Saida: docs/Cursor_vs_GitHub_Copilot.pptx
"""

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree


# ---------- Paleta ----------
COLOR_BG = RGBColor(0xF7, 0xF8, 0xFA)
COLOR_PRIMARY = RGBColor(0x0E, 0x1B, 0x2C)      # azul-marinho escuro
COLOR_ACCENT = RGBColor(0x2F, 0x6F, 0xED)       # azul Microsoft-ish
COLOR_ACCENT2 = RGBColor(0x6E, 0x40, 0xC9)      # roxo Cursor-ish
COLOR_TEXT = RGBColor(0x1F, 0x2A, 0x37)
COLOR_MUTED = RGBColor(0x5B, 0x6B, 0x7B)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_LINE = RGBColor(0xE2, 0xE6, 0xEC)
COLOR_GREEN = RGBColor(0x16, 0xA3, 0x4A)
COLOR_AMBER = RGBColor(0xD9, 0x7A, 0x06)


# ---------- Helpers ----------
def add_background(slide, color=COLOR_BG):
    left = top = 0
    width = prs.slide_width
    height = prs.slide_height
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.line.fill.background()
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    # mandar para tras
    spTree = shape._element.getparent()
    spTree.remove(shape._element)
    spTree.insert(2, shape._element)
    return shape


def add_accent_bar(slide, color=COLOR_ACCENT):
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.18)
    )
    bar.line.fill.background()
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    return bar


def add_textbox(slide, left, top, width, height, text, *,
                size=18, bold=False, color=COLOR_TEXT, align=PP_ALIGN.LEFT,
                anchor=MSO_ANCHOR.TOP, font="Calibri"):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor

    lines = text.split("\n") if isinstance(text, str) else text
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


def add_bullets(slide, left, top, width, height, items, *,
                size=14, color=COLOR_TEXT, bullet_color=None,
                line_spacing=1.15):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)

    bcolor = bullet_color or COLOR_ACCENT

    for i, item in enumerate(items):
        if isinstance(item, tuple):
            head, sub = item
        else:
            head, sub = item, None

        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = line_spacing
        if i > 0:
            p.space_before = Pt(4)

        run = p.add_run()
        run.text = "\u25CF  "
        run.font.name = "Calibri"
        run.font.size = Pt(size)
        run.font.color.rgb = bcolor
        run.font.bold = True

        run2 = p.add_run()
        run2.text = head
        run2.font.name = "Calibri"
        run2.font.size = Pt(size)
        run2.font.color.rgb = color
        run2.font.bold = True

        if sub:
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.LEFT
            p2.line_spacing = line_spacing
            p2.space_after = Pt(2)
            run3 = p2.add_run()
            run3.text = "      " + sub
            run3.font.name = "Calibri"
            run3.font.size = Pt(size - 2)
            run3.font.color.rgb = COLOR_MUTED
    return tb


def add_rounded_card(slide, left, top, width, height, *,
                     fill=COLOR_WHITE, border=COLOR_LINE):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    card.adjustments[0] = 0.06
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = border
    card.line.width = Pt(0.75)
    card.shadow.inherit = False
    return card


def add_header(slide, title, subtitle=None, accent=COLOR_ACCENT):
    add_accent_bar(slide, accent)
    add_textbox(
        slide, Inches(0.5), Inches(0.30), Inches(12.3), Inches(0.6),
        title, size=28, bold=True, color=COLOR_PRIMARY,
    )
    if subtitle:
        add_textbox(
            slide, Inches(0.5), Inches(0.90), Inches(12.3), Inches(0.4),
            subtitle, size=14, color=COLOR_MUTED,
        )


def add_footer(slide, page_number, total):
    add_textbox(
        slide, Inches(0.5), Inches(7.05), Inches(8), Inches(0.3),
        "Cursor vs GitHub Copilot  -  Analise comparativa para decisao",
        size=10, color=COLOR_MUTED,
    )
    add_textbox(
        slide, Inches(11.5), Inches(7.05), Inches(1.5), Inches(0.3),
        f"{page_number} / {total}", size=10, color=COLOR_MUTED, align=PP_ALIGN.RIGHT,
    )


def add_table(slide, left, top, width, height, data, *,
              header_fill=COLOR_PRIMARY, header_color=COLOR_WHITE,
              col_widths=None, row_height=None, font_size=12,
              header_size=12, zebra=True):
    rows = len(data)
    cols = len(data[0])
    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    if col_widths:
        total = sum(col_widths)
        for i, w in enumerate(col_widths):
            table.columns[i].width = int(width * (w / total))

    for r, row in enumerate(data):
        for c, val in enumerate(row):
            cell = table.cell(r, c)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.05)

            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.solid()
                if zebra and r % 2 == 0:
                    cell.fill.fore_color.rgb = RGBColor(0xF1, 0xF4, 0xF8)
                else:
                    cell.fill.fore_color.rgb = COLOR_WHITE

            tf = cell.text_frame
            tf.word_wrap = True
            tf.paragraphs[0].text = ""
            lines = str(val).split("\n")
            for i, line in enumerate(lines):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.alignment = PP_ALIGN.LEFT
                run = p.add_run()
                run.text = line
                run.font.name = "Calibri"
                if r == 0:
                    run.font.size = Pt(header_size)
                    run.font.bold = True
                    run.font.color.rgb = header_color
                else:
                    run.font.size = Pt(font_size)
                    run.font.color.rgb = COLOR_TEXT
                    run.font.bold = (c == 0)
    return table_shape


# ---------- Construcao ----------
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

TOTAL_SLIDES = 13
slide_idx = 0


def new_slide(accent=COLOR_ACCENT):
    global slide_idx
    slide_idx += 1
    s = prs.slides.add_slide(BLANK)
    add_background(s)
    return s


# ===== Slide 1 - Capa =====
s = new_slide()
# fundo escuro
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.line.fill.background()
bg.fill.solid()
bg.fill.fore_color.rgb = COLOR_PRIMARY
spTree = bg._element.getparent()
spTree.remove(bg._element)
spTree.insert(2, bg._element)

# faixa de destaque
stripe = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(3.2), prs.slide_width, Inches(0.06))
stripe.line.fill.background()
stripe.fill.solid()
stripe.fill.fore_color.rgb = COLOR_ACCENT

add_textbox(
    s, Inches(0.7), Inches(1.2), Inches(12), Inches(0.5),
    "ANALISE COMPARATIVA  -  ENGENHARIA",
    size=14, bold=True, color=COLOR_ACCENT,
)
add_textbox(
    s, Inches(0.7), Inches(1.7), Inches(12), Inches(1.2),
    "Cursor vs GitHub Copilot",
    size=54, bold=True, color=COLOR_WHITE,
)
add_textbox(
    s, Inches(0.7), Inches(3.4), Inches(12), Inches(0.6),
    "Beneficios, limitacoes e custo-beneficio no contexto Microsoft",
    size=22, color=RGBColor(0xC9, 0xD2, 0xE0),
)
add_textbox(
    s, Inches(0.7), Inches(6.6), Inches(12), Inches(0.4),
    "Apresentacao para gerencia  |  2026",
    size=12, color=RGBColor(0x8A, 0x97, 0xA8),
)

# ===== Slide 2 - Agenda =====
s = new_slide()
add_header(s, "Agenda", "O que vamos cobrir nesta apresentacao")
items = [
    ("Visao geral dos dois produtos", "Posicionamento, filosofia e modelos suportados"),
    ("Capacidades atuais (2026)", "Estado real do mercado, nao a versao 2023"),
    ("Diferenciais reais de cada um", "Onde cada produto se destaca hoje"),
    ("Limitacoes", "Onde cada produto perde forca"),
    ("Custo e licenciamento", "Tabela de precos de referencia"),
    ("Custo-beneficio no contexto Microsoft", "TCO alem do preco da licenca"),
    ("Recomendacao e proxima etapa", "Padronizacao + POC controlada"),
]
add_bullets(s, Inches(0.7), Inches(1.5), Inches(12), Inches(5.2), items, size=18)
add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 3 - Visao Geral =====
s = new_slide()
add_header(s, "Visao geral", "Posicionamento e filosofia de cada produto")

data = [
    ["Aspecto", "Cursor", "GitHub Copilot"],
    ["Tipo", "IDE com IA no centro (fork do VS Code)",
     "Extensao de IA em multiplos IDEs (VS Code, Visual Studio, JetBrains, Neovim)"],
    ["Filosofia", "AI-first: IA conduz partes do desenvolvimento",
     "AI-assisted: IA complementa o fluxo do desenvolvedor"],
    ["Modelos", "GPT, Claude, Gemini, modelos proprios (Cursor Tab)",
     "GPT, Claude, Gemini (selecao pelo usuario)"],
    ["Maturidade", "Consolidado; crescimento forte em enterprise",
     "Padrao de mercado; ampla adocao enterprise"],
    ["Ecossistema", "Independente, agnostico de cloud",
     "Integrado a GitHub, Azure, Visual Studio, M365"],
]
add_table(
    s, Inches(0.5), Inches(1.55), Inches(12.3), Inches(5.0), data,
    col_widths=[2, 4.5, 4.5], font_size=12, header_size=13,
)
add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 4 - Capacidades Cursor =====
s = new_slide(COLOR_ACCENT2)
add_header(s, "Capacidades atuais - Cursor",
           "Estado em 2026", accent=COLOR_ACCENT2)
items = [
    ("Cursor Tab", "Autocomplete multi-arquivo, antecipa proximas edicoes"),
    ("Composer / Agent Mode", "Execucao autonoma de tarefas e refatoracoes multi-arquivo"),
    ("Background / Cloud Agents", "Tarefas longas em segundo plano (testes, PRs)"),
    ("Bugbot", "Revisao automatizada de Pull Requests"),
    ("Chat com contexto profundo", "Indexacao semantica do repositorio inteiro"),
    ("MCP nativo", "Integracao com Jira, Linear, bancos de dados e mais"),
    ("Edicao via linguagem natural", "Mudancas em multiplos arquivos simultaneamente"),
]
add_bullets(s, Inches(0.7), Inches(1.5), Inches(12), Inches(5.2), items,
            size=16, bullet_color=COLOR_ACCENT2)
add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 5 - Capacidades Copilot =====
s = new_slide(COLOR_ACCENT)
add_header(s, "Capacidades atuais - GitHub Copilot",
           "Estado em 2026", accent=COLOR_ACCENT)
items = [
    ("Autocomplete inline", "Maduro, estavel, latencia muito baixa"),
    ("Copilot Chat", "Explicacoes, geracao e debugging na IDE"),
    ("Copilot Coding Agent / Workspace", "Recebe issue, planeja, implementa e abre PR"),
    ("Copilot Code Review", "Revisao automatica de PRs no GitHub"),
    ("Copilot for PRs", "Geracao de descricao e sumarizacao de mudancas"),
    ("Integracao GitHub nativa", "Issues, PRs, Actions, Discussions sem configurar"),
    ("Stack Microsoft", "Visual Studio, Azure DevOps, Entra ID, Purview, M365"),
    ("Controles enterprise", "Auditoria, politicas, residencia de dados, DLP"),
]
add_bullets(s, Inches(0.7), Inches(1.4), Inches(12), Inches(5.3), items,
            size=15, bullet_color=COLOR_ACCENT)
add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 6 - Diferenciais reais =====
s = new_slide()
add_header(s, "Diferenciais reais", "O que cada produto entrega de unico hoje")

# duas colunas em cards
card_w = Inches(6.0)
card_h = Inches(5.0)
gap = Inches(0.3)
left1 = Inches(0.5)
left2 = left1 + card_w + gap
top = Inches(1.55)

# Card Cursor
add_rounded_card(s, left1, top, card_w, card_h)
add_textbox(s, left1 + Inches(0.3), top + Inches(0.2), card_w - Inches(0.6), Inches(0.5),
            "Cursor", size=22, bold=True, color=COLOR_ACCENT2)
add_textbox(s, left1 + Inches(0.3), top + Inches(0.65), card_w - Inches(0.6), Inches(0.35),
            "IDE desenhado ao redor da IA", size=12, color=COLOR_MUTED)
cur_items = [
    ("Cursor Tab", "Vantagem em autocomplete multi-arquivo"),
    ("Edicao agentiva fluida", "Loop curto: prompt -> diff -> aceitar"),
    ("Iteracao rapida com IA", "Composer, agent e chat integrados"),
    ("Flexibilidade de modelos", "Sem amarracao a um cloud provider"),
]
add_bullets(s, left1 + Inches(0.3), top + Inches(1.15), card_w - Inches(0.6),
            card_h - Inches(1.3), cur_items, size=14, bullet_color=COLOR_ACCENT2)

# Card Copilot
add_rounded_card(s, left2, top, card_w, card_h)
add_textbox(s, left2 + Inches(0.3), top + Inches(0.2), card_w - Inches(0.6), Inches(0.5),
            "GitHub Copilot", size=22, bold=True, color=COLOR_ACCENT)
add_textbox(s, left2 + Inches(0.3), top + Inches(0.65), card_w - Inches(0.6), Inches(0.35),
            "Plataforma integrada ao ecossistema Microsoft", size=12, color=COLOR_MUTED)
cop_items = [
    ("GitHub nativo", "Contexto de issues, PRs, branches e Actions"),
    ("Ecossistema Microsoft", "Visual Studio, Azure, Entra ID, Purview, Defender"),
    ("Governanca enterprise", "Compliance, auditoria, faturamento via EA"),
    ("Cobertura de IDEs", "Atende times heterogeneos (VS, JetBrains, Neovim)"),
    ("Adocao quase zero", "Dev ja usa GitHub - comeca imediatamente"),
]
add_bullets(s, left2 + Inches(0.3), top + Inches(1.15), card_w - Inches(0.6),
            card_h - Inches(1.3), cop_items, size=14, bullet_color=COLOR_ACCENT)

add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 7 - Limitacoes =====
s = new_slide(COLOR_AMBER)
add_header(s, "Limitacoes", "Onde cada produto perde forca", accent=COLOR_AMBER)

card_w = Inches(6.0)
card_h = Inches(5.0)
top = Inches(1.55)
left1 = Inches(0.5)
left2 = left1 + card_w + Inches(0.3)

add_rounded_card(s, left1, top, card_w, card_h)
add_textbox(s, left1 + Inches(0.3), top + Inches(0.2), card_w - Inches(0.6), Inches(0.5),
            "Cursor", size=22, bold=True, color=COLOR_ACCENT2)
cur_items = [
    ("Exige migracao de IDE", "Times em JetBrains / Visual Studio / Neovim precisam mudar"),
    ("Governanca enterprise mais recente", "Menos integrado a Purview, Defender e Entra"),
    ("Faturamento separado", "Nao consolida no Microsoft EA"),
    ("IA pode ser proativa demais", "Risco de mudancas alem do escopo se mal direcionada"),
]
add_bullets(s, left1 + Inches(0.3), top + Inches(0.9), card_w - Inches(0.6),
            card_h - Inches(1.1), cur_items, size=14, bullet_color=COLOR_AMBER)

add_rounded_card(s, left2, top, card_w, card_h)
add_textbox(s, left2 + Inches(0.3), top + Inches(0.2), card_w - Inches(0.6), Inches(0.5),
            "GitHub Copilot", size=22, bold=True, color=COLOR_ACCENT)
cop_items = [
    ("Autocomplete multi-arquivo", "Levemente atras do Cursor Tab em cenarios complexos"),
    ("Experiencia agentiva", "Menos integrada a IDE; Coding Agent roda mais no GitHub"),
    ("Refatoracoes exploratorias", "Fluxo menos fluido dentro do editor"),
    ("Dependencia do ecossistema", "Maior valor entregue dentro de GitHub / Microsoft"),
]
add_bullets(s, left2 + Inches(0.3), top + Inches(0.9), card_w - Inches(0.6),
            card_h - Inches(1.1), cop_items, size=14, bullet_color=COLOR_AMBER)

add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 8 - Custo / Licenciamento =====
s = new_slide()
add_header(s, "Custo e licenciamento",
           "Valores de referencia 2026 - confirmar precos vigentes antes da decisao")

data = [
    ["Plano", "Cursor", "GitHub Copilot"],
    ["Individual", "Pro: ~US$ 20 / usuario / mes",
     "Pro: ~US$ 10 / usuario / mes\nPro+: ~US$ 39 / usuario / mes"],
    ["Time / Business", "Business: ~US$ 40 / usuario / mes",
     "Business: ~US$ 19 / usuario / mes"],
    ["Enterprise", "Sob consulta (a partir de ~US$ 40 / usuario / mes)",
     "Enterprise: ~US$ 39 / usuario / mes"],
    ["Cobranca", "Direto com Cursor (cartao / contrato)",
     "Via GitHub / Azure (consolidavel em Microsoft EA)"],
    ["Limites de uso", "Cotas de modelos premium; uso adicional pago",
     "Cotas de premium requests; uso adicional pago"],
]
add_table(
    s, Inches(0.5), Inches(1.6), Inches(12.3), Inches(4.6), data,
    col_widths=[2.5, 4.5, 5.0], font_size=12, header_size=13,
)
add_textbox(
    s, Inches(0.5), Inches(6.35), Inches(12.3), Inches(0.5),
    "Observacao: o custo efetivo depende do volume real de uso de modelos premium "
    "(Claude Opus, GPT-5, etc.) e deve ser validado em uma POC.",
    size=11, color=COLOR_MUTED,
)
add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 9 - Custo-beneficio Microsoft =====
s = new_slide()
add_header(s, "Custo-beneficio no contexto Microsoft",
           "Vai alem do preco da licenca - considera TCO e governanca")

card_w = Inches(6.0)
card_h = Inches(5.0)
top = Inches(1.55)
left1 = Inches(0.5)
left2 = left1 + card_w + Inches(0.3)

add_rounded_card(s, left1, top, card_w, card_h)
add_textbox(s, left1 + Inches(0.3), top + Inches(0.2), card_w - Inches(0.6), Inches(0.5),
            "Vantagens do Copilot", size=20, bold=True, color=COLOR_ACCENT)
cop_items = [
    ("Consolidacao de fornecedor", "Faturamento via Microsoft EA / GitHub Enterprise"),
    ("Reaproveita identidade e governanca", "Entra ID (SSO/MFA), Purview (DLP), Defender"),
    ("Continuidade de stack", "Azure DevOps, GitHub, Visual Studio, M365"),
    ("Compliance acelerado", "DPA, residencia de dados ja cobertos em contratos atuais"),
    ("Menor TCO oculto", "Sem onboarding de fornecedor, sem nova revisao de seguranca"),
    ("Preco menor no Business", "~US$ 19 vs ~US$ 40 do Cursor"),
]
add_bullets(s, left1 + Inches(0.3), top + Inches(0.9), card_w - Inches(0.6),
            card_h - Inches(1.1), cop_items, size=13, bullet_color=COLOR_ACCENT)

add_rounded_card(s, left2, top, card_w, card_h)
add_textbox(s, left2 + Inches(0.3), top + Inches(0.2), card_w - Inches(0.6), Inches(0.5),
            "Vantagens do Cursor", size=20, bold=True, color=COLOR_ACCENT2)
cur_items = [
    ("Ganho marginal de produtividade", "Em refatoracoes grandes e autocomplete multi-arquivo"),
    ("Util para perfis exploratorios", "R&D, plataforma, modernizacao de legado"),
    ("Estrategia multi-vendor", "Reduz dependencia exclusiva de Microsoft para IA"),
    ("Experiencia de IDE AI-first", "Pode acelerar squads focados em prototipagem"),
]
add_bullets(s, left2 + Inches(0.3), top + Inches(0.9), card_w - Inches(0.6),
            card_h - Inches(1.1), cur_items, size=13, bullet_color=COLOR_ACCENT2)

add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 10 - Trade-off resumido =====
s = new_slide()
add_header(s, "Trade-off resumido",
           "Quem vence em cada criterio para o nosso contexto")

data = [
    ["Criterio", "Vencedor", "Comentario"],
    ["Custo de licenca", "GitHub Copilot",
     "Plano Business mais barato (~US$ 19 vs ~US$ 40)"],
    ["Integracao e governanca", "GitHub Copilot",
     "Reaproveita stack Microsoft (Entra, Purview, Defender)"],
    ["Custo de adocao", "GitHub Copilot",
     "Sem mudanca de IDE nem treinamento pesado"],
    ["Produtividade em edicao multi-arquivo", "Cursor",
     "Vantagem marginal mas perceptivel"],
    ["Continuidade GitHub / Azure / Visual Studio", "GitHub Copilot",
     "Integracao nativa, sem configurar"],
    ["Flexibilidade de modelos", "Empate", "Ambos suportam GPT, Claude e Gemini"],
    ["Cobertura de IDEs do time", "GitHub Copilot",
     "Funciona em VS, VS Code, JetBrains, Neovim"],
]
add_table(
    s, Inches(0.5), Inches(1.55), Inches(12.3), Inches(5.0), data,
    col_widths=[3.5, 2.3, 6.2], font_size=12, header_size=13,
)
add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 11 - Recomendacao =====
s = new_slide(COLOR_GREEN)
add_header(s, "Recomendacao", "Padronizar Copilot, avaliar Cursor como complemento",
           accent=COLOR_GREEN)

# bloco principal
add_rounded_card(s, Inches(0.5), Inches(1.55), Inches(12.3), Inches(2.4),
                 fill=RGBColor(0xE9, 0xF7, 0xEF), border=COLOR_GREEN)
add_textbox(
    s, Inches(0.8), Inches(1.7), Inches(11.7), Inches(0.5),
    "Padronizar GitHub Copilot como ferramenta oficial de IA da engenharia",
    size=20, bold=True, color=COLOR_PRIMARY,
)
reasons = [
    ("Menor TCO", "Licenca + integracao + governanca + adocao"),
    ("Reaproveita a stack Microsoft", "Entra, Purview, GitHub, Azure, Visual Studio"),
    ("Maturidade e estabilidade", "Suficiente para padronizar em toda a engenharia"),
    ("Convergencia funcional", "Hoje ja oferece modo agente, chat e revisao de PRs"),
]
add_bullets(s, Inches(0.8), Inches(2.25), Inches(11.7), Inches(1.6),
            reasons, size=13, bullet_color=COLOR_GREEN)

add_textbox(
    s, Inches(0.5), Inches(4.15), Inches(12.3), Inches(0.4),
    "Onde o Cursor pode entrar como complemento:",
    size=16, bold=True, color=COLOR_PRIMARY,
)
comp = [
    ("Squads especificos", "Refatoracao multi-arquivo intensiva ou prototipagem rapida (R&D, plataforma, legado)"),
    ("Licenca premium pontual", "Grupo reduzido, mantendo Copilot como padrao"),
    ("POC controlada", "60 a 90 dias com metricas objetivas antes de adocao mais ampla"),
]
add_bullets(s, Inches(0.7), Inches(4.6), Inches(12), Inches(2.0),
            comp, size=14, bullet_color=COLOR_ACCENT2)

add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 12 - Proximos passos =====
s = new_slide()
add_header(s, "Proximos passos", "Caminho proposto, com criterios de decisao objetivos")

# 4 cards em linha
steps = [
    ("1. Padronizar", "Adotar GitHub Copilot Business/Enterprise para toda a engenharia"),
    ("2. POC do Cursor", "5 a 10 desenvolvedores de perfis variados, 60 a 90 dias"),
    ("3. Medir", "PRs/dia, lead time, tempo de revisao, satisfacao do dev"),
    ("4. Decidir", "Cursor como complemento para perfis especificos, ou Copilot suficiente"),
]
card_w = Inches(2.95)
card_h = Inches(4.2)
gap = Inches(0.2)
start_left = Inches(0.5)
top = Inches(1.7)

colors = [COLOR_ACCENT, COLOR_ACCENT2, COLOR_AMBER, COLOR_GREEN]
for i, (title, desc) in enumerate(steps):
    left = start_left + (card_w + gap) * i
    add_rounded_card(s, left, top, card_w, card_h)
    # numero grande em circulo
    badge = s.shapes.add_shape(MSO_SHAPE.OVAL, left + Inches(0.3),
                                top + Inches(0.3), Inches(0.7), Inches(0.7))
    badge.line.fill.background()
    badge.fill.solid()
    badge.fill.fore_color.rgb = colors[i]
    tfb = badge.text_frame
    tfb.margin_left = Inches(0); tfb.margin_right = Inches(0)
    tfb.margin_top = Inches(0); tfb.margin_bottom = Inches(0)
    tfb.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tfb.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(i + 1)
    r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = COLOR_WHITE
    r.font.name = "Calibri"

    add_textbox(s, left + Inches(0.25), top + Inches(1.2),
                card_w - Inches(0.5), Inches(0.6),
                title.split(". ", 1)[1] if ". " in title else title,
                size=18, bold=True, color=COLOR_PRIMARY)
    add_textbox(s, left + Inches(0.25), top + Inches(1.9),
                card_w - Inches(0.5), Inches(2.2),
                desc, size=12, color=COLOR_TEXT)

add_footer(s, slide_idx, TOTAL_SLIDES)

# ===== Slide 13 - Conclusao =====
s = new_slide()
# fundo escuro
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.line.fill.background(); bg.fill.solid()
bg.fill.fore_color.rgb = COLOR_PRIMARY
spTree = bg._element.getparent(); spTree.remove(bg._element); spTree.insert(2, bg._element)

stripe = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.18))
stripe.line.fill.background(); stripe.fill.solid()
stripe.fill.fore_color.rgb = COLOR_GREEN

add_textbox(s, Inches(0.7), Inches(0.6), Inches(12), Inches(0.5),
            "CONCLUSAO", size=14, bold=True, color=COLOR_GREEN)
add_textbox(s, Inches(0.7), Inches(1.1), Inches(12), Inches(1.2),
            "Cursor e Copilot convergiram muito em 2026",
            size=34, bold=True, color=COLOR_WHITE)

add_rounded_card(s, Inches(0.7), Inches(2.6), Inches(11.9), Inches(2.5),
                 fill=RGBColor(0x17, 0x26, 0x3A),
                 border=RGBColor(0x2A, 0x3A, 0x55))
add_textbox(
    s, Inches(1.1), Inches(2.85), Inches(11.1), Inches(2.0),
    "Para uma empresa ja consolidada no ecossistema Microsoft, o GitHub Copilot "
    "oferece o melhor custo-beneficio como padrao corporativo.\n\n"
    "O Cursor pode ser avaliado como ferramenta complementar para perfis especificos, "
    "onde a produtividade extra em refatoracao multi-arquivo justifique o investimento adicional.",
    size=17, color=COLOR_WHITE,
)

add_textbox(s, Inches(0.7), Inches(5.4), Inches(12), Inches(0.4),
            "Decisao proposta", size=13, bold=True, color=COLOR_GREEN)
add_textbox(s, Inches(0.7), Inches(5.75), Inches(12), Inches(1.4),
            "Padronizar GitHub Copilot  +  POC controlada do Cursor (60-90 dias) "
            "com metricas objetivas para reavaliar.",
            size=20, bold=True, color=COLOR_WHITE)

add_textbox(s, Inches(0.7), Inches(7.05), Inches(12), Inches(0.3),
            "Obrigado.", size=12, color=RGBColor(0x8A, 0x97, 0xA8))


# ---------- Salvar ----------
out_dir = Path(__file__).parent
out_path = out_dir / "Cursor_vs_GitHub_Copilot.pptx"
prs.save(out_path)
print(f"OK -> {out_path}  ({out_path.stat().st_size/1024:.1f} KB, {len(prs.slides)} slides)")
