from flask import Flask

app = Flask(__name__)

videos = [
    {"id": 1, "title": "FateGo anni 9th", "channel": "Gacha games new", "views": 75000},
    {"id": 2, "title": "Top 10 most underrated country in wc 2026", "channel": "Adam watch football", "view": 4970},
    {"id": 3, "title": "Servants review: Azumi no Isora", "channel": "FGO review", "views": 98693},
    {"id": 4, "title": "Cách setup góc làm việc công nghệ cực chill năm 2026", "channel": "Tech Chill Vlog", "views": 152000},
    {"id": 5, "title": "Review quán phở chọc trời giá 1 triệu có gì đặc biệt?", "channel": "Hôm nay ăn gì", "views": 84300},
    {"id": 6, "title": "Tổng hợp drama chuyển nhượng bóng đá mới nhất tuần này", "channel": "Adam watch football", "views": 12500},
    {"id": 7, "title": "Hướng dẫn code một trang web từ A-Z cho người mới bắt đầu", "channel": "Code Cùng Pro", "views": 450000},
    {"id": 8, "title": "10 mẹo sinh tồn giúp bạn tiết kiệm tiền khi là sinh viên", "channel": "Mẹo Vặt Cuộc Sống", "views": 67000},
    {"id": 9, "title": "Trải nghiệm tựa game bom tấn thế giới mở vừa ra mắt", "channel": "Gacha games new", "views": 298000},
    {"id": 10, "title": "Một ngày làm việc của lập trình viên Backend tại Việt Nam", "channel": "Dev Đời Thường", "views": 53000},
]

@app.route("/")
def home():
    return "<h1>Youtube Backend Demo</h1><a href='/videos'>Go to video</a>"

@app.route("/videos")
def video_list():
    html = "<h2>Video List</h2><ul>"
    for video in videos:
        html += f"<li><a href='/videos/{video['id']}'>{video['title']}</a></li>"
    html += "</ul>"
    return html

@app.route("/videos/<int:video_id>")
def video_detail(video_id):
    for video in videos:
        if video["id"] == video_id:
            return f"""
            <h2>{videos['title']}</h2>
            <p>Channel: {videos['channel']}</p>
            <p>Views: {videos['views']}</p>
            <a href="/videos">Back</a>
            """
    return "Video not found", 404

if __name__ == "__main__":
    app.run(debug=True)    