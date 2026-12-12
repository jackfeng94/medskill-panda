# Changelog

## 2.15.0

- **Sắp xếp lại trang Cài đặt & kết nối theo thứ tự dùng:** dải trên cùng hiện phiên bản Studio, Python và
  thư mục dự án; bên dưới là bốn bước đánh số: 1 Kết nối AI, 2 AI cho Panda Agent, 3 Quyền và bảo mật,
  4 Công cụ bổ trợ cho skill.
- Hướng dẫn mô hình chạy trên máy chuyển vào bước Kết nối AI (mục thu gọn), không còn là khung riêng.
- Chọn quyền cho công cụ nằm chung khung với ghi chú bảo mật, luôn hiện kể cả khi chọn Codex.
- Dòng Python không còn bị ngắt giữa chữ.

## 2.14.3

- **README cập nhật theo Studio hiện tại:** thêm PyMuPDF vào danh sách công cụ bổ trợ cho skill, nhắc rằng trang
  chào mừng hỏi chế độ quyền một lần khi mở lần đầu, gói lại các đoạn đã sửa (cả bản tiếng Anh và tiếng Việt).

## 2.14.2

- **Bỏ khung Giới hạn** ở trang Cài đặt & kết nối.
- **Đổi tên Bamboo thành Bamboo styles** ở thanh bên, tiêu đề trang và nút trên trang Tổng quan.

## 2.14.1

- **PyMuPDF chuyển xuống mục Công cụ bổ trợ cho skill** trong trang Cài đặt & kết nối, cùng chỗ với
  LibreOffice, Pandoc, LaTeX…, có nút Cài và Sao chép lệnh như các công cụ khác. Khung "Studio trên
  máy này" chỉ còn phiên bản, Python và thư mục dự án.

## 2.14.0

- **Hỏi chế độ quyền ngay lần đầu:** trang chào mừng có mục "Panda có cần hỏi trước khi chạy lệnh?"
  với ba lựa chọn: Hỏi mỗi lần, Tự cho phép tạo và sửa file trong dự án, Cho phép tất cả. Chọn một lần
  là xong; đổi lại ở Cài đặt & kết nối.
- **Lựa chọn lưu trong Studio** (`_studio/settings.json` cạnh thư mục dự án) thay vì trong trình duyệt:
  đổi trình duyệt hay xoá dữ liệu duyệt web vẫn giữ. Lựa chọn đã lưu ở bản 2.13 được chuyển sang tự
  động.

## 2.13.0

- **Chế độ quyền cho công cụ** (trang Cài đặt & kết nối, mục AI cho Panda Agent): *Hỏi mỗi lần*
  (mặc định), *Tự cho phép tạo và sửa file trong dự án* hoặc *Cho phép tất cả, không hỏi*. Lựa chọn
  được nhớ trong trình duyệt, áp dụng cho mọi lượt chạy và cho lệnh Tiếp tục trong Terminal. Bước
  duyệt dàn ý và các kiểm tra slide vẫn chạy ở mọi chế độ. Đầu khung chat ghi rõ khi đang không hỏi
  quyền.
- **Vẽ lại panda** ở trang Tổng quan và khung chat trống: panda ngồi ôm cây tre, mảng màu phẳng.

## 2.12.0

- **Nền tre và panda cho Studio:** thân tre vẽ nét mảnh ở mép phải trang, panda ôm cây tre ở trang
  Tổng quan và trong khung chat trống. Màu phẳng, không đổ bóng, không chuyển màu.
- **Bỏ Thư viện skill** khỏi thanh bên và trang Tổng quan; Panda tự chọn skill theo yêu cầu.
- **Panda Agent gọn hơn:** bỏ khung Hoạt động và khung Cấu hình công việc. Thanh tiến độ (bước đang
  làm, %, thời gian còn lại, việc đang chạy) nằm ngay trên khung chat. Với slide và poster, Studio
  hỏi ngôn ngữ, định dạng, phong cách và màu một lần trước khi chạy; bố cục hoặc style chọn từ Bamboo
  hiện thành một dòng nhỏ trên ô nhập, có nút Bỏ chọn.
- **Nút Việc tiếp theo** dưới câu trả lời khi xong lượt: kiểm tra số liệu và trích dẫn, rút gọn chữ,
  làm poster, kiểm tra trước khi nộp, viết abstract… Bấm để đưa yêu cầu vào ô chat rồi sửa và gửi.
  **Đổi ngôn ngữ, định dạng hoặc phong cách** mở lại cửa sổ chọn và ghi lựa chọn mới vào yêu cầu.
- **Chọn AI và model** chuyển sang trang Cài đặt & kết nối (mục AI cho Panda Agent); đầu khung chat
  hiện AI đang dùng. Khi không chọn ngôn ngữ, sản phẩm theo ngôn ngữ của yêu cầu.

## 2.11.0

- **Khung Kết quả chỉ hiện file theo yêu cầu:** PowerPoint, Word, PDF, Excel, HTML trong thư mục
  `out/` hoặc `outputs/`; nếu chưa có thư mục đó thì lấy các file này ngoài thư mục làm việc
  (`build/`, `audit/`, `evidence/`, `figures/`, `sources/`…). Bản nháp, hình, ảnh render và báo cáo
  kiểm tra không hiện nữa. Mỗi file hiện tên và thư mục chứa nó.
- **Nút Mở thư mục** ở khung Kết quả mở thư mục dự án trên máy để xem mọi file còn lại. **Xem tất cả**
  vẫn liệt kê toàn bộ.

## 2.10.1

- **Khung soạn tin gọn hơn:** bỏ dòng "Chỉ dùng tài liệu đã khử định danh bệnh nhân.", nút **Sao chép
  prompt** và gợi ý phím tắt dưới ô nhập. Ctrl / ⌘ + Enter vẫn gửi tin. Ảnh Studio trong README chụp lại.

## 2.10.0

Studio quản lý được dự án, và giao diện bớt giống một ứng dụng AI.

- **Trang Quản lý dự án:** liệt kê mọi dự án kèm lần dùng cuối, ngày tạo, số tệp và dung lượng; tìm
  theo tên, sắp xếp; đổi tên, mở thư mục trên máy, xóa. Thanh bên giữ tám dự án dùng gần đây và có
  lối vào trang này.
- **Thùng rác:** xóa một dự án là chuyển cả hồ sơ lẫn thư mục vào `_studio/trash/`, khôi phục được.
  **Xóa vĩnh viễn** và **Dọn thùng rác** mới xóa khỏi máy, luôn hỏi lại trong một hộp xác nhận. Dự án
  đang có lượt chạy không xóa được.
- **Giao diện phẳng hơn:** tiêu đề dùng Source Serif 4 (chép vào `studio/web/fonts/`), bỏ khối màu
  tối và hình tre ở trang tổng quan, bỏ bóng đổ, góc bo lớn và ô biểu tượng; thanh bên chỉ còn chữ,
  mục đang chọn đánh dấu bằng một vạch; số liệu và workflow xếp theo đường kẻ mảnh như trang báo.
- **Ảnh README:** ảnh Studio chụp lại bằng `assets/src/studio_screens.py` (AI giả lập, không gọi mô
  hình), thay ô Bamboo bằng trang Quản lý dự án.

## 2.9.0

Bamboo gọn lại: chọn theo việc slide cần nói, không phải lướt 188 thẻ trong 13 nhóm.

- **Ba lớp thay cho 13 nhóm:** loại bài (journal club, báo cáo nghiên cứu và hội nghị, bài giảng và
  hướng dẫn, ca lâm sàng, đề cương và PhD, họp lab); 60 kiểu slide chia theo 8 việc (mở đầu và thông
  điệp, câu hỏi và thiết kế, quy trình và thời gian, kết quả lâm sàng, biểu đồ và so sánh, chẩn đoán
  và mô hình, hình ảnh và thí nghiệm, omics và cơ chế); và bố cục, gồm 108 bộ khung nhiều slide cho cả
  bài và 84 ví dụ một slide. Mỗi kiểu slide có tên tiếng Việt. Mọi mã S001–S188 và P001–P024 giữ
  nguyên.
