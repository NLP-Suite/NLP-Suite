"""A small, synthetic PC-ACE database: the xlsx tables PC-ACE exports, for testing the PC-ACE analyzer without a real
database (none ships with the NLP Suite, and the real ones are not ours to publish).

The data is invented, in the shape of Franzosi's story grammar: Event > Semantic triplet > Participant-S, Process,
Participant-O, each made of simplex objects with text, number or date values. Three newspaper documents, four
events. The column names are the ones DB_PCACE_data_analysis_util reads (its reading_list renames the IDs), so the
tables only test the analyzer against the analyzer's own idea of the schema, not against PC-ACE itself.

    python tests/fixtures/pcace_mock.py <folder>
"""

import os
import sys

TEXT, NUMBER, DATE = 1, 2, 3

# setup: the object types --------------------------------------------------------------------------------------
# (ID, name, grammar rule)
SETUP_COMPLEX = [
    (1, "Event", "<event> ::= {<semantic triplet>}"),
    (2, "Semantic triplet", "<semantic triplet> ::= <participant-s> <process> [<participant-o>]"),
    (3, "Participant-S", "<participant-s> ::= <actor> [<number of actors>] [<race>]"),
    (4, "Process", "<process> ::= <action> [<date of action>] [<city>]"),
    (5, "Participant-O", "<participant-o> ::= <actor> [<race>]"),
]
SETUP_SIMPLEX = [
    (1, "Actor", TEXT),
    (2, "Number of actors", NUMBER),
    (3, "Race", TEXT),
    (4, "Action", TEXT),
    (5, "Date of action", DATE),
    (6, "City", TEXT),
]
# (ID, higher complex, lower complex, name, required, order)
SETUP_XREF_COMPLEX = [
    (1, 1, 2, "Semantic triplet", 1, 1),
    (2, 2, 3, "Participant-S", 1, 1),
    (3, 2, 4, "Process", 1, 2),
    (4, 2, 5, "Participant-O", 0, 3),
]
# (ID, complex, simplex, name, required, order)
SETUP_XREF_SIMPLEX = [
    (1, 3, 1, "Actor", 1, 1),
    (2, 3, 2, "Number of actors", 0, 2),
    (3, 3, 3, "Race", 0, 3),
    (4, 4, 4, "Action", 1, 1),
    (5, 4, 5, "Date of action", 0, 2),
    (6, 4, 6, "City", 0, 3),
    (7, 5, 1, "Actor", 1, 1),
    (8, 5, 3, "Race", 0, 2),
]

# data: four events in three documents ------------------------------------------------------------------------
DOCUMENTS = [
    (1, "Atlanta Constitution_04-24-1899.txt", "1899-04-24"),
    (2, "Macon Telegraph_04-25-1899.txt", "1899-04-25"),
    (3, "Savannah Morning News_06-02-1904.txt", "1904-06-02"),
]
# (document, subject actor, number, race, action, date, city, object actor, object race)
EVENTS = [
    (1, "mob", 2000, "white", "lynched", "1899-04-23", "Newnan", "Sam Hose", "black"),
    (2, "mob", 500, "white", "burned", "1899-04-23", "Newnan", "Sam Hose", "black"),
    (2, "sheriff", 1, "unknown", "arrested", "1899-04-22", "Marshallville", "Sam Hose", "black"),
    (3, "crowd", 300, "white", "hanged", "1904-06-01", "Statesboro", "Paul Reed", "black"),
]


