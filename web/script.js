const analyzeBtn = document.getElementById('analyzeBtn');
const editor = document.getElementById('editor');
const resultArea = document.getElementById('resultArea');

analyzeBtn.addEventListener('click', function() {
    const text = editor.value.trim();

    if (text === "") {
        alert("Bạn ơi, hãy nhập bài luận mẫu vào để test nhé!");
        return;
    }

    resultArea.innerHTML = `
        <div class="text-center mt-5">
            <div class="spinner-border text-primary" role="status"></div>
            <p class="mt-2 text-muted">Hệ thống đang quét lỗi lập luận...</p>
        </div>
    `;

    setTimeout(function() {
        let responseHTML = "";

        if (text.includes("điện thoại") || text.includes("giờ học")) {
            responseHTML = `
                <div class="insight-card">
                    <h6 class="fw-bold text-danger">⚠️ Lỗi: Ngụy biện Bù nhìn (Straw Man)</h6>
                    <p>Bạn đang quy chụp những người cấm điện thoại là "muốn biến trường học thành nhà tù". Điều này làm giảm tính khách quan của bài viết.</p>
                </div>
                <div class="insight-card" style="border-left-color: #0dcaf0;">
                    <h6 class="fw-bold text-info">💡 Góc nhìn Phụ huynh (Stakeholder)</h6>
                    <p>Phụ huynh lo lắng con mình sẽ bị mất tập trung, sa đà vào mạng xã hội thay vì nghe giảng.</p>
                </div>
                <div class="insight-card" style="border-left-color: #ffc107;">
                    <h6 class="fw-bold text-warning">🛡️ Giải pháp vá logic</h6>
                    <p>Hãy bổ sung thêm giải pháp quản lý: "Nhà trường có thể cho phép dùng nhưng chỉ trong 10 phút cuối tiết để tra cứu dưới sự giám sát của giáo viên."</p>
                </div>
            `;
        } 
        else if (text.includes("đồng phục") || text.includes("quần áo")) {
            responseHTML = `
                <div class="insight-card">
                    <h6 class="fw-bold text-danger">⚠️ Lỗi: Ngụy biện Trắng - Đen</h6>
                    <p>Bài viết ép người đọc chọn giữa "mất cá tính" hoặc "mặc đồng phục". Thực tế, học sinh vẫn có thể thể hiện cá tính qua giày dép, ba lô hoặc các ngày hội tự do.</p>
                </div>
                <div class="insight-card" style="border-left-color: #0dcaf0;">
                    <h6 class="fw-bold text-info">💡 Góc nhìn Nhà trường (Stakeholder)</h6>
                    <p>Đồng phục giúp tạo môi trường bình đẳng, xóa bỏ ranh giới giàu nghèo và dễ dàng quản lý học sinh khi ra vào trường.</p>
                </div>
            `;
        } 
        else if (text.includes("mạng xã hội") || text.includes("facebook") || text.includes("tiktok")) {
            responseHTML = `
                <div class="insight-card">
                    <h6 class="fw-bold text-danger">⚠️ Lỗi: Khẳng định một chiều (Thiếu bằng chứng)</h6>
                    <p>Bạn nói mạng xã hội hoàn toàn có hại nhưng chưa đưa ra số liệu chứng minh tỷ lệ học sinh bị trầm cảm hoặc sa sút học tập cụ thể.</p>
                </div>
                <div class="insight-card" style="border-left-color: #0dcaf0;">
                    <h6 class="fw-bold text-info">💡 Góc nhìn Chuyên gia tâm lý</h6>
                    <p>Mạng xã hội nếu dùng đúng cách là không gian kết nối bạn bè, học nhóm và giải tỏa áp lực học tập rất tốt.</p>
                </div>
            `;
        } 
        else {
            responseHTML = `
                <div class="insight-card" style="border-left-color: #6c757d;">
                    <h6 class="fw-bold text-secondary">🔍 Chế độ Dummy Test</h6>
                    <p>Hệ thống nhận diện bạn vừa nhập một chủ đề mới (${text.length} ký tự).</p>
                    <hr>
                    <p class="small text-muted mb-0">💡 <strong>Mẹo test:</strong> Bạn hãy nhập các từ khóa sau để xem kết quả demo thay đổi liên tục nhé:</p>
                    <ul class="small text-muted mb-0">
                        <li>Nhập từ: <code>điện thoại</code> hoặc <code>giờ học</code></li>
                        <li>Nhập từ: <code>đồng phục</code> hoặc <code>quần áo</code></li>
                        <li>Nhập từ: <code>mạng xã hội</code> hoặc <code>facebook</code></li>
                    </ul>
                </div>
            `;
        }

        resultArea.innerHTML = responseHTML;

    }, 1000);
});