- **Panda gợi ý ba bố cục kèm lý do:** chọn loại bài và (nếu muốn) điều slide cần nói, thêm từ khoá
  nếu cần. Gợi ý chạy theo luật, offline, không gọi AI; Studio, `find-layout.py --suggest`, Bamboo
  MCP app và file Bamboo offline dùng cùng một bộ luật (`bamboo_suggest.py`) nên luôn ra cùng kết quả.
- **Trang Bamboo trong Studio:** các tab Gợi ý, Kiểu slide (theo 8 việc, mỗi kiểu kèm ví dụ và các bộ
  khung có dùng nó), Bộ khung bài (lọc theo loại bài và việc), Poster, Style. Cửa sổ chọn bố cục cạnh
  Agent lọc theo loại bài và việc. Trang tổng quan đếm kiểu slide và bộ khung thay vì 188 bố cục.
- **Bốn bộ khung mới** cho những loại bài trước đây thiếu: Bài giảng 6 slide (S189), Cập nhật
  guideline 5 slide (S190), Báo cáo ca lâm sàng 6 slide (S191), Báo cáo hội nghị 7 slide (S192).
- **Bamboo MCP app:** `browse_bamboo` nhận thêm `talk` và `job`, trả về ba gợi ý kèm lý do; widget lọc
  theo loại bài và việc, mặc định chỉ hiện bộ khung bài.
- Ảnh Studio, Bamboo và sơ đồ nền tảng trong README được chụp lại; số skill của gói ChatGPT/Codex
  trong sơ đồ giờ được đếm tự động (trước ghi 39, thực tế 50).

## 2.8.0

Ba skill mới cho việc học thuật hằng năm, bài giảng lập từ mục tiêu học tập, và một ví dụ trọn vòng từ
đề cương đến bài báo cáo.

- **Journal club từ bài báo (`journal-club`, `/medskill-panda:journal-club`):** chọn bảng kiểm theo
  thiết kế nghiên cứu (thử nghiệm ngẫu nhiên, thuần tập, bệnh chứng, cắt ngang, chẩn đoán, tổng quan hệ
  thống, định tính), viết bằng lời của chúng tôi. Mỗi câu "có" phải trích nguyên văn từ bài; `appraise.py
  check` loại câu trích không có trong PDF, con số kết quả không có trong câu trích, mức chắc chắn hạ
  bậc mà không nêu lý do. Xuất phiếu thẩm định (HTML, Markdown) và bộ slide PowerPoint theo thứ tự
  journal club quen thuộc, đạt `check_spec.py --recipe jc-classic`.
- **Abstract hội nghị (`conference-abstract`, `/medskill-panda:abstract`):** đếm chữ và ký tự đúng cách
  hội nghị đếm; kiểm tra giới hạn (mỗi giới hạn kèm câu trích từ thông báo), đề mục và thứ tự, tài liệu
  tham khảo, chữ viết tắt trong tiêu đề hoặc chưa giải thích, chỗ trống còn sót, con số không có trong
  `values.json`; so số liệu giữa bản tiếng Việt và tiếng Anh.
- **Trả lời phản biện (`reviewer-response`, `/medskill-panda:reviewer-response`):** tách thư quyết định
  thành từng ý (E1, R1.1…), kiểm tra mỗi ý đã được trả lời, câu "đã sửa" trích đúng đoạn trong bản sửa
  (và không có sẵn trong bản nộp lần đầu), ý giữ nguyên có lý do; xuất thư trả lời Word dạng bảng.
- **Bài giảng theo mục tiêu học tập (`teaching-materials`, `/medskill-panda:lecture-plan`):**
  `objectives.py` từ chối mục tiêu dùng động từ không đo được ("hiểu", "biết"), chia thời lượng theo
  trọng số, gợi ý loại slide theo mức của mục tiêu, và lập bảng đối chiếu mục tiêu × câu hỏi × slide.
- **Ví dụ DEMO-STUDY (`examples/demo-study/`):** một nghiên cứu mô phỏng đi từ cỡ mẫu, phiếu thu thập,
  Bảng 1, so sánh chính, đến abstract hai thứ tiếng và bài báo cáo hội nghị; mọi con số lấy từ
  `values.json`. CI chạy `sh examples/demo-study/check.sh`.
- **Hình minh họa mới** trong README và hướng dẫn: chuỗi DEMO-STUDY và sáu công cụ việc thường ngày,
  vẽ từ kết quả thật của các ví dụ hư cấu (`assets/src/practice.py`).
- **Sửa lỗi:** `values.json` của `data-analysis` làm tròn giống bảng (21,3 thay vì 21,2); cột "đo được"
  trong báo cáo `thesis-format` tiếng Anh không còn lẫn tiếng Việt, và khoảng có hai đầu bằng nhau ghi
  "1.5" thay vì "1.5–1.5".

## 2.7.0

Bảy skill mới cho việc thường ngày của bác sĩ, mỗi skill có lệnh riêng và thẻ công việc trong Studio.

- **Làm lại slide cũ (`deck-makeover`, `/medskill-panda:makeover`):** liệt kê từng slide của file
  PowerPoint cũ (chữ, bảng, biểu đồ kèm số liệu, hình, ghi chú, mọi con số) và chỗ khó đọc (quá nhiều
  chữ, chữ dưới 18 pt, hình bị kéo méo, thiếu ghi chú, quá nhiều màu); lập bảng đối chiếu slide cũ →
  mới để người dùng duyệt; dựng lại bằng `pptx-deck-building`. Lệnh `compare` so hai file và báo mọi
  con số của bộ cũ không còn trong bộ mới (hiểu `3,5` và `3.5`, `1.234` và `1234` là một), trừ số đã
  ghi lý do bỏ.
- **Che thông tin người bệnh trên ảnh (`image-deidentify`, `/medskill-panda:deidentify`):** đọc chữ in
  trên phim, ảnh nội soi, ảnh chụp màn hình HIS bằng Tesseract OCR (tiếng Việt và tiếng Anh), đánh dấu
  nhãn (Họ tên, Mã BN, Số BA, Ngày sinh, BHYT, PID, MRN, DOB…), ngày tháng, mã số dài, số điện thoại,
  tên viết hoa kiểu PACS; liệt kê EXIF và DICOM header. Che bằng ô đen đặc, bỏ metadata, ghi bản sạch
  của ảnh, thư mục, `.pptx` hoặc `.docx`, rồi quét lại. Trang `review.html` để người dùng tự xem từng ảnh;
  báo cáo không bao giờ gọi ảnh là "an toàn". Không có Tesseract thì mọi ảnh là "không kiểm tra được".
- **Báo cáo ca lâm sàng (`case-presentation`, `/medskill-panda:case-report`):** từ tóm tắt bệnh án đã
  ẩn danh ra `case.json` theo trình tự quen thuộc, kiểm tra định danh, ngày tháng cụ thể (phải dùng N1,
  "3 tháng trước"), tuổi trên 89, ảnh chưa qua bước che thông tin, tình trạng đồng ý; dựng bộ slide
  PowerPoint có bảng xét nghiệm theo ngày, dòng thời gian sửa được, chẩn đoán phân biệt, bài học, ghi
  chú trên mọi slide; đạt `check_spec.py --recipe case`.
- **Đề cương và cỡ mẫu (`research-protocol`, `/medskill-panda:protocol`):** `sample_size.py` tính cỡ
  mẫu cho một tỷ lệ, một trung bình, hai tỷ lệ (có hoặc không hiệu chỉnh liên tục), hai trung bình,
  tương quan, giá trị chẩn đoán (Buderer) và sống còn (Schoenfeld), có hệ số thiết kế, mất mẫu, quần
  thể hữu hạn, kèm công thức, nguồn công thức và cảnh báo khi giá trị giả định chưa có nguồn.
  `variables.py` biến một bảng biến số thành từ điển biến, phiếu thu thập Word và file Excel nhập liệu
  có danh sách chọn và kiểm tra khoảng giá trị. Kèm dàn ý đề cương theo cách các trường ở Việt Nam hay
  dùng.
- **Phân tích số liệu (`data-analysis`, `/medskill-panda:analyze-data`):** đọc Excel, CSV, SPSS; kiểm
  tra số liệu (ngoài khoảng, mã lạ, mã phiếu trùng, thiếu); bảng 1 theo nhóm với phép kiểm phù hợp
  (t Welch hoặc Mann-Whitney, ANOVA hoặc Kruskal-Wallis, khi bình phương hoặc Fisher), RR, OR, hiệu
  số nguy cơ hoặc hiệu số trung bình kèm KTC 95%. Phép kiểm viết bằng thư viện chuẩn, không cần scipy
  hay SPSS; làm tròn kiểu 0,5 lên; dấu phẩy thập phân trong bản tiếng Việt. Mọi con số ghi vào
  `values.json`.