def tables():
    """{table file name: (header, rows)} for every table the analyzer reads."""
    t = {
        "setup_Complex.xlsx": (["ID", "Name", "GrammarRule_Text"], [list(r) for r in SETUP_COMPLEX]),
        "setup_Simplex.xlsx": (["ID", "Name", "ValueType"], [list(r) for r in SETUP_SIMPLEX]),
        "setup_Document.xlsx": (["ID", "Name"], [[1, "Newspaper article"]]),
        "setup_xref_Complex-Complex.xlsx": (
            ["ID", "HigherComplex", "LowerComplex", "Name", "Required", "Order"],
            [list(r) for r in SETUP_XREF_COMPLEX],
        ),
        "setup_xref_Simplex-Complex.xlsx": (
            ["ID", "Complex", "Simplex", "Name", "Required", "Order"],
            [list(r) for r in SETUP_XREF_SIMPLEX],
        ),
        "setup_xref_Simplex-Document.xlsx": (["ID", "Simplex", "Name", "Required", "Order"], []),
    }
    complexes, simplexes, texts, numbers, dates = [], [], [], [], []
    xref_cc, xref_sc, xref_cd = [], [], []
    ids = {"c": 0, "s": 0, "v": 0, "cc": 0, "sc": 0}

    def new(kind):
        ids[kind] += 1
        return ids[kind]

    def complex_(setup_id, doc, count):
        cid = new("c")
        name = {c[0]: c[1] for c in SETUP_COMPLEX}[setup_id]
        complexes.append([cid, setup_id, f"{name} {count}"])
        xref_cd.append([len(xref_cd) + 1, cid, doc])
        return cid

    def simplex(complex_id, setup_simplex, value):
        sid, vid = new("s"), new("v")
        value_type = {s[0]: s[2] for s in SETUP_SIMPLEX}[setup_simplex]
        {TEXT: texts, NUMBER: numbers, DATE: dates}[value_type].append([vid, value, 0])
        simplexes.append([sid, setup_simplex, vid, 0])
        xref = next(x[0] for x in SETUP_XREF_SIMPLEX if x[1] == complexes[complex_id - 1][1] and x[2] == setup_simplex)
        xref_sc.append([new("sc"), xref, sid, complex_id, len([r for r in xref_sc if r[3] == complex_id]) + 1])

    def link(higher, lower, xref, order):
        xref_cc.append([new("cc"), higher, xref, lower, order])

    for n, (doc, subj, number, race, action, date, city, obj, obj_race) in enumerate(EVENTS, 1):
        event = complex_(1, doc, n)
        triplet = complex_(2, doc, n)
        link(event, triplet, 1, 1)
        s = complex_(3, doc, n)
        simplex(s, 1, subj)
        simplex(s, 2, number)
        simplex(s, 3, race)
        p = complex_(4, doc, n)
        simplex(p, 4, action)
        simplex(p, 5, date)
        simplex(p, 6, city)
        o = complex_(5, doc, n)
        simplex(o, 1, obj)
        simplex(o, 3, obj_race)
        for order, (lower, xref) in enumerate(((s, 2), (p, 3), (o, 4)), 1):
            link(triplet, lower, xref, order)

    t.update(
        {
            "data_Complex.xlsx": (["ID", "ComplexType", "Identifier"], complexes),
            "data_Simplex.xlsx": (["ID", "SimplexType", "refValue", "Locked"], simplexes),
            "data_SimplexText.xlsx": (["ID", "Value", "Locked"], texts),
            "data_SimplexNumber.xlsx": (["ID", "Value", "Locked"], numbers),
            "data_SimplexDate.xlsx": (["ID", "Value", "Locked"], dates),
            "data_xref_Simplex-Complex.xlsx": (["ID", "xrefID", "Simplex", "Complex", "Order"], xref_sc),
            "data_xref_Complex-Complex.xlsx": (["ID", "HigherComplex", "xrefID", "LowerComplex", "Order"], xref_cc),
            "data_xref_AnyComplex-Complex.xlsx": (["ID", "Complex", "AnyComplex"], []),
            "data_Document.xlsx": (["ID", "Name", "Date"], [list(d) for d in DOCUMENTS]),
            "data_xref_Complex-Document.xlsx": (["ID", "Complex", "Document"], xref_cd),
            "data_xref_Simplex-Document.xlsx": (["ID", "Simplex", "Document"], []),
            "data_xref_Simplex-Simplex-Document.xlsx": (["ID", "xrefID", "Simplex", "Document"], []),
            "data_xref_comment-complex.xlsx": (["ID", "Complex", "Comment"], []),
            "data_xref_comment-simplex.xlsx": (["ID", "Simplex", "Comment"], []),
            "data_xref_Comment-Document.xlsx": (["ID", "Document", "Comment"], []),
            "data_xref_VComment.xlsx": (["ID", "Comment"], []),
            "data_xref_VComment-Document.xlsx": (["ID", "Document"], []),
            "utility_Security.xlsx": (["ID", "Database"], [[1, "PC-ACE mock (synthetic)"]]),
        }
    )
    return t


def write(folder):
    """Writes the tables as xlsx files into folder; returns their paths."""
    import openpyxl

    os.makedirs(folder, exist_ok=True)
    paths = []
    for name, (header, rows) in tables().items():
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(header)
        for row in rows:
            ws.append(row)
        path = os.path.join(folder, name)
        wb.save(path)
        paths.append(path)
    return paths


if __name__ == "__main__":
    sys.stdout.write("\n".join(write(sys.argv[1])) + "\n")
