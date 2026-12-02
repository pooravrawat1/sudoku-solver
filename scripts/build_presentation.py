"""Build the project's editable, Helvetica-style presentation."""

from __future__ import annotations

from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "sudoku-solver-presentation.pptx"
W, H = 12_192_000, 6_858_000  # 13.333 by 7.5 inches
SX, SY = W / 1280, H / 720
INK, PAPER, RED, MUTED = "111111", "F6F5F0", "D71920", "666666"
FONT = "Helvetica Neue"


def emu(value, axis="x"):
    return round(value * (SX if axis == "x" else SY))


def color(hex_value):
    return f'<a:solidFill><a:srgbClr val="{hex_value}"/></a:solidFill>'


def shape_rect(index, x, y, w, h, fill=INK):
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{index}" name="Rectangle {index}"/>'
        '<p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>'
        f'<a:xfrm><a:off x="{emu(x)}" y="{emu(y,"y")}"/>'
        f'<a:ext cx="{emu(w)}" cy="{emu(h,"y")}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        f'{color(fill)}<a:ln><a:noFill/></a:ln></p:spPr></p:sp>'
    )


def text_box(index, value, x, y, w, h, size=24, bold=False,
             fill=INK, align="l", italic=False, name=None, spacing=100):
    paras = []
    for line in value.split("\n"):
        if line:
            props = f'lang="en-US" sz="{size * 100}"'
            if bold:
                props += ' b="1"'
            if italic:
                props += ' i="1"'
            paras.append(
                f'<a:p><a:pPr algn="{align}"/>'
                f'<a:r><a:rPr {props}>{color(fill)}'
                f'<a:latin typeface="{FONT}"/></a:rPr>'
                f'<a:t>{escape(line)}</a:t></a:r>'
                f'<a:endParaRPr lang="en-US" sz="{size * 100}"/></a:p>'
            )
        else:
            paras.append('<a:p><a:pPr/></a:p>')
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{index}" name="{escape(name or "Text " + str(index))}"/>'
        '<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>'
        f'<a:xfrm><a:off x="{emu(x)}" y="{emu(y,"y")}"/>'
        f'<a:ext cx="{emu(w)}" cy="{emu(h,"y")}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        '<a:noFill/><a:ln><a:noFill/></a:ln></p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" '
        f'rIns="0" bIns="0" anchor="t"/><a:lstStyle/>{"".join(paras)}</p:txBody></p:sp>'
    )


class Slide:
    def __init__(self, number, title=None, source=None, dark=False):
        self.number = number
        self.items = []
        self.counter = 2
        self.bg = INK if dark else PAPER
        self.fg = PAPER if dark else INK
        if title:
            self.text(title, 58, 54, 1164, 72, 38, True, name="Title")
            self.rect(58, 140, 1164, 3, self.fg)
        if source:
            self.text(source, 58, 674, 1070, 25, 10, fill=MUTED,
                      name="Source")
        if number > 1:
            self.text(f"{number - 1:02d}", 1160, 672, 64, 28, 13, True,
                      fill=RED, align="r", name="Slide number")

    def rect(self, x, y, w, h, fill=INK):
        self.items.append(shape_rect(self.counter, x, y, w, h, fill))
        self.counter += 1

    def text(self, value, x, y, w, h, size=24, bold=False, fill=None,
             align="l", italic=False, name=None):
        self.items.append(text_box(self.counter, value, x, y, w, h,
                                   size, bold, fill or self.fg, align,
                                   italic, name))
        self.counter += 1

    def xml(self):
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            f'<p:cSld><p:bg><p:bgPr>{color(self.bg)}<a:effectLst/></p:bgPr></p:bg>'
            '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/>'
            '<p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr>'
            '<a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
            '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm>'
            f'</p:grpSpPr>{"".join(self.items)}</p:spTree></p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'
        )


slides = []

# 1. Cover
s = Slide(1, dark=True)
s.rect(58, 58, 44, 44, RED)
s.text("CSC 4330  /  PROGRAMMING LANGUAGE CONCEPTS", 118, 67, 800, 30,
       14, True)
s.text("SUDOKU\nSOLVER", 58, 183, 970, 258, 82, True, name="Title")
s.rect(58, 485, 1164, 4, PAPER)
s.text("Prolog constraints and Python backtracking", 58, 522, 1100, 62,
       28)
s.text("DECEMBER 2026", 58, 628, 600, 30, 14, italic=True, fill="BEBEBE")
slides.append(s)

