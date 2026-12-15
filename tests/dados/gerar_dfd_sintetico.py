"""Gera um PDF sintético que imita o layout do DFD exportado do Compras.gov.br, com dados fictícios."""
import sys
from pathlib import Path
from fpdf import FPDF

RAIZ = Path(__file__).resolve().parents[2]
FONTES = RAIZ / "app" / "fonts"


def gerar(destino: Path, com_suap=True, materiais=True):
    pdf = FPDF(format="A4")
    pdf.add_font("DejaVu", "", str(FONTES / "DejaVuSans.ttf"))
    pdf.add_font("DejaVu", "B", str(FONTES / "DejaVuSans-Bold.ttf"))
    pdf.set_auto_page_break(False)
    pdf.add_page()
    cinza = (120, 120, 120)
    # cabeçalho
    pdf.set_draw_color(40, 80, 160)
    pdf.rect(20 / 72 * 25.4 * 0 + 8, 8, 12, 5)
    pdf.set_font("DejaVu", "B", 8)
    pdf.set_xy(8, 8.5)
    pdf.cell(12, 4, "compras", align="C")
    pdf.set_font("DejaVu", "B", 17)
    pdf.set_xy(30, 7)
    pdf.cell(150, 8, "Documento de Formalização da Demanda")
    pdf.set_draw_color(0, 0, 0)
    pdf.line(7, 19.5, 203, 19.5)
    pdf.set_font("DejaVu", "B", 7)
    pdf.set_xy(7, 26)
    pdf.cell(0, 4, "Número do Documento de Formalização da Demanda: 12/2026")
    pdf.set_font("DejaVu", "B", 10)
    pdf.set_xy(7, 34)
    pdf.cell(0, 5, "1. Informações Gerais")
    # tabela de informações gerais (posições em mm aproximando o layout real)
    pdf.set_text_color(*cinza)
    pdf.set_font("DejaVu", "", 6.5)
    pdf.set_xy(129, 42)
    pdf.multi_cell(30, 3, "Data da conclusão da\ncontratação", align="C")
    pdf.set_xy(7.5, 44)
    pdf.cell(60, 3, "Área requisitante")
    pdf.set_xy(166, 44)
    pdf.cell(10, 3, "UASG")
    pdf.set_xy(177, 44)
    pdf.cell(25, 3, "Editado por", align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_xy(7.5, 52)
    pdf.cell(110, 3, "Departamento de Ensino do Campus Exemplo (fictício)")
    pdf.set_xy(129, 52)
    pdf.cell(30, 3, "15/02/2027 00:00", align="C")
    pdf.set_xy(166, 52)
    pdf.cell(10, 3, "158000")
    pdf.set_xy(177, 50.5)
    pdf.multi_cell(25, 3, "SERVIDORA\nEXEMPLO A", align="C")
    pdf.set_text_color(*cinza)
    pdf.set_xy(7.5, 59)
    pdf.cell(60, 3, "Descrição sucinta do objeto")
    pdf.set_text_color(0, 0, 0)
    pdf.set_xy(7.5, 64)
    pdf.cell(150, 3, "Aquisição de bebedouros e purificadores de água para os blocos de salas de aula (fictício).")
    pdf.set_text_color(*cinza)
    pdf.set_xy(7.5, 69)
    pdf.cell(60, 3, "Justificativa da prioridade")
    pdf.set_text_color(0, 0, 0)
    pdf.set_xy(7.5, 74)
    pdf.multi_cell(190, 3.5, "Quatro dos seis bebedouros estão quebrados ou interditados (fictício).")
    pdf.set_font("DejaVu", "B", 10)
    pdf.set_xy(7, 84)
    pdf.cell(0, 5, "2. Justificativa de Necessidade")
    pdf.set_font("DejaVu", "", 6.5)
    pdf.set_xy(7, 92)
    pdf.multi_cell(196, 3.5, "Os blocos de salas de aula têm 6 bebedouros, dos quais 4 estão quebrados ou interditados.\n"
                   "Estudantes e servidores não dispõem de água potável refrigerada suficiente durante os três turnos (fictício).")
    pdf.set_font("DejaVu", "B", 10)
    pdf.set_xy(7, 106)
    pdf.cell(0, 5, "3. Materiais/Serviços")
    pdf.set_font("DejaVu", "B", 8)
    pdf.set_xy(7, 114)
    pdf.cell(0, 4, "3.1 Materiais")

    cols = [(7, 21), (21, 148), (148, 161), (161, 167), (167, 185), (185, 203)]
    cabs = ["Nº do item", "Grupo", "Descrição", "Qtd", "Val. unit. (R$)", "Val. total (R$)"]

    def tabela(y, linhas):
        pdf.set_fill_color(225, 225, 225)
        pdf.set_font("DejaVu", "B", 6.5)
        for (a, b), c in zip(cols, cabs):
            pdf.rect(a, y, b - a, 4, style="DF")
            pdf.set_xy(a + 0.3, y + 0.5)
            pdf.cell(b - a - 0.5, 3, c)
        y += 4
        pdf.set_font("DejaVu", "", 6.5)
        for linha in linhas:
            for n, ((a, b), c) in enumerate(zip(cols, linha)):
                pdf.line(a, y + 4, b, y + 4)
                if n >= 3:  # números alinhados à direita, como no PDF do Compras.gov.br
                    pdf.set_xy(a, y + 0.5)
                    pdf.cell(b - a - 0.8, 3, c, align="R")
                else:
                    pdf.set_xy(a + 0.3, y + 0.5)
                    pdf.cell(b - a - 0.5, 3, c)
            y += 4
        return y

    if materiais:
        y = tabela(120, [
            ["1", "BEBEDOUROS", "Coluna", "12,00", "3.200,00", "38.400,00"],
            ["2", "PURIFICADORES DE ÁGUA", "", "3,00", "1.500,00", "4.500,00"],
        ])
    else:
        pdf.set_font("DejaVu", "", 6.5)
        pdf.set_xy(7, 120)
        pdf.cell(0, 3, "Nenhum material incluído.")
        y = 124
    pdf.set_font("DejaVu", "B", 8)
    pdf.set_xy(7, y + 4)
    pdf.cell(0, 4, "3.2 Serviços")
    pdf.set_font("DejaVu", "", 6.5)
    pdf.set_xy(7, y + 10)
    pdf.cell(0, 3, "Nenhum serviço incluído.")
    y = y + 20
    pdf.set_font("DejaVu", "B", 10)
    pdf.set_xy(7, y)
    pdf.cell(0, 5, "4. Responsáveis")
    pdf.set_font("DejaVu", "", 6.5)
    pdf.set_xy(7, y + 7)
    pdf.multi_cell(196, 3.5, "Todas as assinaturas eletrônicas seguem o horário oficial de Brasília e fundamentam-se no §3º do Art. 4º do Decreto nº 10.543, de 13 de novembro\nde 2020.")
    yy = y + 17
    for desp, nome, cargo in (("Responsável pelo lançamento da DFD", "SERVIDORA EXEMPLO A", "Chefe do Departamento de Ensino"),
                              ("Demandante do Serviço", "SERVIDOR EXEMPLO E", "Diretor de Ensino")):
        pdf.set_text_color(*cinza)
        pdf.set_xy(7, yy)
        pdf.cell(196, 3, "Despacho: " + desp, align="C")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("DejaVu", "B", 7)
        pdf.set_xy(7, yy + 14)
        pdf.cell(196, 3, nome, align="C")
        pdf.set_font("DejaVu", "", 6.5)
        pdf.set_xy(7, yy + 18)
        pdf.cell(196, 3, cargo, align="C")
        yy += 30
    pdf.set_xy(190, 285)
    pdf.cell(15, 3, "1 de 2")
    pdf.add_page()
    pdf.set_font("DejaVu", "B", 10)
    pdf.set_xy(7, 10)
    pdf.cell(0, 5, "5. Acompanhamento")
    pdf.set_font("DejaVu", "", 6.5)
    pdf.set_xy(7, 17)
    pdf.cell(0, 3, "Nenhum acompanhamento incluído.")
    pdf.set_font("DejaVu", "B", 10)
    pdf.set_xy(7, 30)
    pdf.cell(0, 5, "6. Relacionamentos")
    pdf.set_font("DejaVu", "", 6.5)
    pdf.set_xy(7, 37)
    pdf.cell(0, 3, "Nenhum relacionamento encontrado.")
    pdf.set_xy(190, 285)
    pdf.cell(15, 3, "2 de 2")
    if com_suap:
        pdf.add_page()
        pdf.set_font("DejaVu", "", 7)
        pdf.set_xy(7, 10)
        pdf.cell(0, 4, "Cópia de documento digital impresso por Usuário Exemplo (0000000) em 15 de Dezembro de 2026 às 01:38.")
        pdf.set_font("DejaVu", "B", 9)
        pdf.set_xy(7, 25)
        pdf.cell(0, 5, "Documento Digitalizado Público", align="C")
        pdf.set_font("DejaVu", "", 7)
        for i, l in enumerate(["Assunto: PCA/DFD 12 (fictício)", "Tipo do Documento: Outros Documentos", "Situação: Finalizado"]):
            pdf.set_xy(7, 32 + i * 4)
            pdf.cell(0, 4, l, align="C")
        pdf.set_xy(7, 60)
        pdf.multi_cell(190, 4, "Este documento foi armazenado no SUAP. Para comprovar sua integridade, acesse o verificador.\n"
                       "Código Verificador: 0000000\nCódigo de Autenticação: 00000000")
    pdf.set_title("DFD sintético fictício para testes")
    destino.write_bytes(bytes(pdf.output()))


if __name__ == "__main__":
    gerar(Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "tests" / "dados" / "dfd-comprasgov-sintetico-ficticio.pdf")
