"""Write the break-even what-if workbook. Every result cell is a live Excel formula."""
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill

from simulate_orders import ROOT

BOLD, WHITE = Font(bold=True), Font(bold=True, color="FFFFFF")
INPUT, HEAD = PatternFill("solid", fgColor="FFF2CC"), PatternFill("solid", fgColor="2A78D6")
LOSS, GAIN = PatternFill("solid", bgColor="FBE3D9"), PatternFill("solid", bgColor="DBE9FA")
AED, PCT = '#,##0.00;[Red]-#,##0.00', "0.0%"


def write_workbook(result, a):
    """Inputs start at the measured results, so the sheet first shows what the experiment found."""
    book = Workbook()
    ws = book.active
    ws.title = "What-if"
    ws.sheet_view.showGridLines = False
    ws["A1"] = "Does free delivery pay for itself?"
    ws["A1"].font = Font(bold=True, size=16)
    ws["A2"] = "Simulated experiment, Lantern Eats (an invented company). Change the yellow cells. Everything else is a formula."

    def heading(row, *titles):
        for column, title in enumerate(titles, 1):
            cell = ws.cell(row, column, title)
            cell.font, cell.fill = WHITE, HEAD

    heading(4, "Inputs", "Value", "Where it comes from")
    inputs = [
        ("Orders per customer in 28 days, with the fee", round(result.control["Orders per customer"], 4), "0.000", "Control group"),
        ("Rise in orders with free delivery", round(result.change["Orders per customer, % change"], 4), PCT, "Experiment result"),
        ("Average basket, with the fee (AED)", round(result.control["Average basket, % change"], 2), AED, "Control group"),
        ("Change in basket with free delivery", round(result.change["Average basket, % change"], 4), PCT, "Experiment result"),
        ("Margin kept from each basket", a.margin_rate, PCT, "Assumption"),
        ("Normal delivery fee (AED)", a.delivery_fee, AED, "Assumption"),
        ("Fee in the offer (AED, 0 means free)", 0, AED, "Your choice"),
        ("Courier cost per order (AED)", a.courier_cost, AED, "Assumption"),
    ]
    for row, (label, value, style, source) in enumerate(inputs, 5):
        ws.cell(row, 1, label)
        cell = ws.cell(row, 2, float(value))
        cell.number_format, cell.fill = style, INPUT
        ws.cell(row, 3, source)

    heading(14, "Results", "With the fee", "With the offer", "Change")
    rows = [
        ("Orders per customer", "=B5", "=B5*(1+B6)", "0.000"),
        ("Average basket (AED)", "=B7", "=B7*(1+B8)", AED),
        ("Profit per order (AED)", "=B16*B9+B10-B12", "=C16*B9+B11-B12", AED),
        ("Profit per customer (AED)", "=B15*B17", "=C15*C17", AED),
    ]
    for row, (label, paid, offer, style) in enumerate(rows, 15):
        ws.cell(row, 1, label)
        for column, formula in enumerate((paid, offer, f"=C{row}-B{row}"), 2):
            ws.cell(row, column, formula).number_format = style
    for column in "ABCD":
        ws[f"{column}18"].font = BOLD

    heading(20, "Break-even", "Value", "Meaning")
    answers = [
        ("Does the offer pay?", '=IF(D18>=0,"Yes","No")', "General", "Profit per customer is level or better"),
        ("Rise in orders needed", '=IF(C17>0,B17/C17-1,"Never")', PCT, "Below this rise, the offer loses money"),
        ("Lowest fee that breaks even (AED)", "=MAX(0,B17/(1+B6)-C16*B9+B12)", AED,
         "If orders still rose by the amount in B6. A smaller offer would probably raise them less"),
        ("Basket needed to break even (AED)", '=IF(B6>0,((B10-B11)/B6-B11+B12)/B9,"Never")', AED,
         "Orders this large pay for themselves, if baskets stay the same size"),
    ]
    for row, (label, formula, style, meaning) in enumerate(answers, 21):
        ws.cell(row, 1, label)
        cell = ws.cell(row, 2, formula)
        cell.number_format, cell.font, cell.alignment = style, BOLD, Alignment(horizontal="right")
        ws.cell(row, 3, meaning)

    heading(27, "Change in profit per customer (AED)", "Rise in orders (across), average basket in AED (down)", "", "", "", "", "")
    for column, uplift in enumerate((0, 0.1, 0.2, 0.4, 0.6, 0.8), 2):
        cell = ws.cell(28, column, uplift)
        cell.number_format, cell.font, cell.fill = "0%", BOLD, INPUT
    for row, basket in enumerate((50, 70, 100, 150, 200), 29):
        cell = ws.cell(row, 1, basket)
        cell.number_format, cell.font, cell.fill = "0", BOLD, INPUT
        for column in "BCDEFG":
            ws[f"{column}{row}"] = (f"=$B$5*((1+{column}$28)*($A{row}*(1+$B$8)*$B$9+$B$11-$B$12)"
                                    f"-($A{row}*$B$9+$B$10-$B$12))")
            ws[f"{column}{row}"].number_format = AED
    ws.conditional_formatting.add("B29:G33", CellIsRule(operator="lessThan", formula=["0"], fill=LOSS))
    ws.conditional_formatting.add("B29:G33", CellIsRule(operator="greaterThanOrEqual", formula=["0"], fill=GAIN))

    ws.column_dimensions["A"].width = 46
    for column in "BCDEFG":
        ws.column_dimensions[column].width = 17
    book.save(ROOT / "outputs" / "break_even_what_if.xlsx")
