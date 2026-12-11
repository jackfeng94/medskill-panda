#!/bin/sh
# DEMO-STUDY: one simulated study from protocol to talk, with the plugin's own tools.
#   protocol (sample size, codebook, case report form, data-entry workbook)
#   → data check → Table 1 and the main comparisons → abstract checked against the numbers
#   → conference talk built from the same numbers, in Vietnamese and English.
# Needs python-docx, python-pptx and openpyxl. Fails on any finding.
set -e
X=$(cd "$(dirname "$0")" && pwd)
R=$(cd "$X/../.." && pwd)
S=$R/skills
P=$S/pptx-deck-building/scripts
VARS=$S/research-protocol/assets/example/variables.csv
DATA=$S/data-analysis/assets/example/data.csv
AB=$S/conference-abstract/assets/example
cd "$X"
mkdir -p protocol analysis

# 1. Protocol: sample size with its formula and source, then the codebook, CRF and workbook.
python3 "$S/research-protocol/scripts/sample_size.py" two-proportions --p1 0.35 --p2 0.15 --dropout 0.08 \
  --source "Giả định minh hoạ cho ví dụ, không trích từ nghiên cứu thật" --md protocol/sample-size.md > /dev/null
python3 "$S/research-protocol/scripts/sample_size.py" two-proportions --p1 0.35 --p2 0.15 --dropout 0.08 \
  --source "Giả định minh hoạ cho ví dụ, không trích từ nghiên cứu thật" --json > protocol/sample-size.json
python3 "$S/research-protocol/scripts/variables.py" check "$VARS"
python3 "$S/research-protocol/scripts/variables.py" build "$VARS" --out protocol --title "DEMO-STUDY" > /dev/null

# 2. Analysis: the data are checked against the codebook before anything is computed.
rm -f analysis/values.json analysis/results.json analysis/effect.md
python3 "$S/data-analysis/scripts/analyze.py" profile "$DATA" --codebook protocol/codebook.json --out analysis > /dev/null
python3 "$S/data-analysis/scripts/analyze.py" table1 "$DATA" --codebook protocol/codebook.json --by nhom --out analysis > /dev/null
for O in tai_phat snot22_12t; do
  python3 "$S/data-analysis/scripts/analyze.py" effect "$DATA" --codebook protocol/codebook.json --outcome $O \
    --exposure nhom --exposed 1 --out analysis > /dev/null
done
echo "# analysis: profile clean, Table 1 and two comparisons in analysis/values.json"

# 3. Abstract: limits from the call, every number from values.json, the same numbers in both languages.
python3 "$S/conference-abstract/scripts/abstract.py" check "$AB/abstract_en.md" --rules "$AB/rules.json" --call "$AB/call.txt" --values analysis/values.json
python3 "$S/conference-abstract/scripts/abstract.py" check "$AB/abstract_vi.md" --rules "$AB/rules_vi.json" --call "$AB/call.txt" --values analysis/values.json
python3 "$S/conference-abstract/scripts/abstract.py" compare "$AB/abstract_vi.md" "$AB/abstract_en.md"
cmp -s "$AB/values.json" analysis/values.json || { echo "conference-abstract/assets/example/values.json is out of date"; exit 1; }

# 4. Talk: deck.json from values.json, then the PowerPoint and every check.
python3 make_deck.py "$X" > /dev/null
for L in vi en; do
  (cd "deck/$L" && mkdir -p out &&
   python3 "$P/check_spec.py" deck.json --recipe conference &&
   python3 "$P/pptx_from_spec.py" deck.json out/demo-study.pptx > /dev/null &&
   python3 "$P/check_pptx.py" out/demo-study.pptx &&
   python3 "$S/slop-audit/scripts/lint_slop.py" out/demo-study.pptx --lang "$L")
done
echo "DEMO-STUDY example: all checks passed"