# 2. Question
s = Slide(2, "One puzzle, two search models")
s.text("9 × 9", 58, 195, 540, 140, 96, True)
s.text("81 cells", 61, 327, 500, 48, 27, fill=RED)
s.rect(638, 192, 3, 394)
s.text("QUESTION", 688, 199, 470, 32, 15, True, fill=RED)
s.text("How does each language express the same Sudoku rules and find a solution?",
       688, 253, 475, 220, 32, True)
s.text("Every row, column and 3 × 3 box must contain digits 1–9 exactly once.",
       688, 523, 475, 90, 20)
slides.append(s)

# 3. Contract
s = Slide(3, "The shared board contract", "Source: docs/requirements.md, Sections 4–5")
s.text("INPUT", 58, 188, 520, 30, 15, True, fill=RED)
s.text("Nine rows of nine integers", 58, 238, 520, 58, 29, True)
s.text("0 means empty. Digits 1–9 are fixed clues.", 58, 315, 510, 85, 21)
s.rect(617, 190, 3, 397)
s.text("OUTPUT", 666, 188, 520, 30, 15, True, fill=RED)
s.text("Solved, unsolvable or invalid", 666, 238, 555, 100, 29, True)
s.text("Every solution preserves clues and passes an independent validator.",
       666, 361, 510, 100, 21)
s.rect(58, 552, 1120, 2)
s.text("Both solvers use the same easy, hard and failure fixtures.",
       58, 575, 1100, 55, 21)
slides.append(s)

# 4. Prolog
s = Slide(4, "Prolog states the constraints", "Source: src/prolog/sudoku.pl, sudoku_constraints/1 and solve/2")
s.text("MODEL", 58, 186, 210, 30, 15, True, fill=RED)
for y, line in enumerate([
    "Cells ins 1..9,",
    "maplist(all_distinct, Rows),",
    "transpose(Rows, Columns),",
    "maplist(all_distinct, Columns),",
    "puzzle_boxes(Rows, Boxes),",
    "maplist(all_distinct, Boxes).",
]):
    s.text(line, 58, 230 + y * 46, 700, 39, 22)
s.rect(805, 190, 3, 404)
s.text("SEARCH", 851, 186, 250, 30, 15, True, fill=RED)
s.text("labeling([ffc], Cells)", 851, 241, 353, 92, 24, True)
s.text("Zeros become logic variables. CLP(FD) narrows their domains before labeling chooses values.",
       851, 359, 348, 205, 21)
slides.append(s)

# 5. Python
s = Slide(5, "Python controls the search", "Source: src/python/sudoku.py, _select_empty/1 and _search/1")
s.text("01", 58, 201, 115, 87, 58, True, fill=RED)
s.text("Select", 181, 211, 300, 57, 34, True)
s.text("Choose the empty cell with the fewest legal candidates.",
       181, 279, 900, 66, 22)
s.rect(58, 366, 1164, 2)
s.text("02", 58, 393, 115, 87, 58, True, fill=RED)
s.text("Try, recurse, undo", 181, 403, 670, 57, 34, True)
s.text("Assign each candidate. Recurse. Reset the cell to 0 when a branch fails.",
       181, 473, 966, 85, 22)
s.rect(58, 594, 1164, 2)
slides.append(s)

# 6. Mechanics
s = Slide(6, "Where search happens", "Source: src/prolog/sudoku.pl and src/python/sudoku.py")
s.text("PROLOG", 58, 192, 535, 36, 18, True, fill=RED)
s.text("Constraints propagate", 58, 253, 510, 65, 29, True)
s.text("labeling/2 selects variables and values", 58, 345, 495, 72, 22)
s.text("Backtracking revisits alternatives", 58, 447, 495, 74, 22)
s.rect(624, 190, 3, 395)
s.text("PYTHON", 671, 192, 535, 36, 18, True, fill=RED)
s.text("Candidate checks filter digits", 671, 253, 500, 72, 29, True)
s.text("_select_empty chooses the next cell", 671, 345, 495, 72, 22)
s.text("_search assigns and rolls back", 671, 447, 495, 74, 22)
s.rect(58, 585, 1164, 2)
s.text("Both use depth-first search. The control flow is explicit in Python.",
       58, 604, 1110, 45, 19)
slides.append(s)

# 7. Course concepts
s = Slide(7, "Prolog concepts in this solver", "Source: src/prolog/sudoku.pl; docs/prolog-concepts.md")
s.text("QUERY", 58, 187, 173, 34, 15, True, fill=RED)
s.text("solve(Puzzle, Solution) asks Prolog to satisfy its rules", 230, 181,
       968, 75, 25, True)
s.rect(58, 269, 1164, 2)
s.text("BINDING", 58, 300, 173, 34, 15, True, fill=RED)
s.text("Each zero becomes a clause-local logic variable", 230, 294,
       968, 75, 25, True)
