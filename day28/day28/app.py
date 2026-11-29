from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Thêm "dislikes" và "has_liked" vào dữ liệu gốc
videos = [
    {"id": 1, "title": "Python for Beginners", "channel": "Code Master", "views": 1200, "likes": 0, "dislikes": 0, "has_liked": False},
    {"id": 2, "title": "Top 10 Football Goals", "channel": "Football TV", "views": 5400, "likes": 0, "dislikes": 0, "has_liked": False},
    {"id": 3, "title": "Minecraft Survival Episode 1", "channel": "Gaming World", "views": 8900, "likes": 0, "dislikes": 0, "has_liked": False},
    {"id": 4, "title": "Top 10 worst Football miss Goals ever", "channel": "Football TV", "views": 5820, "likes": 0, "dislikes": 0, "has_liked": False},
    {"id": 5, "title": "Top 10 servants to clear Lostbell in FGO", "channel": "Playing Game Dude", "views": 89400, "likes": 0, "dislikes": 0, "has_liked": False}
]

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# --- CHÈN ĐOẠN CODE VÀO ĐÂY ---
@app.route("/")
def home():
    return redirect("/videos")
# ------------------------------

@app.route("/videos")
def video_list():
    return render_template("videos.html", videos=videos)

@app.route("/videos/<int:video_id>", methods=["GET", "POST"])
def video_detail(video_id):
    # Tìm video theo video_id trong danh sách videos
    video = next((v for v in videos if v["id"] == video_id), None)
    
    if video:
        # Khi mở trang video -> tăng view (GET)
        if request.method == "GET":
            video["views"] += 1

        # Khi bấm nút gửi Form (POST)
        if request.method == "POST":
            action = request.form.get("action")

            # Yêu cầu: Bấm Like (chỉ tăng nếu chưa like)
            if action == "like" and not video.get("has_liked", False):
                video["likes"] = video.get("likes", 0) + 1
                video["has_liked"] = True  # Đánh dấu là đã like

            # Yêu cầu: Bấm Dislike
            elif action == "dislike":
                video["dislikes"] = video.get("dislikes", 0) + 1

        return render_template("video_detail.html", video=video)

    return "Video not found", 404

if __name__ == "__main__":
    app.run(debug=True)