- **Kiểm tra trình bày luận văn (`thesis-format`, `/medskill-panda:thesis-check`):** đo file Word
  (khổ giấy, lề từng phần, phông, cỡ chữ, giãn dòng, thụt đầu dòng, căn lề, số cấp đề mục, tên bảng và
  hình: đánh số theo chương, trên hay dưới, có được nhắc trong văn bản; số trang, độ dài, thứ tự tài
  liệu tham khảo) rồi đối chiếu với quy định của trường do người dùng đưa, mỗi quy định trích nguyên văn.
- **Câu hỏi trắc nghiệm và tài liệu phát tay (`teaching-materials`, `/medskill-panda:quiz`):** mỗi câu
  gắn với slide và đoạn chữ được hỏi; script từ chối câu có đáp án không nằm trong bài giảng, phương án
  "tất cả đều đúng", phương án trùng, và báo câu hỏi phủ định chưa viết hoa, đáp án lộ vì dài, đáp án
  dồn một chữ cái. Xuất Word (kèm đáp án), Moodle GIFT, Aiken; tài liệu phát tay Word từ Markdown.
- **Studio:** bảy thẻ công việc mới trên trang chủ; Tesseract OCR trong mục Công cụ bổ trợ (winget,
  Homebrew, hoặc lệnh apt để sao chép); nhận thêm file `.sav` và `.dcm`. Panda agent biết chuyển việc
  sang các skill mới.

## 2.6.0

- **Kiểm tra trước khi nộp tạp chí (skill mới `submission-readiness`, lệnh
  `/medskill-panda:submission-check`):** đối chiếu bản thảo (Word, Markdown, LaTeX, PDF) với hướng dẫn
  tác giả của tạp chí theo từng yêu cầu. Script đo những gì đo được: số chữ và các mục của tóm tắt, từ
  khoá, số chữ phần chính, các phần IMRaD, từng mục cam kết (đạo đức, đồng ý, xung đột lợi ích, tài trợ,
  đóng góp tác giả, chia sẻ dữ liệu, đăng ký thử nghiệm…), hình và bảng được trích dẫn có chú thích và
  đúng thứ tự không, kiểu tài liệu tham khảo, chỗ còn để trống, và với file Word là giãn dòng, số dòng,
  số trang. Mỗi điều kiểm tra phải trích nguyên văn hướng dẫn, mỗi kết luận "đạt" phải có bằng chứng
  trong bản thảo; script từ chối câu trích không tìm thấy và số liệu mâu thuẫn với kết luận.
- **Báo cáo sẵn sàng nộp:** HTML in được (kèm PDF khi máy có Chrome, Edge hoặc Chromium) và bản tóm tắt
  Markdown: kết luận chung, số điều đạt, đạt một phần, chưa đạt, chưa kiểm chứng được, mức tuân thủ,
  năm việc cần sửa trước, danh sách việc cần sửa theo mức độ (chặn việc nộp, quan trọng, nhỏ) và toàn bộ
  điều kiểm tra kèm bằng chứng. Mức tuân thủ đo mức bản thảo theo đúng hướng dẫn, không phải khả năng
  được nhận đăng.
- **Studio:** thêm thẻ công việc **Kiểm tra trước khi nộp** ở trang tổng quan.

## 2.5.0

- **Cài công cụ bổ trợ ngay trong Studio:** trang **Cài đặt & kết nối** có thêm mục "Công cụ bổ trợ
  cho skill", cho biết máy đã có Node.js, pptxgenjs, LibreOffice, Pandoc, LaTeX, Git và các thư viện
  Python mà skill dùng (python-pptx, python-docx, pypdf, openpyxl, requests, markitdown, matplotlib,
  pillow) hay chưa. Nút **Cài** chạy trình cài chính thức khi không cần mật khẩu quản trị: winget trên
  Windows, Homebrew trên macOS, pip và npm cho riêng tài khoản của bạn. Khi cần quyền quản trị (apt trên
  Linux, BasicTeX trên macOS), Studio đưa lệnh để sao chép và trang tải. Lệnh cài được cố định trong
  `studio/install_tools.py`; trang web chỉ gửi tên công cụ. Công cụ vừa cài mà chưa có trong PATH vẫn
  được agent tìm thấy, vì Studio thêm thư mục của nó (và `NODE_PATH` cho pptxgenjs) khi chạy Claude Code
  hoặc Codex.
- **README gọn lại, tập trung vào Studio:** cài Studio, dùng Studio trong 5 bước, trang Cài đặt & kết
  nối, nên hỏi gì; các cách dùng khác (Claude Code, ChatGPT và Codex, ứng dụng Bamboo) và danh sách skill
  rút còn một mục ngắn. Phần chi tiết vẫn nằm trong hướng dẫn từng bước và `studio/README.md`.

## 2.4.0

- **Tự phát hành trên GitHub:** khi phiên bản mới vào nhánh `main`, workflow `release` tự tạo bản phát
  hành `v<phiên bản>` với ghi chú lấy từ mục tương ứng trong CHANGELOG, kèm gói cập nhật
  `medskill-panda-<phiên bản>.zip` (`tools/release.py`). Không cần tạo release bằng tay nữa.
- **Cập nhật gọn hơn, có ghi chú "Có gì mới":** Studio đọc bản phát hành mới nhất trên GitHub (không có
  thì đọc nhánh `main` như trước). Nút **Cập nhật** tải gói cập nhật khoảng 4,5 MB thay vì cả kho (21 MB);
  gói bỏ ví dụ, hình minh họa README và bài kiểm thử, nên sau khi cập nhật các thư mục đó không còn trong
  thư mục cài. Khung "Có bản mới" có mục **Có gì mới** hiện ghi chú phát hành và liên kết tới trang phát
  hành. Biểu tượng `assets/panda.ico` do lệnh cài Windows tạo ra không còn bị xóa khi cập nhật.
- **Một trang Bamboo:** Studio bỏ nút "Mở Bamboo đầy đủ"; địa chỉ cũ `/bamboo` mở trang Bamboo của Studio.
  Danh mục offline trong skill `presentation-bamboo` vẫn giữ cho người dùng Claude Code.
- **CI chạy thêm trên Windows:** bộ kiểm thử chạy cả trên `windows-latest`, gồm các bài cho lệnh cài
  PowerShell (`install.ps1`) trước đây luôn bị bỏ qua. Lần chạy đầu tìm ra: `openai/tools/build_plugin.py`
  ghi xuống dòng kiểu Windows (CRLF) nên bản dựng trên Windows khác bản đã commit; nay luôn ghi LF.
- **Sửa lỗi Studio trên Windows khi Claude Code cài bằng npm (`claude.cmd`):** cmd.exe cắt tham số ở dấu
  xuống dòng, nên lời nhắc hệ thống của Panda và mọi tùy chọn sau nó (mã phiên, giới hạn lượt, model) bị
  mất. Với `claude.cmd`, Studio giờ truyền lời nhắc và cấu hình quyền qua file tạm riêng của người dùng
  (`--append-system-prompt-file`, `--mcp-config <file>`), xóa khi phiên chạy xong. Lỗi do CI Windows phát hiện.

## 2.3.2

- **Số slide ở góc phải chân trang trong hình xem trước Bamboo:** mỗi slide vẽ trong Studio (thẻ bố cục,
  khung chi tiết từng slide, slide ví dụ của style) có số thứ tự ở góc phải chân trang, khớp với deck
  PPTX và HTML vốn đã đánh số ở vị trí này.

## 2.3.1

- **Studio phát hiện bản mới kịp thời:** trước đây Studio nhớ kết quả kiểm tra phiên bản trong một giờ, kể
  cả khi bấm **Kiểm tra lại**, và GitHub còn trả bản cũ của `plugin.json` thêm năm phút, nên bản vừa phát
  hành không hiện ra. Giờ kết quả chỉ nhớ 15 phút (lỗi mạng: một phút), **Kiểm tra lại** hỏi GitHub ngay
  (`/api/update?fresh=1`) và bỏ qua bộ nhớ đệm của GitHub; Studio cũng tự kiểm tra lại mỗi 30 phút và khi
  mở trang Cài đặt & kết nối. Khi có bản mới, mục **Cài đặt & kết nối** ở thanh bên có chấm cam.

