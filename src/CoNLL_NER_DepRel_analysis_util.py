"""CoNLL Table Analyzer: NER and DepRel analysis from a CoNLL table already made, by any parser (#1479, #816).

Before, named entities and dependency relations were counted only while a parser or the NER GUI ran. These read
them from the table:
  entities: one row per named entity, its whole text ("New York", not New and York), from the table's
    Multi-Word Expression column (Stanza, spaCy, and Stanford CoreNLP from 1.6.53), or, in older CoreNLP tables
    without it, from consecutive tokens of one type in a sentence (ner_spans_util);
  dependency relations: one row per token, its DepRel and the relation's description (Universal Dependencies).

entity_rows() and deprel_rows() are pure (tests/test_CoNLL_NER_DepRel_analysis_util.py); NER_DepRel_stats()
writes the csv files and charts.
"""

import ner_spans_util

ENTITY_HEADER = ["Entity", "NER", "Sentence ID", "Document ID", "Document"]
DEPREL_HEADER = ["DepRel", "DepRel description", "Form", "Sentence ID", "Document ID", "Document"]

_NOT_AN_ENTITY = ("", "O", "_", "nan", "None")


def _cell(row, index):
    if index is None or index >= len(row):
        return ""
    value = row[index]
    return "" if value is None else str(value)


def _entity_type(tag):
    tag = str(tag or "").strip()
    if len(tag) > 2 and tag[1] == "-" and tag[0] in "BIESLU":
        return tag[2:]
    return tag


def entity_rows(header, rows):
    """[Entity, NER, Sentence ID, Document ID, Document] for each named entity in the table."""
    pos = {h: i for i, h in enumerate(header)}
    if "Form" not in pos or "NER" not in pos:
        return []
    form, ner = pos["Form"], pos["NER"]
    sid, did, doc = pos.get("Sentence ID"), pos.get("Document ID"), pos.get("Document")
    out = []
    if "Multi-Word Expression" in pos:
        mwe = pos["Multi-Word Expression"]
        for row in rows:
            text = _cell(row, mwe).strip()
            if text in _NOT_AN_ENTITY:
                continue
            out.append([text, _entity_type(_cell(row, ner)), _cell(row, sid), _cell(row, did), _cell(row, doc)])
        return out
    # no Multi-Word Expression column (CoreNLP tables before 1.6.53): one sentence at a time
    sentence = []
    for row in rows + [None]:
        key = None if row is None else (_cell(row, did), _cell(row, sid))
        if sentence and (row is None or key != (_cell(sentence[0], did), _cell(sentence[0], sid))):
            tags = [_cell(r, ner) for r in sentence]
            if not any(len(t) > 2 and t[1] == "-" for t in tags):
                tags = ner_spans_util.tags_from_types(tags)
            spans = ner_spans_util.entity_spans([_cell(r, form) for r in sentence], tags)
            for r, text, tag in zip(sentence, spans, tags, strict=True):
                if text:
                    out.append([text, _entity_type(tag), _cell(r, sid), _cell(r, did), _cell(r, doc)])
            sentence = []
        if row is not None:
            sentence.append(row)
    return out


def deprel_rows(header, rows):
    """[DepRel, description, Form, Sentence ID, Document ID, Document] for each token with a DepRel."""
    import Stanford_CoreNLP_tags_util

    pos = {h: i for i, h in enumerate(header)}
    if "DepRel" not in pos:
        return []
    out = []
    for row in rows:
        deprel = _cell(row, pos["DepRel"]).strip()
        if deprel in ("", "_", "nan"):
            continue
        description = Stanford_CoreNLP_tags_util.dict_DEPREL.get(deprel, "")
        out.append(
            [
                deprel,
                description,
                _cell(row, pos.get("Form")),
                _cell(row, pos.get("Sentence ID")),
                _cell(row, pos.get("Document ID")),
                _cell(row, pos.get("Document")),
            ]
        )
    return out


def NER_DepRel_stats(inputFilename, outputDir, header, rows, openOutputFiles, chartPackage, dataTransformation):
    """Write the entity and DepRel csv files and their frequency charts; returns the files to open."""
    import csv

    import charts_util
    import IO_files_util

    filesToOpen = []
    for label, file_header, table, charts in (
        (
            "NER",
            ENTITY_HEADER,
            entity_rows(header, rows),
            [
                ([[0, 1]], "NER_type", "Frequency Distribution of Named Entity Types", "NER type"),
                ([[0, 0]], "NER_entity", "Frequency Distribution of Named Entities", "Named entity"),
            ],
        ),
        (
            "DepRel",
            DEPREL_HEADER,
            deprel_rows(header, rows),
            [([[0, 0]], "DepRel", "Frequency Distribution of Dependency Relations (DepRel)", "DepRel")],
        ),
    ):
        if not table:
            print("   CoNLL table analyzer: no " + label + " values in " + inputFilename)  # noqa: T201
            continue
        outputFilename = IO_files_util.generate_output_file_name(inputFilename, "", outputDir, ".csv", label, "list")
        with open(outputFilename, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(file_header)
            writer.writerows(table)
        filesToOpen.append(outputFilename)
        if chartPackage == "No charts":
            continue
        for columns, file_label, title, x_label in charts:
            outputFiles = charts_util.run_all(
                columns,
                outputFilename,
                outputDir,
                outputFileLabel=file_label,
                chartPackage=chartPackage,
                dataTransformation=dataTransformation,
                chart_type_list=["bar"],
                chart_title=title,
                column_xAxis_label_var=x_label,
                hover_info_column_list=[],
                count_var=1,
                complete_sid=False,
            )
            if outputFiles:
                filesToOpen.extend(outputFiles if isinstance(outputFiles, list) else [outputFiles])
    return filesToOpen
