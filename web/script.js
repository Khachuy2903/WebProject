// 1. "Tóm" lấy các phần tử cần thiết từ HTML thông qua ID
const analyzeBtn = document.getElementById('analyzeBtn');
const editor = document.getElementById('editor');
const resultArea = document.getElementById('resultArea');

// 2. Lắng nghe sự kiện: Khi người dùng Click vào nút "Chạy phản biện"
analyzeBtn.addEventListener('click', function() {
    
    // Lấy nội dung người dùng đã gõ
    const text = editor.value.trim();

    // Kiểm tra xem người dùng có bỏ trống không
    if (text === "") {
        alert("Bạn ơi, hãy nhập gì đó để mình còn phản biện chứ!");
        return;
    }

    // 3. Hiệu ứng chờ đợi (Loading) để tăng tính chuyên nghiệp
    resultArea.innerHTML = `
        <div class="text-center mt-5">
            <div class="spinner-border text-primary" role="status"></div>
            <p class="mt-2 text-muted">Đang phân tích logic bài viết...</p>
        </div>
    `;

    // 4. Giả lập quá trình AI xử lý (đợi 1.5 giây)
    setTimeout(function() {
        // Đây là nơi chúng ta tạo ra các "thẻ kết quả" giả lập
        // Sau này bạn sẽ thay phần này bằng dữ liệu thật từ OpenAI/Gemini API
        const responseHTML = `
            <div class="insight-card">
                <h6 class="fw-bold text-danger">⚠️ Lỗ hổng Logic: Khẳng định một chiều</h6>
                <p>Bạn đang nói về lợi ích nhưng chưa đề cập đến chi phí vận hành. Điều này khiến lập luận dễ bị bác bỏ.</p>
            </div>

            <div class="insight-card" style="border-left-color: #0dcaf0;">
                <h6 class="fw-bold text-info">💡 Góc nhìn Phản biện (Devil's Advocate)</h6>
                <p>Nếu tôi là một chủ doanh nghiệp, tôi sẽ phản đối ý kiến này vì nó làm tăng thuế thu nhập lên 5%.</p>
            </div>

            <div class="insight-card" style="border-left-color: #ffc107;">
                <h6 class="fw-bold text-warning">🛡️ Lời khuyên nâng cấp</h6>
                <p>Hãy thêm một đoạn: "Mặc dù chi phí ban đầu cao, nhưng lợi ích dài hạn về môi trường sẽ bù đắp lại..."</p>
            </div>
        `;

        // 5. Đưa kết quả vào giao diện
        resultArea.innerHTML = responseHTML;

    }, 1500);
});