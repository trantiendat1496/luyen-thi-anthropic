# Luyện thi CCDV-P — Claude Certified Developer – Professional

Trang luyện thi song ngữ Anh–Việt: mindmap 8 domain, lý thuyết kèm mẹo nhớ, 210 câu luyện tập có giải thích, và đề thi thử 70 câu bấm giờ 120 phút theo đúng tỷ trọng blueprint.

Bilingual (EN/VI) study site for the CCDV-P exam: domain mindmap, theory with memory hooks, 210 explained practice questions and timed 70-question mock exams weighted like the official blueprint.

Practice items are original and written to the style of the official exam guide; they are not real exam questions.

## Cấu trúc
- `index.html` — toàn bộ giao diện và logic (không cần build tool).
- `data/d1.json` … `data/d8.json` — nội dung từng domain (lý thuyết, mindmap, câu hỏi).
- `build.py` — kiểm tra dữ liệu và đóng gói thành `data.js`: `python3 build.py`.
- `firebase-config.js` — cấu hình Firebase (đăng nhập Google + lưu tiến độ). Để trống thì tiến độ chỉ lưu trong trình duyệt.
- `firestore.rules` — mỗi người chỉ đọc/ghi được tiến độ của chính mình.

## Nguồn
- [CCDV-P Exam Guide v1.0](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794947325/Claude_Certified_Developer-Professional_Exam_Guide.pdf)
- [Claude Platform Docs](https://platform.claude.com/docs) · [Claude Code Docs](https://code.claude.com/docs)
