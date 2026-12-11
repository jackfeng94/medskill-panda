#!/usr/bin/env python3
"""Critical appraisal of one paper for a journal club: a checklist that fits the design, every
answer tied to words in the paper, then a worksheet and a slide deck built from it.

  python appraise.py checklist --design rct [--lang vi] --out appraisal.json
  python appraise.py check     appraisal.json --paper paper.pdf
  python appraise.py report    appraisal.json --paper paper.pdf --out appraisal.md   (also .html)
  python appraise.py deck      appraisal.json --out build/deck.json [--template t.pptx]

Designs: rct, cohort, case-control, cross-sectional, diagnostic, systematic-review, qualitative.
The questions follow the domains of the usual tools (RoB 2, ROBINS-I, QUADAS-2, AMSTAR 2, the
CASP checklists) in this plugin's own words; name the tool you follow in `tool`.

appraisal.json:
  {"language": "vi", "design": "rct", "tool": "RoB 2 domains",
   "paper": {"title", "authors", "journal", "year", "doi"}, "presenter", "event", "date",
   "why": "why this paper", "background": ["what was known", "the gap"],
   "question": {"framework": "PICO", "rows": [{"label": "P", "text": "..."}]},
   "design_summary": {"population": "...", "arms": ["...", "..."], "n": ["n = 60", "n = 60"],
                      "endpoint": "...", "allocation": "R 1:1"},
   "results": [{"label": "...", "value": "...", "quote": "words in the paper", "where": "page 5"}],
   "items": [{"id": "R1", "answer": "yes|no|unclear|na", "quote": "...", "where": "...", "comment": "..."}],
   "certainty": {"rating": "high|moderate|low|very low", "reasons": ["..."]},
   "strengths": [...], "limitations": [...], "discussion": [...],
   "bottom_line": "one sentence", "critique": [...], "applicability": "...", "references": [...]}

check   Errors: an item not answered or not in the checklist; "yes" without a quote; a quote not
        found word for word in the paper; "no", "unclear" or "na" without a quote or a comment;
        a result whose numbers are not in its quote; no bottom line; a certainty rating not in
        the scale or below the starting level without reasons. Exit 1 on any error.
report  The worksheet: question, answer, the paper's words and where, comment; counts; the
        bottom line. Markdown, and HTML next to it.
deck    deck.json for pptx-deck-building in the classic journal-club order (title, why,
        background, question, design, results, summary, discussion, strengths and limits,
        bottom line, critique, references), with speaker notes on every slide.

The paper is read with submission-readiness's reader (.pdf needs pypdf or PyMuPDF; .docx, .md
and .txt need nothing). Python 3.8+, standard library.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "submission-readiness" / "scripts"))
sys.path.insert(0, str(SKILLS / "deck-makeover" / "scripts"))

from submission_check import norm, read_text  # noqa: E402
from makeover import numbers, variants  # noqa: E402

ANSWERS = ("yes", "no", "unclear", "na")
RATINGS = ("high", "moderate", "low", "very low")
MIN_QUOTE = 12

# id -> (domain, English question, Vietnamese question). Own wording, following the domains of each tool.
CHECKLISTS = {
    "rct": ("RoB 2 / CASP RCT domains", [
        ("R1", "question", "Is the question clearly stated (population, intervention, comparison, outcome)?",
         "Câu hỏi nghiên cứu có rõ (đối tượng, can thiệp, so sánh, kết cục) không?"),
        ("R2", "randomisation", "Was the allocation sequence random and properly generated?",
         "Trình tự phân bổ có ngẫu nhiên và được tạo đúng cách không?"),
        ("R3", "randomisation", "Was the allocation concealed until assignment?",
         "Việc phân bổ có được che giấu đến lúc phân nhóm không?"),
        ("R4", "randomisation", "Were the groups similar at baseline?",
         "Các nhóm có tương đồng lúc ban đầu không?"),
        ("R5", "deviations", "Were participants and the people giving care blinded, or could knowing the group change the care?",
         "Người bệnh và người điều trị có bị làm mù không, hay việc biết nhóm có thể làm thay đổi chăm sóc?"),
        ("R6", "measurement", "Were the outcome assessors blinded to the group?",
         "Người đánh giá kết cục có bị làm mù về nhóm không?"),
        ("R7", "missing data", "Was loss to follow-up small and similar between groups?",
         "Tỷ lệ mất theo dõi có thấp và tương đương giữa các nhóm không?"),
        ("R8", "analysis", "Were participants analysed in the groups they were randomised to (intention to treat)?",
         "Người bệnh có được phân tích theo nhóm đã phân ngẫu nhiên (theo ý định điều trị) không?"),
        ("R9", "reporting", "Was the primary outcome registered or prespecified, and is it the one reported?",
         "Kết cục chính có được đăng ký hoặc định trước, và đúng là kết cục được báo cáo không?"),
        ("R10", "precision", "Was the sample size planned, and is the effect reported with a confidence interval?",
         "Cỡ mẫu có được tính trước, và hiệu quả có được báo cáo kèm khoảng tin cậy không?"),
        ("R11", "harms", "Were harms reported, and do the benefits outweigh harms and costs?",
         "Tác dụng không mong muốn có được báo cáo, và lợi ích có vượt tác hại và chi phí không?"),
        ("R12", "applicability", "Do the results apply to our patients and setting?",
         "Kết quả có áp dụng được cho người bệnh và nơi làm việc của chúng ta không?"),
    ]),
    "cohort": ("ROBINS-I / CASP cohort domains", [
        ("C1", "question", "Is the question clearly stated (population, exposure, comparison, outcome)?",
         "Câu hỏi nghiên cứu có rõ (đối tượng, phơi nhiễm, so sánh, kết cục) không?"),
        ("C2", "selection", "Was the cohort recruited in a way that represents the population of interest?",
         "Nhóm thuần tập có được chọn sao cho đại diện cho quần thể quan tâm không?"),
        ("C3", "exposure", "Was the exposure measured accurately and in the same way for everyone?",
         "Phơi nhiễm có được đo chính xác và như nhau cho mọi người không?"),
        ("C4", "outcome", "Was the outcome measured accurately, ideally by assessors unaware of exposure?",
         "Kết cục có được đo chính xác, tốt nhất bởi người không biết tình trạng phơi nhiễm không?"),
        ("C5", "confounding", "Were the important confounders identified?",
         "Các yếu tố gây nhiễu quan trọng có được xác định không?"),
        ("C6", "confounding", "Were they accounted for in the design or the analysis?",
         "Chúng có được kiểm soát trong thiết kế hoặc phân tích không?"),
        ("C7", "follow-up", "Was follow-up complete enough and long enough?",
         "Thời gian và mức độ theo dõi có đủ không?"),
        ("C8", "precision", "Are the results precise (confidence intervals)?",
         "Kết quả có chính xác không (khoảng tin cậy)?"),
        ("C9", "consistency", "Do the results fit other evidence (dose-response, other studies)?",
         "Kết quả có phù hợp với bằng chứng khác (liều–đáp ứng, nghiên cứu khác) không?"),
        ("C10", "applicability", "Do the results apply to our patients and setting?",
         "Kết quả có áp dụng được cho người bệnh và nơi làm việc của chúng ta không?"),
    ]),
    "case-control": ("CASP case-control domains", [
        ("K1", "question", "Is the question clearly stated?", "Câu hỏi nghiên cứu có rõ không?"),
        ("K2", "cases", "Were the cases defined and recruited in an acceptable way?",
         "Ca bệnh có được định nghĩa và chọn một cách chấp nhận được không?"),
        ("K3", "controls", "Were the controls drawn from the same population as the cases?",
         "Nhóm chứng có được chọn từ cùng quần thể với ca bệnh không?"),
        ("K4", "exposure", "Was the exposure measured the same way in cases and controls (recall bias)?",
         "Phơi nhiễm có được đo như nhau ở ca bệnh và nhóm chứng không (sai lệch nhớ lại)?"),
        ("K5", "confounding", "Were confounders identified and accounted for?",
         "Các yếu tố gây nhiễu có được xác định và kiểm soát không?"),
        ("K6", "precision", "Are the results precise (confidence intervals)?", "Kết quả có chính xác không (khoảng tin cậy)?"),
        ("K7", "applicability", "Do the results apply to our patients and setting?",
         "Kết quả có áp dụng được cho người bệnh và nơi làm việc của chúng ta không?"),
    ]),
    "cross-sectional": ("JBI analytical cross-sectional domains", [
        ("X1", "question", "Is the question clearly stated?", "Câu hỏi nghiên cứu có rõ không?"),
        ("X2", "sampling", "Was the sample representative, with the sampling method described?",
         "Mẫu có đại diện, và cách chọn mẫu có được mô tả không?"),
        ("X3", "response", "Was the response rate adequate, with non-responders described?",
         "Tỷ lệ tham gia có đủ, và người không tham gia có được mô tả không?"),
        ("X4", "measurement", "Were exposure and outcome measured with valid, reliable tools?",
         "Phơi nhiễm và kết cục có được đo bằng công cụ có giá trị và tin cậy không?"),
        ("X5", "confounding", "Were confounders identified and accounted for in the analysis?",
         "Các yếu tố gây nhiễu có được xác định và kiểm soát trong phân tích không?"),
        ("X6", "precision", "Are the results precise (confidence intervals)?", "Kết quả có chính xác không (khoảng tin cậy)?"),
        ("X7", "applicability", "Do the results apply to our patients and setting?",
         "Kết quả có áp dụng được cho người bệnh và nơi làm việc của chúng ta không?"),
    ]),
    "diagnostic": ("QUADAS-2 domains", [
        ("D1", "patient selection", "Was a consecutive or random sample of patients enrolled?",
         "Người bệnh có được chọn liên tiếp hoặc ngẫu nhiên không?"),
        ("D2", "patient selection", "Was a case-control design avoided, and were the patients those the test is meant for?",
         "Có tránh thiết kế bệnh–chứng, và người bệnh có đúng là đối tượng dùng xét nghiệm không?"),
        ("D3", "index test", "Was the index test read without knowing the reference result?",
         "Xét nghiệm cần đánh giá có được đọc mà không biết kết quả tiêu chuẩn tham chiếu không?"),
        ("D4", "index test", "Was the threshold set in advance?", "Ngưỡng có được định trước không?"),
        ("D5", "reference standard", "Is the reference standard likely to classify the condition correctly?",
         "Tiêu chuẩn tham chiếu có phân loại đúng bệnh không?"),
        ("D6", "reference standard", "Was the reference read without knowing the index test result?",
         "Tiêu chuẩn tham chiếu có được đọc mà không biết kết quả xét nghiệm cần đánh giá không?"),
        ("D7", "flow and timing", "Did every patient get the same reference standard, within a suitable interval?",
         "Mọi người bệnh có nhận cùng tiêu chuẩn tham chiếu, trong khoảng thời gian phù hợp không?"),
        ("D8", "flow and timing", "Were all patients included in the analysis?", "Mọi người bệnh có được đưa vào phân tích không?"),
        ("D9", "precision", "Are sensitivity and specificity reported with confidence intervals?",
         "Độ nhạy và độ đặc hiệu có được báo cáo kèm khoảng tin cậy không?"),
        ("D10", "applicability", "Do the patients, test and setting match ours?",
         "Người bệnh, xét nghiệm và bối cảnh có giống của chúng ta không?"),
    ]),
    "systematic-review": ("AMSTAR 2 / CASP systematic review domains", [
        ("S1", "question", "Is the question focused (PICO) and was a protocol registered beforehand?",
         "Câu hỏi có tập trung (PICO) và đề cương có được đăng ký trước không?"),
        ("S2", "search", "Was the search comprehensive (several databases, grey literature, no language limit)?",
         "Tìm kiếm có toàn diện (nhiều cơ sở dữ liệu, tài liệu xám, không giới hạn ngôn ngữ) không?"),
        ("S3", "selection", "Were selection and data extraction done in duplicate?",
         "Việc chọn bài và trích xuất dữ liệu có được làm độc lập bởi hai người không?"),
        ("S4", "risk of bias", "Was the risk of bias of the included studies assessed with a suitable tool?",
         "Nguy cơ sai lệch của các nghiên cứu được chọn có được đánh giá bằng công cụ phù hợp không?"),
        ("S5", "synthesis", "Was it sensible to combine the results, and was heterogeneity explored?",
         "Gộp kết quả có hợp lý, và tính không đồng nhất có được phân tích không?"),
        ("S6", "publication bias", "Was publication bias assessed?", "Sai lệch xuất bản có được đánh giá không?"),
        ("S7", "certainty", "Was the certainty of evidence graded (GRADE)?",
         "Mức độ chắc chắn của bằng chứng có được xếp hạng (GRADE) không?"),
        ("S8", "precision", "Are the pooled results precise?", "Kết quả gộp có chính xác không?"),
        ("S9", "applicability", "Do the results apply to our patients and setting?",
         "Kết quả có áp dụng được cho người bệnh và nơi làm việc của chúng ta không?"),
    ]),
    "qualitative": ("CASP qualitative domains", [
        ("Q1", "aims", "Are the aims clearly stated?", "Mục tiêu có được nêu rõ không?"),
        ("Q2", "method", "Is a qualitative method appropriate to the aims?", "Phương pháp định tính có phù hợp với mục tiêu không?"),
        ("Q3", "recruitment", "Was recruitment appropriate to the aims?", "Cách tuyển chọn có phù hợp với mục tiêu không?"),
        ("Q4", "data collection", "Were data collected in a way that addresses the question?",
         "Dữ liệu có được thu thập theo cách trả lời được câu hỏi không?"),
        ("Q5", "reflexivity", "Was the relationship between researcher and participants considered?",
         "Mối quan hệ giữa nhà nghiên cứu và người tham gia có được xem xét không?"),
        ("Q6", "ethics", "Were ethical issues taken into account?", "Các vấn đề đạo đức có được xem xét không?"),
        ("Q7", "analysis", "Was the analysis rigorous?", "Phân tích có chặt chẽ không?"),
        ("Q8", "findings", "Are the findings clearly stated and supported by the data?",
         "Kết quả có được nêu rõ và được dữ liệu hỗ trợ không?"),
        ("Q9", "value", "How valuable is the research for our practice?", "Nghiên cứu có giá trị thế nào với thực hành của chúng ta?"),
    ]),
}
# Where certainty starts before downgrading (GRADE): randomised trials high, observational low.
START = {"rct": "high", "systematic-review": "high", "diagnostic": "high", "cohort": "low", "case-control": "low",
         "cross-sectional": "low", "qualitative": None}

LABELS = {
    "vi": dict(why="Vì sao chọn bài này", background="Bối cảnh", question="Câu hỏi nghiên cứu",
               design="Thiết kế nghiên cứu", results="Kết quả chính", summary="Tóm tắt kết quả",
               discussion="Bàn luận của tác giả", strengths="Điểm mạnh", limitations="Hạn chế",
               appraisal="Thẩm định: điểm mạnh và hạn chế", critique="Nhận xét của người trình bày",
               references="Tài liệu tham khảo", population="Đối tượng", endpoint="Kết cục chính",
               item="Câu hỏi", answer="Trả lời", evidence="Bằng chứng trong bài", comment="Nhận xét",
               worksheet="Phiếu thẩm định", certainty="Mức độ chắc chắn", bottom="Kết luận",
               applicability="Khả năng áp dụng", measure="Kết cục", value="Kết quả trong bài",
               yes="Có", no="Không", unclear="Không rõ", na="Không áp dụng",
               high="cao", moderate="trung bình", low="thấp", **{"very low": "rất thấp"}),
    "en": dict(why="Why this paper", background="Background", question="The question",
               design="Study design", results="Main results", summary="Results at a glance",
               discussion="The authors' discussion", strengths="Strengths", limitations="Limitations",
               appraisal="Appraisal: strengths and limitations", critique="The presenter's critique",
               references="References", population="Population", endpoint="Primary endpoint",
               item="Question", answer="Answer", evidence="Evidence in the paper", comment="Comment",
               worksheet="Appraisal worksheet", certainty="Certainty", bottom="Bottom line",
               applicability="Applicability", measure="Outcome", value="As reported",
               yes="Yes", no="No", unclear="Unclear", na="Not applicable",
               high="high", moderate="moderate", low="low", **{"very low": "very low"}),
}


def lang_of(spec: dict) -> str:
    return spec.get("language") if spec.get("language") in LABELS else "vi"


def checklist(design: str, lang: str) -> dict:
    tool, items = CHECKLISTS[design]
    k = 2 if lang == "en" else 3
    return {"language": lang, "design": design, "tool": tool,
            "paper": {"title": "", "authors": "", "journal": "", "year": "", "doi": ""},
            "presenter": "", "event": "", "date": "", "why": "", "background": [],
            "question": {"framework": "PICO", "rows": [{"label": x, "text": ""} for x in "PICO"]},
            "design_summary": {"population": "", "arms": [], "n": [], "endpoint": "", "allocation": ""},
            "results": [],
            "items": [{"id": i[0], "domain": i[1], "question": i[k], "answer": "", "quote": "", "where": "", "comment": ""}
                      for i in items],
            "certainty": {"rating": "", "reasons": []},
            "strengths": [], "limitations": [], "discussion": [], "bottom_line": "", "critique": [],
            "applicability": "", "references": []}


def questions(design: str, lang: str) -> dict:
    k = 2 if lang == "en" else 3
    return {i[0]: (i[1], i[k]) for i in CHECKLISTS.get(design, ("", []))[1]}


def found(quote: str, paper_norm: str) -> bool:
    q = norm(quote)
    if q in paper_norm:
        return True
    # PDF text loses hyphens at line ends and spaces around symbols; try without spaces as a last resort.
    return re.sub(r"[\s-]", "", q) in re.sub(r"[\s-]", "", paper_norm)


def check(spec: dict, paper: str | None) -> tuple[list, list]:
    errors, warnings = [], []
    design = spec.get("design")
    if design not in CHECKLISTS:
        return ["design must be one of: " + ", ".join(CHECKLISTS)], []
    pn = norm(paper) if paper is not None else None
    expected = questions(design, "en")
    seen = set()

    def quote_ok(where, quote):
        if len(norm(quote)) < MIN_QUOTE:
            errors.append("{}: quote too short to find reliably (at least {} characters)".format(where, MIN_QUOTE))
            return False
        if pn is not None and not found(quote, pn):
            errors.append("{}: quote not found word for word in the paper: '{}'".format(where, quote[:80]))
            return False
        return True

    for it in spec.get("items", []):
        iid = it.get("id")
        where = "items[{}]".format(iid)
        if iid not in expected:
            errors.append("{}: not a question of the {} checklist".format(where, design))
            continue
        seen.add(iid)
        ans = str(it.get("answer", "")).strip().lower()
        if ans not in ANSWERS:
            errors.append("{}: answer must be yes, no, unclear or na".format(where))
            continue
        quote, comment = (it.get("quote") or "").strip(), (it.get("comment") or "").strip()
        if ans == "yes" and not quote:
            errors.append("{}: 'yes' needs the paper's words in `quote`".format(where))
        elif quote:
            quote_ok(where, quote)
            if not it.get("where"):
                warnings.append("{}: say where the quote is (`where`: page or section)".format(where))
        elif not comment:
            errors.append("{}: '{}' needs a quote or a comment saying what is missing".format(where, ans))
    for iid in expected:
        if iid not in seen:
            errors.append("items: {} not answered".format(iid))

    results = spec.get("results") or []
    if not results:
        errors.append("results: at least one main result with its quote")
    for i, r in enumerate(results):
        where = "results[{}]".format(i)
        if not r.get("label") or not r.get("value") or not r.get("quote"):
            errors.append("{}: needs `label`, `value` and `quote`".format(where))
            continue
        if quote_ok(where, r["quote"]):
            qn = norm(r["quote"])
            for n in numbers(r["value"]):
                if not any(re.search(r"(?<![\d.,])" + re.escape(v.lower()) + r"(?![\d])", qn) for v in variants(n)):
                    errors.append("{}: {} in the value is not in the quote".format(where, n))

    cert = spec.get("certainty") or {}
    rating = str(cert.get("rating", "")).strip().lower()
    if rating not in RATINGS:
        if design != "qualitative":
            errors.append("certainty.rating must be one of: " + ", ".join(RATINGS))
    else:
        start = START.get(design)
        if start and RATINGS.index(rating) > RATINGS.index(start) and not cert.get("reasons"):
            errors.append("certainty: {} starts {} and is rated {}; give the reasons for downgrading".format(design, start, rating))
        if start and RATINGS.index(rating) < RATINGS.index(start) and not cert.get("reasons"):
            errors.append("certainty: rated above the starting level ({}) without reasons for upgrading".format(start))
    if not (spec.get("bottom_line") or "").strip():
        errors.append("bottom_line: the one sentence the audience should remember")
    for key in ("why", "critique", "applicability"):
        if not spec.get(key):
            warnings.append("{}: empty".format(key))
    if not spec.get("limitations"):
        warnings.append("limitations: none listed; every study has some")
    title = (spec.get("paper") or {}).get("title")
    if pn is not None and title and not found(title, pn):
        warnings.append("paper.title not found in the paper text; check it is the right file")
    return errors, warnings


def counts(spec: dict) -> dict:
    out = {a: 0 for a in ANSWERS}
    for it in spec.get("items", []):
        a = str(it.get("answer", "")).lower()
        if a in out:
            out[a] += 1
    return out


def report_md(spec: dict) -> str:
    lang = lang_of(spec)
    L = LABELS[lang]
    q = questions(spec["design"], lang)
    p = spec.get("paper") or {}
    lines = ["# {}: {}".format(L["worksheet"], p.get("title", "")), "",
             "{} · {} {} · {}".format(p.get("authors", ""), p.get("journal", ""), p.get("year", ""), spec.get("tool", "")), ""]
    c = counts(spec)
    lines += [" · ".join("{}: {}".format(L[a], c[a]) for a in ANSWERS), "",
              "| # | {} | {} | {} | {} |".format(L["item"], L["answer"], L["evidence"], L["comment"]),
              "|---|---|---|---|---|"]
    for it in spec.get("items", []):
        dom, text = q.get(it.get("id"), ("", it.get("question", "")))
        ev = "“{}” ({})".format(it["quote"], it.get("where", "")) if it.get("quote") else ""
        cell = lambda s: str(s or "").replace("|", "\\|").replace("\n", " ")
        lines.append("| {} | {} | {} | {} | {} |".format(it.get("id"), cell(text), L.get(str(it.get("answer")).lower(), it.get("answer")),
                                                      cell(ev), cell(it.get("comment"))))
    cert = spec.get("certainty") or {}
    if cert.get("rating"):
        lines += ["", "**{}:** {}".format(L["certainty"], L.get(cert["rating"].lower(), cert["rating"]))]
        lines += ["- " + r for r in cert.get("reasons", [])]
    if spec.get("applicability"):
        lines += ["", "**{}:** {}".format(L["applicability"], spec["applicability"])]
    lines += ["", "**{}:** {}".format(L["bottom"], spec.get("bottom_line", "")), ""]
    return "\n".join(lines)


def report_html(spec: dict) -> str:
    lang = lang_of(spec)
    L = LABELS[lang]
    q = questions(spec["design"], lang)
    p = spec.get("paper") or {}
    e = html.escape
    rows = []
    for it in spec.get("items", []):
        dom, text = q.get(it.get("id"), ("", it.get("question", "")))
        a = str(it.get("answer", "")).lower()
        ev = ('<q>{}</q><span class="where">{}</span>'.format(e(it["quote"]), e(it.get("where", ""))) if it.get("quote") else "")
        rows.append('<tr><td class="id">{}</td><td><span class="dom">{}</span>{}</td><td class="a {}">{}</td><td>{}</td><td>{}</td></tr>'.format(
            e(it.get("id", "")), e(dom), e(text), a.replace(" ", "-"), e(L.get(a, a)), ev, e(it.get("comment", ""))))
    c = counts(spec)
    cert = spec.get("certainty") or {}
    css = ("body{font:15px/1.5 Inter,'Segoe UI',Arial,sans-serif;color:#16212B;max-width:1100px;margin:32px auto;padding:0 24px}"
           "h1{font:700 26px/1.25 'Source Serif 4',Georgia,serif;margin:0 0 6px}.meta{color:#55636F;margin-bottom:18px}"
           "table{border-collapse:collapse;width:100%;border-top:2px solid #16212B}td,th{border-bottom:1px solid #D9D4CB;"
           "padding:8px 10px;vertical-align:top;text-align:left}th{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:#6B6458}"
           ".id{font-weight:700;width:44px}.dom{display:block;font-size:12px;color:#6B6458;text-transform:uppercase;letter-spacing:.05em}"
           ".a{font-weight:700;width:90px}.a.yes{color:#2E7D4F}.a.no{color:#B4362C}.a.unclear{color:#8A5B00}.a.na{color:#6B6458}"
           "q{display:block;font-style:normal;color:#33414D}q:before{content:'“'}q:after{content:'”'}"
           ".where{font-size:12px;color:#6B6458}.tally{margin:0 0 14px;font-weight:600}"
           ".bottom{margin-top:22px;border-left:6px solid #0F5E7A;padding:8px 14px;font:600 18px/1.4 'Source Serif 4',Georgia,serif}")
    tally = " · ".join("{}: {}".format(L[a], c[a]) for a in ANSWERS)
    extra = ""
    if cert.get("rating"):
        extra += "<p><b>{}:</b> {}</p>".format(e(L["certainty"]), e(L.get(cert["rating"].lower(), cert["rating"])))
        if cert.get("reasons"):
            extra += "<ul>" + "".join("<li>{}</li>".format(e(r)) for r in cert["reasons"]) + "</ul>"
    if spec.get("applicability"):
        extra += "<p><b>{}:</b> {}</p>".format(e(L["applicability"]), e(spec["applicability"]))
    return ('<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{t}</title><style>{css}</style></head><body>'
            '<h1>{t}</h1><div class="meta">{meta}</div><p class="tally">{tally}</p><table><thead><tr><th>#</th><th>{h1}</th>'
            '<th>{h2}</th><th>{h3}</th><th>{h4}</th></tr></thead><tbody>{rows}</tbody></table>{extra}'
            '<div class="bottom">{bottom}</div></body></html>').format(
        lang=lang, t=e(L["worksheet"] + ": " + p.get("title", "")), css=css,
        meta=e("{} · {} {} · {}".format(p.get("authors", ""), p.get("journal", ""), p.get("year", ""), spec.get("tool", ""))),
        tally=e(tally), h1=e(L["item"]), h2=e(L["answer"]), h3=e(L["evidence"]), h4=e(L["comment"]),
        rows="".join(rows), extra=extra, bottom=e(spec.get("bottom_line", "")))


def _list(v):
    return v if isinstance(v, list) else [v] if v else []


def _citation(p: dict) -> str:
    parts = [p.get("authors"), p.get("journal"), str(p.get("year") or "")]
    s = ". ".join(x for x in parts if x)
    return s + (". DOI: " + p["doi"] if p.get("doi") else "")


def deck(spec: dict, template: str | None = None) -> dict:
    lang = lang_of(spec)
    L = LABELS[lang]
    p = spec.get("paper") or {}
    notes = spec.get("notes") or {}
    cite = _citation(p)
    slides = [{"type": "title", "title": p.get("title", ""), "subtitle": cite, "presenter": spec.get("presenter", ""),
               "event": spec.get("event", ""), "date": spec.get("date", ""), "role": "title",
               "notes": notes.get("title") or "Introduce the paper, the journal and why it matters to this audience."}]
    if spec.get("why"):
        slides.append({"type": "bullets", "title": L["why"], "bullets": _list(spec["why"]), "role": "why",
                       "notes": notes.get("why") or "Say in one breath why this paper is worth the group's hour."})
    if spec.get("background"):
        slides.append({"type": "bullets", "title": L["background"], "bullets": _list(spec["background"]), "role": "background",
                       "notes": notes.get("background") or "What was known, what was missing, what the authors set out to do."})
    qn = spec.get("question") or {}
    rows = [r for r in qn.get("rows", []) if r.get("text")]
    if rows:
        slides.append({"type": "pico", "title": qn.get("title") or L["question"], "rows": rows, "role": "question",
                       "notes": notes.get("question") or "Read the question in the {} framework.".format(qn.get("framework", "PICO"))})
    ds = spec.get("design_summary") or {}
    arms = _list(ds.get("arms"))
    if ds.get("population") and arms:
        ns = _list(ds.get("n")) + [""] * len(arms)
        nodes = [{"id": "pop", "x": 0, "y": 0.15, "w": 0.24, "h": 0.7, "text": [L["population"], ds["population"]]}]
        edges = []
        k = len(arms)
        if ds.get("allocation"):
            nodes.append({"id": "r", "x": 0.29, "y": 0.4, "w": 0.08, "h": 0.2, "text": ds["allocation"], "style": "primary", "shape": "circle"})
            edges.append({"from": "pop", "to": "r"})
        gap = 0.06
        h = (1 - gap * (k - 1)) / k
        for i, arm in enumerate(arms[:4]):
            style = "int" if i == 0 else "ctl" if i == 1 else "muted"
            nodes.append({"id": "a%d" % i, "x": 0.42, "y": round(i * (h + gap), 3), "w": 0.32, "h": round(h, 3),
                          "text": [arm] + ([ns[i]] if ns[i] else []), "style": style})
            edges.append({"from": "r" if ds.get("allocation") else "pop", "to": "a%d" % i, "elbow": True})
        if ds.get("endpoint"):
            nodes.append({"id": "ep", "x": 0.79, "y": 0.15, "w": 0.21, "h": 0.7, "text": [L["endpoint"], ds["endpoint"]]})
            edges += [{"from": "a%d" % i, "to": "ep", "elbow": True} for i in range(min(k, 4))]
        slides.append({"type": "diagram", "title": ds.get("title") or L["design"], "nodes": nodes, "edges": edges,
                       "role": "design", "notes": notes.get("design") or "Walk through who was enrolled, how they were allocated and what was measured."})
    res = spec.get("results") or []
    if res:
        slides.append({"type": "table", "title": spec.get("results_title") or L["results"],
                       "columns": [L["measure"], L["value"]], "rows": [[r["label"], r["value"]] for r in res], "col_widths": [0.6, 0.4],
                       "role": "results", "notes": notes.get("results") or "\n".join(
                           "{}: {} ({})".format(r["label"], r["value"], r.get("where", "")) for r in res)})
        top = res[:3]
        slides.append({"type": "big-number", "title": spec.get("summary_title") or L["summary"],
                       "numbers": [{"value": r.get("headline") or r["value"], "label": r["label"]} for r in top],
                       "role": "results-summary",
                       "notes": notes.get("summary") or "The numbers to remember, as reported in the paper."})
    if spec.get("discussion"):
        slides.append({"type": "bullets", "title": L["discussion"], "bullets": _list(spec["discussion"]), "role": "discussion",
                       "notes": notes.get("discussion") or "How the authors read their result, before our own appraisal."})
    slides.append({"type": "two-column", "title": spec.get("appraisal_title") or L["appraisal"], "role": "appraisal",
                   "left": {"heading": L["strengths"], "bullets": _list(spec.get("strengths")) or ["—"], "style": "primary"},
                   "right": {"heading": L["limitations"], "bullets": _list(spec.get("limitations")) or ["—"], "style": "muted"},
                   "notes": notes.get("appraisal") or _appraisal_note(spec, L)})
    support = []
    cert = spec.get("certainty") or {}
    if cert.get("rating"):
        support.append("{}: {}".format(L["certainty"], L.get(cert["rating"].lower(), cert["rating"])))
    if spec.get("applicability"):
        support.append(spec["applicability"])
    slides.append({"type": "key-message", "message": spec.get("bottom_line", ""), "support": support, "role": "bottom-line",
                   "notes": notes.get("bottom_line") or "Say the bottom line, then stop and let the group react."})
    if spec.get("critique"):
        slides.append({"type": "bullets", "title": L["critique"], "bullets": _list(spec["critique"]), "role": "critique",
                       "notes": notes.get("critique") or "Your own view, separate from the authors'. Open the discussion."})
    refs = [cite] + _list(spec.get("references"))
    slides.append({"type": "references", "title": L["references"], "items": [r for r in refs if r], "role": "references",
                   "notes": notes.get("references") or "The appraised paper first, then the other sources."})
    out = {"cite": cite, "page_numbers": True, "slides": slides}
    if template:
        out["template"] = template
    return out


def _appraisal_note(spec: dict, L: dict) -> str:
    c = counts(spec)
    q = questions(spec["design"], lang_of(spec))
    weak = [it for it in spec.get("items", []) if str(it.get("answer", "")).lower() in ("no", "unclear")]
    lines = ["{} ({}): {}".format(L["worksheet"], spec.get("tool", ""), ", ".join("{} {}".format(L[a], c[a]) for a in ANSWERS))]
    lines += ["{} {}: {}".format(it["id"], L[str(it["answer"]).lower()], q.get(it["id"], ("", ""))[1]) for it in weak]
    return "\n".join(lines)


def load_paper(path: str | None) -> str | None:
    return read_text(path) if path else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("checklist")
    c.add_argument("--design", required=True, choices=sorted(CHECKLISTS))
    c.add_argument("--lang", default="vi", choices=sorted(LABELS))
    c.add_argument("--out", required=True)
    k = sub.add_parser("check")
    k.add_argument("appraisal")
    k.add_argument("--paper")
    k.add_argument("--json", action="store_true")
    r = sub.add_parser("report")
    r.add_argument("appraisal")
    r.add_argument("--paper")
    r.add_argument("--out", required=True)
    d = sub.add_parser("deck")
    d.add_argument("appraisal")
    d.add_argument("--out", required=True)
    d.add_argument("--template")
    a = ap.parse_args(argv)

    if a.cmd == "checklist":
        out = Path(a.out)
        if out.exists():
            print("appraise: {} exists; not overwritten".format(out), file=sys.stderr)
            return 1
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(checklist(a.design, a.lang), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("appraise: wrote {} ({} questions, {})".format(out, len(CHECKLISTS[a.design][1]), CHECKLISTS[a.design][0]))
        return 0

    spec = json.loads(Path(a.appraisal).read_text(encoding="utf-8"))
    if a.cmd == "deck":
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(deck(spec, a.template), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("appraise: wrote {} ({} slides)".format(out, len(deck(spec)["slides"])))
        return 0

    errors, warnings = check(spec, load_paper(a.paper))
    if a.cmd == "check":
        if a.json:
            print(json.dumps({"errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
        else:
            for x in errors:
                print("ERROR   " + x)
            for x in warnings:
                print("warning " + x)
            print("appraise: {} errors, {} warnings{}".format(len(errors), len(warnings),
                                                            "" if a.paper else " (no --paper: quotes not checked)"))
        return 1 if errors else 0
    if errors:
        for x in errors:
            print("ERROR   " + x)
        print("appraise: fix the errors before writing the worksheet", file=sys.stderr)
        return 1
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".md").write_text(report_md(spec), encoding="utf-8")
    out.with_suffix(".html").write_text(report_html(spec), encoding="utf-8")
    print("appraise: wrote {} and {}".format(out.with_suffix(".md"), out.with_suffix(".html")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
