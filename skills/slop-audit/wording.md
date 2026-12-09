# Slide wording: short, plain, specific

Read this before writing slide text (stage 6) and when fixing S15, S18, S20, S22 or S23 findings.
The slide carries the claim and the number. Explanations, caveats and transitions go in the
speaker notes.

## Limits

| What | Limit | Checked by |
|------|-------|------------|
| Title | One assertion, 12 words or fewer (Vietnamese: about 16 syllables) | read it |
| Bullets | 3 per slide, 4 at most | read it |
| One bullet or line | 16 words (Vietnamese: 22 syllables) | `lint_slop.py` S22 |
| Body text per slide | 40 words (Vietnamese: 60 syllables), title and credit excluded | S18 |
| Figure credit | 90 characters, names the source only | S23, `check_spec.py` |

## Cutting a line

1. Keep the number and the comparison; drop the frame around them.
2. Drop words that repeat the title.
3. Use a noun phrase instead of a sentence when the verb adds nothing.
4. Delete a stock phrase rather than replacing it with another one.

| Before | After |
|--------|-------|
| Structured postoperative care was associated with a significantly lower rate of polyp recurrence over the 24-month follow-up period | Recurrence 18% vs 31% at 24 months |
| It is important to note that the subgroup analyses play a key role in understanding the results | Subgroups: exploratory only |
| This chart shows that symptoms improved in both arms | (delete; the title already says it) |
| Chăm sóc có cấu trúc đóng vai trò quan trọng trong việc giảm tỷ lệ tái phát polyp một cách hiệu quả | Tái phát 18% so với 31% sau 24 tháng |
| Không chỉ cải thiện triệu chứng mà còn mở ra hướng tiếp cận mới cho bệnh nhân | SNOT-22 giảm 12 điểm, kéo dài đến tháng 24 |
| Như hình trên cho thấy, có thể thấy rằng hai nhóm khác biệt rõ rệt | (xóa; tiêu đề đã nói điều này) |

## Words to drop

English: it is important to note, plays a key role, pivotal, crucial, holistic, leverage,
underscores, landscape, delve, robust, seamless, game-changer, paradigm shift, furthermore,
moreover, in conclusion, as we can see, this chart shows.

Tiếng Việt: đóng vai trò quan trọng / then chốt, góp phần nâng cao, mở ra hướng, hứa hẹn,
một cách hiệu quả / toàn diện / đáng kể, không chỉ… mà còn, bức tranh toàn cảnh, hành trình,
chìa khóa, vượt trội, vô cùng, cực kỳ, tóm lại, nhìn chung, đáng chú ý là, có thể thấy rằng,
như hình trên cho thấy.

## Figure credits

- One line directly under the image it credits, starting at the image's left edge
  (`pptx_from_spec.py` places it there). Not in the slide footer, not under the bullets.
- Name where that image comes from: author, journal, year, figure or panel.
  `Source: Long GV et al. NEJM 2026, Fig. 1A` · `Nguồn: Long GV và cs. NEJM 2026, Hình 1A`.
- Own chart from trial data: cite the trial, not the plotting tool.
  `Data: KEYNOTE-054 (Eggermont 2021)`.
- Do not describe the picture ("this figure shows…") or the edits ("recoloured, cropped"):
  the title carries the message, `figures/manifest.json` records the edits.
- An AI-drawn illustration says so in the credit (`Illustration: AI-generated, anatomy checked
  by the author`); that disclosure is not process narration.
- The figure must support the title. If the title is about recurrence at 24 months, the
  picture is the recurrence curve, not a schema of the trial.
