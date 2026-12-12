<div align="center">

<img src="assets/logo.png" alt="Medskill Panda" width="128">

[English](README.md) · **Tiếng Việt**

# Medskill Panda

**Slide y khoa, poster và bài viết khoa học có kiểm chứng, do chính agent AI của bạn thực hiện.**<br>
Panda phỏng vấn bạn, cùng bạn lập kế hoạch bài nói, đối chiếu mọi con số với nguồn và viết bằng
tiếng Việt, tiếng Anh hoặc song ngữ. Cách dùng dễ nhất là **Medskill Panda Studio**: một trang web
mở trong trình duyệt, chạy ngay trên máy của bạn.

[![licence MIT](https://img.shields.io/badge/licence-MIT-11607a)](LICENSE)
[![version 2.15.0](https://img.shields.io/badge/version-2.15.0-4a5a6a)](CHANGELOG.md)
[![skills-48-](https://img.shields.io/badge/skills-48-11607a)](#các-skill)
[![tests](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml/badge.svg)](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml)
[![unit tests 189](https://img.shields.io/badge/unit%20tests-189-11607a)](tests/)

<img src="assets/studio.vi.8bbd46f1.png" alt="Medskill Panda Studio: dự án Journal club SINUS-52 với câu trả lời của Panda, bảng ba phương án bố cục Bamboo, các nút việc tiếp theo và khung tài liệu nguồn; bên dưới là trang tổng quan, hộp xin quyền chạy công cụ kèm tiến độ, cửa sổ chọn trước khi bắt đầu (ngôn ngữ, định dạng, style, màu) và trang quản lý dự án có thùng rác" width="100%">

</div>

## 1. Cài Studio

Bạn cần gói Claude trả phí (hoặc ChatGPT có Codex) và Python 3.9 trở lên.

**macOS và Linux:** mở Terminal, dán dòng sau rồi nhấn Enter.

```bash
curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh
```

**Windows:** mở PowerShell (menu Start → gõ "PowerShell"), dán dòng sau rồi nhấn Enter.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"
```

Lệnh cài Studio vào `~/medskill-panda` (`%USERPROFILE%\medskill-panda` trên Windows), thêm
**Medskill Panda Studio** vào Applications, menu Start hoặc menu ứng dụng, cài PyMuPDF và, nếu máy
chưa có AI nào, cài luôn Claude Code. Sau đó Studio tự mở. Lần sau, mở Studio từ Launchpad,
Spotlight hoặc menu Start. Dự án của bạn nằm trong `~/Medskill Panda Projects`.

<details>
<summary>Không dùng terminal (tải ZIP)</summary>

1. Trên GitHub, bấm **Code → Download ZIP** rồi giải nén. Đừng chạy từ bên trong file ZIP.
2. Bấm đúp `Start Medskill Panda.command` (macOS) hoặc `Start Medskill Panda.bat` (Windows).
   Trên Windows, trình khởi động đề nghị cài Python và Git for Windows nếu máy chưa có. Trên Linux,
   chạy `python3 -B studio/server.py` trong thư mục đó.
3. Nếu macOS báo "Apple could not verify…", bấm **Done**, mở **System Settings → Privacy &
   Security** rồi bấm **Open Anyway**, hoặc xoá cờ tải về một lần:

   ```bash
   xattr -dr com.apple.quarantine ~/Downloads/medskill-panda-main
   ```

</details>

Lần đầu làm quen? [Hướng dẫn từng bước](docs/HUONG-DAN.md) chỉ rõ từng cú bấm.

## 2. Dùng Studio

1. **Kết nối AI.** Trang chào mừng kiểm tra Claude Code và Codex. Bấm **Cài** nếu máy chưa có, rồi
   **Đăng nhập**: trang đăng nhập của Claude hoặc ChatGPT mở trong trình duyệt. Chỉ cần một AI.
   Studio không lưu mật khẩu hay khoá API. Trang này cũng hỏi một lần: Panda có cần hỏi trước khi
   chạy lệnh không.
2. **Tạo dự án.** Bấm **Dự án mới** và thêm tài liệu nguồn: PDF, DOCX, PPTX, CSV hoặc ảnh, đã bỏ
   thông tin định danh.
3. **Nói điều bạn cần.** Gõ yêu cầu, hoặc bắt đầu từ một công việc ở trang tổng quan (journal club,
   bài giảng, bài báo, poster…), rồi bấm **Gửi Panda**. Không có khung cấu hình: với slide và poster,
   Studio hỏi ngôn ngữ slide, định dạng, style và màu chủ đạo một lần trong một cửa sổ nhỏ trước khi
   chạy.
4. **Trả lời và duyệt.** Panda hỏi trong cửa sổ bật lên: một cú bấm để duyệt cấu trúc và từng phần
   của dàn ý. Khi cần chạy công cụ, một hộp hiện đúng lệnh sẽ chạy: **Cho phép một lần** hoặc **Từ
   chối**, hoặc tắt các hộp này ở mục **Quyền cho công cụ** trong trang Cài đặt. Cho phép chạy công
   cụ không có nghĩa là duyệt nội dung.
5. **Nhận kết quả.** Thanh phía trên khung chat hiện bước đang làm, phần trăm đã xong, thời gian còn
   lại và việc Panda đang làm. Khi xong lượt, các nút **Việc tiếp theo** gợi ý việc kế tiếp (kiểm
   tra số liệu và trích dẫn, rút gọn slide, đổi ngôn ngữ, định dạng hoặc phong cách…); bấm một nút
   để đưa yêu cầu vào khung chat, đọc, sửa rồi gửi. Khung **Kết quả** chỉ hiện file bạn yêu cầu
   (PowerPoint, Word, PDF…); **Mở thư mục** mở thư mục dự án, nơi có bản nháp, hình và báo cáo những
   gì đã và chưa kiểm chứng.

Giao diện mặc định là tiếng Việt; bấm **EN** ở góc trên bên phải để chuyển sang tiếng Anh.

**Quản lý dự án** ở thanh bên liệt kê mọi dự án, kèm lần dùng cuối, số tệp và dung lượng. Bạn có
thể tìm, sắp xếp, đổi tên, mở thư mục hoặc xóa. Dự án đã xóa nằm trong thùng rác ngay trên trang đó
và khôi phục được; **Xóa vĩnh viễn** mới xóa thư mục khỏi máy.

**Bamboo styles** ở thanh bên là thư viện bố cục, sắp xếp để bạn ít phải lướt tìm. Chọn loại bài
(journal club, báo cáo nghiên cứu, bài giảng, ca lâm sàng, đề cương, họp lab) và điều slide cần nói,
Panda gợi ý ba bố cục kèm lý do. Muốn tự xem thì có 60 kiểu slide chia theo 8 việc, 108 bộ khung cho
cả bài, 24 bố cục poster và 7 style. Mở một bố cục để xem từng slide, đổi style và gửi cho Panda
bằng một cú bấm.

<img src="assets/bamboo.vi.b360f40b.png" alt="Bố cục Bamboo: catalogue offline đã chọn Journal club và Kết quả lâm sàng, với ba bố cục được gợi ý kèm lý do; bên dưới là một slide ở style Academic, Wet Lab và Dark, khung poster P001 và ứng dụng Bamboo trong khung chat" width="100%">

## 3. Trang Cài đặt & kết nối

**Cài đặt & kết nối** (cuối thanh bên) gom mọi thứ về máy này. Dải trên cùng hiện phiên bản Studio,
Python và thư mục dự án; bên dưới là bốn bước đánh số: kết nối AI, chọn AI cho Panda Agent, quyền
và bảo mật, công cụ bổ trợ cho skill.

- **Cập nhật.** Khi có bản mới, nút này cho xem có gì mới và cài bằng một cú bấm; Studio khởi động
  lại, dự án của bạn được giữ nguyên.
- **Kết nối AI.** Kiểm tra, cài và đăng nhập Claude Code, Codex. Trên Windows, **Thêm vào PATH**
  sửa lỗi "claude is not recognized".
- **AI cho Panda Agent.** Claude Code, Codex hoặc mô hình trên máy, và model nào. Lựa chọn dùng khi
  dự án mở phiên mới; trang Agent hiện lựa chọn hiện tại ở đầu khung chat.
- **Quyền cho công cụ** (Claude Code). *Hỏi mỗi lần* (mặc định) hiện hộp hỏi cho từng lần dùng công
  cụ; *Tự cho phép tạo và sửa file trong dự án* thôi hỏi khi ghi file; *Cho phép tất cả, không hỏi*
  chạy không hiện hộp nào. Trang chào mừng hỏi một lần khi mở Studio lần đầu, và lựa chọn được lưu
  trong Studio nên đổi trình duyệt vẫn giữ. Bước duyệt dàn ý và các kiểm tra slide vẫn chạy ở mọi
  chế độ. Codex luôn làm việc trong sandbox của dự án và không hỏi.
- **Công cụ bổ trợ cho skill.** Một số bước cần thêm chương trình: Node.js và pptxgenjs (khung
  Bamboo, bản nháp PowerPoint), PyMuPDF (cắt hình và bảng từ PDF nguồn), LibreOffice (xuất PDF và
  ảnh slide để kiểm tra), Pandoc (Markdown và Word), LaTeX (Beamer, poster LaTeX), Tesseract (đọc
  chữ trên ảnh lâm sàng để che thông tin người bệnh), Git (Claude Code trên Windows) và các thư viện
  Python mà skill dùng. Studio cho biết máy đã có gì và cài phần còn thiếu bằng trình cài chính
  thức: winget trên Windows, Homebrew trên macOS, pip và npm cho riêng tài khoản của bạn. Khi việc
  cài cần mật khẩu quản trị (Linux, LaTeX trên macOS), Studio đưa lệnh để sao chép và trang tải.
- **Mô hình chạy trên máy.** Studio có thể chạy Claude Code với [Ollama](https://ollama.com), [LM
  Studio](https://lmstudio.ai) hoặc `llama-server` của llama.cpp thay vì máy chủ của Anthropic:
  không tốn token trả phí và không gì rời khỏi máy. Tải một model giỏi dùng công cụ (ví dụ `ollama
  pull qwen3-coder`), chọn **LLM trên máy** ở mục **AI cho Panda Agent** trong trang Cài đặt rồi bấm
  **Tải danh sách**. Model trên máy yếu hơn nhiều với việc dài; hãy đọc kỹ dàn ý và báo cáo kiểm
  tra.

Studio chỉ nghe trên `127.0.0.1` với mã riêng cho mỗi lần mở và không công bố gì ra ngoài. Chi tiết
và cách xử lý sự cố: [`studio/README.md`](studio/README.md).

## Bạn nhận được gì

- **Không con số nào từ trí nhớ.** Mọi HR, %, khoảng tin cậy đều có nguồn, vị trí trong bài
  (trang, bảng, hình) và câu trích nguyên văn. PMID, DOI, NCT chỉ lấy từ tra cứu thật.
- **Không dựng slide trước khi bạn duyệt dàn ý.** Với Claude Code, hook khoá `build/` và `out/`
  cho đến khi bạn đồng ý `plan.md`.
- **Không "slide AI".** Nhãn eyebrow, gợi ý "bấm tiếp", placeholder và các dấu hiệu slide do máy
  làm bị phát hiện ngay lúc lưu.
- **Đã sẵn sàng nộp chưa?** **Kiểm tra trước khi nộp** đối chiếu bản thảo với hướng dẫn tác giả
  của tạp chí theo từng yêu cầu: trích nguyên văn yêu cầu, mỗi kết luận gắn với bằng chứng trong bản
  thảo, rồi đưa ra việc cần sửa trước và danh sách kiểm tra (HTML và PDF).
- **Cả việc thường ngày.** Làm lại slide cũ mà không mất con số nào, che họ tên và mã bệnh nhân in
  trên phim và ảnh chụp màn hình, làm slide báo cáo ca bệnh từ tóm tắt bệnh án, viết đề cương với
  cỡ mẫu có nguồn, phiếu thu thập và file nhập liệu, phân tích số liệu ra bảng 1 và chỉ số hiệu quả,
  kiểm tra trình bày luận văn theo quy định của trường, và soạn câu hỏi trắc nghiệm cùng tài liệu
  phát tay từ bài giảng.
- **Cả việc của năm học.** Thẩm định bài báo cho journal club theo đúng bảng kiểm của thiết kế, mỗi
  câu trả lời trích từ bài; kiểm tra abstract hội nghị theo thông báo và số liệu của nghiên cứu, bản
  Việt và bản Anh; trả lời phản biện từng ý, mỗi chỉnh sửa được đối chiếu với bản thảo mới; lập bài
  giảng từ mục tiêu học tập đo được và đối chiếu mục tiêu với slide và câu hỏi.
- **Ba định dạng.** HTML (một file chạy offline, có bút laser), PowerPoint trong template của bạn
  với biểu đồ sửa được, và LaTeX Beamer.
- **Hợp với Việt Nam.** Định dạng số `0,58`, phác đồ Bộ Y tế và Dược thư Quốc gia, hoặc bất kỳ
  tạp chí, hội nghị quốc tế nào.

<img src="assets/example-slides.vi.0745477e.png" alt="Sáu slide HTML của ví dụ DEMO-CRS: tiêu đề, dòng bệnh nhân, Kaplan–Meier, forest plot, điểm triệu chứng SNOT-22, hiệu quả tuyệt đối" width="100%">

<sub>Bộ slide do plugin dựng từ dữ liệu mô phỏng (<a href="examples/demo-crs/">examples/demo-crs</a>). Bản PowerPoint, bản thảo bài báo và các biểu đồ có trong hướng dẫn.</sub>

<img src="assets/example-study.vi.e6ffa78d.png" alt="DEMO-STUDY từ đề cương đến bài báo cáo: phiếu thu thập, Bảng 1 theo nhóm, kiểm tra abstract theo thông báo hội nghị và kết quả phân tích (0 lỗi, số liệu khớp giữa hai ngôn ngữ), và năm slide báo cáo hội nghị dựng từ values.json" width="100%">

<sub>Một nghiên cứu mô phỏng từ đề cương đến bài báo cáo (<a href="examples/demo-study/">examples/demo-study</a>): mọi con số trên slide và trong abstract đều lấy từ kết quả phân tích.</sub>

<img src="assets/practice-tools.vi.824b79c9.png" alt="Sáu công cụ việc thường ngày trên ví dụ hư cấu: phiếu thẩm định journal club có trích dẫn từ bài, bảng trả lời phản biện, báo cáo trình bày luận văn, bảng đối chiếu mục tiêu học tập với câu hỏi, ảnh chụp màn hình đã che thông tin định danh, và diễn tiến trong slide ca lâm sàng" width="100%">

## Nên hỏi gì

| Bạn muốn | Gõ |
|----------|----|
| Làm bài nói | *"Làm slide giao ban 20 phút về viêm mũi xoang mạn có polyp"* |
| Chọn bố cục trước | *"Cho tôi xem bố cục Bamboo cho journal club năm slide"* |
| Làm poster | *"Làm poster A0 từ paper.pdf"* |
| Viết bài báo | *"Viết bài báo cohort theo STROBE cho [tạp chí]"* |
| Viết tiếng Việt, tóm tắt song ngữ | *"Viết bài báo gốc về [đề tài], tóm tắt song ngữ"* |
| Chỉ chốt nội dung bài nói | `/medskill-panda:grill-deck` |
| Kiểm tra bộ slide có sẵn | `/medskill-panda:audit-deck` |
| Xem từng bài nói đang ở bước nào | `/medskill-panda:status` |
| Thiết lập dự án viết bài | `/medskill-panda:scientific-writer-init` |
| Kiểm tra bản thảo Word, LaTeX hoặc Markdown | `/medskill-panda:audit-manuscript paper.docx` |
| Đối chiếu bản thảo với hướng dẫn tác giả của tạp chí trước khi nộp | `/medskill-panda:submission-check paper.docx guidelines.pdf` |
| Chuyển bài báo thành bài nói hoặc poster, giữ nguyên số liệu | `/medskill-panda:paper-to-deck` |
| Làm lại slide cũ theo template bệnh viện, giữ nguyên mọi con số | `/medskill-panda:makeover old.pptx template.pptx` |
| Che họ tên, mã bệnh nhân in trên ảnh | `/medskill-panda:deidentify deck.pptx` |
| Làm slide báo cáo ca lâm sàng từ tóm tắt bệnh án đã ẩn danh | `/medskill-panda:case-report case.docx` |
| Viết đề cương: cỡ mẫu, biến số, phiếu thu thập | `/medskill-panda:protocol` |
| Phân tích số liệu: kiểm tra số liệu, bảng 1, RR hoặc OR kèm KTC 95% | `/medskill-panda:analyze-data data.xlsx` |
| Kiểm tra trình bày luận văn theo quy định của trường | `/medskill-panda:thesis-check thesis.docx regulation.pdf` |
| Câu hỏi trắc nghiệm và tài liệu phát tay từ bài giảng | `/medskill-panda:quiz lecture.pptx 20` |
| Lập bài giảng từ mục tiêu học tập, kèm bảng đối chiếu mục tiêu với câu hỏi | `/medskill-panda:lecture-plan objectives.docx` |
| Thẩm định bài báo và dựng slide journal club | `/medskill-panda:journal-club paper.pdf` |
| Kiểm tra abstract hội nghị theo thông báo và kết quả nghiên cứu | `/medskill-panda:abstract abstract.docx call.pdf` |
| Trả lời phản biện từng ý | `/medskill-panda:reviewer-response decision.pdf revised.docx` |

Trong Studio, gõ yêu cầu vào khung chat. Các lệnh `/medskill-panda:…` dùng trong Claude Code.

## Cách dùng khác

**Claude Code** (terminal, ứng dụng desktop, claude.ai/code) có đủ plugin kèm hook. Trong một phiên
Claude Code:

```text
/plugin marketplace add jackfeng94/medskill-panda
```

```text
/plugin install medskill-panda@medskill-panda
```

Mở lại `claude`, rồi yêu cầu bằng lời thường. `claude --agent medskill-panda:panda` mở phiên để
Panda tự chọn skill. Cập nhật bằng `/plugin marketplace update medskill-panda`.

**ChatGPT và Codex:** `openai/plugin/` là gói mang đi được của cùng các skill, có cả Panda. Trong
thư mục này chạy `codex plugin marketplace add .`, rồi cài **Medskill Panda** trong mục Plugins. Ở
đó không có hook, nên hãy yêu cầu xem dàn ý trước.

**Ứng dụng Bamboo:** `python3 -B openai/mcp/server.py`, rồi
`claude mcp add --transport http bamboo http://127.0.0.1:8766/mcp`. Ứng dụng chỉ đọc catalogue bố
cục. Xem [`openai/mcp/README.md`](openai/mcp/README.md).

## Các skill

48 skill. Panda (`agents/panda.md`) tự chọn cho bạn; `medical-deck` là điểm bắt đầu cho slide.

| Nhóm | Skill |
|------|-------|
| Trình bày | `medical-deck` · `deck-grilling` · `deck-planning` · `presentation-bamboo` · `evidence-research` · `medical-figures` · `template-matching` · `html-deck-building` · `pptx-deck-building` · `beamer-deck-building` · `slop-audit` · `evidence-audit` · `grill-deck` · `audit-deck` |
| Việc thường ngày | `journal-club` · `deck-makeover` · `case-presentation` · `teaching-materials` · `image-deidentify` |
| Đề tài và luận văn | `research-protocol` · `data-analysis` · `thesis-format` |
| Viết và nghiên cứu | `scientific-writing` · `conference-abstract` · `submission-readiness` · `reviewer-response` · `literature-review` · `research-lookup` · `citation-management` · `peer-review` · `scientific-critical-thinking` · `hypothesis-generation` · `research-grants` · `venue-templates` |
| Lâm sàng (chỉ dữ liệu nghiên cứu hoặc đã bỏ định danh) | `clinical-reports` · `clinical-decision-support` · `treatment-plans` |
| Hình và poster | `scientific-schematics` · `infographics` · `generate-image` · `latex-posters` · `pptx-posters` |
| File và web | `docx` · `pdf` · `pptx` · `xlsx` · `markitdown` · `parallel-web` |

Khoá API không bắt buộc: `OPENROUTER_API_KEY` cho `generate-image`, `scientific-schematics` và
`infographics`; `PARALLEL_API_KEY` cho `parallel-web` và `research-lookup`. Mọi thứ khác, kể cả toàn
bộ quy trình làm slide và tra cứu PubMed, không cần khoá.

Kết quả lâm sàng cần người có chuyên môn xem lại và không dùng để quyết định điều trị. Đừng đưa
thông tin định danh bệnh nhân vào tài liệu nguồn.

## Phát triển

```bash
python -m unittest discover -s tests -v
```

`skills/` là nguồn; `openai/plugin/` được sinh ra từ đó bằng `openai/tools/build_plugin.py`. CI chạy
trên Linux và Windows. Thay đổi giữa các phiên bản nằm trong [`CHANGELOG.md`](CHANGELOG.md).

## Giấy phép

MIT, © Nguyen-Minh-Tan Phung ([@jackfeng94](https://github.com/jackfeng94), blog: [bstan.vn](https://bstan.vn)). Thành phần của
bên thứ ba và giấy phép: xem [`NOTICE.md`](NOTICE.md).
