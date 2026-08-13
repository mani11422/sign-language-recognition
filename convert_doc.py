import sys
import os
import re

try:
    import docx
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
except ImportError:
    print("python-docx package not found. Installing python-docx...")
    os.system("pip install python-docx")
    import docx
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_box_border_to_cell(cell, color_hex="CCCCCC", size="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="{size}" w:space="0" w:color="{color_hex}"/>\n'
        f'  <w:left w:val="single" w:sz="{size}" w:space="0" w:color="{color_hex}"/>\n'
        f'  <w:bottom w:val="single" w:sz="{size}" w:space="0" w:color="{color_hex}"/>\n'
        f'  <w:right w:val="single" w:sz="{size}" w:space="0" w:color="{color_hex}"/>\n'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)

def convert_md_to_docx(md_path, docx_path):
    print(f"Reading {md_path}...")
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    doc = Document()

    # Configure Margins (1 inch all sides)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Styling setup
    # Normal font
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x22, 0x22, 0x22)

    NAVY = RGBColor(0x00, 0x33, 0x66)
    DARK_BLUE = RGBColor(0x1A, 0x52, 0x76)
    DARK_GRAY = RGBColor(0x44, 0x44, 0x44)

    in_code_block = False
    code_lines = []

    in_table = False
    table_data = []

    def flush_table():
        nonlocal in_table, table_data
        if not in_table or not table_data:
            in_table = False
            table_data = []
            return
        
        # Calculate rows and max cols
        num_rows = len(table_data)
        num_cols = max(len(row) for row in table_data)
        
        table = doc.add_table(rows=num_rows, cols=num_cols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        for r_idx, row_content in enumerate(table_data):
            for c_idx, cell_text in enumerate(row_content):
                if c_idx < num_cols:
                    cell = table.cell(r_idx, c_idx)
                    cell.text = cell_text.strip()
                    set_cell_margins(cell, top=120, bottom=120, left=150, right=150)
                    
                    if r_idx == 0:
                        # Header Row
                        set_cell_background(cell, "003366")
                        for p in cell.paragraphs:
                            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            for run in p.runs:
                                run.font.bold = True
                                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                                run.font.size = Pt(10.5)
                    else:
                        # Data Rows
                        bg_color = "F2F5F8" if r_idx % 2 == 1 else "FFFFFF"
                        set_cell_background(cell, bg_color)
                        add_box_border_to_cell(cell, "D0D7DE", "4")
                        for p in cell.paragraphs:
                            for run in p.runs:
                                run.font.size = Pt(10)
                                run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

        doc.add_paragraph() # Spacing after table
        in_table = False
        table_data = []

    def flush_code_block():
        nonlocal in_code_block, code_lines
        if not code_lines:
            in_code_block = False
            return

        code_text = "".join(code_lines)
        table = doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = table.cell(0, 0)
        set_cell_background(cell, "F6F8FA")
        add_box_border_to_cell(cell, "D0D7DE", "6")
        set_cell_margins(cell, top=140, bottom=140, left=180, right=180)

        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(code_text.rstrip())
        run.font.name = 'Consolas'
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0x1F, 0x23, 0x28)

        doc.add_paragraph() # Spacing after code block
        in_code_block = False
        code_lines = []

    i = 0
    while i < len(lines):
        line = lines[i]

        # Handle Code Block ```
        if line.strip().startswith("```"):
            if in_code_block:
                flush_code_block()
            else:
                if in_table:
                    flush_table()
                in_code_block = True
                code_lines = []
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        # Handle Table |
        if "|" in line and (line.strip().startswith("|") or line.strip().endswith("|")):
            # Check if separator line e.g. |---|---|
            if re.match(r'^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$', line.strip()):
                i += 1
                continue # skip markdown separator line
            
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not in_table:
                in_table = True
                table_data = []
            table_data.append(cells)
            i += 1
            continue
        else:
            if in_table:
                flush_table()

        # Handle Headings
        stripped = line.strip()
        if stripped.startswith("# "):
            h_text = stripped[2:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(h_text)
            run.font.name = 'Calibri'
            run.font.size = Pt(22)
            run.font.bold = True
            run.font.color.rgb = NAVY

        elif stripped.startswith("## "):
            h_text = stripped[3:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(h_text)
            run.font.name = 'Calibri'
            run.font.size = Pt(16)
            run.font.bold = True
            run.font.color.rgb = DARK_BLUE

        elif stripped.startswith("### "):
            h_text = stripped[4:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(h_text)
            run.font.name = 'Calibri'
            run.font.size = Pt(13)
            run.font.bold = True
            run.font.color.rgb = DARK_GRAY

        elif stripped.startswith("#### "):
            h_text = stripped[5:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(h_text)
            run.font.name = 'Calibri'
            run.font.size = Pt(11.5)
            run.font.bold = True
            run.font.color.rgb = DARK_GRAY

        elif stripped.startswith("---"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            p_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CCCCCC"/></w:pBdr>')
            p._p.get_or_add_pPr().append(p_border)

        elif stripped.startswith("- ") or stripped.startswith("* "):
            bullet_text = stripped[2:].strip()
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_after = Pt(3)
            add_formatted_runs(p, bullet_text)

        elif re.match(r'^\d+\.\s+', stripped):
            num_text = re.sub(r'^\d+\.\s+', '', stripped)
            p = doc.add_paragraph(style='List Number')
            p.paragraph_format.space_after = Pt(3)
            add_formatted_runs(p, num_text)

        elif stripped == "":
            pass # ignore blank lines or add small space

        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.15
            add_formatted_runs(p, stripped)

        i += 1

    if in_table:
        flush_table()
    if in_code_block:
        flush_code_block()

    print(f"Saving to {docx_path}...")
    doc.save(docx_path)
    print("Conversion complete!")

def add_formatted_runs(paragraph, text):
    # Quick inline markdown parser for **bold**, *italic*, `code`, and equations
    pattern = re.compile(r'(\*\*.*?\*\*|\*.*?\*|`.*?`|\$\$.*?\$\$|\$.*?\$|\[.*?\]\(.*?\))')
    tokens = pattern.split(text)

    for token in tokens:
        if not token:
            continue
        if token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            run.font.bold = True
        elif token.startswith("*") and token.endswith("*"):
            run = paragraph.add_run(token[1:-1])
            run.font.italic = True
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(0xC7, 0x25, 0x4E)
        elif (token.startswith("$$") and token.endswith("$$")) or (token.startswith("$") and token.endswith("$")):
            eq_text = token.strip("$")
            run = paragraph.add_run(eq_text)
            run.font.name = 'Cambria Math'
            run.font.italic = True
            run.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
        elif token.startswith("[") and "]" in token:
            link_text = token[1:token.index("]")]
            run = paragraph.add_run(link_text)
            run.font.underline = True
            run.font.color.rgb = RGBColor(0x00, 0x66, 0xCC)
        else:
            paragraph.add_run(token)

if __name__ == "__main__":
    md_file = r"c:\Users\mani1\OneDrive\Desktop\Prashanth\Sign-Language-Recogination-main\Project_Documentation_Sharath_Format.md"
    docx_file = r"c:\Users\mani1\OneDrive\Desktop\Prashanth\Sign-Language-Recogination-main\Project_Documentation_Sharath_Format.docx"
    convert_md_to_docx(md_file, docx_file)