s.rect(58, 382, 1164, 2)
s.text("GOALS", 58, 413, 173, 34, 15, True, fill=RED)
s.text("Validate, post constraints, label, then verify", 230, 407,
       968, 75, 25, True)
s.rect(58, 495, 1164, 2)
s.text("BACKTRACK", 58, 526, 173, 34, 15, True, fill=RED)
s.text("When a choice fails, Prolog tries another value", 230, 520,
       968, 75, 25, True)
slides.append(s)

# 8. Validation
s = Slide(8, "Correctness has its own checks",
          "Source: tests/prolog/test_sudoku.pl and tests/python/; run Dec 1, 2026")
s.text("26", 58, 197, 445, 160, 112, True)
s.text("PROLOG TESTS", 58, 353, 430, 45, 18, True, fill=RED)
s.rect(617, 188, 3, 351)
s.text("21", 666, 197, 445, 160, 112, True)
s.text("PYTHON TESTS", 666, 353, 430, 45, 18, True, fill=RED)
s.rect(58, 534, 1164, 3)
s.text("Tests cover easy and hard puzzles, malformed boards, clue preservation, and valid puzzles with no solution.",
       58, 564, 1126, 90, 22)
slides.append(s)

# 9. Runtime
s = Slide(9, "Runtime changes with puzzle", "Source: reports/benchmark/summary.csv; Oct 6, 2026, median of seven runs")
s.text("MEDIAN SOLVE TIME  /  MILLISECONDS", 58, 177, 700, 32, 15, True, fill=RED)
s.text("EASY", 58, 243, 190, 44, 20, True)
s.text("Python", 250, 242, 135, 38, 17)
s.rect(396, 250, 1.510333 * 14, 24, INK)
s.text("1.51", 430, 241, 125, 42, 18, True)
s.text("Prolog", 250, 300, 135, 38, 17)
s.rect(396, 307, 7.648945 * 14, 24, RED)
s.text("7.65", 517, 299, 125, 42, 18, True)
s.rect(58, 369, 1164, 2)
s.text("HARD", 58, 416, 190, 44, 20, True)
s.text("Python", 250, 415, 135, 38, 17)
s.rect(396, 422, 39.344667 * 14, 24, INK)
s.text("39.34", 962, 414, 130, 42, 18, True)
s.text("Prolog", 250, 473, 135, 38, 17)
s.rect(396, 480, 14.863014 * 14, 24, RED)
s.text("14.86", 620, 472, 130, 42, 18, True)
s.text("Same fixtures and machine. Solver startup and fixture loading excluded.",
       58, 588, 1100, 55, 18)
slides.append(s)

# 10. Lines
s = Slide(10, "Solver source is similar in size",
          "Source: reports/benchmark/source_lines.csv; scripts/count_lines.py")
s.text("93", 58, 210, 540, 170, 112, True)
s.text("PROLOG", 58, 376, 530, 50, 20, True, fill=RED)
s.rect(615, 190, 3, 310)
s.text("97", 665, 210, 540, 170, 112, True)
s.text("PYTHON", 665, 376, 530, 50, 20, True, fill=RED)
s.rect(58, 501, 1164, 3)
s.text("Counted solver modules only. Blank and comment-only lines are excluded. Python docstrings count as source.",
       58, 538, 1120, 103, 20)
slides.append(s)

# 11. Interpretation
s = Slide(11, "What the results support", "Source: reports/milestone-4.md; docs/design.md, Section 7")
s.text("01", 58, 189, 99, 75, 44, True, fill=RED)
s.text("Prolog maps Sudoku rules to constraints directly",
       163, 190, 1023, 72, 28, True)
s.rect(58, 294, 1164, 2)
s.text("02", 58, 319, 99, 75, 44, True, fill=RED)
s.text("Python exposes selection, candidate checks and rollback.",
       163, 320, 1023, 84, 28, True)
s.rect(58, 432, 1164, 2)
s.text("LIMIT", 58, 466, 100, 36, 15, True, fill=RED)
s.text("Two fixtures, different heuristics and timing APIs. These runs do not establish a general language speed ranking.",
       163, 465, 1006, 125, 22)
slides.append(s)

# 12. Live demo
s = Slide(12, "Watch the solver work", "Source: README.md, Interactive Sudoku lab")
s.text("python3.14 scripts/serve_ui.py", 58, 208, 1112, 80, 42, True)
s.rect(58, 302, 1164, 3)
s.text("Open 127.0.0.1:8000", 58, 339, 760, 55, 29, True)
s.text("Choose Backtracking demo. Press Watch Prolog. Step through choices, bindings and undo events.",
       58, 418, 1090, 122, 25)
