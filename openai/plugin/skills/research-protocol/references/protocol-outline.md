# Protocol outline

The outline most Vietnamese universities and hospitals use for a thesis or an institutional
research protocol (đề cương luận văn, đề tài cấp cơ sở). The school's or the ethics committee's
own form always wins: when the user gives one, follow its headings and order instead.

| # | Vietnamese heading | What goes in it |
|---|---|---|
| 1 | Đặt vấn đề | The problem and why it matters here, what is known, the gap, the question. Ends with the objectives. |
| 2 | Mục tiêu nghiên cứu | 1–3 objectives, each starting with a verb that matches the design ("Mô tả…", "Xác định tỷ lệ…", "Đánh giá kết quả…", "Phân tích mối liên quan…"). Every objective has a matching result table in section 4. |
| 3 | Tổng quan tài liệu | Background, definitions, studies in Vietnam and abroad (with references), what this study adds. |
| 4 | Đối tượng và phương pháp nghiên cứu | See below. |
| 5 | Dự kiến kết quả | Empty result tables (dummy tables), one group per objective, built from the variable list. |
| 6 | Dự kiến bàn luận | One line per objective on what the results will be compared with. |
| 7 | Kế hoạch và kinh phí | Timeline (Gantt) and budget, when the form asks for them. |
| 8 | Tài liệu tham khảo | In the school's style (often Vancouver, Vietnamese references first). |
| 9 | Phụ lục | Case report form, consent form and information sheet, interview questionnaire, approvals. |

## Section 4: Đối tượng và phương pháp

1. **Đối tượng nghiên cứu**: tiêu chuẩn lựa chọn, tiêu chuẩn loại trừ (each criterion measurable).
2. **Địa điểm và thời gian**.
3. **Thiết kế nghiên cứu**: name the design precisely (mô tả cắt ngang, bệnh–chứng, thuần tập tiến cứu/hồi cứu, can thiệp có nhóm chứng, thử nghiệm lâm sàng ngẫu nhiên, nghiên cứu chẩn đoán).
4. **Cỡ mẫu và cách chọn mẫu**: the formula, every assumed value with its source, the
   adjustment for loss to follow-up, and the sampling method (toàn bộ, thuận tiện, ngẫu nhiên hệ
   thống, cụm…). Use `scripts/sample_size.py`; paste its paragraph.
5. **Biến số và chỉ số nghiên cứu**: the variable table (name, definition, type, how measured,
   unit or categories), grouped by objective. It is `variables.csv`.
6. **Công cụ và quy trình thu thập**: the case report form, who collects, from which source,
   how measurements are standardised. A flow chart of the study steps.
7. **Xử lý và phân tích số liệu**: software, descriptive statistics, the tests for each
   objective (planned before the data exist), the significance level.
8. **Sai số và cách khắc phục**: selection, information and confounding bias, and what the
   design does about each.
9. **Đạo đức nghiên cứu**: ethics committee approval, informed consent (or the reason for a
   waiver), confidentiality (study codes, no names on forms, where the key is kept), the
   right to withdraw, risks and benefits.

## Reporting guideline by design

Use the matching checklist while writing the methods, so the paper can report it later:
STROBE (observational), CONSORT (randomised trial; SPIRIT for its protocol), STARD
(diagnostic accuracy), TRIPOD (prediction model), CARE (case report), PRISMA (systematic review).

## Consent form: the parts every version has

Purpose of the study; what taking part involves and how long; possible risks and discomforts;
possible benefits; alternatives; confidentiality and who sees the data; that taking part is
voluntary and refusing changes nothing in their care; how to withdraw; costs and compensation;
who to contact (investigator and ethics committee); signature lines for the participant (or
legal representative) and the investigator, with the date. Write it in plain language the
participant can read, at the level of a newspaper, not a textbook.
