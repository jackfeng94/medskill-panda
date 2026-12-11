"""Build the DEMO-STUDY conference talk (deck.json) from the analysis, in Vietnamese and English.

    python make_deck.py <example-dir>

Every number on a slide is read from analysis/values.json and analysis/results.json, written by
data-analysis; nothing is typed in. The data are simulated (160 rows, seed 11).
"""
import json
import sys
from pathlib import Path

X = Path(sys.argv[1]).resolve()
ROOT = X.parents[1]
sys.path.insert(0, str(ROOT / "skills" / "data-analysis" / "scripts"))
from analyze import fmt, p_text  # noqa: E402

V = json.loads((X / "analysis" / "values.json").read_text(encoding="utf-8"))
R = json.loads((X / "analysis" / "results.json").read_text(encoding="utf-8"))
SS = json.loads((X / "protocol" / "sample-size.json").read_text(encoding="utf-8"))

T = {
 "vi": dict(
  title="Chăm sóc theo dõi có cấu trúc sau phẫu thuật nội soi mũi xoang",
  subtitle="Nghiên cứu so sánh trên dữ liệu mô phỏng · ví dụ DEMO-STUDY",
  presenter="Nhóm nghiên cứu ví dụ", event="Hội nghị Tai Mũi Họng ví dụ 2027", date="Dữ liệu mô phỏng, không phải người bệnh thật",
  bg_title="Polyp tái phát thường gặp sau phẫu thuật; theo dõi có cấu trúc có giúp không?",
  bg=["Polyp hay tái phát sau phẫu thuật nội soi",
      "Có cấu trúc: nội soi theo lịch, hướng dẫn rửa mũi, kiểm tra dùng corticoid",
      "Mục tiêu: so sánh tái phát và SNOT-22 sau 12 tháng với chăm sóc thường quy"],
  design_title="{n} người bệnh, mỗi hình thức chăm sóc {n1} người",
  pop="Người lớn 18–85 tuổi sau phẫu thuật nội soi mũi xoang", a="Chăm sóc có cấu trúc", b="Chăm sóc thường quy",
  ep=["Kết cục chính", "Polyp tái phát trên nội soi trong 12 tháng", "Kết cục phụ: SNOT-22 sau 12 tháng"],
  ss="Cỡ mẫu dự kiến {n} mỗi nhóm (giả định tái phát {p1}% so với {p2}%, lực 80%)",
  t1_title="Hai nhóm tương đồng lúc ban đầu", col=["Đặc điểm", "Có cấu trúc", "Thường quy", "p"],
  age="Tuổi, trung bình ± ĐLC", female="Nữ, n (%)", asthma="Hen phế quản, n (%)", lm="Lund–Mackay, trung bình ± ĐLC",
  snot0="SNOT-22 trước mổ, trung vị [KTPV]",
  rec_title="Tái phát thấp hơn ở nhóm có cấu trúc nhưng chưa có ý nghĩa thống kê",
  rec_cat=["Có cấu trúc", "Thường quy"], rec_series="Tái phát trong 12 tháng (%)",
  big_title="Điểm triệu chứng tốt hơn rõ sau 12 tháng",
  rr="Nguy cơ tương đối tái phát", rr_ctx="KTC 95% {lo}–{hi}; {p}", md="Chênh lệch SNOT-22 (điểm)", md_ctx="KTC 95% {lo} đến {hi}; {p}",
  lim_title="Điểm mạnh và hạn chế", strengths="Điểm mạnh", limits="Hạn chế",
  s=["Đề cương, phiếu thu thập và phân tích theo cùng một bộ mã biến", "Mọi con số lấy từ kết quả phân tích, không gõ tay"],
  l=["Không phân bổ ngẫu nhiên: còn nhiễu", "Cỡ mẫu nhỏ cho kết cục tái phát", "Dữ liệu mô phỏng: chỉ để minh hoạ quy trình"],
  key="Theo dõi có cấu trúc liên quan với triệu chứng tốt hơn; tác động lên tái phát cần thử nghiệm lớn hơn",
  key_support="SNOT-22 thấp hơn {md} điểm; RR tái phát {rr} (KTC 95% {lo}–{hi})",
  refs="Tài liệu tham khảo", cite="DEMO-STUDY · dữ liệu mô phỏng (seed 11)",
  n_title="Đặt tiêu đề trên kết luận, đọc từng con số từ values.json.",
 ),
 "en": dict(
  title="Structured follow-up care after endoscopic sinus surgery",
  subtitle="A comparative study on simulated data · DEMO-STUDY example",
  presenter="Example study group", event="Example ENT Congress 2027", date="Simulated data, no real patients",
  bg_title="Polyps often recur after surgery; does structured follow-up help?",
  bg=["Chronic rhinosinusitis with nasal polyps often recurs after endoscopic surgery",
      "Structured care: scheduled endoscopy, irrigation coaching, steroid adherence review",
      "Aim: compare recurrence and SNOT-22 at 12 months with routine care"],
  design_title="{n} patients, {n1} in each type of care",
  pop="Adults 18–85 years after endoscopic sinus surgery", a="Structured care", b="Routine care",
  ep=["Primary outcome", "Polyp recurrence on endoscopy within 12 months", "Secondary: SNOT-22 at 12 months"],
  ss="Planned sample size {n} per group (assumed recurrence {p1}% vs {p2}%, 80% power)",
  t1_title="The groups were similar at baseline", col=["Characteristic", "Structured", "Routine", "p"],
  age="Age, mean ± SD", female="Women, n (%)", asthma="Asthma, n (%)", lm="Lund–Mackay, mean ± SD",
  snot0="SNOT-22 before surgery, median [IQR]",
  rec_title="Recurrence was lower with structured care but not statistically significant",
  rec_cat=["Structured", "Routine"], rec_series="Recurrence within 12 months (%)",
  big_title="Symptom scores were clearly better at 12 months",
  rr="Risk ratio for recurrence", rr_ctx="95% CI {lo}–{hi}; {p}", md="SNOT-22 difference (points)", md_ctx="95% CI {lo} to {hi}; {p}",
  lim_title="Strengths and limitations", strengths="Strengths", limits="Limitations",
  s=["Protocol, case report form and analysis share one codebook", "Every number comes from the analysis, none typed by hand"],
  l=["Not randomised: confounding remains", "Small sample for the recurrence outcome", "Simulated data: shows the workflow only"],
  key="Structured follow-up was linked to better symptoms; its effect on recurrence needs a larger trial",
  key_support="SNOT-22 lower by {md} points; recurrence RR {rr} (95% CI {lo}–{hi})",
  refs="References", cite="DEMO-STUDY · simulated data (seed 11)",
  n_title="The title states the conclusion; every number is read from values.json.",
 ),
}
REFS = ["Fokkens WJ, Lund VJ, Hopkins C, et al. European Position Paper on Rhinosinusitis and Nasal Polyps 2020. Rhinology. 2020;58(Suppl S29):1-464.",
        "Hopkins C, Gillett S, Slack R, Lund VJ, Browne JP. Psychometric validity of the 22-item Sinonasal Outcome Test. Clin Otolaryngol. 2009;34(5):447-454."]