s.text("Inspect a log entry to see the rule and its source line.",
       58, 557, 1074, 76, 20, fill=MUTED)
slides.append(s)


def package():
    ct = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
          '<Default Extension="xml" ContentType="application/xml"/>',
          '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
          '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
          '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
          '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>']
    ct += [f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
           for i in range(1, len(slides) + 1)]
    ct.append('</Types>')
    presentation = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        '<p:sldIdLst>' + ''.join(f'<p:sldId id="{255+i}" r:id="rId{i+1}"/>'
                                for i in range(1, len(slides)+1)) + '</p:sldIdLst>'
        f'<p:sldSz cx="{W}" cy="{H}" type="screen16x9"/>'
        '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
        + ''.join(f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
                  for i in range(1, len(slides)+1)) + '</Relationships>'
    )
    master = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/>'
        '<p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm>'
        '<a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/>'
        '<a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>'
        '<p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" '
        'accent4="accent4" accent5="accent5" accent6="accent6" '
        'bg1="lt1" bg2="lt2" folHlink="folHlink" hlink="hlink" '
        'tx1="dk1" tx2="dk2"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        '<p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles>'
        '</p:sldMaster>'
    )
    layout = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'type="blank" preserve="1"><p:cSld><p:spTree>'
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/>'
        '</p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/>'
        '<a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/>'
        '<a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/>'
        '</p:clrMapOvr></p:sldLayout>'
    )
    theme = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Helvetica Brutal">'
        '<a:themeElements><a:clrScheme name="Minimal">'
        '<a:dk1><a:srgbClr val="111111"/></a:dk1><a:lt1><a:srgbClr val="F6F5F0"/></a:lt1>'
        '<a:dk2><a:srgbClr val="111111"/></a:dk2><a:lt2><a:srgbClr val="FFFFFF"/></a:lt2>'
        '<a:accent1><a:srgbClr val="D71920"/></a:accent1>'
        '<a:accent2><a:srgbClr val="666666"/></a:accent2>'
        '<a:accent3><a:srgbClr val="111111"/></a:accent3>'
        '<a:accent4><a:srgbClr val="F6F5F0"/></a:accent4>'
        '<a:accent5><a:srgbClr val="D71920"/></a:accent5>'
        '<a:accent6><a:srgbClr val="666666"/></a:accent6>'
        '<a:hlink><a:srgbClr val="D71920"/></a:hlink>'
        '<a:folHlink><a:srgbClr val="D71920"/></a:folHlink></a:clrScheme>'
        '<a:fontScheme name="Helvetica Neue"><a:majorFont><a:latin typeface="Helvetica Neue"/>'
        '</a:majorFont><a:minorFont><a:latin typeface="Helvetica Neue"/></a:minorFont></a:fontScheme>'
        '<a:fmtScheme name="Minimal"><a:fillStyleLst><a:solidFill><a:srgbClr val="111111"/>'
        '</a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="12700"><a:solidFill>'
        '<a:srgbClr val="111111"/></a:solidFill></a:ln></a:lnStyleLst>'
        '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
        '<a:bgFillStyleLst><a:solidFill><a:srgbClr val="F6F5F0"/>'
        '</a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'
    )
    core = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        '<dc:title>Sudoku Solver</dc:title><dc:subject>Prolog and Python comparison</dc:subject>'
        '<dc:creator>Sudoku Solver project</dc:creator></cp:coreProperties>'
    )
    app = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        f'<Slides>{len(slides)}</Slides><Application>Microsoft Office PowerPoint</Application>'
        '</Properties>'
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "".join(ct))
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
                   '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                   '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                   '</Relationships>')
        z.writestr("docProps/core.xml", core)
        z.writestr("docProps/app.xml", app)
        z.writestr("ppt/presentation.xml", presentation)
        z.writestr("ppt/_rels/presentation.xml.rels", rels)
        z.writestr("ppt/slideMasters/slideMaster1.xml", master)
        z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
                   '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
                   '</Relationships>')
        z.writestr("ppt/slideLayouts/slideLayout1.xml", layout)
        z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
                   '</Relationships>')
        z.writestr("ppt/theme/theme1.xml", theme)
        for i, slide in enumerate(slides, 1):
            z.writestr(f"ppt/slides/slide{i}.xml", slide.xml())
            z.writestr(f"ppt/slides/_rels/slide{i}.xml.rels",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                       '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                       '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
                       '</Relationships>')
    print(OUTPUT)


if __name__ == "__main__":
    package()
