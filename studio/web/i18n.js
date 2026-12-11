// Interface language for Studio: Vietnamese (the source text) or English.
// Static text in index.html is translated by walking the page once and remembering the
// Vietnamese original of each text node and placeholder; text built by app.js goes through t().
// The choice is kept in localStorage. Nothing here changes the language of slides or papers.
'use strict';
const EN={
// Helper tools on the Setup page
'Kiểm tra trước khi nộp':'Check before submitting',
'Journal club từ bài báo':'Journal club from a paper','Thẩm định theo đúng thiết kế, mỗi câu trả lời trích từ bài; phiếu thẩm định và slide.':'Appraised with the checklist for its design, every answer quoted from the paper; a worksheet and slides.','Thẩm định bài báo đã tải lên cho buổi journal club, rồi dựng phiếu thẩm định và slide. Đối tượng và thời lượng: ':'Appraise the uploaded paper for journal club, then build the worksheet and the slides. Audience and time: ','Bài giảng theo mục tiêu':'Lecture from learning objectives','Mục tiêu học tập đo được, dàn ý theo trọng số, bảng đối chiếu mục tiêu với slide và câu hỏi.':'Testable objectives, an outline weighted by them, a blueprint of objectives against slides and questions.','Lập dàn ý bài giảng từ mục tiêu học tập và bảng đối chiếu mục tiêu với câu hỏi. Đối tượng, thời lượng và mục tiêu: ':'Plan the lecture from its learning objectives and map objectives to questions. Learners, time and objectives: ','Abstract hội nghị':'Conference abstract','Đối chiếu với thông báo hội nghị: giới hạn chữ, đề mục, viết tắt; số liệu khớp kết quả; bản Việt và Anh.':'Checked against the call: word limit, headings, abbreviations; numbers match the results; Vietnamese and English versions.','Kiểm tra abstract hội nghị đã tải lên theo thông báo của hội nghị (tên hội nghị, loại bài): ':'Check the uploaded conference abstract against the call for abstracts (meeting, category): ','Trả lời phản biện':'Response to reviewers','Tách từng ý của phản biện, trả lời từng ý, kiểm tra mỗi chỉnh sửa có trong bản thảo mới.':'Splits the letter into points, answers each, and checks every change is in the revised manuscript.','Soạn thư trả lời phản biện từ thư quyết định đã tải lên, kèm bản thảo đã sửa. Tạp chí: ':'Write the response to reviewers from the uploaded decision letter and the revised manuscript. Journal: ',
'Gợi ý':'Suggestions','Kiểu slide':'Slide types','Bộ khung bài':'Talk skeletons','Loại bài':'Talk type','Việc':'Job','Chọn loại bài và điều slide cần nói, Panda gợi ý ba bố cục. Hoặc xem 60 kiểu slide theo 8 việc, và bộ khung cho cả bài.':'Pick the kind of talk and what the slide has to say, and Panda suggests three layouts. Or browse the 60 slide types by job, and skeletons for a whole talk.','Mọi loại bài':'Any talk type','Mọi việc':'Any job','Tất cả việc':'All jobs','Bạn đang trình bày gì?':'What are you presenting?','Slide này cần nói gì?':'What does this slide have to say?','Chưa chọn':'Not chosen','Cả bài':'Whole talk','Xem mọi kiểu slide của việc này':'See every slide type for this job','Xem mọi bộ khung bài':'See every talk skeleton','kiểu slide':'slide type','bộ khung':'skeletons','ví dụ':'examples','hợp với':'fits','khớp':'matches','bộ khung {n} slide':'{n}-slide skeleton','Thêm từ khoá nếu muốn: forest plot, ALI, Western blot...':'Add words if you like: forest plot, ALI, Western blot...','Có trong bộ khung':'In skeletons','Ví dụ dùng kiểu slide này':'Examples that use this slide type','Có trong các bộ khung':'Used in these skeletons','dùng kiểu slide Bamboo':'using Bamboo slide type','Xem kiểu slide với style này':'See slide types in this style','Làm lại slide cũ':'Redo an old deck','Giữ nội dung và số liệu, dựng lại theo template, bớt chữ, thêm ghi chú.':'Keeps the content and numbers; rebuilds in your template with less text and speaker notes.','Làm lại bộ slide đã tải lên: giữ nguyên nội dung và số liệu, dựng lại gọn hơn theo template. ':'Redo the uploaded deck: keep its content and numbers, rebuild it cleaner in the template. ','Che thông tin trên ảnh':'Cover identifiers in images','Tìm và che họ tên, mã bệnh nhân, ngày sinh in trên phim, ảnh nội soi, ảnh chụp màn hình.':'Finds and covers names, record numbers and dates of birth printed on scans, endoscopy images and screenshots.','Kiểm tra và che thông tin người bệnh trên các ảnh trong tài liệu đã tải lên. ':'Check the pictures in the uploaded files and cover patient identifiers. ','Báo cáo ca lâm sàng':'Clinical case report','Từ tóm tắt bệnh án ra slide: diễn tiến, bảng xét nghiệm, bàn luận, bài học.':'From a case summary to slides: timeline, results table, discussion, learning points.','Làm slide báo cáo ca lâm sàng từ tóm tắt bệnh án (đã ẩn danh): ':'Make case-report slides from this (de-identified) case summary: ','Đề cương và cỡ mẫu':'Protocol and sample size','Tính cỡ mẫu có nguồn công thức, bảng biến số, phiếu thu thập, file nhập liệu.':'Sample size with the formula\'s source, variable table, case report form, data-entry workbook.','Xây dựng đề cương nghiên cứu (thiết kế, cỡ mẫu, biến số, phiếu thu thập). Câu hỏi nghiên cứu: ':'Write a research protocol (design, sample size, variables, case report form). Research question: ','Phân tích số liệu':'Analyse study data','Từ file Excel, CSV hoặc SPSS ra bảng 1, phép kiểm, RR, OR, KTC 95%.':'From an Excel, CSV or SPSS file to Table 1, tests, RR, OR and 95% CI.','Phân tích số liệu nghiên cứu đã tải lên (kiểm tra số liệu, bảng 1, so sánh kết cục). Biến nhóm và kết cục: ':'Analyse the uploaded study data (data check, Table 1, outcome comparison). Group and outcome variables: ','Kiểm tra trình bày luận văn':'Check thesis formatting','Đối chiếu file Word với quy định của trường: lề, phông, giãn dòng, bảng, hình.':'Checks the Word file against your university\'s rules: margins, font, spacing, tables, figures.','Kiểm tra trình bày luận văn đã tải lên theo quy định của trường (đã tải lên hoặc dán vào đây): ':'Check the uploaded thesis against the university\'s formatting rules (uploaded or pasted here): ','Câu hỏi trắc nghiệm từ bài giảng':'Quiz questions from a lecture','Câu hỏi có đáp án, giải thích và slide nguồn; xuất Word, Moodle; tài liệu phát tay.':'Questions with answers, explanations and source slides; Word or Moodle export; a handout.','Soạn câu hỏi trắc nghiệm và tài liệu phát tay từ bài giảng đã tải lên. Đối tượng và số câu: ':'Write multiple-choice questions and a handout from the uploaded lecture. Learners and number of questions: ','đọc chữ trên ảnh lâm sàng để che thông tin người bệnh':'reads text on clinical images so patient identifiers can be covered','Đối chiếu bản thảo với hướng dẫn tác giả của tạp chí: việc cần sửa, danh sách kiểm tra.':'Checks the manuscript against the journal\'s author guidelines: what to fix, a revision checklist.','Kiểm tra bản thảo đã tải lên theo hướng dẫn tác giả của tạp chí (tạp chí, loại bài): ':'Check the uploaded manuscript against the journal\'s author guidelines (journal, article type): ',
'Công cụ bổ trợ cho skill':'Helper tools for the skills','Không bắt buộc. Một số bước cần thêm chương trình trên máy: dựng PowerPoint, xuất PDF, đọc Word. Bấm Cài để Studio cài bằng trình cài chính thức (winget, Homebrew, pip, npm); nếu không cài được tự động, sao chép lệnh hoặc mở trang tải.':'Optional. Some steps need extra programs on this computer: building PowerPoint, exporting PDF, reading Word. Click Install and Studio runs the official installer (winget, Homebrew, pip, npm); where it cannot, copy the command or open the download page.',
'Thư viện Python cho skill':'Python packages for the skills','đọc và ghi PowerPoint, Word, Excel, PDF; vẽ biểu đồ':'read and write PowerPoint, Word, Excel and PDF; draw charts','khung Bamboo và bản nháp PowerPoint':'Bamboo frames and PowerPoint drafts','thư viện Node dựng file PowerPoint':'the Node library that builds PowerPoint files','chuyển PPTX và DOCX sang PDF và ảnh để kiểm tra slide':'turns PPTX and DOCX into PDF and images to check the slides','chuyển bản thảo giữa Markdown và Word':'converts manuscripts between Markdown and Word','slide Beamer và poster LaTeX (PDF)':'Beamer slides and LaTeX posters (PDF)','Claude Code trên Windows chạy lệnh qua Git Bash':'Claude Code on Windows runs commands through Git Bash',
'Đang cài… có thể mất vài phút.':'Installing… this can take a few minutes.','còn thiếu:':'missing:','cài Node.js trước':'install Node.js first','Trang tải ↗':'Download page ↗','Chưa cài được':'Could not install','Dùng Sao chép lệnh hoặc trang tải.':'Use Copy command or the download page.',
'Có gì mới':'What\'s new','Xem bản phát hành trên GitHub ↗':'See the release on GitHub ↗',
// Bamboo library
'Bấm một bố cục để xem từng slide, đổi style và dùng ngay trong Agent.':'Click a layout to see every slide, try a style and use it in the Agent.','Style xem trước':'Preview style','Style gợi ý của từng bố cục':'Suggested style of each layout','Tiêu đề có đường kẻ màu nhấn':'Title with an accent rule','Thanh màu cạnh tiêu đề':'Accent bar beside the title','Tối giản, tiêu đề lớn':'Minimal, large title','Dùng style này trong Agent →':'Use this style in the Agent →','Xem bố cục với style này':'Browse layouts in this style','Bảng màu':'Palette','Nền':'Background','Chữ':'Text','Nhấn':'Accent','Chữ phụ':'Secondary text','Khung':'Frame','Viền':'Border','Cách dùng':'How to use','Ví dụ':'Examples','Dùng trong Agent →':'Use in the Agent →','Sao chép ID':'Copy ID','Số phần':'Sections','Khổ in':'Print sizes','Style gợi ý':'Suggested style','Số slide':'Slides','Biến thể':'Variants','Nội dung cần có':'What it should contain','Xem với style':'Preview with style','Ngang':'Landscape','Dọc':'Portrait','Bố cục poster':'Poster layout','Từng slide':'Slide by slide','gợi ý':'suggested',
// PDF tools on the setup page
'PyMuPDF (cắt hình từ PDF)':'PyMuPDF (crops PDF figures)','Đã cài':'Installed','Chưa cài':'Not installed','chỉ liệt kê được chú thích':'captions only','Cài ngay':'Install now','Kiểm tra Studio trên máy này, kết nối AI và cập nhật bản mới. Không cần dán API key.':'Check Studio on this computer, connect an AI and install updates. No API key to paste.','Studio trên máy này':'Studio on this computer','Chỉ cần một AI sẵn sàng. Đăng nhập mở trang của Claude hoặc ChatGPT trong trình duyệt; Studio không lưu mật khẩu hay khóa API.':'One ready AI is enough. Sign in opens the Claude or ChatGPT page in your browser; Studio stores no password or API key.','Cập nhật lên':'Update to','Có bản mới':'New version','Bạn đang dùng':'You are on','Cập nhật tải bản mới từ GitHub, chép đè thư mục cài rồi khởi động lại Studio; dự án của bạn được giữ nguyên.':'Update downloads it from GitHub, copies it over the install folder and restarts Studio; your projects are kept.','Đang tải bản mới':'Downloading','Đang cài bản mới':'Installing','Kiểm tra và chép file vào thư mục cài…':'Checking and copying files into the install folder…','Phiên bản Studio':'Studio version','bấm Cập nhật ở trên':'click Update above','mới nhất':'up to date','chưa kiểm tra được bản mới':'could not check for a new version','dùng để chạy Studio và các công cụ kiểm tra':'runs Studio and the checking tools','cần để đưa hình và bảng của bài báo vào slide':'needed to put the paper\'s figures and tables on slides','Sao chép':'Copy','Thư mục dự án':'Projects folder','Đang cài…':'Installing…','◎   Giới thiệu & bắt đầu':'◎   About & getting started','Chào mừng':'Welcome','Giới thiệu & bắt đầu':'About & getting started','Chào mừng đến':'Welcome to','Không gian làm việc cho nghiên cứu y khoa: từ bài báo nguồn đến slide, bài viết và poster. Số liệu được đối chiếu với nguồn, và bạn duyệt từng bước.':'A workspace for medical research: from source papers to slides, manuscripts and posters. Numbers are checked against their sources, and you approve each step.','Tác giả':'Author','Dùng Studio trong 5 bước':'Studio in 5 steps','Kết nối AI':'Connect an AI','Claude Code hoặc OpenAI Codex, đăng nhập một lần.':'Claude Code or OpenAI Codex, signed in once.','Tạo dự án, thêm tài liệu':'Create a project, add sources','Bài báo PDF, dữ liệu, mẫu PowerPoint của khoa.':'Paper PDFs, data, your department\'s PowerPoint template.','Chọn công việc':'Choose the task','Journal club, seminar, bài báo, poster… rồi mô tả yêu cầu.':'Journal club, seminar, manuscript, poster… then describe what you need.','Trả lời và duyệt':'Answer and approve','Panda hỏi trong cửa sổ bật lên; bấm một lựa chọn để duyệt cấu trúc và từng phần dàn ý.':'Panda asks in a pop-up; one click approves the structure and each section of the plan.','Nhận kết quả':'Get the result','PowerPoint, Word hoặc PDF; Panda kiểm tra số liệu và trích dẫn trước khi giao.':'PowerPoint, Word or PDF; Panda checks numbers and citations before handing over.','Kiểm tra kết nối':'Connection check','Vào Studio, kết nối sau':'Enter Studio, connect later','Vào Studio →':'Enter Studio →','Đang cài… (1–3 phút)':'Installing… (1–3 min)','Cài không thành công:':'Install failed:','Chưa cài trên máy này':'Not installed on this computer','Cài':'Install','chưa đăng nhập':'not signed in','Đăng nhập trong trình duyệt, Studio tự kiểm tra lại.':'Sign in in your browser; Studio checks again by itself.','Chưa cài · cần để đưa hình và bảng của bài báo vào slide':'Not installed · needed to put the paper\'s figures and tables on slides','Đang kiểm tra Claude Code và Codex trên máy này...':'Checking Claude Code and Codex on this computer...','Đã kết nối. Bạn có thể bắt đầu.':'Connected. You can start.','Chưa có AI nào sẵn sàng. Cài và đăng nhập một trong hai bằng nút bên dưới; chỉ cần một.':'No AI is ready yet. Install and sign in to one of them with the buttons below; one is enough.','Kết nối thành công. Đang vào Studio…':'Connected. Opening Studio…','Đồng ý, tiếp tục':'Agree, continue','Đồng ý tất cả, làm tiếp các phần còn lại':'Agree to all, go on with the rest','Panda cần bạn quyết định':'Panda needs your decision','Bấm một lựa chọn để gửi ngay, hoặc chọn Khác để ghi ý kiến.':'Click an option to send it now, or write your own answer below.','Khác: ghi điều bạn muốn thay đổi hoặc câu trả lời riêng':'Other: write what to change, or your own answer','Gửi ý kiến này':'Send this','Ghi ý kiến trước khi gửi.':'Write something before sending.','Không mở được tệp.':'Could not open the file.','có bản {v}':'{v} available','Cập nhật':'Update','Cập nhật Medskill Panda lên bản mới và khởi động lại Studio? Dự án của bạn được giữ nguyên.':'Update Medskill Panda to the new version and restart Studio? Your projects are kept.','Đang cập nhật…':'Updating…','Không cập nhật được:':'Could not update:','Đã là bản mới nhất.':'Already up to date.','Đã cập nhật lên':'Updated to','Đang khởi động lại Studio…':'Restarting Studio…','Studio chưa khởi động lại. Đóng cửa sổ Studio và mở lại.':'Studio did not restart. Close the Studio window and open it again.','Sao chép lệnh':'Copy command','Đang cài… (1–2 phút)':'Installing… (1–2 min)','Đã cài PyMuPDF':'PyMuPDF installed','Không cài được PyMuPDF:':'Could not install PyMuPDF:','Hãy dùng Sao chép lệnh và chạy trong Terminal.':'Use Copy command and run it in a terminal.',
// Time left in the run bar
'còn ~{m}':'~{m} left','bước này còn ~{m}':'this step ~{m} left','phút':'min','giờ':'h',
// Panda's questions as a form
'PANDA CẦN BẠN QUYẾT ĐỊNH':'PANDA NEEDS YOUR DECISION','Panda cần bạn trả lời':'Panda needs your answers','Chọn đề xuất của Panda hoặc ghi câu trả lời riêng. Các câu trả lời được gửi lại thành một tin nhắn.':'Pick Panda\'s recommendation or write your own answer. The answers go back as one message.','Đồng ý tất cả đề xuất':'Accept all recommendations','Trả lời trong khung chat':'Answer in the chat','Gửi câu trả lời ↑':'Send answers ↑','Trả lời các câu hỏi':'Answer the questions','Đề xuất':'Recommended','Khác…':'Other…','Ghi câu trả lời khác':'Write another answer','Câu trả lời của bạn':'Your answer','Đã điền sẵn đề xuất của Panda.':'Panda\'s recommendation is filled in.','Chưa trả lời:':'Not answered yet:',
// before-start dialog for slide jobs
'TRƯỚC KHI BẮT ĐẦU':'BEFORE WE START','Chọn nhanh để Panda làm đúng ý':'A few quick choices so Panda gets it right','Ngôn ngữ, định dạng, phong cách và màu quyết định cả bộ slide. Chọn trước để khỏi phải làm lại.':'Language, format, style and colour shape the whole deck. Choose them now so nothing has to be redone.','Ngôn ngữ trên slide':'Slide language','Định dạng':'Format','Phong cách':'Style','Màu chủ đạo':'Main colour','Để Panda hỏi sau':'Let Panda ask later','Bắt đầu':'Start','Tiếng Việt':'Vietnamese','Song ngữ':'Bilingual','PowerPoint (sửa được)':'PowerPoint (editable)','HTML (hiệu ứng, bút trình chiếu)':'HTML (animation, presenter pen)','PDF (Beamer)':'PDF (Beamer)','Để Panda đề xuất':'Let Panda suggest','Để Panda chọn':'Let Panda choose','Mẫu của tôi (đã tải lên)':'My template (uploaded)','Theo phong cách':'From the style','Màu khác':'Other colour','Xanh tre':'Bamboo green','Xanh ngọc':'Teal','Xanh dương':'Blue','Đỏ rượu':'Wine red','Cam đất':'Terracotta','Xám than':'Charcoal',
// one-click connection, model choice, layout picker
'Đang ghi':'Writing','Đang đọc':'Reading','Đang chạy lệnh':'Running','Đang tìm trong file':'Searching files','Đang dùng skill':'Using skill','Đang tra cứu':'Looking up','Subagent đang làm':'Subagent working on','Cập nhật danh sách việc':'Updating the to-do list','Đang dùng công cụ':'Using tool','Đang soạn':'Writing','Đang sửa':'Editing','Đang chuẩn bị lệnh':'Preparing command','Đang viết trả lời':'Writing a reply','Đang suy nghĩ':'Thinking','Đang chuẩn bị':'Preparing','ký tự':'characters','Bước':'Step','đang chờ bạn':'waiting for you','bước':'steps','mô hình đang xử lý, chưa có phản hồi mới':'model working, no new output for',
'Thêm vào PATH':'Add to PATH','Terminal chưa tìm thấy lệnh này (chưa có trong PATH).':'Terminals cannot find this command yet (not on PATH).','Đã thêm vào PATH:':'Added to PATH:','Mở cửa sổ Terminal mới để dùng.':'Open a new terminal window to use it.',
'Fable · mới nhất':'Fable · latest',
'Opus · mới nhất':'Opus · latest',
'Sonnet · mới nhất':'Sonnet · latest',
'Haiku · mới nhất':'Haiku · latest',
'Tên đầy đủ khác…':'Other full name…',
'Để trống để dùng model trong cấu hình Codex.':'Leave empty to use the model in your Codex config.',
'Để trống để dùng model trong cấu hình Codex:':'Leave empty to use the model in your Codex config:',
'Theo cấu hình Codex':'From your Codex config',
'Xem và chọn':'Browse',
'Kết nối một chạm':'One-click connection',
'Bấm Kiểm tra để Studio tự chạy lệnh kiểm tra. Bấm Đăng nhập để mở trang đăng nhập của Claude hoặc ChatGPT trong trình duyệt.':'Check runs the test commands for you. Sign in opens the Claude or ChatGPT sign-in page in your browser.',
'Chưa kiểm tra':'Not checked yet',
'Kiểm tra':'Check',
'Đăng nhập':'Sign in',
'Mô hình trên máy':'Model on this computer',
'Chưa cài hoặc muốn làm bằng tay':'Not installed yet, or prefer the terminal',
'hướng dẫn chính thức ↗':'official guide ↗',
'. Cài Codex CLI theo tài liệu của OpenAI. Sau khi cài, mở lại Studio rồi bấm Kiểm tra.':'. Install the Codex CLI from the OpenAI docs. Then reopen Studio and press Check.',
'Codex dùng sandbox workspace-write, không nâng quyền trong Studio. Không trộn phiên Claude và Codex trong một dự án.':'Codex runs in the workspace-write sandbox and never gets extra permissions from Studio. Do not mix Claude and Codex sessions in one project.',
'Chọn bố cục':'Choose a layout',
'Đóng':'Close',
'Màu theo bố cục':'Layout colours',
'bố cục':'layouts',
'Đang kiểm tra...':'Checking...',
'Không kết nối được server. Hãy mở phần mềm và bật server.':'Cannot reach the server. Open the app and start its server.',
'Chưa cài CLI':'CLI not installed',
'Đã đăng nhập':'Signed in',
'Chưa đăng nhập':'Not signed in',
'Đang mở trang đăng nhập...':'Opening the sign-in page...',
'Mở trang đăng nhập ↗':'Open the sign-in page ↗',
'Đăng nhập trong trình duyệt rồi bấm Kiểm tra.':'Finish signing in in your browser, then press Check.',
'Cài Claude Code: ':'Install Claude Code: ',
'Loại':'Type',
'Nhóm':'Group',
'Chọn bố cục này':'Choose this layout',
'Codex: workspace-write, không nâng quyền.':'Codex: workspace-write, no extra permissions.',
// sidebar and top bar
'＋ Dự án mới':'＋ New project','Tổng quan':'Overview','Thư viện skill':'Skill library','File dự án':'Project files',
'DỰ ÁN CỦA BẠN':'YOUR PROJECTS','⚙   Cài đặt & kết nối':'⚙   Setup & connection','Cài đặt & kết nối':'Setup & connection',
'Đang kiểm tra':'Checking','Kết nối':'Connect','Chưa kết nối AI':'No AI connected',
// home
'Nghiên cứu khoa học.':'Scientific research.','Một không gian làm việc.':'One workspace.',
'Từ câu hỏi nghiên cứu đến bài báo, slide và scientific poster. Sử dụng các skill trong plugin Medskill Panda với Claude Code, OpenAI Codex hoặc mô hình chạy trên máy, có quy trình kiểm chứng và phê duyệt rõ ràng.':
 'From a research question to a paper, slides and a scientific poster. Uses the Medskill Panda skills with Claude Code, OpenAI Codex or a model on your own computer, with clear checking and approval steps.',
'✧   Mở Panda Agent':'✧   Open Panda Agent','Khám phá Bamboo ↗':'Explore Bamboo ↗',
'Bạn muốn thực hiện công việc gì?':'What would you like to do?','Tất cả skill →':'All skills →',
'Agent không tự phê duyệt plan, không bịa kết quả nghiên cứu và không tự cấp quyền cho thao tác cần người dùng cho phép.':
 'The agent never approves a plan for you, never invents research results and never grants itself permission for an action you must allow.',
'Skill tích hợp':'Skills','Bố cục slide':'Slide layouts','Mẫu poster':'Poster layouts','Style khoa học':'Styles','Bắt đầu →':'Start →',
'Tổng quan tài liệu':'Literature review','Tìm kiếm, đánh giá và tổng hợp bằng chứng khoa học.':'Search, appraise and synthesise the evidence.',
'Viết bài báo khoa học':'Write a paper','Manuscript, abstract, discussion, peer review.':'Manuscript, abstract, discussion, peer review.',
'Thiết kế PowerPoint':'PowerPoint talk','Journal club, seminar, báo cáo PhD, hội nghị.':'Journal club, seminar, PhD report, conference.',
'Poster hội nghị, khổ in và e-poster.':'Conference poster, print size or e-poster.',
'Nghiên cứu Dry Lab / Wet Lab':'Dry lab / wet lab research','Lập kế hoạch, phân tích nghiên cứu và trình bày kết quả.':'Plan, analyse and present results.',
'Đề cương PhD / Grant':'PhD proposal / grant','Research gap, specific aims, phương pháp và timeline.':'Research gap, specific aims, methods and timeline.',
'Thực hiện tổng quan tài liệu về: ':'Do a literature review on: ','Hỗ trợ viết bài báo khoa học dựa trên tài liệu đã cung cấp. ':'Help me write a paper from the sources provided. ',
'Tạo bài thuyết trình khoa học từ tài liệu nguồn. ':'Make a scientific talk from the source files. ','Thiết kế scientific poster từ tài liệu nguồn. ':'Design a scientific poster from the source files. ',
'Hỗ trợ nghiên cứu dry lab / wet lab. Mục tiêu: ':'Help with dry lab / wet lab research. Goal: ','Xây dựng đề cương nghiên cứu. Mục tiêu: ':'Draft a research proposal. Goal: ',
// agent page
'Chọn workflow, nhập yêu cầu và làm việc theo từng vòng hội thoại.':'Choose a workflow, type your request and work through it turn by turn.',
'Tiếp tục trong Terminal ↗':'Continue in Terminal ↗','Chưa chọn dự án':'No project selected','Tạo dự án để bắt đầu':'Create a project to start','Phiên mới':'New session',
'Chào bạn, tôi là Panda.':'Hello, I am Panda.','Chọn loại công việc ở bên phải, tải tài liệu nguồn và mô tả mục tiêu của bạn.':'Choose the kind of work on the right, add your sources and describe your goal.',
'Chọn workflow, thêm tài liệu và mô tả mục tiêu nghiên cứu.':'Choose a workflow, add your sources and describe your research goal.',
'Đang chạy...':'Running...','Dừng':'Stop','Ví dụ: Tạo 15 slide journal club từ bài báo đã tải lên...':'Example: Make a 15-slide journal club from the uploaded paper...',
'Chỉ dùng tài liệu đã khử định danh bệnh nhân.':'Use de-identified documents only.',
'Sao chép prompt':'Copy prompt','Gửi Panda ↑':'Send to Panda ↑','Cấu hình công việc':'Job settings','Tự động chọn skill':'Choose skill automatically',
'Ngôn ngữ đầu ra':'Output language','Định dạng':'Format','AI Engine':'AI engine','LLM trên máy (Ollama, LM Studio…)':'Local model (Ollama, LM Studio…)',
'Claude: quyền công cụ theo cấu hình Claude.':'Claude: tool permissions follow your Claude settings.',
'Codex: workspace-write, không nâng quyền. Model theo cấu hình Codex.':'Codex: workspace-write, no escalation. Model follows your Codex settings.',
'Claude Code chạy với mô hình trên máy bạn: không tốn token, nhưng yếu hơn ở việc dài nhiều bước. Luôn đọc kỹ kế hoạch và báo cáo kiểm tra.':
 'Claude Code runs with a model on your computer: no paid tokens, but weaker at long multi-step work. Always read the plan and the audit report.',
'Model (Claude)':'Model (Claude)','Theo cấu hình Claude':'From your Claude settings',
'Phần mềm':'Server','Địa chỉ server':'Server address','Model trên máy':'Local model','Tải danh sách':'Load list',
'Gõ hoặc chọn tên model':'Type or pick a model name','Đang hỏi server...':'Asking the server...',
'Không kết nối được server. Hãy mở phần mềm và bật server, rồi bấm Tải danh sách.':'Cannot reach the server. Open the app, start its server, then click Load list.',
'Server chạy nhưng chưa có model nào. Tải một model trong phần mềm đó trước.':'The server is running but has no model. Download one in that app first.',
'model sẵn sàng':'models available','URL tuỳ chỉnh':'Custom URL',
'Bamboo · thiết kế':'Bamboo · design','Bố cục (ID)':'Layout (ID)','S002 hoặc P001':'S002 or P001','Phong cách':'Style','Tự động chọn':'Choose automatically',
'Yêu cầu bổ sung':'Extra requirements','Ví dụ: A0 dọc, 15 phút, mẫu hội nghị...':'Example: A0 portrait, 15 minutes, congress template...',
'Xem thư viện bố cục ↗':'Open the layout library ↗',
'Cấu hình workflow được áp dụng ở đầu phiên; khi tiếp tục hội thoại, hãy nêu thay đổi trong tin nhắn.':'These settings apply when a session starts; later, state any change in your message.',
'Tài liệu nguồn':'Source files','Thêm tài liệu':'Add files','PDF, DOCX, PPTX, CSV, hình ảnh · tối đa 25 MB/tệp':'PDF, DOCX, PPTX, CSV, images · up to 25 MB each',
'Kết quả':'Results','Xem tất cả':'See all','Hoạt động':'Activity','Xóa hiển thị':'Clear','Chưa có hoạt động.':'No activity yet.',
// bamboo, skills, files
'Tìm RCT, RNA-seq, Western blot, ALI...':'Search RCT, RNA-seq, Western blot, ALI...','Tất cả nhóm':'All groups',
'Dùng bố cục này →':'Use this layout →','Không tìm thấy bố cục phù hợp.':'No matching layout.',
'Danh mục được đọc trực tiếp từ plugin đang chạy.':'Read directly from the running plugin.','Tìm skill...':'Search skills...','Tất cả':'All',
'Sử dụng skill →':'Use skill →','Không tìm thấy skill.':'No skill found.',
'Danh sách tài liệu nguồn và các file thực sự có trong thư mục dự án.':'Source files and the files that actually exist in the project folder.',
'Làm mới':'Refresh','Chưa có tệp.':'No files yet.','Tải ↓':'Download ↓','Dự án:':'Project:','Chưa có dự án.':'No projects yet.',
// setup
'Studio hỗ trợ Claude Code, OpenAI Codex và mô hình chạy trên máy, không yêu cầu dán API key vào giao diện.':'Studio works with Claude Code, OpenAI Codex and models on your own computer; you never paste an API key here.',
'Kiểm tra lại':'Check again','Trạng thái môi trường':'Environment',
'Phát hiện CLI không đồng nghĩa đã đăng nhập. Lần chạy đầu có thể cần xác thực nhà cung cấp đã chọn.':'Finding a CLI does not mean you are signed in. The first run may ask you to sign in.',
'Kết nối Claude Code':'Connect Claude Code','1. Cài Claude Code theo tài liệu chính thức.':'1. Install Claude Code from the official docs.',
'Hướng dẫn cài đặt ↗':'Install guide ↗','2. Trong Terminal, đăng nhập và kiểm tra:':'2. In a terminal, sign in and check:',
'Kết nối OpenAI Codex':'Connect OpenAI Codex','Cài Codex CLI từ tài liệu chính thức, đăng nhập tài khoản đủ điều kiện rồi chạy:':'Install the Codex CLI from the official docs, sign in with an eligible account, then run:',
'Codex dùng sandbox workspace-write, không nâng quyền trong Studio. Dùng Terminal khi cần tương tác gốc. Không trộn phiên Claude và Codex.':
 'Codex uses a workspace-write sandbox with no escalation in Studio. Use a terminal when you need its own prompts. Do not mix Claude and Codex sessions.',
'3. Mở lại Studio hoặc nhấn Kiểm tra lại. Plugin được nạp từ bản ZIP đã giải nén.':'3. Restart Studio or click Check again. The plugin is loaded from the unzipped folder.',
'Mô hình chạy trên máy':'Models on your computer',
'Cần Claude Code (không cần đăng nhập Anthropic) và một phần mềm có API /v1/messages: Ollama 0.14+, LM Studio 0.4.1+ hoặc llama.cpp server. Tải một model, bật server, rồi chọn “LLM trên máy” trong Agent.':
 'Needs Claude Code (no Anthropic sign-in) and an app with the /v1/messages API: Ollama 0.14+, LM Studio 0.4.1+ or llama.cpp server. Download a model, start the server, then choose “Model on this computer” in the Agent.',
'Nên dùng model mạnh về gọi công cụ, ngữ cảnh từ 64k token trở lên (ví dụ qwen3-coder, gpt-oss). Model nhỏ thường dừng giữa chừng hoặc ghi sai số liệu. Tìm kiếm web có sẵn của Claude không dùng được.':
 'Use a model that is good at tool use, with a context of 64k tokens or more (for example qwen3-coder, gpt-oss). Small models often stop half-way or get numbers wrong. Claude’s built-in web search is not available.',
'Quyền và bảo mật':'Permissions and security',
'Studio chạy trên 127.0.0.1, không mở cổng công khai. Các yêu cầu công cụ cần phê duyệt sẽ xuất hiện trong Agent; quyết định chỉ áp dụng một lần. Quyền đã cấu hình sẵn trong Claude Code vẫn có hiệu lực.':
 'Studio runs on 127.0.0.1 and opens no public port. Tool requests that need approval appear in the Agent; each decision applies once. Permissions already set in Claude Code still apply.',
'File nguồn và phiên chat được lưu cục bộ, nhưng nội dung cần thiết có thể được gửi đến Claude / OpenAI hoặc dịch vụ do bạn cấp quyền; với mô hình chạy trên máy, nội dung ở lại trên máy bạn. Không đưa thông tin bệnh nhân định danh, dữ liệu mật hoặc tài liệu không được phép xử lý.':
 'Source files and chats are stored locally, but content may be sent to Claude, OpenAI or a service you allow. With a model on your computer, it stays on your computer. Never add identifiable patient data, confidential data or files you may not process.',
'Giới hạn':'Limits',
'Giao diện không thay thế quyền và bước kiểm chứng của plugin. Một số connector yêu cầu tương tác gốc của Claude; dùng “Tiếp tục trong Terminal” khi bị chặn. Studio chỉ cài các công cụ trong danh sách trên; các thư viện khác do Claude đề xuất và bạn phê duyệt lệnh cài.':
 'This page does not replace the plugin’s permissions and checks. Some connectors need Claude’s own prompts; use “Continue in Terminal” when blocked. Studio installs only the tools listed above; for anything else Claude proposes the install command and you approve it.',
'Không có CLI AI, bạn vẫn có thể duyệt Bamboo và chuẩn bị prompt.':'Without an AI CLI you can still browse Bamboo and prepare prompts.',
'Đã phát hiện CLI':'CLI found','Chưa tìm thấy':'Not found',
// dialog and messages
'Tạo dự án mới':'New project','Tên dự án':'Project name','Ví dụ: Nasal epithelial immunity':'Example: Nasal epithelial immunity','Hủy':'Cancel','Tạo dự án':'Create project',
'Bạn':'You','Trạng thái':'Status','Phiên':'Session','có thể tiếp tục':'can be resumed','Sẵn sàng mở phiên mới':'Ready for a new session',
'Hãy đợi hoặc dừng lượt chạy hiện tại trước khi đổi dự án.':'Wait for or stop the current run before switching projects.',
'Nhập tên dự án.':'Enter a project name.','Đã sao chép.':'Copied.','Nhập nội dung yêu cầu trước.':'Type your request first.','Nhập nội dung yêu cầu.':'Type your request.',
'Chọn hoặc gõ tên model trên máy.':'Pick or type the local model name.',
'Đang kết nối AI...':'Connecting to the AI...','Yêu cầu cấp quyền:':'Permission request:',
'Xem toàn bộ tham số trước khi cho phép. Quyết định này không phải duyệt nội dung nghiên cứu. Yêu cầu tự từ chối nếu hết thời gian.':
 'Read every parameter before allowing. This is not approval of the research content. The request is refused automatically if it times out.',
'Từ chối':'Deny','Cho phép một lần':'Allow once','Đang chờ bạn cấp quyền...':'Waiting for your permission...','Agent đang xử lý...':'Agent is working...',
'Lỗi:':'Error:','Lượt chạy đã kết thúc.':'Run finished.','Đã dừng lượt chạy.':'Run stopped.','Kết nối:':'Connection:',
'Hãy đợi lượt chạy kết thúc trước khi thêm tài liệu.':'Wait for the run to finish before adding files.','vượt quá 25 MB.':'is over 25 MB.','Đã thêm tài liệu nguồn.':'Source files added.',
'Hãy kết thúc lượt chạy hiện tại.':'Finish the current run first.','Chọn dự án trước.':'Choose a project first.',
'Đã sao chép lệnh. Dán vào Terminal để mở phiên AI. Đóng Terminal trước khi quay lại Studio.':'Command copied. Paste it into a terminal to open the AI session. Close that terminal before returning to Studio.',
'Mở phiên mới? Lịch sử hiển thị trong Studio sẽ bị xóa, nhưng file dự án được giữ nguyên.':'Start a new session? The chat shown in Studio is cleared; project files are kept.',
'Không kết nối được Studio:':'Cannot reach Studio:','Đã chọn':'Selected','Thiết kế scientific poster':'Design a scientific poster','Tạo bài thuyết trình':'Make a talk',
'theo bố cục Bamboo':'with Bamboo layout','Tệp nguồn':'Source','Tệp dự án':'Project file',
};
let LANG=localStorage.getItem('panda-lang')||((navigator.language||'').toLowerCase().startsWith('vi')?'vi':'en');
function t(s){return LANG==='en'&&Object.prototype.hasOwnProperty.call(EN,s)?EN[s]:s;}
const I18N_NODES=[],I18N_ATTRS=[];
(function collect(){
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
 while((n=w.nextNode())){const s=n.nodeValue.trim();if(s&&EN[s]!==undefined)I18N_NODES.push([n,n.nodeValue,s]);}
 for(const e of document.querySelectorAll('[placeholder],[title],[aria-label]'))for(const a of ['placeholder','title','aria-label']){const v=e.getAttribute(a);if(v&&EN[v]!==undefined)I18N_ATTRS.push([e,a,v]);}
})();
function applyLang(){
 document.documentElement.lang=LANG;
 for(const [n,orig,key] of I18N_NODES)n.nodeValue=orig.replace(key,t(key));
 for(const [e,a,v] of I18N_ATTRS)e.setAttribute(a,t(v));
 document.querySelectorAll('#langSwitch button').forEach(b=>b.classList.toggle('active',b.dataset.lang===LANG));
}
function setLang(l){LANG=l==='en'?'en':'vi';localStorage.setItem('panda-lang',LANG);applyLang();if(typeof onLangChange==='function')onLangChange();}
applyLang();