## 2.3.0

- **Bamboo trong Studio xem được nội dung, không chỉ là danh sách ID:** trang Bamboo có ba thẻ **Bố cục
  slide**, **Poster** và **Style**. Bấm một bố cục sẽ mở khung chi tiết bên phải: vẽ lại từng slide trong
  chuỗi (hoặc poster ngang/dọc) với tên từng vùng nội dung, phần "Nội dung cần có", số slide, biến thể và
  style gợi ý; đổi style ngay trong khung để xem trước; nút **Dùng trong Agent** điền sẵn bố cục và style,
  nút **Sao chép ID**. Thẻ Style cho xem bảng màu, cách dùng và slide ví dụ của 7 style, rồi dùng style đó
  trong Agent hoặc duyệt bố cục với style đó.
- **Hình xem trước rõ hơn:** mỗi vùng được vẽ theo loại nội dung (biểu đồ cột, đường cong sống còn, ROC,
  forest plot, bảng, heatmap, hình ảnh, sơ đồ, timeline…) và theo kiểu tiêu đề của style (kẻ ngang, thanh
  bên, tối giản). Hộp **Chọn bố cục** trong Agent cũng dùng hình mới. Tên nhóm hiện theo ngôn ngữ giao diện.
- **Liên kết blog của tác giả:** thẻ tác giả trên trang chào mừng của Studio có thêm liên kết **Blog** tới
  https://bstan.vn bên cạnh GitHub; phần giấy phép trong hai README cũng ghi blog.

## 2.2.1

- **Nút Cập nhật lớn trong Cài đặt & kết nối:** dòng chữ nhỏ "có bản mới… Cập nhật" trong mục Plugin
  được thay bằng nút **Cập nhật lên vX** cạnh **Kiểm tra lại**, kèm một khung báo bản mới. Khi cập nhật,
  khung hiện tiến độ tải (MB), bước cài và khởi động lại; Studio tự tải lại trang khi bản mới đã chạy.
  Cập nhật chạy nền (`/api/update?job=1` để xem tiến độ), không còn treo yêu cầu trong lúc tải.
- **Trang Cài đặt & kết nối sắp xếp lại:** cột trái "Studio trên máy này" (phiên bản, Python, PyMuPDF,
  thư mục dự án kèm nút Sao chép), cột phải "Kết nối AI" có nút **Cài** Claude Code / Codex ngay cạnh
  khi máy chưa có, và lời giải thích ngắn gọn hơn.

## 2.2.0

- **Studio là cách dùng chính, cài đủ bằng một lệnh:** lệnh cài (`install.sh`, `install.ps1`) giờ cài
  thêm Claude Code bằng trình cài chính thức của Anthropic khi máy chưa có Claude Code hay Codex
  (`studio/install_cli.py`; `MEDSKILL_PANDA_NO_CLAUDE=1` để bỏ qua). README đưa Studio lên đầu.
- **Trang chào mừng trong Studio:** mở Studio sẽ thấy giới thiệu tác giả, 5 bước sử dụng và kiểm tra
  kết nối Claude Code / Codex. Chưa cài thì có nút **Cài** (chạy trình cài chính thức), chưa đăng nhập
  thì có nút **Đăng nhập**; Studio tự kiểm tra lại và chuyển về trang tổng quan khi đã kết nối. Lần sau
  mở Studio, nếu đã kết nối thì vào thẳng trang tổng quan.
- **Câu hỏi của Panda hiện đủ thông tin, trả lời một cú bấm:** cửa sổ bật lên có phần nội dung
  (`context`) chứa đủ những gì cần để quyết định, ví dụ bảng các slide của phần dàn ý đang duyệt; mỗi
  lựa chọn là một nút, bấm là gửi. Nếu agent quên khối `panda-questions` mà tin nhắn kết thúc bằng câu
  hỏi, Studio vẫn mở cửa sổ với toàn bộ tin nhắn và các lựa chọn đồng ý / chỉnh sửa. Đường dẫn tới file
  trong dự án (ví dụ `plan.md`) mở được ngay trong Studio.
- **Sửa thanh phần trăm và thời gian còn lại không hiện:** Studio đọc được `STATUS.md` viết theo nhiều
  kiểu (bảng có hoặc không có cột số, danh sách), khi không đọc được thì tự suy ra bước hiện tại từ các
  file trong thư mục bài nói; với việc làm slide, thanh tiến độ hiện ngay từ lượt phỏng vấn đầu tiên.
  Ước tính thời gian không còn bị kéo lệch bởi bước vừa thấy đã xong.

## 2.1.2

- **Lệnh cài đặt cài luôn PyMuPDF:** `install.sh` và `install.ps1` gọi `studio/install_pdf.py` để cài
  PyMuPDF vào thư mục người dùng của Python mà Studio dùng (không đụng Python hệ thống; Python của
  Homebrew được cài với `--user`). Cài không được thì vẫn tiếp tục; đặt `MEDSKILL_PANDA_NO_PDF=1` để bỏ qua.
- **Cài PyMuPDF bằng một nút trong Studio:** dòng PyMuPDF ở trang Cài đặt & kết nối có nút **Cài ngay**
  (chạy cùng script), cạnh nút **Sao chép lệnh**.
- **Cập nhật ngay trong Studio:** dòng Plugin hiện **Cập nhật** khi GitHub có bản mới hơn. Bấm một lần:
  Studio tải bản mới (hoặc `git pull --ff-only` nếu là bản clone), chép đè thư mục cài rồi tự khởi động
  lại cùng địa chỉ, trang đang mở tự tải lại. Dự án được giữ nguyên.

## 2.1.1

- **Cài Studio bằng một lệnh trên macOS và Linux.** `install.sh`:
  `curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh`
  tải Studio về `~/medskill-panda`, thêm ứng dụng **Medskill Panda Studio** vào Applications (macOS)
  hoặc menu ứng dụng (Linux) rồi mở luôn. Không còn cảnh báo "Apple không thể xác minh…", vì tệp
  không tải qua trình duyệt. Chạy lại lệnh để cập nhật; dự án trong `~/Medskill Panda Projects`
  được giữ nguyên.
- **Windows cũng cài bằng một lệnh.** `install.ps1`: dán
  `powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"`
  vào PowerShell để cài vào `%USERPROFILE%\medskill-panda`, tạo lối tắt **Medskill Panda Studio** ở
  menu Start và màn hình nền rồi mở Studio. Chạy lại để cập nhật.
- **Hướng dẫn mở Studio trên macOS khi bị Gatekeeper chặn.** README, GUIDE, HƯỚNG DẪN và
  `studio/README.md` thêm cách xử lý thông báo "Apple không thể xác minh…" khi bấm đúp
  `Start Medskill Panda.command`: Cài đặt hệ thống → Quyền riêng tư & Bảo mật → Vẫn mở, hoặc
  `xattr -dr com.apple.quarantine <thư mục>`.

## 2.1.0

- **PyMuPDF: hỏi trước khi cài, kiểm tra trong Studio.** Khi máy thiếu PyMuPDF (cần để cắt hình và
  bảng từ PDF nguồn), `source_inventory.py` ghi kèm lệnh cài đúng cho Python đang dùng. Panda hỏi bạn
  có cho cài không (trong Studio hiện cửa sổ "Cài PyMuPDF" / "Tiếp tục không cắt hình"), bạn đồng ý
  thì cài rồi chạy lại. Không bao giờ tự cài khi chưa hỏi. Trang "Cài đặt & kết nối" của Studio có
  thêm dòng PyMuPDF: đã cài (kèm phiên bản) hoặc chưa cài, với nút sao chép lệnh cài.

## 2.0.2

