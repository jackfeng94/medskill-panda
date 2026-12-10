<div align="center">

<img src="assets/logo.png" alt="Medskill Panda" width="128">

[English](README.md) · **Tiếng Việt**

# Medskill Panda

**Slide y khoa, poster và bài viết khoa học có kiểm chứng, do chính agent AI của bạn thực hiện.**<br>
Phỏng vấn bạn, cùng bạn lập kế hoạch bài nói, đối chiếu mọi con số với nguồn, bắt các dấu hiệu
"slide do máy làm", và hỗ trợ viết bài báo, tổng quan, đề cương, poster bằng tiếng Việt, tiếng Anh
hoặc song ngữ. Dùng trong Claude Code, trên một trang web chạy ngay trên máy, hoặc trong ChatGPT và Codex.

[![licence MIT](https://img.shields.io/badge/licence-MIT-11607a)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-c0392b)](#1-claude-code)
[![ChatGPT and Codex](https://img.shields.io/badge/ChatGPT%20%26%20Codex-skills-4a5a6a)](#3-chatgpt-và-codex)
[![version 2.3.0](https://img.shields.io/badge/version-2.3.0-4a5a6a)](CHANGELOG.md)
[![skills-37-](https://img.shields.io/badge/skills-37-11607a)](#các-skill)
[![tests](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml/badge.svg)](https://github.com/jackfeng94/medskill-panda/actions/workflows/tests.yml)
[![unit tests 110](https://img.shields.io/badge/unit%20tests-138-11607a)](tests/)
[![python 3.8+](https://img.shields.io/badge/python-3.8%2B-4a5a6a)](#hook)

**Cách nhanh nhất: Medskill Panda Studio, một dòng lệnh.** Lệnh cài Studio, PyMuPDF và (nếu máy
chưa có AI nào) Claude Code, rồi mở trang chào mừng tự kiểm tra kết nối và đăng nhập bằng một cú bấm.

```bash
curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh
```

Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"`

**Chưa quen terminal hay Claude Code? Bắt đầu từ [hướng dẫn từng bước](docs/HUONG-DAN.md).**

<img src="assets/example-slides.vi.0745477e.png" alt="Sáu slide HTML của ví dụ DEMO-CRS: tiêu đề, dòng bệnh nhân, Kaplan–Meier, forest plot, điểm triệu chứng SNOT-22, hiệu quả tuyệt đối" width="100%">

<sub>Bộ slide thật do plugin dựng từ dữ liệu mô phỏng (<a href="examples/demo-crs/">examples/demo-crs</a>): tiêu đề khẳng định, hình vẽ từ dữ liệu, dòng nguồn trên mọi slide, 0 lỗi slop.</sub>

</div>

---

## Vì sao dùng

- **Không con số nào từ trí nhớ.** Mọi HR, %, khoảng tin cậy trên slide đều có nguồn, vị trí
  trong bài (trang, bảng, hình) và câu trích nguyên văn. PMID, DOI, NCT chỉ lấy từ tra cứu thật.
- **Không dựng slide trước khi bạn duyệt kế hoạch.** Trong Claude Code, hook khoá thư mục
  `build/` và `out/` cho đến khi `plan.md` được bạn đồng ý.
- **Bố cục được chọn, không ứng biến.** 188 bố cục slide và 24 bố cục poster, 7 style (Bamboo),
  chọn ngay lúc lập dàn ý; nội dung vẫn chỉ lấy từ tài liệu của bạn.
- **Không "slide AI".** Nhãn eyebrow, gợi ý "bấm tiếp" trên slide, ghi chú "đã đổi màu",
  placeholder… bị phát hiện ngay lúc lưu.
- **Hợp với Việt Nam.** Phỏng vấn và slide bằng tiếng Việt, định dạng số `0,58`, tra cứu
  phác đồ Bộ Y tế và Dược thư Quốc gia, dùng template bệnh viện của bạn.

## Dùng ở đâu

<div align="center">
<img src="assets/platforms.vi.8fdaa2c2.png" alt="Dùng Medskill Panda ở đâu: bốn lối vào (Claude Code, Medskill Panda Studio, ChatGPT và Codex, ứng dụng Bamboo trong chat) cùng dẫn đến agent Panda; Panda chuyển slide cho medical-deck, poster cho presentation-bamboo, bài báo cho scientific-writing; cùng các bước kiểm tra, cuối cùng nhận file HTML, PPTX, PDF hoặc DOCX" width="100%">
</div>

| Lối vào | Bạn có gì | Bước duyệt |
|---------|-----------|------------|
| [Claude Code](#1-claude-code) (terminal, ứng dụng máy tính, claude.ai/code) | Plugin đầy đủ: 37 skill, agent Panda, lệnh tắt và hook | Hook cưỡng chế |
| [Medskill Panda Studio](#2-medskill-panda-studio-trên-trình-duyệt-không-cần-gõ-lệnh) | Trang web chạy trên máy: dự án, tài liệu nguồn, Bamboo, trò chuyện với Panda; tự gọi Claude Code, Codex hoặc mô hình trên máy | Có hook khi dùng Claude Code |
| [ChatGPT và Codex](#3-chatgpt-và-codex) | Gói 39 skill mang đi được (`openai/plugin/`), có cả Panda | Chỉ bằng hướng dẫn |
| [Ứng dụng Bamboo](#4-chỉ-xem-bố-cục-bamboo) | Trình duyệt bố cục ngay trong chat (widget MCP), chỉ đọc | Không ghi file |

Skill ở mọi nơi là một. Khác nhau ở mức cưỡng chế: chỉ Claude Code chạy hook để thật sự chặn
việc dựng slide khi kế hoạch chưa được duyệt.

## Cài đặt và sử dụng từng bước

Chọn một cách. Chưa biết chọn gì? Bắt đầu với **Medskill Panda Studio** (bước 2): một lệnh cài đủ
mọi thứ, phần còn lại làm trên trình duyệt. Riêng Claude Code là bản đầy đủ chạy trong terminal. Nếu chưa
từng dùng terminal, [hướng dẫn cho người mới](docs/HUONG-DAN.md) chỉ từng cú bấm.

### 1. Claude Code

Cần một gói Claude trả phí. Có Python 3.8+ thì hook mới chạy; không có thì hook tự im lặng.

1. Cài Claude Code. macOS hoặc Linux:

   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```

   Windows (PowerShell):

   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```

   Trên Windows, nếu sau đó gõ `claude` bị báo "not recognized", là do bộ cài đặt chương trình vào
   `%USERPROFILE%\.local\bin` nhưng chưa thêm thư mục đó vào PATH. Thêm theo hướng dẫn trong thông
   báo của bộ cài (System Properties → Environment Variables → Path của user → New), hoặc bấm
   **Thêm vào PATH** trong trang Cài đặt của Studio, rồi mở cửa sổ terminal mới. Nên cài thêm
   [Git for Windows](https://git-scm.com/downloads/win): Claude Code chạy công cụ Bash qua Git Bash,
   và nhiều script của skill cần nó.

2. Tạo một thư mục cho bài nói, mở terminal trong thư mục đó rồi chạy Claude Code. Lần đầu sẽ có
   bước đăng nhập.

   ```bash
   claude
   ```

3. Cài plugin, gõ ngay trong phiên Claude Code đó:

   ```text
   /plugin marketplace add jackfeng94/medskill-panda
   ```

   ```text
   /plugin install medskill-panda@medskill-panda
   ```

   Thoát (`/exit`) rồi chạy lại `claude` để plugin được nạp.
4. Gõ yêu cầu bằng lời thường:

   ```text
   Làm journal club 15 phút bằng PowerPoint từ trial.pdf, tiếng Việt
   ```

5. Trả lời các câu hỏi, đọc `plan.md` và duyệt. File kết quả nằm trong `out/`, kèm báo cáo những
   gì đã và chưa kiểm chứng.

**Kiểm tra:** lệnh `/agents` có `medskill-panda:panda`. Muốn Panda tự chọn skill cho cả phiên:
`claude --agent medskill-panda:panda`. Cập nhật về sau: `/plugin marketplace update medskill-panda`.
Plugin dùng được cả trong ứng dụng Claude trên máy tính và trên claude.ai/code. Muốn thử bản tải
về mà không cài: `claude --plugin-dir ./medskill-panda`.

### 2. Medskill Panda Studio (trên trình duyệt, không cần gõ lệnh)

Cần Python 3.9+. Lệnh bên dưới cài luôn Claude Code nếu máy chưa có nó hay Codex CLI
([cài Codex](#cài-openai-codex) bằng tay), và trang chào mừng của Studio giúp bạn đăng nhập.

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
khởi động lại. Nếu máy chưa có PyMuPDF, cùng trang đó có nút **Cài ngay**.

**Windows, một lệnh.** Mở PowerShell (menu Start → gõ "PowerShell"), dán dòng này rồi nhấn
Enter:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.ps1 | iex"
```

Lệnh này cài vào `%USERPROFILE%\medskill-panda`, thêm **Medskill Panda Studio** vào menu Start và
màn hình nền rồi mở luôn; nếu thiếu Python hoặc Git for Windows, launcher sẽ đề nghị cài. Chạy lại
để cập nhật.

**Làm bằng tay (không dùng Terminal):**

1. Tải repo này: trên GitHub bấm **Code → Download ZIP**, rồi giải nén. Đừng chạy ngay bên trong
   file ZIP.
2. Mở Studio từ thư mục vừa giải nén: bấm đúp `Start Medskill Panda.command` (macOS) hoặc
   `Start Medskill Panda.bat` (Windows). Trên Windows, launcher tự tìm Python kể cả khi chưa có
   trong PATH, đề nghị cài Python và Git for Windows bằng winget nếu thiếu, và tìm được Claude Code
   trong `.local\bin`. Trên Linux, hoặc khi máy chặn bấm đúp, chạy lệnh này trong
   thư mục đó:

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

   Trình duyệt mở trang ở địa chỉ `127.0.0.1`. Giữ cửa sổ terminal mở trong lúc làm việc.
3. Bấm **Dự án mới**.
4. Thêm tài liệu nguồn (PDF, DOCX, PPTX, CSV, hình ảnh; đã khử định danh), chọn workflow, ngôn ngữ
   và định dạng ở cột phải, gõ yêu cầu rồi bấm **Gửi Panda**.
   Với slide và poster, Studio hỏi trước ngôn ngữ trên slide, định dạng, phong cách và màu chủ đạo
   trong một cửa sổ nhỏ, để bộ slide không bị làm theo kiểu bạn không muốn.
5. Trả lời Panda trong khung chat. Khi cần chạy công cụ, một hộp hiện đúng yêu cầu đó: bấm **Cho
   phép một lần** hoặc **Từ chối**. Cho phép công cụ không phải là duyệt nội dung.
6. Kết quả hiện trong mục **File dự án** và trong thư mục `~/Medskill Panda Projects/`.

**Kiểm tra:** bấm **Kết nối** ở góc trên bên phải. Studio tự chạy lệnh kiểm tra và cho biết
Claude Code, Codex đã cài bản nào, đã đăng nhập chưa. Nếu chưa, bấm **Đăng nhập**: trang đăng nhập
Claude hoặc ChatGPT mở trong trình duyệt. Cùng trang đó kiểm tra server mô hình trên máy bằng một
lần bấm. Nút **VI | EN** cạnh đó đổi ngôn ngữ giao diện.

Ô **Model** đổi theo engine: với Claude là các tên gọi tắt (Fable, Opus, Sonnet, Haiku, luôn là bản
mới nhất của dòng đó) hoặc tên đầy đủ như `claude-opus-5-5`; với Codex là model tài khoản Codex của
bạn có (để trống thì dùng model trong cấu hình Codex). Trong **Bamboo · thiết kế**, nút **Xem và
chọn** mở cửa sổ hình xem trước các bố cục; bấm một bố cục để điền sẵn bố cục và phong cách.

**Tuỳ chọn: không tốn token, dùng mô hình chạy trên máy.** Studio có thể cho Claude Code chạy với
một server mô hình trên máy bạn thay vì máy chủ của Anthropic. Dùng được với
[Ollama](https://ollama.com) 0.14 trở lên, [LM Studio](https://lmstudio.ai) 0.4.1 trở lên, hoặc
`llama-server` của llama.cpp; phần mềm khác có API kiểu Anthropic Messages (vLLM, proxy LiteLLM)
thì chọn **URL tuỳ chỉnh**.

1. Cài một trong các phần mềm trên và tải một model mạnh về gọi công cụ, ngữ cảnh từ 64k token
   trở lên. Ví dụ với Ollama:

   ```bash
   ollama pull qwen3-coder
   ```

2. Bật server của phần mềm đó (Ollama tự chạy nền; trong LM Studio, bật local server).
3. Ở ô **AI Engine** trong Studio, chọn **LLM trên máy (Ollama, LM Studio…)**, chọn phần mềm rồi
   bấm **Tải danh sách**. Chọn model và gửi yêu cầu như bình thường.

Hook, các bước duyệt và hộp cho phép công cụ vẫn hoạt động như cũ, và dữ liệu không rời khỏi máy.
Có hai điểm khác: mô hình trên máy yếu hơn nhiều ở việc dài nhiều bước (có thể dừng giữa chừng hoặc
chép sai số liệu, nên đọc kỹ kế hoạch và báo cáo kiểm tra), và không dùng được tìm kiếm web có sẵn
của Claude. Studio chỉ kết nối tới server trên chính máy này (`127.0.0.1`/`localhost`); đặt
`PANDA_LOCAL_LLM_ALLOW_REMOTE=1` nếu muốn dùng một máy khác trong mạng.

### 3. ChatGPT và Codex

Cần Codex CLI hoặc ứng dụng ChatGPT trên máy tính có hỗ trợ plugin.

#### Cài OpenAI Codex

Codex có sẵn trong các gói ChatGPT Plus, Pro, Business, Edu và Enterprise, hoặc dùng được với
khoá API của OpenAI. Chỉ cần cài Codex CLI một lần; Studio và các bước dưới đây đều dùng nó.

1. Cài đặt. macOS hoặc Linux:

   ```bash
   curl -fsSL https://chatgpt.com/codex/install.sh | sh
   ```

   Windows (PowerShell):

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
   ```

   Hoặc bằng Homebrew (macOS) hay npm (cần Node.js):

   ```bash
   brew install --cask codex
   ```

   ```bash
   npm install -g @openai/codex
   ```

2. Mở một cửa sổ terminal mới và chạy lệnh dưới. Lần đầu, chọn **Sign in with ChatGPT** (hoặc
   dùng khoá API):

   ```bash
   codex
   ```

3. **Kiểm tra:** `codex --version` in ra số phiên bản. Trong Studio, nút **Kết nối** báo Codex đã
   đăng nhập. Nếu Windows báo không nhận ra `codex`, hãy mở terminal mới hoặc bấm **Thêm vào PATH**
   ở trang Cài đặt của Studio. Nếu bộ cài Windows gặp lỗi, hướng dẫn của OpenAI cũng hỗ trợ chạy
   Codex trong WSL2.

#### Thêm gói Medskill Panda

1. Tải repo này về máy (Download ZIP hoặc `git clone`).
2. Trong thư mục đó, thêm repo làm marketplace plugin, nếu phiên bản Codex của bạn có lệnh này:

   ```bash
   codex plugin marketplace add .
   ```

3. Mở mục Plugins, chọn **Medskill Panda** và cài. Khởi động lại ứng dụng nếu chưa thấy.
4. Hỏi bằng lời thường:

   ```text
   Dùng Medskill Panda làm slide journal club từ bài báo đính kèm. Cho xem kế hoạch trước.
   ```

Ở đây không có hook, nên không có gì chặn việc dựng slide khi kế hoạch chưa duyệt: hãy yêu cầu
xem kế hoạch trước và tự kiểm tra. Gói này chưa được cài thử vào một tài khoản ChatGPT đã đăng nhập.

### 4. Chỉ xem bố cục Bamboo

Không cần cài: mở `skills/presentation-bamboo/assets/medskill-panda-bamboo.html` bằng trình duyệt,
tìm kiếm (ví dụ *journal club* hoặc *RCT*), lọc theo style rồi sao chép prompt dùng sẵn vào bất kỳ
cuộc chat nào.

Muốn xem bố cục ngay trong Claude Code:

1. Chạy server Bamboo từ thư mục repo và để nó chạy:

   ```bash
   python3 -B openai/mcp/server.py
   ```

2. Ở một terminal khác, nối server vào Claude Code:

   ```bash
   claude mcp add --transport http bamboo http://127.0.0.1:8766/mcp
   ```

3. Mở `claude` rồi hỏi: *"Dùng bamboo tìm bố cục journal club."* Claude trả lời bằng mã như
   *S085 Journal club five slides*.

Server chỉ đọc danh mục: không giữ dữ liệu người dùng, không ghi file, không gọi ra ngoài. Widget
cho ChatGPT mới là bản thử chạy trên máy, chưa triển khai ở đâu.

## Bắt đầu nhanh

| Bạn muốn | Gõ |
|----------|----|
| Làm bài thuyết trình | *"Làm slide grand rounds 20 phút về viêm mũi xoang mạn có polyp mũi"* |
| Chọn bố cục trước | *"Cho xem bố cục Bamboo cho journal club 5 slide"* |
| Làm poster | *"Làm poster A0 từ bai-bao.pdf"* |
| Chỉ chốt ý tưởng bài nói | `/medskill-panda:grill-deck` |
| Kiểm tra slide có sẵn | `/medskill-panda:audit-deck` |
| Xem tiến độ các bài nói | `/medskill-panda:status` |
| Thiết lập dự án viết bài báo | `/medskill-panda:scientific-writer-init` |
| Viết bài báo bằng tiếng Anh cho tạp chí quốc tế | *"Draft a STROBE cohort paper for [journal]"* |
| Viết tổng quan tài liệu | *"Viết tổng quan hệ thống về SGLT2i trong suy thận mạn"* |
| Kiểm tra bản thảo Word/LaTeX/Markdown | `/medskill-panda:audit-manuscript bai-bao.docx` |
| Từ bài báo ra slide hoặc poster, cùng số liệu | `/medskill-panda:paper-to-deck` |

## Panda agent

Plugin có sẵn một agent tên **Panda** (`agents/panda.md`). Panda đọc yêu cầu, tự chọn và nối các
skill: `medical-deck` cho slide, `presentation-bamboo` và các skill dựng poster cho poster,
`scientific-writing` cho bài báo, và cả hai khi việc cần cả hai, ví dụ từ bài báo ra slide. Panda
giữ nguyên các bước duyệt (brief, kế hoạch, bản cuối) và không bao giờ duyệt thay bạn. Agent chạy
trên mô hình Opus mới nhất (`model: opus`); muốn dùng mô hình khác, chép file vào `.claude/agents/`
của dự án, sửa dòng đó rồi chạy `claude --agent panda`.

Mở cả phiên làm việc dưới vai Panda:

```bash
claude --agent medskill-panda:panda
```

Hoặc trong phiên bình thường, giao một việc cho Panda: gõ `@` rồi chọn `medskill-panda:panda`,
hoặc viết *"Dùng agent panda làm slide journal club từ bai-bao.pdf"*. Lệnh `/agents` liệt kê
agent này. Muốn Panda là mặc định cho một thư mục dự án, thêm
`{"agent": "medskill-panda:panda"}` vào `.claude/settings.json`.

Cách dùng giống hệt trong ứng dụng Claude trên máy tính và trên claude.ai/code. Studio mặc định
trò chuyện với Panda, còn gói ChatGPT mang Panda dưới dạng một skill.

## Cách hoạt động

<div align="center">
<img src="assets/pipeline.vi.e8ded3ad.png" alt="Medskill Panda làm việc thế nào: mỗi bước lưu một file (brief.md, plan.md, claims.json, figures/, out/, audit/, STATUS.md) qua ba phần: chuẩn bị, tìm bằng chứng, làm và kiểm tra. Bạn đặt yêu cầu, duyệt dàn ý và nhận kết quả; phát hiện lỗi thì quay lại sửa đúng bước gây lỗi" width="100%">
</div>

Slide và bản thảo dùng chung một trục bằng chứng: cùng brief, cùng kế hoạch đã duyệt, cùng sổ
bằng chứng, rồi tách thành tuyến slide và tuyến viết bài, nhập lại ở bước kiểm tra. Với bài
thuyết trình, chỉ cần nói *"làm slide journal club về SINUS-52"*; `medical-deck` chạy các bước:

| # | Bước | Skill | Bạn cần làm |
|---|------|-------|-------------|
| 1 | Phỏng vấn | `deck-grilling` | Trả lời một lượt câu hỏi, xác nhận `brief.md` |
| 2 | Template | `template-matching` | Đưa file .pptx/.potx của bệnh viện (nếu có) |
| 3 | Kế hoạch | `deck-planning` + `presentation-bamboo` | **Duyệt `plan.md`**, mỗi slide hoặc mỗi mục có một bố cục Bamboo |
| 4 | Bằng chứng | `evidence-research` | — |
| 5 | Hình | `medical-figures` | — |
| 6 | Dựng slide | `html-deck-building` · `pptx-deck-building` · `beamer-deck-building` | — |
| 7 | Kiểm tra | `slop-audit` + `evidence-audit` | — |
| 8 | Bàn giao | — | Nhận file và báo cáo những gì đã/chưa kiểm chứng |

**Ba định dạng xuất:** HTML (một file offline, có chuyển động, bút laser), PowerPoint
(trong template của bạn, biểu đồ gốc sửa được), LaTeX Beamer (PDF, hợp với bảo vệ luận án
và bài có công thức).

<div align="center">
<img src="assets/example-pptx.vi.56f66d78.png" alt="Cùng bài nói dưới dạng PowerPoint sửa được trong một template có nhận diện riêng: slide tiêu đề, sơ đồ thử nghiệm gốc, Kaplan–Meier, forest plot, biểu đồ đường gốc, các con số chính" width="100%">
</div>

## Bố cục Bamboo

`presentation-bamboo` là bộ **188 bố cục slide** (S001–S188, 60 mẫu) và **24 bố cục poster**
(P001–P024, 8 mẫu) với **7 style**: academic, drylab, wetlab, omics, translational, defense và
dark. Panda chọn bố cục lúc lập dàn ý và ghi vào `plan.md`; sau đó một script vẽ khung `.pptx`
có nhãn, chỉnh sửa được. Khung không bao giờ là bản cuối: nội dung đến sau, từ tài liệu của bạn,
qua đủ các bước duyệt.

<div align="center">
<img src="assets/bamboo.vi.43ba3786.png" alt="Bố cục Bamboo: tình huống S085 journal club 5 slide mở trong danh mục offline, có khung từng slide và prompt dùng sẵn; bên dưới là cùng một slide ở style Academic, Wet Lab và Dark, khung poster P001, và ứng dụng Bamboo trong chat" width="100%">
</div>

Ba cách xem danh mục:

- **Trong bất kỳ cuộc chat nào:** *"Cho xem bố cục Bamboo cho journal club 5 slide"*.
- **Offline:** mở `skills/presentation-bamboo/assets/medskill-panda-bamboo.html` bằng trình duyệt.
  Tìm kiếm, lọc theo nhóm hoặc style, sao chép prompt.
- **Như một ứng dụng:** `openai/mcp/server.py` đưa danh mục vào Claude Code hoặc widget trong chat;
  xem [từng bước](#4-chỉ-xem-bố-cục-bamboo) và [`openai/mcp/README.md`](openai/mcp/README.md).

Script vẽ khung cần Node.js và `pptxgenjs`.

## Medskill Panda Studio

Một trang web chạy ngay trên máy của bạn, giao diện tiếng Việt hoặc tiếng Anh, cho người không muốn dùng terminal. Studio dùng plugin
trong thư mục này và điều khiển Claude Code (hoặc Codex) thay bạn.

<div align="center">
<img src="assets/studio.vi.13863ce0.png" alt="Medskill Panda Studio: dự án Journal club SINUS-52 với câu trả lời của Panda, bảng ba phương án bố cục Bamboo, phần cấu hình công việc và tài liệu nguồn; bên dưới là trang tổng quan có hình tre, một yêu cầu cấp quyền kèm tiến độ trực tiếp, cửa sổ hỏi trước (ngôn ngữ, định dạng, phong cách, màu) và trang Bamboo" width="100%">
</div>

Cách cài và mở: xem [từng bước](#2-medskill-panda-studio-trên-trình-duyệt-không-cần-gõ-lệnh).

Dự án lưu ở `~/Medskill Panda Projects/` (đổi bằng `PANDA_STUDIO_HOME`). Studio chỉ nghe ở
`127.0.0.1` với mã truy cập riêng cho mỗi lần mở, không lưu khoá API, không đăng gì lên mạng; đừng
mở nó ra mạng ngoài. Với Codex không có hook và không có cầu nối cho phép trên trình duyệt: Codex
chạy trong sandbox riêng, tắt mạng, và các bước duyệt chỉ là hướng dẫn. Chi tiết và xử lý sự cố:
[`studio/README.md`](studio/README.md).

Trang đầu tiên là trang chào mừng: giới thiệu tác giả, cách dùng Studio trong 5 bước và kiểm tra
Claude Code, Codex ngay lúc đó, kèm nút **Cài** và **Đăng nhập**; khi đã có AI sẵn sàng, Studio
chuyển sang trang tổng quan. Khi Panda cần bạn quyết định (cấu trúc, từng phần dàn ý), cửa sổ bật
lên hiện đủ thông tin để quyết định, ví dụ bảng các slide của phần đó, và mỗi câu trả lời chỉ cần
một cú bấm. Trong lúc Panda làm việc, Studio hiện bước đang làm, phần trăm hoàn thành và thời gian
còn lại (lấy từ `STATUS.md` của bài nói, từ các file trong thư mục bài nói, hoặc danh sách việc
của agent), thời gian đã chạy và việc đang làm ngay lúc đó.

## Gói ChatGPT và Codex

`openai/plugin/` là bản mang đi được, dựng từ cùng bộ skill: 37 workflow cộng Panda và
`scientific-writer-init` dưới dạng skill, tổng 39. Gói này không có hook, lệnh tắt hay Studio, nên
các bước duyệt là hướng dẫn viết sẵn để mô hình làm theo, không bị cưỡng chế.
`.agents/plugins/marketplace.json` trỏ đến gói này.

Cách cài: xem [từng bước](#3-chatgpt-và-codex).

Gói này chưa phải bản đã phát hành trên ChatGPT và chưa được cài thử vào một tài khoản ChatGPT đã
đăng nhập. Một số skill gọi script cục bộ, cần Python, Node.js hoặc LaTeX trên máy chạy chúng.

## Viết khoa học

Chạy `/medskill-panda:scientific-writer-init` một lần trong thư mục dự án. Từ đó, mỗi yêu
cầu viết đi theo cùng nguyên tắc như làm slide:

1. **Phỏng vấn ngắn**: loại bài, nơi công bố, **ngôn ngữ (tiếng Việt, tiếng Anh hay song
   ngữ)**, định dạng (Word, LaTeX, Markdown), thiết kế nghiên cứu và guideline báo cáo.
2. **Bạn duyệt dàn ý** trước khi viết.
3. **Bằng chứng**: tra PubMed, Europe PMC, OpenAlex, Crossref miễn phí; mỗi nhận định gắn
   với nguồn và câu trích. Bản thảo chưa công bố không gửi ra ngoài.
4. **Viết từng phần**, số liệu chỉ từ dữ liệu của bạn hoặc từ nguồn đã mở.
5. **Kiểm tra** bằng `/medskill-panda:audit-manuscript`: văn phong "AI" bằng cả tiếng Việt
   và tiếng Anh, con số thiếu trích dẫn, placeholder, `p = 0.000`, dấu thập phân lẫn lộn,
   số liệu lệch giữa bản tiếng Việt và tiếng Anh, liên kết nhận định–bằng chứng, guideline,
   tác giả.

<div align="center">
<img src="assets/example-manuscript.vi.03a72a63.png" alt="Trang bản thảo mẫu có tóm tắt tiếng Anh và tiếng Việt, cạnh kết quả lint_prose" width="100%">
</div>

## Biểu đồ

Hình vẽ từ dữ liệu, không bao giờ từ trí nhớ: mỗi biểu đồ được vẽ từ con số trong sổ bằng
chứng hoặc dữ liệu của tác giả, lưu dạng SVG cho slide HTML, PowerPoint và bản thảo, và ghi
nhãn theo ngôn ngữ của bài (`0,75` cho tiếng Việt, `0.75` cho tiếng Anh).

<div align="center">
<img src="assets/chart-gallery.vi.5a52b044.png" alt="Tám loại biểu đồ: Kaplan–Meier kèm số còn theo dõi, forest plot, sơ đồ CONSORT, biểu đồ đường kèm dải tin cậy, cột nhóm kèm khoảng tin cậy, box plot kèm từng bệnh nhân, cột chồng phân độ NYHA, đường ROC" width="100%">
</div>

<sub>Cả tám biểu đồ vẽ từ dữ liệu mô phỏng bằng <a href="examples/demo-crs/make_charts.py">examples/demo-crs/make_charts.py</a>; bản tiếng Anh ở <code>examples/demo-crs/out/charts/en/</code>.</sub>

## Các skill

<details open>
<summary><b>Thuyết trình (14)</b> — một điểm vào duy nhất: <code>medical-deck</code></summary>

| Skill | Vai trò |
|-------|---------|
| `medical-deck` | Điều phối 8 bước; điểm bắt đầu cho mọi yêu cầu làm slide |
| `deck-grilling` | Phỏng vấn để chốt brief: đối tượng, thời lượng, định dạng, template, nguồn |
| `deck-planning` | Dàn ý tiêu đề-khẳng định, hình cho từng slide, ngân sách thời gian |
| `presentation-bamboo` | 188 bố cục slide và 24 bố cục poster, 7 style; khung `.pptx` có nhãn |
| `evidence-research` | PubMed, Europe PMC, ClinicalTrials.gov, phác đồ Bộ Y tế; trích số nguyên văn |
| `medical-figures` | Kaplan–Meier, forest plot, CONSORT/PRISMA, hình cơ chế, hình động |
| `template-matching` | Đo màu, font, bố cục từ template bệnh viện/hội nghị |
| `html-deck-building` | Bộ slide HTML một file, chuyển động, công cụ trình chiếu |
| `pptx-deck-building` | PowerPoint trong template, biểu đồ gốc, ghi chú người nói |
| `beamer-deck-building` | LaTeX Beamer → PDF, template hội nghị / seminar / bảo vệ |
| `slop-audit` | Bắt dấu hiệu slide do máy làm |
| `evidence-audit` | Đối chiếu số với nguồn, kiểm tra trích dẫn, quét thông tin định danh bệnh nhân |
| `grill-deck` | Lệnh tắt: chỉ chạy phỏng vấn |
| `audit-deck` | Lệnh tắt: chạy cả hai bước kiểm tra trên slide có sẵn |

</details>

<details>
<summary><b>Viết & nghiên cứu (9)</b></summary>

`scientific-writing` · `literature-review` · `research-lookup` · `citation-management` ·
`peer-review` · `scientific-critical-thinking` · `hypothesis-generation` ·
`research-grants` · `venue-templates`

</details>

<details>
<summary><b>Lâm sàng (3)</b> — chỉ dùng với dữ liệu nghiên cứu/đã khử định danh</summary>

`clinical-reports` · `clinical-decision-support` · `treatment-plans`

Mọi đầu ra cần người có chuyên môn duyệt; không dùng để ra quyết định điều trị.

</details>

<details>
<summary><b>Hình ảnh & poster (5)</b></summary>

`scientific-schematics` · `infographics` · `generate-image` · `latex-posters` · `pptx-posters`

</details>

<details>
<summary><b>Tệp & web (6)</b></summary>

`docx` · `pdf` · `pptx` · `xlsx` · `markitdown` · `parallel-web`

</details>

## Hook

Chỉ có trong Claude Code. Hoạt động khi làm slide và poster, im lặng ở mọi việc khác:

| Hook | Làm gì |
|------|--------|
| `route_prompt.py` | Yêu cầu làm slide, poster hay xem bố cục Bamboo → nhắc chỗ bắt đầu: `medical-deck`, `presentation-bamboo` rồi skill dựng poster, hoặc danh mục Bamboo |
| `plan_gate.py` | Chặn ghi vào `build/`, `out/` và lệnh dựng slide cho đến khi `plan.md` được duyệt |
| `slop_on_save.py` | Kiểm tra mỗi slide HTML vừa lưu: dấu hiệu do máy làm, và từng con số so với `evidence/claims.json` |

Cần Python 3.8+; không có Python thì hook tự bỏ qua, không bao giờ chặn công việc vì lỗi
của chính nó. Tắt cổng duyệt: `MEDSKILL_PANDA_NO_GATE=1`.

## Khoá API (tuỳ chọn)

| Biến | Dùng cho |
|------|----------|
| `OPENROUTER_API_KEY` | `generate-image`, `scientific-schematics`, `infographics` |
| `PARALLEL_API_KEY` | `parallel-web`, `research-lookup` |

Các skill còn lại, kể cả toàn bộ quy trình làm slide, Bamboo và tra cứu PubMed, không cần khoá.
Studio không lưu khoá nào; nó dùng tài khoản Claude Code hoặc Codex bạn đã đăng nhập.

## Đã kiểm tra những gì

| Phần | Đã kiểm tra | Chưa kiểm tra |
|------|-------------|---------------|
| Plugin Claude Code | `claude plugin validate`; một phiên Panda thật; bộ unit test; ví dụ mẫu | — |
| Studio với Claude Code | Chạy thật với tài khoản đã đăng nhập: dự án, gợi ý Bamboo, cho phép công cụ trên trình duyệt | Launcher trên Windows và macOS |
| Studio với Codex | Đầu ra Codex mô phỏng (`studio/tests/test_codex.py`) | Chạy Codex đã đăng nhập |
| Studio với mô hình trên máy | Claude Code thật chạy qua Studio với một server giả có API kiểu Anthropic: tên model, địa chỉ và khoá giả đến đúng, không gửi token đăng nhập thật | Model thật trên Ollama, LM Studio hoặc llama.cpp (máy kiểm tra không có GPU) |
| Gói ChatGPT và Codex | Dựng lại từ `skills/` và so từng file trong test | Cài vào tài khoản ChatGPT |
| Ứng dụng Bamboo | MCP qua HTTP, tìm kiếm, widget trên trình duyệt, một phiên Claude Code thật dùng nó qua `claude mcp add` | Chạy trong ChatGPT thật |

## Phát triển

```bash
python -m unittest discover -s tests -v
```

Test dùng thư viện chuẩn; cài thêm `pypdf python-pptx python-docx reportlab requests pyyaml` để
chạy cả test PDF/PPTX/DOCX, kiểm tra gói ChatGPT và các script tra cứu. Sau khi sửa một skill, dựng
lại gói mang đi được vào một thư mục mới rồi thay `openai/plugin/` bằng nó:

```bash
python3 -B openai/tools/build_plugin.py --output /tmp/openai-plugin
```

`skills/` là bản gốc; `openai/plugin/` được sinh ra từ đó và test sẽ báo lỗi nếu hai bên lệch nhau.
CI chạy trên mỗi lần push. Thay đổi giữa các phiên bản ở [`CHANGELOG.md`](CHANGELOG.md).

## Giấy phép

MIT, © Nguyen-Minh-Tan Phung ([@jackfeng94](https://github.com/jackfeng94), blog: [bstan.vn](https://bstan.vn)). Các thành phần
bên thứ ba và giấy phép của chúng: xem [`NOTICE.md`](NOTICE.md).
