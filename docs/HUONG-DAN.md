# Hướng dẫn sử dụng Medskill Panda từ A đến Z

[English](GUIDE.md) · **Tiếng Việt**

Hướng dẫn này dành cho người **chưa từng dùng terminal hay Claude Code**. Làm lần lượt từ
trên xuống; mỗi bước có cách kiểm tra đã làm đúng chưa. Lần đầu mất khoảng 20–30 phút.

**Mục lục**

1. [Medskill Panda làm được gì](#1-medskill-panda-làm-được-gì)
2. [Cần chuẩn bị gì](#2-cần-chuẩn-bị-gì)
3. [Mở terminal](#3-mở-terminal)
4. [Cài Claude Code](#4-cài-claude-code)
5. [Tạo thư mục làm việc và đăng nhập](#5-tạo-thư-mục-làm-việc-và-đăng-nhập)
6. [Cài plugin Medskill Panda](#6-cài-plugin-medskill-panda)
7. [Làm bài thuyết trình đầu tiên](#7-làm-bài-thuyết-trình-đầu-tiên)
8. [Kiểm tra một bộ slide có sẵn](#8-kiểm-tra-một-bộ-slide-có-sẵn)
9. [Viết bài báo, luận văn, đề cương](#9-viết-bài-báo-luận-văn-đề-cương)
10. [Làm tiếp vào hôm sau](#10-làm-tiếp-vào-hôm-sau)
11. [Để agent Panda chọn giúp bạn](#11-để-agent-panda-chọn-giúp-bạn)
12. [Không dùng terminal: Studio, ChatGPT và Codex](#12-không-dùng-terminal-studio-chatgpt-và-codex)
13. [Cập nhật plugin](#13-cập-nhật-plugin)
14. [Xử lý sự cố](#14-xử-lý-sự-cố)
15. [Lưu ý về dữ liệu và trách nhiệm](#15-lưu-ý-về-dữ-liệu-và-trách-nhiệm)
16. [Giải thích thuật ngữ](#16-giải-thích-thuật-ngữ)

---

## 1. Medskill Panda làm được gì

Medskill Panda là một **plugin** (gói mở rộng) cho **Claude Code**, trợ lý AI chạy trên máy
tính của bạn. Sau khi cài, bạn chỉ cần gõ yêu cầu bằng tiếng Việt hoặc tiếng Anh, ví dụ
*"Làm slide journal club 15 phút về thử nghiệm SINUS-52"*, và plugin sẽ:

1. hỏi bạn một lượt câu hỏi (đối tượng nghe, thời lượng, ngôn ngữ, định dạng…);
2. lập kế hoạch từng slide, chọn bố cục trong danh mục Bamboo, và **chờ bạn duyệt**;
3. tra cứu PubMed, ClinicalTrials.gov…, ghi lại nguồn và câu trích cho từng con số;
4. vẽ biểu đồ từ dữ liệu, dựng slide HTML, PowerPoint hoặc PDF;
5. tự kiểm tra: số liệu so với nguồn, dấu hiệu "slide do máy làm", thông tin bệnh nhân;
6. giao file cùng báo cáo: cái gì đã kiểm chứng, cái gì chưa.

Với bài báo, luận văn, đề cương, quy trình tương tự nhưng đầu ra là file Word, LaTeX hoặc
Markdown, bằng tiếng Việt, tiếng Anh hoặc song ngữ. Hướng dẫn này dùng Claude Code trong
terminal; muốn làm trên trình duyệt, hoặc trong ChatGPT và Codex, xem
[mục 12](#12-không-dùng-terminal-studio-chatgpt-và-codex).

![Quy trình](../assets/pipeline.vi.e8ded3ad.png)

## 2. Cần chuẩn bị gì

| Thứ cần có | Ghi chú |
|------------|---------|
| Máy tính macOS, Windows 10/11 hoặc Linux | Có kết nối internet |
| Tài khoản Claude **trả phí** (Pro, Max, Team hoặc Enterprise) hoặc tài khoản Claude Console | Claude Code không chạy với tài khoản miễn phí |
| Python 3.8 trở lên | Để các bước tự kiểm tra hoạt động. macOS và Linux thường có sẵn; trên Windows cài từ python.org và **tích "Add python.exe to PATH"** khi cài |
| PowerPoint, Word hoặc LibreOffice | Chỉ để mở file kết quả `.pptx`, `.docx` |

Không cần biết lập trình. Bạn chỉ gõ vài lệnh có sẵn trong hướng dẫn này.

## 3. Mở terminal

Terminal là cửa sổ để gõ lệnh.

- **macOS:** nhấn `Cmd + Space`, gõ `Terminal`, nhấn Enter.
- **Windows:** nhấn phím Windows, gõ `PowerShell`, chọn **Windows PowerShell**.
- **Linux:** nhấn `Ctrl + Alt + T`.

Mỗi khi hướng dẫn có một khung lệnh, hãy **sao chép nguyên khung**, dán vào terminal và nhấn
Enter. Trên Windows, dán bằng chuột phải hoặc `Ctrl + V`.

## 4. Cài Claude Code

Chọn **một** lệnh đúng với máy của bạn.

**macOS hoặc Linux:**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**Windows, trong PowerShell:**

```powershell
irm https://claude.ai/install.ps1 | iex
```

**Windows, nếu bạn dùng Command Prompt (CMD) thay vì PowerShell:**

```bat
curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd
```

**Kiểm tra:** đóng terminal, mở lại, rồi gõ:

```bash
claude --version
```

Nếu thấy một số phiên bản là đã cài xong. Nếu báo *"claude is not recognized"* hoặc
*"command not found"*, xem [Xử lý sự cố](#14-xử-lý-sự-cố).

> Lệnh cài lấy từ tài liệu chính thức của Claude Code:
> [code.claude.com/docs/en/setup](https://code.claude.com/docs/en/setup). Nếu lệnh trên không
> chạy, hãy xem trang đó vì lệnh có thể đã đổi.

## 5. Tạo thư mục làm việc và đăng nhập

Mỗi bài thuyết trình hoặc bài báo nên có một thư mục riêng. Tạo thư mục `bai-noi` trong thư
mục Documents:

**macOS hoặc Linux:**

```bash
mkdir -p ~/Documents/bai-noi && cd ~/Documents/bai-noi
```

**Windows (PowerShell):**

```powershell
mkdir $HOME\Documents\bai-noi; cd $HOME\Documents\bai-noi
```

Khởi động Claude Code trong thư mục đó:

```bash
claude
```

Lần đầu, Claude Code mở trình duyệt để bạn **đăng nhập** tài khoản Claude. Đăng nhập xong,
quay lại terminal. Khi thấy ô nhập có dấu `>` là sẵn sàng.

## 6. Cài plugin Medskill Panda

Trong ô nhập của Claude Code (không phải terminal thường), gõ lần lượt hai lệnh sau, mỗi lệnh
nhấn Enter:

```text
/plugin marketplace add jackfeng94/medskill-panda
```

```text
/plugin install medskill-panda@medskill-panda
```

Làm theo lời nhắc trên màn hình nếu có. Sau đó **thoát Claude Code** (gõ `/exit` hoặc nhấn
`Ctrl + C` hai lần) rồi chạy lại `claude` để plugin được nạp.

**Kiểm tra:** gõ `/plugin` và xem `medskill-panda` có trong danh sách đã cài. Hoặc gõ
`/medskill-panda:status`; nếu Claude trả lời rằng chưa có bài nói nào là plugin đã chạy.

## 7. Làm bài thuyết trình đầu tiên

### 7.1. Chuẩn bị tài liệu (không bắt buộc)

Nếu bạn có bài báo PDF, guideline hoặc template PowerPoint của bệnh viện, hãy chép chúng vào
thư mục `bai-noi` trước. Plugin sẽ dùng chúng làm nguồn chính và tìm thêm nếu thiếu.

### 7.2. Gõ yêu cầu

Trong Claude Code, gõ yêu cầu bằng lời thường. Ví dụ:

```text
Làm slide journal club 15 phút về bài báo SINUS-52 trong file sinus-52.pdf, cho bác sĩ nội trú
```

### 7.3. Trả lời câu hỏi

Lượt đầu, plugin **chỉ hỏi chứ chưa làm gì**. Bạn nhận khoảng 6–8 câu hỏi đánh số, mỗi câu
có đáp án gợi ý. Bạn có thể trả lời ngắn:

```text
1 đồng ý; 2 15 phút + 5 phút hỏi đáp; 3 tiếng Việt, giữ thuật ngữ tiếng Anh; 4 PowerPoint;
5 dùng template bv.pptx; 6 người trình bày: BS. Nguyễn Văn A, khoa Tim mạch
```

Plugin tóm tắt thành `brief.md` và hỏi bạn xác nhận. Trả lời *"Đúng"* hoặc sửa chỗ sai.

### 7.4. Duyệt kế hoạch

Plugin viết `plan.md`: tiêu đề từng slide (là một câu kết luận), hình minh hoạ, các con số
cần tìm, thời gian mỗi slide. Mở file này hoặc đọc ngay trên màn hình, rồi:

- đồng ý: gõ *"Duyệt kế hoạch"*;
- muốn sửa: nói rõ, ví dụ *"Gộp slide 4 và 5, thêm một slide về tác dụng phụ"*.

**Trước khi bạn duyệt, plugin không dựng slide nào.** Đây là chủ ý: một bộ phận tự động
(gọi là *hook*) chặn việc ghi vào thư mục `build/` và `out/` cho đến khi kế hoạch được duyệt.

### 7.5. Chờ plugin làm việc

Plugin tra cứu, vẽ hình, dựng slide rồi tự kiểm tra. Việc này mất vài phút đến vài chục phút
tuỳ độ dài. Bạn có thể đọc tiến độ trên màn hình. Nếu Claude Code hỏi xin phép chạy lệnh hoặc
ghi file, đọc và chọn **Yes**.

### 7.6. Mở kết quả

Mọi thứ nằm trong một thư mục con mang tên bài nói, ví dụ `bai-noi/sinus-52/`:

| File | Là gì |
|------|-------|
| `out/<tên>.html` | Bộ slide HTML. Mở bằng Chrome, Edge, Safari hoặc Firefox |
| `out/<tên>.pptx` | Bộ slide PowerPoint (nếu bạn chọn PowerPoint). Mọi chữ, sơ đồ, biểu đồ đều sửa được |
| `audit/` | Báo cáo kiểm tra: số liệu, nguồn, dấu hiệu "slide do máy làm" |
| `brief.md`, `plan.md` | Thông tin bài nói và kế hoạch bạn đã duyệt |
| `evidence/` | Nguồn, câu trích và vị trí trong bài báo của từng con số |
| `STATUS.md` | Tiến độ từng bước |

Mở thư mục nhanh từ terminal: macOS `open .`, Windows `explorer .`.

![Ví dụ bộ slide HTML](../assets/example-slides.vi.0745477e.png)

*Ví dụ bộ slide HTML do plugin dựng từ dữ liệu mô phỏng (thư mục `examples/demo-crs`).*

![Ví dụ bộ slide PowerPoint](../assets/example-pptx.vi.56f66d78.png)

*Cùng thử nghiệm thành một bài journal club 12 slide hoàn chỉnh bằng PowerPoint trong template: mục lục, câu hỏi PICO, sơ đồ thử nghiệm, hình kèm câu chốt, độ lớn hiệu quả, điểm mạnh và hạn chế, kết luận, tài liệu tham khảo. Sơ đồ và biểu đồ sửa được.*

**Trình chiếu file HTML:**

| Phím | Tác dụng |
|------|----------|
| `→`, `Space`, `Enter` | Slide tiếp / bước tiếp |
| `←` | Slide trước |
| `F` | Toàn màn hình |
| `N` | Ghi chú cho người nói |
| `L` | Bút laser |
| `P` | Bút vẽ; `C` khoanh tròn; `Z` hoàn tác; `E` xoá nét trên slide |
| `Esc` | Về con trỏ thường |
| `1`–`9` | Nhảy đến slide số đó |

### 7.7. Sửa sau khi đã có slide

Cứ nói bằng lời: *"Slide 6 nhiều chữ quá, rút còn 3 ý"*, *"Đổi biểu đồ cột thành forest
plot"*, *"Thêm slide tài liệu tham khảo"*. Plugin sửa đúng bước liên quan và kiểm tra lại.

Các loại biểu đồ plugin vẽ từ dữ liệu, bạn có thể gọi tên khi yêu cầu sửa:

![Các loại biểu đồ](../assets/chart-gallery.vi.5a52b044.png)

### 7.8. Journal club từ một bài báo (PDF)

Chép file PDF bài báo vào thư mục làm việc rồi gõ, ví dụ:

```text
Làm journal club 15 phút bằng PowerPoint từ trial.pdf, tiếng Việt
```

Sau các câu hỏi thường lệ và khi bạn duyệt kế hoạch, plugin đọc toàn văn PDF, ghi mọi con số kèm
trang và câu trích, lấy hình (đường Kaplan–Meier, forest plot) từ chính PDF, rồi dựng bộ slide
đầy đủ: tiêu đề kèm trích dẫn bài báo, mục lục, câu hỏi dạng PICO, sơ đồ thử nghiệm, kết quả kèm
một câu chốt, độ lớn hiệu quả, điểm mạnh và hạn chế, kết luận, tài liệu tham khảo và slide kết,
có ghi chú người nói trên mọi slide. Trước khi dựng, plugin kiểm tra không thiếu phần nào.

### 7.9. Chọn bố cục trước (Bamboo)

Lúc lập kế hoạch, plugin chọn cho mỗi slide hoặc mỗi mục một bố cục trong danh mục Bamboo và ghi
lựa chọn vào `plan.md`. Danh mục có 60 kiểu slide chia theo 8 việc (mở đầu, thiết kế, quy trình, kết
quả lâm sàng, biểu đồ, chẩn đoán và mô hình, hình ảnh và thí nghiệm, omics), 108 bộ khung cho cả
bài, 24 bố cục poster và 7 style. Trong Studio, **Bamboo → Gợi ý** hỏi bạn đang trình bày gì và
slide cần nói gì, rồi đưa ra ba bố cục kèm lý do. Bạn cũng có thể xem trước:

```text
Cho xem bố cục Bamboo cho journal club 5 slide, style wetlab
```

Bạn nhận một danh sách ngắn, ví dụ *S085 Journal club 5 slide*, kèm thứ tự slide và khi nào hợp
với từng phương án. Nói phương án bạn chọn, hoặc tự mở danh mục bằng trình duyệt:
`skills/presentation-bamboo/assets/medskill-panda-bamboo.html` trong thư mục plugin. Bố cục chỉ
là khung trống có nhãn: nội dung vẫn lấy từ tài liệu của bạn và kế hoạch bạn đã duyệt.

### 7.10. Làm lại slide cũ

Có bài giảng năm ngoái, chữ dày đặc, template cũ? Giữ nội dung và để Panda dựng lại:

```text
/medskill-panda:makeover old.pptx template-benh-vien.pptx
```

Trong Studio, chọn **Làm lại slide cũ**. Panda liệt kê từng slide (chữ, bảng, biểu đồ, hình, ghi
chú, con số) và chỗ khó đọc (quá nhiều chữ, chữ nhỏ hơn 18 pt, hình bị kéo méo), rồi đưa ra bảng
đối chiếu slide cũ với slide mới: giữ, tách, gộp, chuyển thành biểu đồ hay đưa vào ghi chú. Chưa
dựng gì cho đến khi bạn duyệt bảng này. Dựng xong, một bước kiểm tra so hai file và dừng lại nếu
còn con số nào của bộ cũ bị mất.

### 7.11. Báo cáo ca lâm sàng

Dán hoặc tải lên tóm tắt bệnh án đã ẩn danh (bệnh sử, khám, cận lâm sàng, hình ảnh, diễn tiến):

```text
/medskill-panda:case-report tom-tat-benh-an.docx
```

Trong Studio, chọn **Báo cáo ca lâm sàng**. Panda viết `case/case.json` theo trình tự quen thuộc
(lý do vào viện, khám, cận lâm sàng theo ngày, hình ảnh, diễn tiến, chẩn đoán phân biệt, chẩn
đoán, điều trị, bàn luận, bài học), không nhận họ tên, số hồ sơ hay ngày tháng cụ thể (dòng thời
gian dùng N1, "3 tháng trước vào viện"), hỏi về sự đồng ý của người bệnh, và dựng file PowerPoint
sửa được, có bảng xét nghiệm và dòng thời gian.

### 7.12. Che thông tin người bệnh trên ảnh

Phim CT, ảnh nội soi và ảnh chụp màn hình HIS thường còn họ tên, mã bệnh nhân hay ngày sinh.
Trước khi trình chiếu slide hoặc poster:

```text
/medskill-panda:deidentify deck.pptx
```

Trong Studio, chọn **Che thông tin trên ảnh**. Panda đọc chữ trên từng ảnh bằng Tesseract OCR (cài
một lần ở trang Cài đặt), đánh dấu tên, mã số, ngày tháng, số điện thoại, rồi ghi một bản sạch:
các vùng đó được che bằng ô đen đặc và bỏ hết metadata. Bạn vẫn cần tự xem `review.html`: OCR
không nhận ra khuôn mặt, hình xăm hay chữ viết tay.

### 7.13. Câu hỏi trắc nghiệm và tài liệu phát tay từ bài giảng

```text
/medskill-panda:quiz bai-giang.pptx 20
```

Trong Studio, chọn **Câu hỏi trắc nghiệm từ bài giảng**. Mỗi câu ghi rõ slide nguồn và đoạn chữ
được hỏi; bước kiểm tra loại câu có đáp án không nằm trong bài giảng và báo các lỗi hay gặp ("tất
cả đều đúng", đáp án lộ vì dài hơn hẳn, đáp án dồn vào một chữ cái). Bạn nhận đề Word kèm đáp án,
file Moodle (GIFT) hoặc Aiken để nhập vào hệ thống học tập, và một trang tài liệu phát tay.

### 7.14. Thẩm định bài báo cho journal club

```text
/medskill-panda:journal-club bai-bao.pdf
```

Trong Studio, chọn **Journal club từ bài báo**. Panda xác định thiết kế theo việc tác giả thực sự
làm (thử nghiệm ngẫu nhiên, thuần tập, nghiên cứu độ chính xác chẩn đoán, tổng quan hệ thống…) và
dùng bảng kiểm của thiết kế đó. Mỗi câu "có" đều trích nguyên văn từ bài và ghi trang hoặc mục; bước
kiểm tra loại câu trích không có trong PDF, và con số trên slide không có trong câu trích. Điều bài
không nói thì ghi "không rõ" kèm nhận xét. Bạn nhận phiếu thẩm định (HTML và Markdown) và file
PowerPoint theo thứ tự quen thuộc: lý do chọn bài, bối cảnh, câu hỏi, thiết kế, kết quả, tóm tắt,
bàn luận của tác giả, điểm mạnh và hạn chế, kết luận, nhận xét của người trình bày, tài liệu. Muốn
một bài đầy đủ có duyệt dàn ý và hình lấy từ PDF thì dùng mục 7.8.

<img src="../assets/practice-tools.vi.824b79c9.png" alt="Sáu công cụ việc thường ngày trên ví dụ hư cấu: phiếu thẩm định journal club có trích dẫn từ bài, bảng trả lời phản biện, báo cáo trình bày luận văn, bảng đối chiếu mục tiêu học tập với câu hỏi, ảnh chụp màn hình đã che thông tin định danh, và diễn tiến trong slide ca lâm sàng" width="100%">

### 7.15. Bài giảng lập từ mục tiêu học tập

```text
/medskill-panda:lecture-plan muc-tieu.docx
```

Trong Studio, chọn **Bài giảng theo mục tiêu**. Mỗi mục tiêu phải bắt đầu bằng động từ kiểm tra
được (liệt kê, mô tả, chẩn đoán, xử trí, phân biệt, đánh giá, lập kế hoạch); "hiểu", "biết", "nắm
được" bị từ chối. Panda chia thời lượng cho từng mục tiêu theo trọng số, gợi ý loại slide hợp với
mức của mục tiêu (ca ngắn kèm câu hỏi cho "chẩn đoán", bảng so sánh cho "phân biệt"), rồi chuyển
dàn ý sang quy trình làm slide quen thuộc. Khi có câu hỏi trắc nghiệm (mục 7.13), bảng đối chiếu cho
thấy câu hỏi và slide nào phủ mỗi mục tiêu, và báo mục tiêu chưa có câu hỏi hoặc chỉ được hỏi ở mức
thấp hơn.

## 8. Kiểm tra một bộ slide có sẵn

Chép file `.pptx` hoặc `.html` vào thư mục làm việc, rồi gõ:

```text
/medskill-panda:audit-deck
```

Plugin hỏi tên file và bài báo gốc (nếu có), rồi báo: số liệu sai hoặc không có nguồn, trích
dẫn không tra được, thông tin định danh bệnh nhân, dấu hiệu "slide do máy làm". Lỗi chặn được
liệt kê trước.

## 9. Viết bài báo, luận văn, đề cương

### 9.1. Thiết lập dự án viết (một lần cho mỗi thư mục)

Tạo thư mục mới, ví dụ `bai-bao`, chạy `claude` trong đó, rồi gõ:

```text
/medskill-panda:scientific-writer-init
```

Lệnh này tạo `CLAUDE.md` và `AGENTS.md`, file hướng dẫn cho Claude về cách viết có kiểm chứng.

### 9.2. Yêu cầu viết

Ví dụ:

```text
Viết bài báo gốc về nghiên cứu cắt ngang tỷ lệ suy yếu ở người cao tuổi nằm viện,
dữ liệu trong data/ket-qua.xlsx, gửi Tạp chí Y học Việt Nam, tóm tắt song ngữ
```

```text
Draft a STROBE-compliant cohort paper in English for an international journal from data/results.csv
```

Giống khi làm slide, plugin hỏi trước (loại bài, nơi gửi, **ngôn ngữ: Việt, Anh hay song
ngữ**, định dạng Word/LaTeX/Markdown, thiết kế nghiên cứu), rồi viết dàn ý và **chờ bạn
duyệt** trước khi viết.

Đặt dữ liệu và bảng kết quả vào thư mục `data/`, bài báo đã có vào `sources/`. Plugin chỉ lấy
số liệu từ đó hoặc từ nguồn đã tra cứu, không tự nghĩ ra số.

### 9.3. Kiểm tra bản thảo

```text
/medskill-panda:audit-manuscript drafts/v2_bai-bao.docx
```

Báo cáo nằm trong `audit/`: cụm từ sáo kiểu AI, câu phóng đại, thống kê thiếu trích dẫn,
`p = 0.000`, dấu thập phân lẫn lộn, số liệu lệch giữa bản tiếng Việt và tiếng Anh. Plugin
không tự sửa bản thảo; nó đề xuất và chỉ sửa những gì bạn đồng ý, lưu thành phiên bản mới.

Chỗ nào ghi `[MISSING: …]` là thông tin **chỉ bạn mới điền được** (ví dụ số quyết định của hội
đồng đạo đức). Plugin cố ý để lộ, không bịa.

![Ví dụ bản thảo](../assets/example-manuscript.vi.03a72a63.png)

*Bản thảo mẫu: tóm tắt tiếng Anh và tiếng Việt, bảng từ dữ liệu, và chỗ `[MISSING]` mà bộ kiểm tra chỉ ra.*

### 9.4. Đối chiếu với hướng dẫn của tạp chí trước khi nộp

Khi bản thảo đã gần xong, đối chiếu nó với hướng dẫn tác giả của tạp chí định nộp. Đính kèm hướng
dẫn (PDF hoặc văn bản) hoặc đưa địa chỉ trang web:

```text
/medskill-panda:submission-check paper.docx guidelines.pdf
```

Trong Studio, chọn **Kiểm tra trước khi nộp** ở trang tổng quan. Plugin đo những gì đo được (độ dài
và các mục của tóm tắt, từ khoá, số chữ, các mục cam kết, việc trích dẫn hình và bảng, kiểu tài liệu
tham khảo, số dòng và số trang trong Word), biến mỗi yêu cầu của hướng dẫn thành một điều kiểm tra có
trích nguyên văn, và mỗi kết luận "đạt" đều gắn với bằng chứng trong bản thảo. Những gì không kiểm
được từ các file đang có (độ phân giải hình, thư gửi ban biên tập) được ghi rõ là chưa kiểm chứng.
Kết quả là `submission/readiness.html` (kèm PDF): việc cần sửa trước, danh sách kiểm tra và toàn bộ
điều kiểm tra. Con số trên báo cáo đo mức bản thảo theo đúng hướng dẫn, không phải khả năng được
nhận đăng.

### 9.5. Từ bài báo ra slide hoặc poster

Khi bài báo đã viết xong, chuyển nó thành slide hoặc poster dùng **cùng số liệu**:

```text
/medskill-panda:paper-to-deck
```

Plugin đọc sổ bằng chứng của bài báo, chỉ hỏi thêm những gì bài nói cần (sự kiện, người nghe,
thời lượng, định dạng), rồi nhập mọi nhận định kèm nguồn và câu trích. Con số nào trên slide không
có trong bài báo sẽ bị báo ngay khi slide được lưu.

### 9.6. Đề cương và cỡ mẫu

```text
/medskill-panda:protocol
```

Trong Studio, chọn **Đề cương và cỡ mẫu**. Nếu bạn có mẫu đề cương của trường hoặc hội đồng đạo
đức, Panda theo đúng mẫu đó. Cỡ mẫu được tính bằng script cho các thiết kế hay dùng (một tỷ lệ hoặc
một trung bình, hai nhóm, tương quan, giá trị chẩn đoán, sống còn), kèm công thức, nguồn công thức,
từng tham số và phần hiệu chỉnh mất mẫu, viết sẵn thành đoạn văn cho đề cương. Mỗi giá trị giả
định (tỷ lệ, độ lệch chuẩn) cần nguồn riêng: một nghiên cứu được trích dẫn, nghiên cứu thử hoặc
nhận định lâm sàng do bạn nêu. Từ một bảng biến số, bạn còn có từ điển biến, phiếu thu thập số
liệu bằng Word có ô đánh dấu, và file Excel nhập liệu có danh sách chọn và kiểm tra khoảng giá trị.

### 9.7. Phân tích số liệu

```text
/medskill-panda:analyze-data data.xlsx
```

Trong Studio, chọn **Phân tích số liệu**. Panda kiểm tra số liệu trước (giá trị ngoài khoảng, mã
không có trong từ điển biến, mã phiếu trùng, số liệu thiếu) và dừng lại cho đến khi bạn sửa xong.
Sau đó Panda lập bảng 1 theo nhóm với phép kiểm phù hợp cho từng dòng (Word và Markdown) và phép
so sánh chính: nguy cơ tương đối, tỷ số chênh và hiệu số nguy cơ, hoặc hiệu số trung bình, kèm
khoảng tin cậy 95%. Mọi con số được ghi vào `analysis/values.json` để slide và bài báo dùng chung.
Những phân tích cần hiệu chỉnh, mô hình sống còn hay đo lặp lại được nêu rõ để bạn làm bằng phần
mềm thống kê hoặc nhờ người làm thống kê.

### 9.8. Kiểm tra trình bày luận văn

```text
/medskill-panda:thesis-check luan-van.docx quy-dinh.pdf
```

Trong Studio, chọn **Kiểm tra trình bày luận văn**. Hãy đưa quy định hiện hành của trường: Panda
không kiểm tra theo quy định nhớ sẵn. Panda đo file Word (lề, phông và cỡ chữ, giãn dòng, thụt đầu
dòng, căn lề, số cấp đề mục, tên bảng và hình và việc nhắc đến chúng trong văn bản, số trang, độ
dài, thứ tự tài liệu tham khảo) rồi ghi `thesis-check/report.html`: cần sửa gì, theo thứ tự bạn
sẽ sửa trong Word, và những điều cần xem bằng mắt.

### 9.9. Abstract hội nghị

```text
/medskill-panda:abstract abstract.docx thong-bao.pdf
```

Trong Studio, chọn **Abstract hội nghị**. Hãy đưa thông báo nhận bài của hội nghị: giới hạn được lấy
từ đó kèm câu trích, không lấy theo trí nhớ, và đếm đúng cách hội nghị đếm (chỉ phần thân hay tính
cả tiêu đề, số chữ hay số ký tự). Bước kiểm tra gồm tiêu đề, các đề mục bắt buộc và thứ tự của
chúng, tài liệu tham khảo (thường không được có), chữ viết tắt phải giải thích ở lần đầu, từ khoá,
và chỗ trống còn sót. Khi có `values.json` từ mục 9.7, mọi con số trong abstract phải là số do phân
tích tạo ra; khi có cả bản tiếng Việt và tiếng Anh, hai bản phải cùng con số.

### 9.10. Trả lời phản biện

```text
/medskill-panda:reviewer-response thu-quyet-dinh.pdf ban-sua.docx
```

Trong Studio, chọn **Trả lời phản biện**. Panda tách thư thành từng ý, giữ nguyên lời của phản biện
(E1, R1.1, R1.2…), rồi cùng bạn quyết định từng ý: đã sửa, giải thích hay giữ nguyên. Câu trả lời
"đã sửa" phải trích đoạn mới trong bản thảo đã sửa và ghi vị trí; bước kiểm tra loại câu trích không
có trong bản đã sửa hoặc đã có sẵn trong bản nộp lần đầu, ý giữ nguyên mà không nêu lý do, và ý chưa
được trả lời. Thư trả lời xuất ra Word dạng bảng: ý kiến, trả lời, chỉnh sửa và vị trí. Cách làm y
như vậy với góp ý của hội đồng luận văn.

### 9.11. Từ đề cương đến bài báo cáo: trọn vòng

`examples/demo-study/` đưa một nghiên cứu mô phỏng đi qua các mục 9.6, 9.7, 9.9 và bước dựng slide:
cỡ mẫu và phiếu thu thập, kiểm tra số liệu, Bảng 1 và so sánh chính, abstract đối chiếu với thông
báo hội nghị và con số, rồi bài báo cáo hội nghị bằng tiếng Việt và tiếng Anh. Mọi con số trên slide
và trong abstract đều lấy từ `analysis/values.json`. Chạy bằng `sh examples/demo-study/check.sh`.

<img src="../assets/example-study.vi.e6ffa78d.png" alt="DEMO-STUDY từ đề cương đến bài báo cáo: phiếu thu thập, Bảng 1 theo nhóm, kiểm tra abstract theo thông báo hội nghị và kết quả phân tích (0 lỗi, số liệu khớp giữa hai ngôn ngữ), và năm slide báo cáo hội nghị dựng từ values.json" width="100%">

## 10. Làm tiếp vào hôm sau

Mở terminal, vào lại đúng thư mục, chạy `claude`:

```bash
cd ~/Documents/bai-noi
```

```bash
claude
```

Rồi gõ:

```text
/medskill-panda:status
```

Plugin đọc `STATUS.md` và cho biết mỗi bài đang ở bước nào, bước tiếp theo là gì. Gõ
*"Làm tiếp bài sinus-52"* để tiếp tục.

## 11. Để agent Panda chọn giúp bạn

Medskill Panda có sẵn một agent tên **Panda**. Bạn không cần nhớ dùng skill hay lệnh nào: chỉ
cần mô tả việc, Panda tự chọn skill và làm theo đúng thứ tự. Panda vẫn dừng lại hỏi bạn ở mỗi
bước cần duyệt (brief, kế hoạch, bản cuối) và không bao giờ duyệt thay bạn.

Mở Claude Code dưới vai Panda, ngay trong thư mục làm việc:

```bash
claude --agent medskill-panda:panda
```

Rồi gõ yêu cầu bằng lời thường, ví dụ:

```text
Từ bai-bao.pdf, làm journal club 15 phút bằng PowerPoint, sau đó tóm tắt một trang bằng Word.
```

Các cách dùng khác:

- Trong phiên `claude` bình thường, gõ `@`, chọn `medskill-panda:panda` rồi viết yêu cầu, hoặc
  viết *"Dùng agent panda để …"*.
- Gõ `/agents` để thấy Panda trong danh sách agent đã cài.
- Muốn mọi phiên trong một thư mục đều mở dưới vai Panda: tạo file `.claude/settings.json` trong
  thư mục đó với nội dung `{"agent": "medskill-panda:panda"}`.
- Trong ứng dụng Claude trên máy tính hoặc trên claude.ai/code: mở phiên Claude Code đã cài plugin
  và dùng `@` như trên.

Panda chạy trên mô hình Opus mới nhất. Muốn nhanh hơn hoặc tiết kiệm hơn: chép
[`agents/panda.md`](https://github.com/jackfeng94/medskill-panda/blob/main/agents/panda.md) vào
`.claude/agents/panda.md` trong thư mục làm việc, đổi `model: opus` thành `sonnet` (hoặc `inherit`
để dùng mô hình của phiên) rồi mở bằng `claude --agent panda`. Đừng sửa bản trong plugin đã cài:
mỗi lần cập nhật sẽ bị ghi đè.

**Kiểm tra:** gõ `/agents`; phải thấy `medskill-panda:panda` trong danh sách.

## 12. Không dùng terminal: Studio, ChatGPT và Codex

![Dùng Medskill Panda ở đâu](../assets/platforms.vi.1d6d53ec.png)

**Medskill Panda Studio** là một trang web chạy ngay trên máy của bạn. Cần Python 3.9+; lệnh bên
dưới cài luôn Claude Code nếu máy chưa có chương trình AI nào, và trang chào mừng của Studio kiểm tra
kết nối, đăng nhập bằng một cú bấm (mục 4 và 5 là cách làm bằng tay). Sau đó bạn làm việc hoàn
toàn trên trình duyệt.

**macOS và Linux, một lệnh (nên dùng).** Mở Terminal, dán dòng này rồi nhấn Enter:

```bash
curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh
```

Lệnh này tải Studio về `~/medskill-panda`, thêm ứng dụng **Medskill Panda Studio** vào Applications
(macOS) hoặc menu ứng dụng (Linux) rồi mở luôn. macOS không hiện cảnh báo "Apple không thể xác
minh", vì không có gì được tải qua trình duyệt. Lần sau mở từ Launchpad hoặc Spotlight. Chạy lại
đúng dòng đó để cập nhật; các dự án của bạn (`~/Medskill Panda Projects`) được giữ nguyên.

Lệnh cũng cài luôn PyMuPDF để agent cắt hình và bảng từ file PDF của bạn. Khi đã cài, trang
**Cài đặt & kết nối** hiện nút **Cập nhật** mỗi khi có bản mới: bấm một lần là Studio tự tải về và
khởi động lại. Nếu máy chưa có PyMuPDF, nút **Cài** nằm ở mục **Công cụ bổ trợ cho skill**. Trang này cũng liệt kê
các công cụ bổ trợ mà một số bước cần (Node.js, LibreOffice, Pandoc, LaTeX, Tesseract, Git, thư viện
Python),
mỗi công cụ còn thiếu có nút **Cài**.

**Windows, một lệnh.** Mở PowerShell (menu Start → gõ "PowerShell"), dán dòng này rồi nhấn
Enter:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"
```

Lệnh này cài vào `%USERPROFILE%\medskill-panda`, thêm **Medskill Panda Studio** vào menu Start và
màn hình nền rồi mở luôn; nếu thiếu Python hoặc Git for Windows, launcher sẽ đề nghị cài. Chạy lại
để cập nhật.

**Làm bằng tay (không dùng Terminal):**

1. Tải thư mục plugin: trên trang GitHub, bấm **Code → Download ZIP** rồi giải nén. Đừng chạy
   ngay bên trong file ZIP.
2. Bấm đúp `Start Medskill Panda.command` (macOS) hoặc `Start Medskill Panda.bat` (Windows).
   Trên Linux, hoặc khi máy chặn bấm đúp, mở terminal trong thư mục plugin rồi chạy:

   ```bash
   python3 -B studio/server.py
   ```

   Nếu macOS báo "Apple không thể xác minh 'Start Medskill Panda.command' không chứa phần mềm độc hại":
   tệp tải từ Internet bị chặn cho tới khi bạn cho phép một lần. Bấm **Xong** (đừng bấm Chuyển vào
   Thùng rác), mở **Cài đặt hệ thống → Quyền riêng tư & Bảo mật**, kéo xuống phần **Bảo mật**, bấm
   **Vẫn mở** cạnh tên tệp, rồi bấm đúp lại. Hoặc gỡ cờ "tải từ Internet" cho cả thư mục một lần
   (sửa đường dẫn cho đúng):

   ```bash
   xattr -dr com.apple.quarantine ~/Downloads/medskill-panda-main
   ```

   Thư mục lấy bằng `git clone` không bị gắn cờ này.

   Trình duyệt mở một trang ở địa chỉ `127.0.0.1`. Giữ cửa sổ terminal mở trong lúc làm việc.
3. Bấm **Dự án mới**, thêm tài liệu nguồn (PDF, DOCX, PPTX, CSV, hình ảnh; đã khử định danh)
   ở cột phải, gõ yêu cầu rồi bấm **Gửi Panda**. Với slide và poster, Studio hỏi một lần ngôn ngữ
   trên slide, định dạng, phong cách và màu chủ đạo.
4. Panda trả lời trong khung chat. Khi cần dùng công cụ (ghi file, chạy script), một hộp hiện
   đúng yêu cầu đó: bấm **Cho phép một lần** hoặc **Từ chối**
   (muốn thôi hỏi, chọn chế độ khác ở mục **Quyền cho công cụ** trong **Cài đặt & kết nối**). Cho phép công cụ không phải là
   duyệt nội dung; brief và kế hoạch vẫn duyệt trong cuộc trò chuyện. Thanh phía trên khung chat
   hiện bước đang làm, phần trăm và thời gian còn lại. Khi xong lượt, bấm một nút **Việc tiếp theo**
   để đưa yêu cầu kế tiếp vào khung chat, sửa nếu cần rồi gửi.
5. Khung **Kết quả** chỉ hiện file bạn yêu cầu; **Mở thư mục** mở thư mục dự án trong
   `~/Medskill Panda Projects/`, nơi có bản nháp, hình và báo cáo kiểm tra.
6. Mục **Quản lý dự án** ở thanh bên dùng để đổi tên, mở thư mục hoặc xóa dự án. Dự án đã xóa vào
   thùng rác và khôi phục được; chỉ **Xóa vĩnh viễn** mới xóa thư mục khỏi máy.

Giao diện mở bằng tiếng Việt; bấm **EN** ở góc trên bên phải nếu muốn tiếng Anh.

**Không tốn token:** Studio cũng dùng được mô hình chạy trên máy bạn qua Ollama, LM Studio hoặc
llama.cpp. Cài một phần mềm, tải model (ví dụ `ollama pull qwen3-coder`), bật server, rồi vào
**Cài đặt & kết nối**, ở mục **AI cho Panda Agent** chọn **LLM trên máy (Ollama, LM Studio…)** và bấm
**Tải danh sách**. Mô hình trên máy
chậm hơn và dễ sai hơn ở việc dài: đọc kỹ kế hoạch và báo cáo kiểm tra. Chi tiết trong README.

![Medskill Panda Studio](../assets/studio.vi.86e91e27.png)

**ChatGPT và Codex.** Thư mục `openai/plugin/` chứa cùng bộ skill cho ứng dụng của OpenAI. Khi đã
cài Codex, chạy `codex plugin marketplace add .` trong thư mục plugin (nếu phiên bản Codex của bạn
có lệnh này), rồi cài *Medskill Panda* trong mục Plugins và hỏi bằng lời thường: *"Dùng Medskill
Panda làm slide journal club từ bài báo đính kèm."* Ở đó không có hook, nên không có gì thật sự
chặn việc dựng slide khi kế hoạch chưa duyệt: hãy nói *"cho xem kế hoạch trước"* và tự kiểm tra.
Gói này chưa được thử trong một tài khoản ChatGPT đã đăng nhập.

**Kiểm tra:** trong Studio, góc trên bên phải hiện **Claude CLI** với chấm xanh.

## 13. Cập nhật plugin

Trong Claude Code:

```text
/plugin marketplace update medskill-panda
```

Thoát và mở lại `claude`. Với dự án viết đã thiết lập từ trước, chạy lại
`/medskill-panda:scientific-writer-init` và chọn **Back up** để nhận hướng dẫn mới (bản cũ
được giữ thành `CLAUDE.md.bak`).

## 14. Xử lý sự cố

| Hiện tượng | Cách xử lý |
|------------|------------|
| `claude is not recognized` / `command not found` sau khi cài | Đóng **tất cả** cửa sổ terminal rồi mở lại. Trên Windows, bộ cài có thể chưa thêm `%USERPROFILE%\.local\bin` vào PATH: thêm thư mục đó (hoặc bấm **Thêm vào PATH** trong trang Cài đặt của Studio), rồi mở cửa sổ mới |
| Windows: Claude báo hook chặn ghi file, hoặc thiếu `sh` | Cập nhật plugin (hook giờ chạy được cả trong PowerShell). Vẫn nên cài Git for Windows |
| Windows: `python is not recognized` khi mở Studio | Dùng `Start Medskill Panda.bat` bản mới: tự tìm Python hoặc đề nghị cài. Hoặc cài Python từ python.org và tích *Add python.exe to PATH* |
| Lỗi `irm is not recognized` | Bạn đang ở CMD; mở **PowerShell** hoặc dùng lệnh cài cho CMD |
| Lỗi tham số khi dán lệnh `curl … \| bash` trên Windows | Đó là lệnh cho macOS/Linux; dùng lệnh PowerShell |
| Không đăng nhập được | Kiểm tra tài khoản là gói trả phí; thử lại `claude` và đăng nhập trong trình duyệt |
| `/medskill-panda:…` báo không có lệnh | Plugin chưa nạp: thoát `claude` và mở lại; gõ `/plugin` để xem đã cài chưa |
| Plugin báo *"plan gate: build/ and out/ stay closed…"* | Kế hoạch chưa được duyệt. Đọc `plan.md` và gõ *"Duyệt kế hoạch"* |
| Plugin chỉ hỏi mà không làm slide | Đúng thiết kế: lượt đầu luôn là phỏng vấn. Trả lời các câu hỏi là tiếp tục |
| Các bước tự kiểm tra không thấy chạy | Chưa có Python 3.8+. Cài Python (Windows: tích *Add to PATH*), mở lại terminal |
| File `.pptx` mở bị lệch phông | Máy thiếu phông của template; cài phông đó hoặc chọn phông có sẵn khi trả lời câu hỏi |
| Báo không tìm thấy `--agent medskill-panda:panda` | Cập nhật Claude Code (`claude update`) và plugin (mục 13), rồi mở lại `claude` |
| Studio báo không tìm thấy Claude CLI | Gõ `claude --version` trong terminal, đăng nhập bằng `claude auth login`, rồi mở lại Studio |
| Hộp cho phép công cụ trong Studio biến mất | Yêu cầu hết hạn sau khoảng hai phút; gửi lại tin nhắn và trả lời hộp sớm hơn |
| Muốn dừng giữa chừng | Nhấn `Esc` để ngắt lượt đang chạy; công việc đã ghi file không mất |

Vẫn không được: mở một *issue* tại
[github.com/jackfeng94/medskill-panda/issues](https://github.com/jackfeng94/medskill-panda/issues),
mô tả việc bạn làm và dán thông báo lỗi.

## 15. Lưu ý về dữ liệu và trách nhiệm

- **Không đưa thông tin định danh bệnh nhân** (họ tên, số hồ sơ, ngày sinh, ảnh khuôn mặt) vào
  thư mục làm việc. Plugin có bước quét, nhưng bước quét không thay được việc khử định danh.
- **Bạn chịu trách nhiệm cuối cùng** về nội dung trình bày và bài báo. Đọc báo cáo kiểm tra,
  nhất là phần "chưa kiểm chứng", trước khi trình bày hoặc nộp.
- Bản thảo chưa công bố được xử lý trên máy bạn; plugin không gửi nội dung đó cho dịch vụ
  tìm kiếm bên ngoài nếu bạn chưa cho phép. Chỉ từ khoá tìm kiếm được gửi đi.
- Các skill lâm sàng (báo cáo ca, phác đồ) chỉ dùng cho tài liệu nghiên cứu hoặc đã khử định
  danh, không dùng để ra quyết định điều trị.

## 16. Giải thích thuật ngữ

| Thuật ngữ | Nghĩa |
|-----------|-------|
| Terminal | Cửa sổ gõ lệnh (Terminal trên macOS, PowerShell trên Windows) |
| Thư mục làm việc | Thư mục bạn đang đứng khi chạy `claude`; mọi file được tạo trong đó |
| Claude Code | Trợ lý AI của Anthropic chạy trong terminal, đọc và ghi file trên máy bạn |
| Plugin | Gói mở rộng cài thêm vào Claude Code; Medskill Panda là một plugin |
| Agent | Một Claude có vai trò và hướng dẫn riêng; Panda là agent của plugin, tự chọn skill |
| Bamboo | Danh mục bố cục: 60 kiểu slide trong 8 việc, 108 bộ khung bài, 24 bố cục poster, 7 style (`presentation-bamboo`) |
| Studio | Trang web chạy trên máy để làm việc với Panda mà không cần terminal (`studio/server.py`) |
| Skill | Một bộ hướng dẫn chuyên biệt trong plugin, ví dụ `medical-deck`, `scientific-writing` |
| Lệnh `/…` | Lệnh gõ trong Claude Code, bắt đầu bằng dấu `/` |
| Hook | Bộ phận chạy tự động, ví dụ chặn dựng slide khi kế hoạch chưa duyệt |
| Brief | Tóm tắt yêu cầu bài nói sau phỏng vấn (`brief.md`) |
| Plan / dàn ý | Kế hoạch từng slide hoặc từng phần bài báo, bạn duyệt trước khi dựng |
| Sổ bằng chứng | Danh sách con số và nhận định kèm nguồn, vị trí và câu trích |
| Slop | Dấu hiệu nội dung do máy làm: nhãn thừa, cụm từ sáo, chỉ dẫn "bấm tiếp" trên slide… |
| Markdown (`.md`) | Định dạng văn bản đơn giản, mở được bằng mọi trình soạn thảo |
