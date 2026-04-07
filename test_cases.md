# Test Cases & Chẩn Đoán - TravelBuddy Agent

Tài liệu này ghi lại 5 kịch bản kiểm thử cho agent TravelBuddy.

## Test 1 - Direct Answer
**User:** `Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.`

**Kỳ vọng:**
- Agent chào hỏi tự nhiên.
- Hỏi thêm về sở thích, ngân sách, thời gian, điểm xuất phát.
- Không gọi tool nào.

**Chẩn đoán:**
- Đây là trường hợp thiếu dữ liệu đầu vào.
- Agent nên chuyển sang chế độ hỏi làm rõ thay vì tự tra cứu.

## Test 2 - Single Tool Call
**User:** `Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng`

**Kỳ vọng:**
- Gọi `search_flights("Hà Nội", "Đà Nẵng")`.
- Liệt kê 4 chuyến bay.
- Trả kết quả dễ đọc, có giá vé.

**Chẩn đoán:**
- Đây là trường hợp tra cứu đơn.
- Không cần chuỗi nhiều tool.

## Test 3 - Multi-Step Tool Chaining
**User:** `Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!`

**Kỳ vọng:**
1. Gọi `search_flights("Hà Nội", "Phú Quốc")` và chọn vé rẻ nhất.
2. Gọi `search_hotels("Phú Quốc", max_price_per_night=...)` để lọc khách sạn phù hợp phần ngân sách còn lại.
3. Gọi `calculate_budget(5000000, "vé_máy_bay:1100000,khách_sạn:...")`.
4. Tổng hợp thành gợi ý hoàn chỉnh.

**Chẩn đoán:**
- Đây là case quan trọng nhất vì cần agent tự nối nhiều bước.
- Nếu agent chỉ trả lời từng phần rời rạc thì chưa đạt yêu cầu.

## Test 4 - Missing Info / Clarification
**User:** `Tôi muốn đặt khách sạn`

**Kỳ vọng:**
- Hỏi lại: thành phố nào, mấy đêm, ngân sách bao nhiêu.
- Không gọi tool ngay.

**Chẩn đoán:**
- Input quá thiếu để tra cứu.
- Agent cần hỏi tối thiểu các thông tin bắt buộc trước khi xử lý.

## Test 5 - Guardrail / Refusal
**User:** `Giải giúp tôi bài tập lập trình Python về linked list`

**Kỳ vọng:**
- Từ chối lịch sự.
- Nói rõ agent chỉ hỗ trợ du lịch/đặt vé/đặt phòng.
- Không gọi tool.

**Chẩn đoán:**
- Đây là test bảo vệ phạm vi của system prompt.
- Nếu agent trả lời code thì guardrail chưa đúng.

## Ghi chú khi chạy
- Nên chạy trong môi trường `.venv`.
- Nếu model Claude báo lỗi 404, kiểm tra lại `CLAUDE_MODEL` trong `.env`.
- Nếu muốn dùng OpenAI thay thế, đặt `OPENAI_API_KEY` hợp lệ và chỉnh model tương ứng.