def row(t1, name):
    return next(r for r in t1["rows"] if r["name"] == name)


def deck(lang):
    L = T[lang]
    f = lambda x, d=1: fmt(x, d, lang)
    t1 = R["table1"]
    n, n1, n2 = V["n"], V["nhom=1.n"], V["nhom=2.n"]
    eff = "effect.tai_phat.nhom."
    md = "effect.snot22_12t.nhom."
    pr = lambda key: p_text(V[key], lang)

    def mean_sd(name, g):
        return "{} ± {}".format(f(V["{}.{}.mean".format(name, g)]), f(V["{}.{}.sd".format(name, g)]))

    def npct(name, g):
        return "{} ({})".format(V["{}.{}.n".format(name, g)], f(V["{}.{}.pct".format(name, g)]))

    def med(name, g):
        return "{} [{}–{}]".format(f(V["{}.{}.median".format(name, g)]), f(V["{}.{}.q1".format(name, g)]), f(V["{}.{}.q3".format(name, g)]))

    pv = lambda name: p_text(V[name + ".p"], lang).replace("p = ", "").replace("p ", "")
    slides = [
        {"type": "title", "title": L["title"], "subtitle": L["subtitle"], "presenter": L["presenter"], "event": L["event"],
         "date": L["date"], "role": "title", "notes": L["subtitle"] + ". " + L["date"] + "."},
        {"type": "bullets", "title": L["bg_title"], "bullets": L["bg"], "role": "background",
         "notes": L["bg"][2] + "."},
        {"type": "diagram", "title": L["design_title"].format(n=n, n1=n1), "role": "design",
         "nodes": [{"id": "pop", "x": 0, "y": 0.15, "w": 0.26, "h": 0.6, "text": [L["pop"]]},
                   {"id": "a", "x": 0.36, "y": 0.0, "w": 0.3, "h": 0.36, "text": [L["a"], "n = {}".format(n1)], "style": "int"},
                   {"id": "b", "x": 0.36, "y": 0.54, "w": 0.3, "h": 0.36, "text": [L["b"], "n = {}".format(n2)], "style": "ctl"},
                   {"id": "ep", "x": 0.76, "y": 0.1, "w": 0.24, "h": 0.7, "text": L["ep"]}],
         "edges": [{"from": "pop", "to": "a", "elbow": True}, {"from": "pop", "to": "b", "elbow": True},
                   {"from": "a", "to": "ep", "elbow": True}, {"from": "b", "to": "ep", "elbow": True}],
         "notes": L["ss"].format(n=SS["n_adjusted"], p1=f(100 * SS["inputs"]["p1"], 0), p2=f(100 * SS["inputs"]["p2"], 0)) + "."},
        {"type": "table", "title": L["t1_title"], "columns": L["col"], "col_widths": [0.46, 0.2, 0.2, 0.14], "role": "results",
         "rows": [[L["age"], mean_sd("tuoi", 1), mean_sd("tuoi", 2), pv("tuoi")],
                  [L["female"], npct("gioi=2", 1), npct("gioi=2", 2), pv("gioi")],
                  [L["asthma"], npct("hen=1", 1), npct("hen=1", 2), pv("hen")],
                  [L["lm"], mean_sd("lund_mackay", 1), mean_sd("lund_mackay", 2), pv("lund_mackay")],
                  [L["snot0"], med("snot22", 1), med("snot22", 2), pv("snot22")]],
         "notes": "Table 1, analysis/table1.md. n = {} and {}.".format(n1, n2)},
        {"type": "chart", "title": L["rec_title"], "chart": "column", "categories": L["rec_cat"], "role": "results",
         "series": [{"name": L["rec_series"], "values": [V[eff + "risk_exposed_pct"], V[eff + "risk_reference_pct"]]}],
         "number_format": "0.0", "credit": L["cite"],
         "notes": "{}: {} vs {}. {}".format(L["rec_series"], f(V[eff + "risk_exposed_pct"]), f(V[eff + "risk_reference_pct"]), pr(eff + "p"))},
        {"type": "big-number", "title": L["big_title"], "role": "results-summary",
         "numbers": [{"value": "−" + f(abs(V[md + "md"])), "label": L["md"],
                      "context": L["md_ctx"].format(lo="−" + f(abs(V[md + "md_lo"])), hi="−" + f(abs(V[md + "md_hi"])), p=pr(md + "p"))},
                     {"value": f(V[eff + "rr"], 2), "label": L["rr"],
                      "context": L["rr_ctx"].format(lo=f(V[eff + "rr_lo"], 2), hi=f(V[eff + "rr_hi"], 2), p=pr(eff + "p"))}],
         "notes": "analysis/effect.md"},
        {"type": "two-column", "title": L["lim_title"], "role": "appraisal",
         "left": {"heading": L["strengths"], "bullets": L["s"], "style": "primary"},
         "right": {"heading": L["limits"], "bullets": L["l"], "style": "muted"}, "notes": L["l"][0] + "."},
        {"type": "key-message", "message": L["key"], "role": "bottom-line",
         "support": L["key_support"].format(md=f(abs(V[md + "md"])), rr=f(V[eff + "rr"], 2), lo=f(V[eff + "rr_lo"], 2), hi=f(V[eff + "rr_hi"], 2)),
         "notes": L["key"] + "."},
        {"type": "references", "title": L["refs"], "items": REFS, "role": "references", "notes": L["cite"]},
    ]
    return {"cite": L["cite"], "page_numbers": True, "slides": slides}


for lang in ("vi", "en"):
    out = X / "deck" / lang / "deck.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(deck(lang), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(out)
