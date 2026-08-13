import zipfile
import re
import html
import os

def escape_xml(text):
    return html.escape(text).replace("\n", "&#10;")

def parse_markdown_to_openxml(md_content):
    lines = md_content.splitlines()
    
    xml_parts = []
    
    in_code = False
    code_buf = []
    
    in_table = False
    table_rows = []

    def render_runs(text):
        # Parses **bold**, *italic*, `code`, equations
        # Returns openxml string of <w:r>...
        pattern = re.compile(r'(\*\*.*?\*\*|\*.*?\*|`.*?`|\$\$.*?\$\$|\$.*?\$|\[.*?\]\(.*?\))')
        tokens = pattern.split(text)
        res = []
        for tok in tokens:
            if not tok:
                continue
            if tok.startswith("**") and tok.endswith("**"):
                val = escape_xml(tok[2:-2])
                res.append(f'<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">{val}</w:t></w:r>')
            elif tok.startswith("*") and tok.endswith("*"):
                val = escape_xml(tok[1:-1])
                res.append(f'<w:r><w:rPr><w:i/></w:rPr><w:t xml:space="preserve">{val}</w:t></w:r>')
            elif tok.startswith("`") and tok.endswith("`"):
                val = escape_xml(tok[1:-1])
                res.append(f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="19"/><w:color w:val="C7254E"/><w:shd w:val="clear" w:color="auto" w:fill="F8F8F8"/></w:rPr><w:t xml:space="preserve">{val}</w:t></w:r>')
            elif (tok.startswith("$$") and tok.endswith("$$")) or (tok.startswith("$") and tok.endswith("$")):
                val = escape_xml(tok.strip("$"))
                res.append(f'<w:r><w:rPr><w:i/><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:color w:val="003366"/></w:rPr><w:t xml:space="preserve">{val}</w:t></w:r>')
            elif tok.startswith("[") and "]" in tok:
                label = escape_xml(tok[1:tok.index("]")])
                res.append(f'<w:r><w:rPr><w:u w:val="single"/><w:color w:val="0066CC"/></w:rPr><w:t xml:space="preserve">{label}</w:t></w:r>')
            else:
                val = escape_xml(tok)
                res.append(f'<w:r><w:t xml:space="preserve">{val}</w:t></w:r>')
        return "".join(res)

    def flush_table():
        nonlocal in_table, table_rows
        if not table_rows:
            in_table = False
            return
        
        num_cols = max(len(r) for r in table_rows)
        tbl_xml = [
            '<w:tbl>',
            '  <w:tblPr>',
            '    <w:tblStyle w:val="TableGrid"/>',
            '    <w:tblW w:w="0" w:type="auto"/>',
            '    <w:tblJustification w:val="center"/>',
            '    <w:tblBorders>',
            '      <w:top w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>',
            '      <w:left w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>',
            '      <w:bottom w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>',
            '      <w:right w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>',
            '      <w:insideH w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>',
            '      <w:insideV w:val="single" w:sz="4" w:space="0" w:color="D0D7DE"/>',
            '    </w:tblBorders>',
            '  </w:tblPr>'
        ]
        
        for r_idx, row in enumerate(table_rows):
            tbl_xml.append('  <w:tr>')
            for c_idx in range(num_cols):
                c_text = row[c_idx] if c_idx < len(row) else ""
                bg_color = "003366" if r_idx == 0 else ("F2F5F8" if r_idx % 2 == 1 else "FFFFFF")
                tc_xml = [
                    '    <w:tc>',
                    '      <w:tcPr>',
                    f'        <w:shd w:val="clear" w:color="auto" w:fill="{bg_color}"/>',
                    '        <w:tcMar><w:top w:w="120" w:type="dxa"/><w:bottom w:w="120" w:type="dxa"/><w:left w:w="150" w:type="dxa"/><w:right w:w="150" w:type="dxa"/></w:tcMar>',
                    '      </w:tcPr>',
                    '      <w:p>'
                ]
                
                if r_idx == 0:
                    tc_xml.append('        <w:pPr><w:jc w:val="center"/></w:pPr>')
                    val = escape_xml(c_text.strip())
                    tc_xml.append(f'        <w:r><w:rPr><w:b/><w:color w:val="FFFFFF"/><w:sz w:val="21"/></w:rPr><w:t xml:space="preserve">{val}</w:t></w:r>')
                else:
                    runs = render_runs(c_text.strip())
                    tc_xml.append(f'        {runs}')
                
                tc_xml.append('      </w:p>')
                tc_xml.append('    </w:tc>')
                tbl_xml.extend(tc_xml)
            tbl_xml.append('  </w:tr>')
        tbl_xml.append('</w:tbl>')
        xml_parts.append("\n".join(tbl_xml))
        in_table = False
        table_rows = []

    def flush_code():
        nonlocal in_code, code_buf
        if not code_buf:
            in_code = False
            return
        code_str = escape_xml("\n".join(code_buf))
        tbl_xml = (
            '<w:tbl>\n'
            '  <w:tblPr>\n'
            '    <w:tblW w:w="0" w:type="auto"/>\n'
            '    <w:tblJustification w:val="center"/>\n'
            '    <w:tblBorders>\n'
            '      <w:top w:val="single" w:sz="6" w:space="0" w:color="D0D7DE"/>\n'
            '      <w:left w:val="single" w:sz="6" w:space="0" w:color="D0D7DE"/>\n'
            '      <w:bottom w:val="single" w:sz="6" w:space="0" w:color="D0D7DE"/>\n'
            '      <w:right w:val="single" w:sz="6" w:space="0" w:color="D0D7DE"/>\n'
            '    </w:tblBorders>\n'
            '  </w:tblPr>\n'
            '  <w:tr>\n'
            '    <w:tc>\n'
            '      <w:tcPr>\n'
            '        <w:shd w:val="clear" w:color="auto" w:fill="F6F8FA"/>\n'
            '        <w:tcMar><w:top w:w="140" w:type="dxa"/><w:bottom w:w="140" w:type="dxa"/><w:left w:w="180" w:type="dxa"/><w:right w:w="180" w:type="dxa"/></w:tcMar>\n'
            '      </w:tcPr>\n'
            '      <w:p>\n'
            '        <w:pPr><w:spacing w:before="40" w:after="40"/></w:pPr>\n'
            f'        <w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="19"/><w:color w:val="1F2328"/></w:rPr><w:t xml:space="preserve">{code_str}</w:t></w:r>\n'
            '      </w:p>\n'
            '    </w:tc>\n'
            '  </w:tr>\n'
            '</w:tbl>'
        )
        xml_parts.append(tbl_xml)
        in_code = False
        code_buf = []

    for line in lines:
        stripped = line.strip()
        
        if stripped.startswith("```"):
            if in_code:
                flush_code()
            else:
                if in_table:
                    flush_table()
                in_code = True
                code_buf = []
            continue
            
        if in_code:
            code_buf.append(line)
            continue
            
        if "|" in line and (stripped.startswith("|") or stripped.endswith("|")):
            if re.match(r'^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$', stripped):
                continue
            row = [c.strip() for c in stripped.strip("|").split("|")]
            if not in_table:
                in_table = True
                table_rows = []
            table_rows.append(row)
            continue
        else:
            if in_table:
                flush_table()

        if stripped.startswith("# "):
            title = escape_xml(stripped[2:].strip())
            xml_parts.append(
                '<w:p><w:pPr><w:pStyle w:val="Heading1"/><w:spacing w:before="360" w:after="160"/></w:pPr>'
                f'<w:r><w:rPr><w:b/><w:sz w:val="44"/><w:color w:val="003366"/></w:rPr><w:t>{title}</w:t></w:r></w:p>'
            )
        elif stripped.startswith("## "):
            h2 = escape_xml(stripped[3:].strip())
            xml_parts.append(
                '<w:p><w:pPr><w:pStyle w:val="Heading2"/><w:spacing w:before="280" w:after="120"/></w:pPr>'
                f'<w:r><w:rPr><w:b/><w:sz w:val="32"/><w:color w:val="1A5276"/></w:rPr><w:t>{h2}</w:t></w:r></w:p>'
            )
        elif stripped.startswith("### "):
            h3 = escape_xml(stripped[4:].strip())
            xml_parts.append(
                '<w:p><w:pPr><w:pStyle w:val="Heading3"/><w:spacing w:before="200" w:after="80"/></w:pPr>'
                f'<w:r><w:rPr><w:b/><w:sz w:val="26"/><w:color w:val="444444"/></w:rPr><w:t>{h3}</w:t></w:r></w:p>'
            )
        elif stripped.startswith("#### "):
            h4 = escape_xml(stripped[5:].strip())
            xml_parts.append(
                '<w:p><w:pPr><w:spacing w:before="160" w:after="60"/></w:pPr>'
                f'<w:r><w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="555555"/></w:rPr><w:t>{h4}</w:t></w:r></w:p>'
            )
        elif stripped.startswith("---"):
            xml_parts.append(
                '<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CCCCCC"/></w:pBdr><w:spacing w:before="120" w:after="120"/></w:pPr></w:p>'
            )
        elif stripped.startswith("- ") or stripped.startswith("* "):
            runs = render_runs(stripped[2:].strip())
            xml_parts.append(
                f'<w:p><w:pPr><w:pStyle w:val="ListBullet"/><w:spacing w:after="60"/></w:pPr>{runs}</w:p>'
            )
        elif re.match(r'^\d+\.\s+', stripped):
            content = re.sub(r'^\d+\.\s+', '', stripped)
            runs = render_runs(content)
            xml_parts.append(
                f'<w:p><w:pPr><w:pStyle w:val="ListNumber"/><w:spacing w:after="60"/></w:pPr>{runs}</w:p>'
            )
        elif stripped == "":
            pass
        else:
            runs = render_runs(stripped)
            xml_parts.append(
                f'<w:p><w:pPr><w:spacing w:after="120"/><w:line w:line="276" w:lineRule="auto"/></w:pPr>{runs}</w:p>'
            )

    if in_table:
        flush_table()
    if in_code:
        flush_code()

    body_xml = "\n".join(xml_parts)

    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {body_xml}
    <w:sectPr>
      <w:pgSz w:w="12240" w:h="15840"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>'''
    return document_xml

content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

doc_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
        <w:sz w:val="22"/>
        <w:color w:val="222222"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:rPr>
      <w:b/>
      <w:sz w:val="44"/>
      <w:color w:val="003366"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:rPr>
      <w:b/>
      <w:sz w:val="32"/>
      <w:color w:val="1A5276"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/>
    <w:rPr>
      <w:b/>
      <w:sz w:val="26"/>
      <w:color w:val="444444"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListBullet">
    <w:name w:val="List Bullet"/>
    <w:pPr>
      <w:ind w:left="360"/>
    </w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListNumber">
    <w:name w:val="List Number"/>
    <w:pPr>
      <w:ind w:left="360"/>
    </w:pPr>
  </w:style>
  <w:style w:type="table" w:styleId="TableGrid">
    <w:name w:val="Table Grid"/>
  </w:style>
</w:styles>'''

def create_docx(md_path, docx_path):
    print("Reading Markdown...")
    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()
        
    doc_xml_str = parse_markdown_to_openxml(md_text)
    
    print(f"Packaging OpenXML docx to {docx_path}...")
    with zipfile.ZipFile(docx_path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content_types_xml)
        z.writestr('_rels/.rels', rels_xml)
        z.writestr('word/_rels/document.xml.rels', doc_rels_xml)
        z.writestr('word/styles.xml', styles_xml)
        z.writestr('word/document.xml', doc_xml_str)
        
    print("Done! Native .docx file created successfully.")

if __name__ == "__main__":
    md_file = r"c:\Users\mani1\OneDrive\Desktop\Prashanth\Sign-Language-Recogination-main\Project_Documentation_Sharath_Format.md"
    docx_file = r"c:\Users\mani1\OneDrive\Desktop\Prashanth\Sign-Language-Recogination-main\Project_Documentation_Sharath_Format.docx"
    create_docx(md_file, docx_file)