- **Cấu trúc slide không còn bị khóa vào PICO.** `deck-planning/structures.md` liệt kê các cấu
  trúc: journal club 10 phần (Title page, Why this paper?, Background, Materials and methods,
  Results, Summary of results, Discussion, Strengths and limitations, Conclusion, Critique), journal
  club thẩm định, journal club ngắn, IMRaD cho hội nghị, tổng quan hệ thống/phân tích gộp, nghiên
  cứu chẩn đoán, nghiên cứu cơ bản (kể theo từng hình), bài giảng, cập nhật guideline, ca lâm sàng
  và M&M. Panda chọn cấu trúc theo yêu cầu của người dùng, thể loại bài nói và thiết kế nghiên cứu
  của bài báo, rồi hỏi lại bằng 2–3 lựa chọn. Khung câu hỏi theo thiết kế (PICO cho can thiệp, PECO
  cho phơi nhiễm, PIRD cho chẩn đoán…), không mặc định PICO. `check_spec.py` có recipe mới
  (`jc-classic`, `research`, `evidence-synthesis`, `basic-science`, `guideline`, `case`) và nhận các
  trường `section`, `role`, `from_source` trên slide.
- **Đưa hình và bảng của bài báo nguồn vào slide.** `medical-figures/scripts/source_inventory.py`
  quét PDF, DOCX, PPTX và ảnh nguồn: liệt kê từng hình và bảng kèm trang, chú thích, ảnh cắt sẵn
  (`F2.png`, `T1.png`) và dữ liệu bảng (`T1.json`, dùng thẳng cho slide `table`). Plan ghi ID ở cột
  Source; slide kết quả hiện hình hoặc bảng gốc có dòng trích nguồn thay vì kể lại bằng gạch đầu
  dòng. `check_spec.py` báo lỗi khi plan chọn một hình mà slide không có, và nhắc khi bộ slide
  không dùng hình nào của bài báo.
- **Plan chia theo section, duyệt từng section.** `plan.md` viết theo tiêu đề
  `## Section N · Tên · k slides`. Panda hỏi cấu trúc và danh sách section trước, rồi trình 2–4 slide
  mỗi lần với các lựa chọn "Duyệt section này", "Sửa" và "Duyệt section này và các section còn
  lại" (hiện thành cửa sổ trong Studio). Sau khi dựng, `check_spec.py` đối chiếu số slide của từng
  section với plan đã duyệt, để con số ghi trong plan được áp dụng thật.
- **Studio: phần trăm và thời gian còn lại.** Thanh tiến độ tính phần trăm theo độ dài thường gặp
  của từng bước, đọc tiến độ trong bước (`doing 14/22` trong `STATUS.md`), và hiện "bước này còn
  ~4 phút" cùng "còn ~25 phút" cho cả lượt chạy. Không hiện ước tính khi Panda đang chờ bạn.

- **Studio: Panda hỏi bằng cửa sổ, không bắt gõ trả lời.** Khi cần bạn quyết định (chốt brief, duyệt
  plan, chọn giữa các phương án), Panda kèm các câu hỏi dạng có cấu trúc và Studio mở một cửa sổ khi
  lượt chạy xong: mỗi câu có lựa chọn sẵn (đánh dấu "Đề xuất"), ô "Khác…" để ghi ý riêng, nút "Đồng ý
  tất cả đề xuất" và "Gửi câu trả lời". Câu trả lời được gửi lại thành một tin nhắn `Q1 (…): …`. Vẫn
  có thể đóng cửa sổ để trả lời trong khung chat, và mở lại bằng nút "Trả lời các câu hỏi" dưới tin
  nhắn. Câu hỏi dạng "Q1 … / Đề xuất: …" viết theo kiểu cũ cũng được nhận ra. Áp dụng cho cả Claude
  Code và Codex.

## 2.0.1

- **Ảnh Studio trong README chụp lại** theo giao diện mới: nút "Gửi Panda", hình tre ở trang Tổng
  quan, cửa sổ hỏi ngôn ngữ/định dạng/phong cách/màu, yêu cầu cấp quyền kèm thanh tiến độ trực tiếp,
  và không còn ô tick xác nhận.
- **Studio: nút gửi đổi thành "Gửi Panda"** (tiếng Anh "Send to Panda").
- **Studio: nền mang chất Bamboo hơn.** Khối giới thiệu ở trang Tổng quan có hình thân tre, đốt và
  lá vẽ phẳng; nền trang có thân tre rất nhạt dọc mép phải. Không dùng gradient hay bóng đổ.
- **Studio hỏi trước khi làm slide.** Ở lượt đầu của một việc làm slide hoặc poster, một cửa sổ nhỏ
  hỏi ngôn ngữ trên slide, định dạng (PowerPoint, HTML, PDF Beamer), phong cách Bamboo (hoặc mẫu
  của bạn đã tải lên) và màu chủ đạo (theo phong cách, 6 màu có sẵn hoặc màu tự chọn). Lựa chọn
  được gửi kèm cho Panda cùng lời dặn không hỏi lại; bấm "Để Panda hỏi sau" để bỏ qua.
  `deck-grilling` giờ cũng hỏi phong cách và màu ngay vòng đầu khi chưa có mẫu.
- **Studio bỏ ô tick xác nhận dữ liệu** trước khi gửi cho Agent. Không cần đánh dấu nữa; dưới khung
  soạn chỉ còn một dòng nhắc ngắn: chỉ dùng tài liệu đã khử định danh bệnh nhân. README và hướng
  dẫn bỏ bước "đánh dấu ô đồng ý".
- **README: thêm hướng dẫn cài OpenAI Codex** (mục "Cài OpenAI Codex" trong phần ChatGPT và
  Codex): lệnh cài cho macOS/Linux, Windows, Homebrew, npm; đăng nhập bằng ChatGPT hoặc khoá API;
  cách kiểm tra và xử lý khi Windows không nhận ra lệnh `codex`. Phần Studio dẫn tới mục này.
