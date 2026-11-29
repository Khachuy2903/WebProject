
def init_db():
    conn = get_db_connection()

    # 1. Tạo bảng Species nếu chưa tồn tại
    conn.execute('''
        CREATE TABLE IF NOT EXISTS Species (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            scientific_name TEXT,
            category TEXT,
            difficulty TEXT,
            toxicity TEXT,
            water_cycle_days INTEGER,
            temperament TEXT
        )
    ''')

    # 2. Kiểm tra các cột hiện có trong database
    columns = [
        row['name']
        for row in conn.execute("PRAGMA table_info(Species)").fetchall()
    ]

    # Nếu database cũ chưa có cột temperament thì bổ sung
    if 'temperament' not in columns:
        conn.execute(
            "ALTER TABLE Species ADD COLUMN temperament TEXT"
        )

    # 3. Chuẩn hóa danh mục cũ sang danh mục mới
    conn.execute('''
        UPDATE Species
        SET category = CASE
            WHEN category = 'Cá cảnh'
                THEN 'Thú cảnh thủy sinh'
            WHEN category IN ('Cây nội thất', 'Cây mọng nước')
                THEN 'Thực vật'
            ELSE category
        END
    ''')

    # 4. Chuẩn hóa dữ liệu độc tính cũ
    conn.execute('''
        UPDATE Species
        SET toxicity = CASE
            WHEN toxicity IN ('Không', 'Vô hại')
                THEN 'Vô hại'
            WHEN toxicity LIKE '%độc%'
                THEN 'Có độc tính'
            ELSE toxicity
        END
    ''')

    # 5. Tạo bảng MarketPosts nếu chưa tồn tại
    conn.execute('''
        CREATE TABLE IF NOT EXISTS MarketPosts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            price REAL DEFAULT 0,
            post_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 6. Kiểm tra dữ liệu mẫu
    count = conn.execute(
        "SELECT COUNT(*) FROM Species"
    ).fetchone()[0]

    if count == 0:
        sample_data = [
            (
                'Cây Lan Ý',
                'Spathiphyllum wallisii',
                'Thực vật',
                'Dễ',
                'Có độc tính',
                7,
                None
            ),
            (
                'Cá Bảy Màu',
                'Poecilia reticulata',
                'Thú cảnh thủy sinh',
                'Dễ',
                'Vô hại',
                3,
                'Hiền lành'
            ),
            (
                'Sen Đá Ngọc Bổng',
                'Crassula ovata',
                'Thực vật',
                'Trung bình',
                'Có độc tính',
                14,
                None
            )
        ]

        conn.executemany('''
            INSERT INTO Species
            (name, scientific_name, category, difficulty,
             toxicity, water_cycle_days, temperament)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sample_data)

        print("BioDex: Đã thêm dữ liệu mẫu!")

    conn.commit()
    conn.close()

    print("BioDex: Database đã sẵn sàng!")
