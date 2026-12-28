# Luyện thi chứng chỉ Claude

Trang luyện thi song ngữ Anh–Việt cho các chứng chỉ Claude của Anthropic. Mỗi chứng chỉ có mindmap, lý thuyết kèm mẹo nhớ, ngân hàng câu luyện tập có giải thích, và đề thi thử bấm giờ chia đúng tỷ trọng blueprint.

Bilingual (EN/VI) study site for Anthropic's Claude certifications. Each certification gets a domain mindmap, theory with memory hooks, an explained question bank and timed mock exams weighted like the official blueprint.

Hiện có / Available: Developer **CCDV-F** (Foundations) · **CCDV-P** (Professional); Architect **CCAR-F** (Foundations) · **CCAR-P** (Professional).

Practice items are original and written to the style of the official exam guides; they are not real exam questions.

## Cấu trúc
- `index.html` — giao diện và logic (không cần build tool). Route: `#/` trang chọn chứng chỉ, `#<cert>/<view>` (vd. `#ccdvf/practice`). Link cũ kiểu `#practice` tự chuyển sang `#ccdvp/...`.
- `data/certs.json` — danh sách chứng chỉ: mã, tiêu đề, số câu/thời gian/điểm đạt/lệ phí, quy tắc ăn điểm, bảng thông tin kỳ thi, link exam guide.
- `data/<cert>/d1.json` … `d8.json` — nội dung từng domain. File phụ `d2.b.json` (chỉ có `questions`) được gộp vào domain tương ứng. File phụ có thể chứa cả `theory` theo kỹ năng.
- `data/<cert>/dN.theory.json` — lý thuyết, mindmap, bẫy, mẹo nhớ viết theo khóa prep; mỗi thẻ có `lesson`. Khi có file này, nội dung cũ trong `dN.json` tự chuyển xuống mục “Mở rộng”, trừ thẻ liệt kê ở `superseded`.
- `data/<cert>/lessons.json` — danh sách bài trong khóa học (mã dạng `486743-s07` là màn 7 của bài 486743) và bài làm căn cứ cho từng câu. Câu có `lesson` mới được vào đề thi; câu không có chỉ nằm ở Luyện tập (“Mở rộng”).
- `data/<cert>/forms.json` — 5 đề cố định, do `python3 make_forms.py <cert> 5` tạo: đúng tỷ trọng domain, không để hai câu gần trùng ý (`related.json`) chung một đề, bỏ câu trong `reserve.json`. Chạy lại thì đề đổi, nhớ tăng `formsRev`.
- `build.py` — kiểm tra dữ liệu, tạo `data-<cert>.js` và `certs.js`, tự gắn mã phiên bản vào `index.html`: `python3 build.py`.
- `firebase-config.js` — cấu hình Firebase (đăng nhập Google + lưu tiến độ). Để trống thì tiến độ chỉ lưu trong trình duyệt.
- `firestore.rules` — mỗi người chỉ đọc/ghi được tiến độ của chính mình: CCDV-P ở `users/{uid}`, các chứng chỉ khác ở `users/{uid}/certs/{certId}`.

## Thêm một chứng chỉ mới
1. Thêm một mục vào `data/certs.json` (id viết thường, ví dụ `ccaf`).
2. Tạo `data/<id>/d1.json` … theo cùng schema.
3. Chạy `python3 build.py`, rồi commit và push. Trang chọn chứng chỉ tự hiện thẻ mới.

## Nguồn
- [CCDV-F Exam Guide v1.1](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf) · [CCDV-P Exam Guide v1.0](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794947325/Claude_Certified_Developer-Professional_Exam_Guide.pdf)
- [Claude Platform Docs](https://platform.claude.com/docs) · [Claude Code Docs](https://code.claude.com/docs)
- CCDV-P: 5 đề thi thử (350 câu) dựa trên nội dung [các khóa prep trên Anthropic Partner Academy](https://anthropic-partners.skilljar.com/path/claude-certified-developer-professional); câu hỏi và lý thuyết tự viết, không chép bài học hay quiz.
- 28/12/2026: ngân hàng CCDV-P bỏ 215 câu không có trong khóa prep (`data/ccdvp/removed.json`; bản cũ ở commit f1d6ed0). Các câu này thuộc phạm vi exam guide nhưng khóa không dạy. Khi bộ đề đánh số thay đổi, tăng `formsRev` trong `data/certs.json` để điểm cao nhất cũ không gán nhầm sang đề mới.
- CCDV-F (28/12/2026): lý thuyết, mindmap, bí kíp và 5 đề (350 câu) dựa trên hai path [Claude Certified Developer – Foundations](https://anthropic-partners.skilljar.com/path/claude-certified-developer-foundations) và [Claude Developer](https://anthropic-partners.skilljar.com/path/claude-developer); nội dung tự viết. Câu và thẻ cũ mà khóa không dạy được giữ ở mục “Mở rộng”, không vào đề thi.
- CCAR-F và CCAR-P (28/12/2026): dựa trên path [Claude Architect](https://anthropic-partners.skilljar.com/path/claude-architect), các khóa prep chính thức và exam guide ([CCAR-F v1.2](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161298/Claude_Certified_Architect_-_Foundations_Exam_Guide_v1.2.pdf) · [CCAR-P v1.1](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161304/Claude_Certified_Architect_-_Professional_Exam_Guide_Updated_Dec_7.pdf)); nội dung tự viết. Mỗi chứng chỉ có 5 đề cố định: F 60 câu/đề, P 70 câu/đề. Mỗi câu và thẻ ghi nguồn là một bài học, hoặc một mục tiêu trong exam guide (`eg-…`) khi không bài nào dạy ý đó. Số câu mỗi domain trong một đề đặt ở `quota` trong `data/certs.json`; câu dư nằm trong `reserve.json`, chỉ dùng ở phần luyện tập và đề thông minh.