- **Studio: theo dõi tiến độ trực tiếp.** Thanh trạng thái không còn chỉ ghi "Agent đang chạy":
  giờ hiện bước hiện tại (ví dụ "Bước 6/8: Build"), phần trăm, đồng hồ thời gian đã chạy, việc đang
  làm ngay lúc đó ("Đang soạn crs-talk/build/deck.json · 6.9 KB", "Đang chạy lệnh: …", "Đang tra
  cứu: …") và danh sách các bước với dấu ✓ xong, ● đang làm, ! chờ bạn. Phần trăm lấy từ
  `STATUS.md` của bài nói, nếu không có thì từ danh sách việc của agent. Claude Code chạy với
  `--include-partial-messages` nên file dài hiện ra ngay khi đang viết, không phải chờ viết xong.
  Sau 45 giây không có tin mới, thanh báo mô hình vẫn đang xử lý. Mỗi dòng nhật ký có giờ. Codex
  cũng hiện lệnh đang chạy. Chỉ hiện tên file và mô tả lệnh, không hiện nội dung file.
- **Chữ trên slide gọn hơn, bớt giọng AI.** `lint_slop` bắt thêm cụm từ sáo rỗng tiếng Anh và tiếng
  Việt (`it is important to note`, `plays a key role`, `đóng vai trò quan trọng`, `mở ra hướng`,
  `một cách hiệu quả`, `không chỉ… mà còn`, `tóm lại`…), câu giải thích điều hiển nhiên ("biểu đồ
  này cho thấy", "như hình trên", "có thể thấy rằng"; S20 giờ chạy tự động), và luật mới S22: một
  gạch đầu dòng quá 16 từ (tiếng Việt 22 âm tiết); mục tài liệu tham khảo được miễn. Thêm
  `skills/slop-audit/wording.md`: giới hạn chữ, ví dụ sửa trước/sau bằng hai thứ tiếng; các skill
  dựng slide và Panda dẫn tới file này.
- **Trích dẫn hình phù hợp với slide.** Dòng nguồn giờ nằm ngay dưới hình, thẳng mép trái của hình
  (trước đây nằm ở đáy khung, có khi cách xa hình), chiều cao theo độ dài chữ nên không tràn, và
  không còn chữ nghiêng giả. Luật S23 và `check_spec` cảnh báo dòng nguồn dài quá 90 ký tự hoặc mô
  tả hình thay vì ghi nguồn. `medical-figures`: ghi đúng nguồn của chính hình đó (bài báo và panel,
  thử nghiệm, atlas), và chọn panel chứng minh cho tiêu đề. Dòng nguồn trong ví dụ DEMO-CRS rút
  gọn còn tên nguồn.
- **Sửa lỗi hook chặn ghi file trên Windows không có Git Bash.** Claude Code khi đó chạy hook bằng
  PowerShell; lệnh `sh …` không có nên hook thất bại, và trên Windows hook thất bại thì chặn luôn
  thao tác. Lệnh hook trong `hooks/hooks.json` giờ viết được cho cả sh lẫn PowerShell: sh (macOS,
  Linux, Git Bash) chạy `run-hook.sh` như cũ; PowerShell gọi `py` hoặc `python` với
  `hooks/run_hook.py`, in JSON thuần ASCII, và luôn thoát 0 nếu không có Python. Bộ test giờ chạy
  đúng chuỗi lệnh trong `hooks.json` (sh và bash) và cả nhánh PowerShell.
- **Launcher Windows (`Start Medskill Panda.bat`) viết lại:** tìm Python qua `py`, `python`,
  `python3` và các thư mục cài thường gặp (bỏ qua bản giả của Microsoft Store); nếu không có, đề
  nghị cài Python 3.12 bằng winget, hoặc chỉ cách cài. Đề nghị cài Git for Windows nếu thiếu.
  Thêm `.local\bin` và `%APPDATA%\npm` vào PATH của cửa sổ đó, nên tìm được Claude Code và
  Codex vừa cài. File giữ xuống dòng CRLF (`.gitattributes`).
- **Studio tìm Claude Code và Codex khi chưa có trong PATH** (`claude.exe` trong `.local\bin`,
  bản npm `.cmd`), và trên Windows hiện nút **Thêm vào PATH** để thêm thư mục đó vào PATH của
  người dùng, đúng như bộ cài yêu cầu. README, hướng dẫn: thêm mục xử lý ba lỗi này.
- **Sửa lỗi Studio không mở được trên Windows** (`UnicodeDecodeError: 'charmap' codec can't
  decode byte 0x8d`). Python trên Windows đọc file bằng bảng mã cp1252, còn file của plugin là
  UTF-8 có chữ tiếng Việt. Mọi chỗ đọc/ghi file và đọc kết quả lệnh con (Studio, gói OpenAI, script
  của các skill, 55 chỗ) giờ ghi rõ UTF-8; `Start Medskill Panda.bat` đặt thêm `PYTHONUTF8=1`.
- **Sửa lỗi cổng duyệt plan trên Windows:** hook `plan_gate` bị lỗi khi in lý do chặn có tiếng
  Việt ra console Windows, nên không chặn được. Hook giờ ghi thẳng byte UTF-8.
- Đã chạy toàn bộ test trong môi trường giả lập cp1252: tái hiện đúng lỗi cũ, bản sửa qua hết.
  Thêm 3 test: quét mã tìm chỗ đọc/ghi file thiếu `encoding`, kiểm tra file `.bat`, và hook in
  tiếng Việt dưới bảng mã cp1252.
- **Studio: kết nối một chạm.** Trang Cài đặt & kết nối (hoặc nút Kết nối) tự chạy kiểm tra: phiên
  bản Claude Code và Codex, đã đăng nhập chưa (`claude auth status`, `codex login status`), và
  server mô hình trên máy. Nút **Đăng nhập** chạy `claude auth login` / `codex login`, mở trang đăng
  nhập trong trình duyệt và hiện link dự phòng. Chỉ chạy lệnh cố định, không nhận lệnh từ trình
  duyệt; không đọc email hay token. Code trong `studio/connect.py`.
- **Studio: chọn bố cục bằng hình xem trước.** Nút **Xem và chọn** mở cửa sổ lưới hình thu nhỏ của
  188 bố cục slide và 24 poster, lọc theo chữ, nhóm, và đổi màu theo phong cách đã chọn. Bấm là
  điền sẵn ID và phong cách; dưới ô ID hiện hình bố cục đang chọn.
- **Studio: model theo engine.** Claude dùng đúng tên trong Claude Code: mặc định của bạn, `fable`,
  `opus`, `sonnet`, `haiku` (bản mới nhất của mỗi dòng) hoặc tên đầy đủ như `claude-opus-5-5`; bỏ
  danh sách cũ thiếu Fable. Codex có ô model riêng, gợi ý lấy từ cấu hình Codex của bạn, truyền qua
  `-m`. Server kiểm tra tên model trước khi chạy. Lệnh "Tiếp tục trong Terminal" mang theo model đã
  chọn. Thêm 4 test.
- **Studio song ngữ:** nút **VI | EN** ở góc trên đổi toàn bộ giao diện sang tiếng Anh (nhớ lựa
  chọn cho lần sau). Chữ giao diện gom trong `studio/web/i18n.js`; có test báo lỗi khi một câu
  tiếng Việt chưa có bản tiếng Anh. Thẻ Bamboo hiện tên theo ngôn ngữ đã chọn.
- **Studio dùng mô hình chạy trên máy (không tốn token):** engine mới "LLM trên máy" cho Claude Code
  chạy với Ollama, LM Studio, llama.cpp server hoặc URL tuỳ chỉnh (vLLM, LiteLLM). Chọn phần mềm,
  bấm "Tải danh sách" để lấy các model đang có, rồi chọn model. Hook, bước duyệt và hộp cho phép
  công cụ giữ nguyên. Chỉ kết nối server trên chính máy (trừ khi đặt
  `PANDA_LOCAL_LLM_ALLOW_REMOTE=1`); gỡ mọi biến chứa token Anthropic hoặc đám mây trước khi chạy,
  nên token thật không bao giờ gửi tới server local (lỗi này phát hiện và sửa ngay khi chạy thử).
  Đã thử với Claude Code thật và một server giả, chưa thử với model thật. Thêm 4 test.
- **README có mục "Cài đặt và sử dụng từng bước"** cho bốn cách dùng: Claude Code, Studio,
  ChatGPT/Codex, và chỉ xem bố cục Bamboo (file HTML offline, hoặc nối server Bamboo vào Claude
  Code bằng `claude mcp add`, đã chạy thử thật). Các mục Studio và ChatGPT bên dưới bỏ phần bước
  trùng lặp, chỉ còn mô tả và liên kết về hướng dẫn.
- **Sơ đồ "Dùng Medskill Panda ở đâu" làm lại:** ít chữ hơn, chữ to hơn (nhỏ nhất 19 px thay vì
  13–14 px). Mỗi lối vào chỉ còn tên, nơi chạy, lệnh và một dòng về cách giữ bước duyệt; ba làn
  slide, poster, bài báo mỗi làn hai dòng (bố cục và định dạng xuất). Câu chữ viết lại cho tự nhiên.
- **Chú thích ảnh Studio và Bamboo** rút gọn còn hai câu; bỏ các dòng lặp ý.

## 2.0.0

Bản đa nền tảng: cùng một bộ skill dùng được trong Claude Code, trên trang web chạy tại máy
(Studio), và trong ChatGPT/Codex.

- **Bamboo (`presentation-bamboo`, skill thứ 37):** 188 bố cục slide (S001–S188) và 24 bố cục
  poster (P001–P024), 7 style. Chọn bố cục ngay ở bước lập kế hoạch và ghi vào `plan.md`; script
  vẽ khung `.pptx` có nhãn. `medical-deck`, `deck-planning`, `deck-grilling`, `html-deck-building`,
  `pptx-deck-building`, `pptx-posters`, `latex-posters` có thêm đoạn hướng dẫn dùng Bamboo. Danh
  mục HTML offline: tìm kiếm theo đầu từ (gõ "rct" không còn khớp nhầm giữa từ), bỏ nhãn phiên bản cũ.
- **Medskill Panda Studio (`studio/`):** trang web chạy ở `127.0.0.1`, tạo dự án, thêm tài liệu,
  chọn Bamboo, trò chuyện với Panda qua Claude Code hoặc Codex; yêu cầu dùng công cụ hiện trên
  trình duyệt để cho phép một lần hoặc từ chối. Câu trả lời của Panda hiển thị dạng Markdown (bảng,
  tiêu đề, danh sách) thay vì chữ thô. Bỏ tên các skill đã gỡ, thêm `beamer-deck-building`.
  Launcher cho macOS, Windows, Linux.
- **Gói ChatGPT/Codex (`openai/plugin/`, 39 skill):** dựng từ `skills/` bằng
  `openai/tools/build_plugin.py`; phiên bản đọc từ `plugin.json`; test kiểm tra gói luôn khớp bản
  dựng mới. `.agents/plugins/marketplace.json` trỏ tới gói này.
- **Ứng dụng Bamboo trong chat (`openai/mcp/`):** MCP server chỉ đọc với widget duyệt bố cục.
  Tìm kiếm theo đầu từ, hiểu "RCT" là thử nghiệm ngẫu nhiên.
- **Agent Panda:** biết Bamboo (chọn bố cục khi lập kế hoạch, poster bắt đầu từ Bamboo), không dùng emoji.
- **Hook `route_prompt`:** yêu cầu làm poster được nhắc bắt đầu từ `presentation-bamboo` rồi skill
  dựng poster; yêu cầu xem bố cục Bamboo có lời nhắc riêng.
- **README và hướng dẫn viết lại:** mục "Dùng ở đâu", Bamboo, Studio, ChatGPT/Codex, bảng những gì
  đã và chưa kiểm tra. Hướng dẫn có mục 7.9 (chọn bố cục) và mục 12 mới (không dùng terminal);
  sửa liên kết "Xử lý sự cố" bị lệch số mục.
- **Hình minh hoạ mới:** sơ đồ "Dùng Medskill Panda ở đâu" (`assets/src/platforms.py`), ảnh chụp
  Studio và Bamboo (từ một lần chạy thật, ảnh gốc trong `assets/src/screens/`), sơ đồ quy trình
  cập nhật bước Bamboo.
- **Test:** 86 test (thêm catalogue Bamboo, MCP, Studio, gói OpenAI, định tuyến poster).

- **Agent Panda (`agents/panda.md`):** agent điều phối, tự chọn và nối các skill (slide, bài báo,
  poster, tài liệu lâm sàng), giữ nguyên các bước duyệt và nguồn bằng chứng. Chạy trên mô hình
  Opus mới nhất. Dùng bằng `claude --agent medskill-panda:panda`, `@medskill-panda:panda` hoặc
  `.claude/settings.json`. README và hướng dẫn (mục 11 mới) có phần cách dùng; thêm 2 test kiểm
  tra agent chỉ gọi skill có thật.

- **`CLAUDE.md` cho người phát triển repo:** cấu trúc, lệnh test, các quy tắc mà test kiểm tra,
  quy ước mã, phong cách hình ảnh, cách dựng lại ảnh README, quy trình git/PR. Giúp các phiên Claude
  Code sau làm đúng ngay từ đầu.

- **Font ảnh minh hoạ:** tiêu đề dùng Source Serif 4 (giấy phép SIL OFL, kèm trong
  `assets/src/fonts/`, hỗ trợ đủ dấu tiếng Việt) thay DejaVu Serif; chữ thường Inter, mã JetBrains
  Mono; bỏ chữ nghiêng giả. `shoot.js` chờ font tải xong mới chụp.
- **Bản thảo ví dụ:** tiêu đề đầu đoạn dùng dấu hai chấm (`Background:`, `Methods:`, `Kết quả:`…).

- **Hình "cách hoạt động" thiết kế lại từ đầu:** thay sơ đồ hai làn với bảy hộp màu đánh số bằng
  chuỗi file (brief.md → plan.md → claims.json → figures/ → out/ → audit/ → STATUS.md), mỗi bước vẽ
  thành tờ tài liệu gấp góc, chia ba phần (Chuẩn bị, Tìm bằng chứng, Làm và kiểm tra). Bước duyệt
  dàn ý là thanh chắn ngang chuỗi, ba lần bạn tham gia đánh dấu bằng vòng tròn, vòng sửa lỗi là
  đường cong phía dưới, mục "Kiểm tra tự động" ở cuối. Câu chữ viết mới, song ngữ.

- **Ví dụ đổi sang chuyên khoa Tai Mũi Họng:** `examples/demo-hf` thành `examples/demo-crs`, thử
  nghiệm mô phỏng DEMO-CRS (viêm mũi xoang mạn có polyp, chăm sóc có cấu trúc sau phẫu thuật nội soi
  xoang so với thường quy, tiêu chí chính tái phát polyp trên nội soi trong 24 tháng). Slide HTML,
  PowerPoint journal club 12 slide, 8 biểu đồ (Kaplan–Meier, forest plot, CONSORT, SNOT-22, cột nhóm,
  box plot điểm Lund–Kennedy, cột chồng độ polyp, ROC bạch cầu ái toan) và ảnh README dựng lại.
- **Bản thảo ví dụ thành IMRaD đầy đủ:** Abstract, Tóm tắt, Introduction có trích dẫn (EPOS 2020,
  SNOT-22, Lund–Mackay), Methods, Results (bảng, hình, phân nhóm), Discussion, References.
- Forest plot: nhãn phân nhóm nằm ngoài trục, không còn đè lên khoảng tin cậy rộng.
- `deck_text.py`: hộp danh sách tài liệu tham khảo (`References`) không tính vào số chữ của slide.
- Ví dụ câu lệnh trong README và hướng dẫn đổi sang chủ đề tai mũi họng (SINUS-52, viêm mũi xoang).

- **PowerPoint truyền đạt tốt hơn và đủ thành phần:** `pptx_from_spec.py` có thêm các loại slide
  `agenda` (mục lục, đánh dấu phần đang nói, số phút), `section` (slide chuyển phần), `pico` (câu
  hỏi nghiên cứu dạng PICO), `two-column`/`comparison` (điểm mạnh và hạn chế, cũ và mới),
  `key-message` (câu kết luận cần nhớ, chữ lớn). Slide tiêu đề có thêm `affiliation`, `event`,
  `date`; `figure-text` và `two-column` có `takeaway` (một câu chốt dưới đường kẻ màu nhấn);
  `big-number` canh giữa, có vạch ngăn và dòng `context`; `references` nhận mục có cấu trúc
  (đánh số, thụt dòng treo, tên tạp chí in nghiêng). Đường kẻ và mũi tên không còn bóng mờ.
- **`check_spec.py`:** kiểm tra `deck.json` trước khi dựng: trường bắt buộc, ghi chú, nguồn của
  slide số liệu, và đủ thành phần theo loại bài (`--recipe journal-club`, `journal-club-report`,
  `conference`, `lecture`).
- **Từ một bài báo PDF ra bộ PPTX journal club đầy đủ:** bảng thành phần trong
  `pptx-deck-building`, ánh xạ recipe trong `deck-planning`, mục 7.8 trong hướng dẫn. Ví dụ
  DEMO-HF giờ là bài journal club 12 slide; CI chạy `check_spec`, `check_pptx`, `lint_slop` trên nó.
- **Badge số unit test** trong README; test bảo đảm con số khớp bộ test.

## 1.3.0

### Mới trong lần này
- **Kiểm tra số liệu ngay khi lưu slide:** hook `slop_on_save.py` giờ đối chiếu mọi con số trên
  slide vừa lưu với `evidence/claims.json` (dùng `check_claims.slide_findings`). Số không có nhận
  định nào bị báo UNSUPPORTED, số thuộc nhận định của slide khác bị báo ELSEWHERE; chưa có
  `claims.json` mà slide có số cũng bị báo.
- **Lệnh `/medskill-panda:paper-to-deck`:** từ bài báo viết bằng `scientific-writing` ra slide hoặc
  poster dùng chung sổ bằng chứng. `medical-deck/scripts/manuscript_to_evidence.py` nhập các nhận
  định đánh dấu `[claim:…] [evidence:…]` (giá trị, câu trích, nguồn, trạng thái kiểm chứng).
- **CI chạy ví dụ DEMO-HF** (`examples/demo-hf/check.sh`): dựng slide HTML, PowerPoint và bản
  thảo bằng chính công cụ của plugin rồi chạy mọi bước kiểm tra.
- **Gỡ hai skill ít liên quan:** `market-research-reports`, `scholar-evaluation` (còn 36 skill).

### Từ sau 1.2.0
- Ảnh README và hướng dẫn mang mã nội dung trong tên (`pipeline.vi.1069afb3.png`…), do
  `assets/src/publish_art.py` tạo và tự cập nhật đường dẫn: đổi ảnh là đổi tên, nên trình duyệt
  và GitHub không còn hiện bản cũ. Test bảo đảm mọi ảnh đều có mã và đều được dùng.
- Hướng dẫn A–Z có thêm ảnh ở các bước: kết quả slide HTML và PowerPoint, các loại biểu đồ, bản
  thảo mẫu.
- Ảnh README theo phong cách đồ hoạ tạp chí: sơ đồ quy trình có dải màu theo giai đoạn, biểu tượng
  nét mảnh, tiêu đề chữ có chân, ngoặc nhóm ba giai đoạn; ảnh ví dụ thành các "plate" kiểu hình
  trong bài báo (cột chú thích, slide lớn kèm ảnh nhỏ, trang bản thảo có chú thích đánh số, biểu đồ
  gắn nhãn A–H). Không bo góc, không đổ bóng, không nền chuyển màu.
- Slide tiêu đề của ví dụ có đường Kaplan–Meier thật thay cho khoảng trống.
- `pptx_from_spec.py`, sơ đồ (`diagram`): kiểu mặc định mới, ô vuông viền mảnh, dải màu nhấn ở
  đầu ô, dòng đầu in đậm cùng màu, chữ căn trái, không bóng, đường nối mảnh màu xám; kiểu bo góc
  cũ vẫn có qua `theme.corners: "rounded"`. Sửa lỗi đường nối vào hình tròn (ô ngẫu nhiên hoá) đi
  chéo vì dùng sai điểm nối.
- Hướng dẫn từ A đến Z cho người mới (`docs/HUONG-DAN.md`, `docs/GUIDE.md`): cài Claude Code,
  đăng nhập, cài plugin, làm bài thuyết trình đầu tiên, kiểm tra slide, viết bài báo, làm tiếp,
  cập nhật, xử lý sự cố, thuật ngữ; liên kết từ đầu hai README.
- Ảnh README làm lại theo phong cách tài liệu khoa học: sơ đồ hai làn (bạn / Medskill Panda)
  với nhãn rõ trên từng mũi tên, góc vuông, không đổ bóng; slide mẫu và ảnh ví dụ bỏ bo góc,
  đổ bóng và nền chuyển màu.
- Ví dụ DEMO-HF thiết kế lại: slide HTML 6 trang (slide tiêu đề nền màu, khung biểu đồ, khung
  kết luận) và bản PowerPoint dựng bằng `pptx-deck-building` trong một template có nhận diện
  riêng (`make_template.py`), với sơ đồ và biểu đồ gốc sửa được; ảnh README tương ứng.
- `lint_slop.py` không đếm chân trang, số trang và dòng nguồn của PPTX vào giới hạn chữ (S18),
  giống cách đã làm với HTML.
- Bộ sưu tập biểu đồ (`examples/demo-hf/make_charts.py`): Kaplan–Meier kèm số còn theo dõi, forest
  plot, CONSORT, biểu đồ đường kèm dải KTC, cột nhóm kèm KTC, box plot kèm từng điểm, cột chồng
  phân độ NYHA, ROC; dạng SVG, tiếng Anh và tiếng Việt; thêm mục Biểu đồ vào hai README.
- Ảnh README làm lại: sơ đồ quy trình dạng thẻ theo dải ngang (băng tiêu đề và đầu vào →
  trục chung → hai làn slide và viết bài → dải kiểm tra → bàn giao và thư mục dự án), cùng ảnh đầu ra thật của bộ slide và bản
  thảo; mỗi ảnh có bản tiếng Anh và tiếng Việt. Script sinh ảnh ở `assets/src/`.
- Ví dụ trọn vẹn `examples/demo-hf/` (dữ liệu mô phỏng): bộ slide HTML tiếng Anh và tiếng
  Việt, bản thảo Word có tóm tắt song ngữ, dựng lại bằng `build.sh`.
- `lint_prose.py` nhận diện ngôn ngữ theo từng đoạn: bài song ngữ dùng 0.75 ở phần tiếng Anh
  và 0,75 ở phần tiếng Việt không còn bị báo lẫn dấu thập phân; "chênh lệch tuyệt đối" và các
  thuật ngữ thống kê tương tự không còn bị coi là phóng đại.
- README song ngữ: `README.md` (tiếng Anh, bản mặc định trên GitHub) và `README.vi.md`
  (tiếng Việt), có nút chuyển ngôn ngữ.
- `lint_prose.py --compare` bỏ qua số thứ tự trích dẫn như `[4]`.
- Test giữ hai bản README đồng bộ: đủ skill, cùng phiên bản, cùng các lệnh, ảnh tồn tại.

## 1.2.0

### Viết khoa học
- Viết lại hướng dẫn dự án (`templates/CLAUDE.scientific-writer.md`, `AGENTS…`): phỏng vấn →
  tác giả duyệt dàn ý → bằng chứng → viết → kiểm tra → bàn giao. Bỏ các quy định mâu thuẫn với
  skill `scientific-writing` ("không bao giờ hỏi", chỉ tiêu số trích dẫn, bắt buộc hình AI,
  mọi tìm kiếm qua dịch vụ trả phí).
- Chọn ngôn ngữ ngay từ đầu: tiếng Việt, tiếng Anh hoặc song ngữ, với quy tắc riêng cho từng
  ngôn ngữ và kiểm tra số liệu khớp giữa hai bản.
- Mặc định dùng công cụ tra cứu miễn phí; bản thảo chưa công bố không gửi ra ngoài khi chưa
  được tác giả cho phép.
- `lint_prose.py` mới (Markdown, LaTeX, Word; tiếng Việt và tiếng Anh): placeholder, văn phong
  "máy làm", phóng đại, thống kê thiếu trích dẫn, `p = 0.000`, dấu thập phân lẫn lộn, gạch đầu
  dòng tràn lan, số lệch giữa hai bản ngôn ngữ.
- Lệnh `/medskill-panda:audit-manuscript` chạy mọi bước kiểm tra bản thảo và ghi báo cáo.
- Ba script của `literature-review` có `--help`.
- Test cho template, `lint_prose.py` và các script viết bài; CI cài thêm `python-docx`.

## 1.1.0

### Gộp chức năng trùng lặp
- `scientific-slides` được gộp vào quy trình `medical-deck`. `medical-deck` giờ là điểm vào
  duy nhất cho mọi yêu cầu làm slide (y khoa và nghiên cứu nói chung).
- Thêm skill `beamer-deck-building`: bước 6 xuất LaTeX Beamer (PDF), dùng lại các template
  hội nghị / seminar / bảo vệ luận án và script kiểm tra của `scientific-slides`.
- Hướng dẫn về loại bài nói, thời lượng, cấu trúc và thiết kế slide chuyển sang
  `deck-planning/references/`.
- Bỏ quy trình "mỗi slide là một ảnh AI" của `scientific-slides`, vì nó đi ngược nguyên tắc
  mọi con số phải có nguồn. Ảnh AI cho từng hình vẫn có trong `medical-figures` và `generate-image`.
- Mô tả của `pptx` không còn tự nhận mọi yêu cầu "slides/presentation"; nó là bộ công cụ
  .pptx cấp thấp, còn bài thuyết trình mới đi qua `medical-deck`.

### Sửa lỗi
- Cổng duyệt kế hoạch (`hooks/talk.py`) không còn coi "isn't approved yet", "not yet been
  approved" hay "approved? no" là đã duyệt. Có từ phủ định là chặn.
- `lint_slop.py` báo lỗi chặn S00 khi không nhận ra slide nào, thay vì báo "0 lỗi".
- `lint_slop.py` quét theo từng khối (đoạn, tiêu đề, chú thích): mỗi lỗi trích đúng phần tử
  của nó và không bị báo trùng.
- `slop-audit` ghi rõ: S00–S04 được kiểm tra tự động, S05–S06 cần xem bằng mắt.

### Tính năng mới
- `lint_slop.py` và các script của `evidence-audit` đọc được PDF (mỗi trang một slide).
- Cổng duyệt kế hoạch chặn cả `latexmk`, `pdflatex`, `xelatex`, `lualatex`.
- Lệnh `/medskill-panda:status`: xem tiến độ từng bài thuyết trình và bước tiếp theo.
- `evidence-research`: nguồn Việt Nam (Quyết định của Bộ Y tế, Dược thư Quốc gia, tạp chí
  trong nước).
- Bộ test `tests/` (thư viện chuẩn `unittest`) và CI trên GitHub Actions.
- Hook không còn sinh thư mục `__pycache__` trong plugin.

## 1.0.0

- Phát hành đầu tiên: 38 skill, hook cho slide y khoa, lệnh `scientific-writer-init`.
