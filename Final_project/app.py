from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates')
)

print("APP LOCATION:", BASE_DIR)
print("TEMPLATE FOLDER:", app.template_folder)
print("FOLDER EXISTS:", os.path.exists(app.template_folder))
print("FILES:", os.listdir(app.template_folder)
      if os.path.exists(app.template_folder) else "NOT FOUND")

app.secret_key = 'biodex_secret_key_...'
app.secret_key = 'biodex_secret_key_lop10'  # Khóa bảo mật để dùng tính năng thông báo (flash message)

# Hàm hỗ trợ kết nối Database gọn gàng
def get_db_connection():
    conn = sqlite3.connect(
        os.path.join(BASE_DIR, 'biodex.db')
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

# Thêm hàm tự động tạo bảng nếu chưa có để không bao giờ bị lỗi no such table nữa

def init_db():
    conn = get_db_connection()

    try:
        # =====================================
        # 1. BẢNG THƯ VIỆN SINH VẬT
        # =====================================

        conn.execute('''
            CREATE TABLE IF NOT EXISTS Species (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                scientific_name TEXT,
                category TEXT,
                difficulty TEXT,
                toxicity TEXT,
                water_cycle_days INTEGER,
                temperament TEXT,
                image_url TEXT
            )
        ''')

        # Bổ sung cột nếu database cũ chưa có
        species_columns = [
            row['name']
            for row in conn.execute(
                "PRAGMA table_info(Species)"
            ).fetchall()
        ]

        if 'temperament' not in species_columns:
            conn.execute(
                "ALTER TABLE Species ADD COLUMN temperament TEXT"
            )

        if 'image_url' not in species_columns:
            conn.execute(
                "ALTER TABLE Species ADD COLUMN image_url TEXT"
            )

        # =====================================
        # 2. BẢNG CHỢ GIAO LƯU
        # =====================================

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

        # =====================================
        # 3. BẢNG QUẦN THỂ CÁ NHÂN
        # =====================================

        conn.execute('''
            CREATE TABLE IF NOT EXISTS UserPets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL DEFAULT 1,
                species_id INTEGER NOT NULL,
                nickname TEXT,
                population_count INTEGER NOT NULL DEFAULT 1,
                date_added TEXT,
                last_cared_at TEXT,
                notes TEXT,

                FOREIGN KEY (species_id)
                    REFERENCES Species(id)
            )
        ''')

        # Kiểm tra và bổ sung cột cho database cũ
        pet_columns = [
            row['name']
            for row in conn.execute(
                "PRAGMA table_info(UserPets)"
            ).fetchall()
        ]

        if 'population_count' not in pet_columns:
            conn.execute('''
                ALTER TABLE UserPets
                ADD COLUMN population_count INTEGER NOT NULL DEFAULT 1
            ''')

        if 'date_added' not in pet_columns:
            conn.execute('''
                ALTER TABLE UserPets
                ADD COLUMN date_added TEXT
            ''')

        if 'last_cared_at' not in pet_columns:
            conn.execute('''
                ALTER TABLE UserPets
                ADD COLUMN last_cared_at TEXT
            ''')

        if 'notes' not in pet_columns:
            conn.execute('''
                ALTER TABLE UserPets
                ADD COLUMN notes TEXT
            ''')

        
# Bổ sung số lượng ban đầu của quần thể
        if 'initial_population_count' not in pet_columns:
            conn.execute('''
                ALTER TABLE UserPets
                ADD COLUMN initial_population_count INTEGER DEFAULT 1
            ''')

    # Cập nhật dữ liệu cũ theo số lượng hiện tại
            conn.execute('''
                UPDATE UserPets
                SET initial_population_count = population_count
            ''')


        # =====================================
        # 4. BẢNG NHÓM CHĂM SÓC
        # =====================================

        conn.execute('''
            CREATE TABLE IF NOT EXISTS CareGroups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pet_id INTEGER NOT NULL,
                group_name TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity >= 0),
                condition_label TEXT DEFAULT 'Bình thường',
                care_plan TEXT,
                group_status TEXT DEFAULT 'Đang chăm sóc',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                notes TEXT,

                FOREIGN KEY (pet_id)
                    REFERENCES UserPets(id)
                    ON DELETE CASCADE
            )
        ''')


# =====================================
# 5. BẢNG LỊCH SỬ BIẾN ĐỘNG QUẦN THỂ
# =====================================

        conn.execute('''
            CREATE TABLE IF NOT EXISTS PopulationEvents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                pet_id INTEGER NOT NULL,
                group_id INTEGER,

                event_type TEXT NOT NULL,

                quantity INTEGER NOT NULL
                    CHECK(quantity > 0),

                event_date TEXT NOT NULL,

                cause TEXT,
                notes TEXT,

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (pet_id)
                    REFERENCES UserPets(id),

                FOREIGN KEY (group_id)
                    REFERENCES CareGroups(id)
            )
        ''')


        # =====================================
        # 5. BẢNG NHẬT KÝ CHĂM SÓC
        # =====================================

        conn.execute('''
            CREATE TABLE IF NOT EXISTS CareLogs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER NOT NULL,
                log_date TEXT NOT NULL,
                activity TEXT NOT NULL,
                food TEXT,
                health TEXT NOT NULL,
                status TEXT,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (group_id)
                    REFERENCES CareGroups(id)
                    ON DELETE CASCADE
            )
        ''')

        # =====================================
        # 6. TẠO NHÓM CHÍNH CHO QUẦN THỂ CŨ
        # =====================================

        conn.execute('''
            INSERT INTO CareGroups (
                pet_id,
                group_name,
                quantity,
                condition_label
            )
            SELECT
                UserPets.id,
                'Nhóm chính',
                UserPets.population_count,
                'Bình thường'
            FROM UserPets
            WHERE NOT EXISTS (
                SELECT 1
                FROM CareGroups
                WHERE CareGroups.pet_id = UserPets.id
            )
            AND UserPets.population_count >= 1
        ''')

        # =====================================
        # 7. KIỂM SOÁT SỐ LƯỢNG KHI THÊM NHÓM
        # =====================================

        conn.execute('''
            CREATE TRIGGER IF NOT EXISTS check_group_quantity_insert
            BEFORE INSERT ON CareGroups
            BEGIN
                SELECT CASE
                    WHEN (
                        SELECT COALESCE(SUM(quantity), 0)
                        FROM CareGroups
                        WHERE pet_id = NEW.pet_id
                    ) + NEW.quantity > (
                        SELECT population_count
                        FROM UserPets
                        WHERE id = NEW.pet_id
                    )
                    THEN RAISE(
                        ABORT,
                        'So luong nhom vuot qua tong quan the'
                    )
                END;
            END;
        ''')

        # =====================================
        # 8. KIỂM SOÁT SỐ LƯỢNG KHI SỬA NHÓM
        # =====================================

        conn.execute('''
            CREATE TRIGGER IF NOT EXISTS check_group_quantity_update
            BEFORE UPDATE OF quantity, pet_id ON CareGroups
            BEGIN
                SELECT CASE
                    WHEN (
                        SELECT COALESCE(SUM(quantity), 0)
                        FROM CareGroups
                        WHERE pet_id = NEW.pet_id
                          AND id != OLD.id
                    ) + NEW.quantity > (
                        SELECT population_count
                        FROM UserPets
                        WHERE id = NEW.pet_id
                    )
                    THEN RAISE(
                        ABORT,
                        'So luong nhom vuot qua tong quan the'
                    )
                END;
            END;
        ''')

        # =====================================
        # 9. DỮ LIỆU MẪU THƯ VIỆN
        # =====================================

        count = conn.execute(
            "SELECT COUNT(*) FROM Species"
        ).fetchone()[0]

        if count == 0:
            conn.execute('''
                INSERT INTO Species
                (name, scientific_name, category, difficulty,
                 toxicity, water_cycle_days)
                VALUES
                ('Cây Lan Ý', 'Spathiphyllum wallisii',
                 'Cây nội thất', 'Dễ', 'Có độc nhẹ', 7)
            ''')

            conn.execute('''
                INSERT INTO Species
                (name, scientific_name, category, difficulty,
                 toxicity, water_cycle_days)
                VALUES
                ('Cá Bảy Màu', 'Poecilia reticulata',
                 'Cá cảnh', 'Dễ', 'Không', 3)
            ''')

            conn.execute('''
                INSERT INTO Species
                (name, scientific_name, category, difficulty,
                 toxicity, water_cycle_days)
                VALUES
                ('Sen Đá Ngọc Bổng', 'Crassula ovata',
                 'Cây mọng nước', 'Trung bình', 'Không', 14)
            ''')

        conn.commit()
        print("BioDex database initialized successfully!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# Khởi tạo database
init_db()

# ==========================================
# 1. TRANG CHỦ & TÌM KIẾM THƯ VIỆN (TÍNH NĂNG 1)
# ==========================================
# ==========================================
# 1. TRANG CHỦ & TÌM KIẾM BIODEx
# ==========================================

@app.route('/')
def index():

    # Lấy dữ liệu từ form tìm kiếm
    search_query = request.args.get('search', '').strip()

    # getlist cho phép chọn nhiều checkbox
    categories = request.args.getlist('category')
    toxicities = request.args.getlist('toxicity')
    temperaments = request.args.getlist('temperament')

    conn = get_db_connection()

    # Câu truy vấn SQL cơ bản
    sql = "SELECT * FROM Species WHERE 1=1"
    params = []

    # 1. Tìm kiếm theo tên thường hoặc tên khoa học
    if search_query:
        sql += '''
            AND (
                name LIKE ?
                OR scientific_name LIKE ?
            )
        '''
        keyword = f"%{search_query}%"
        params.extend([keyword, keyword])

    # 2. Lọc danh mục (OR trong cùng nhóm)
    if categories:
        placeholders = ', '.join(['?'] * len(categories))
        sql += f" AND category IN ({placeholders})"
        params.extend(categories)

    # 3. Lọc độc tính (OR trong cùng nhóm)
    # Không chọn = hiển thị cả hai loại độc tính
    if toxicities:
        placeholders = ', '.join(['?'] * len(toxicities))
        sql += f" AND toxicity IN ({placeholders})"
        params.extend(toxicities)

    # 4. Lọc hành vi
    if temperaments:
        placeholders = ', '.join(['?'] * len(temperaments))
        sql += f" AND temperament IN ({placeholders})"
        params.extend(temperaments)

    # Sắp xếp theo tên sinh vật
    sql += " ORDER BY name ASC"

    # Thực thi truy vấn
    species_list = conn.execute(sql, params).fetchall()

    conn.close()

    return render_template(
        'index.html',
        species_list=species_list,
        search_query=search_query,
        selected_categories=categories,
        selected_toxicities=toxicities,
        selected_temperaments=temperaments
    )

@app.route('/add_species', methods=['GET', 'POST'])
def add_species():

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        scientific_name = request.form.get('scientific_name', '').strip()
        category = request.form.get('category')
        difficulty = request.form.get('difficulty')
        toxicity = request.form.get('toxicity')
        temperament = request.form.get('temperament')
        water_cycle = request.form.get('water_cycle_days')

        if not name or not category or not difficulty or not toxicity:
            flash('Vui lòng điền đầy đủ thông tin!', 'danger')
            return redirect(url_for('add_species'))

        try:
            water_cycle = int(water_cycle)
            if water_cycle < 1:
                raise ValueError
        except (ValueError, TypeError):
            flash('Chu kỳ chăm sóc không hợp lệ!', 'danger')
            return redirect(url_for('add_species'))

        conn = get_db_connection()

        conn.execute('''
            INSERT INTO Species
            (name, scientific_name, category, difficulty,
             toxicity, water_cycle_days, temperament)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            name, scientific_name, category, difficulty,
            toxicity, water_cycle, temperament or None
        ))

        conn.commit()
        conn.close()

        flash('Thêm sinh vật thành công!', 'success')
        return redirect(url_for('index'))

    return render_template('add_species.html')
# ==========================================
# 2. SỔ TAY CHĂM SÓC CÁ NHÂN (TÍNH NĂNG 2)
# ==========================================

@app.route('/my-garden')
def my_garden():
    conn = get_db_connection()
    user_id = 1

    try:
        # Lấy danh sách quần thể sinh vật
        pets = conn.execute('''
            SELECT
                UserPets.id,
                UserPets.nickname,
                UserPets.population_count,
                UserPets.last_cared_at,
                UserPets.notes,
                Species.name AS species_name,
                Species.water_cycle_days,
                Species.image_url
            FROM UserPets
            JOIN Species ON UserPets.species_id = Species.id
            WHERE UserPets.user_id = ?
        ''', (user_id,)).fetchall()

        # Chuyển dữ liệu thành dictionary để có thể bổ sung groups
        pets_data = []

        for pet in pets:
            pet_data = dict(pet)

            # Lấy các nhóm chăm sóc thuộc quần thể này
            groups = conn.execute('''
                SELECT
                    id,
                    group_name,
                    quantity,
                    condition_label,
                    care_plan,
                    group_status,
                    created_at,
                    notes
                FROM CareGroups
                WHERE pet_id = ?
                ORDER BY created_at ASC
            ''', (pet['id'],)).fetchall()

            pet_data['groups'] = [dict(group) for group in groups]
            pets_data.append(pet_data)

        return render_template('my_garden.html', pets=pets_data)

    except Exception as e:
        print('Lỗi tải sổ tay:', e)
        flash('Không thể tải sổ tay chăm sóc!', 'danger')
        return render_template('my_garden.html', pets=[])

    finally:
        conn.close()

# ==========================================
# 3. CHỢ GIAO LƯU & ĐĂNG TIN (TÍNH NĂNG 3)
# ==========================================
@app.route('/marketplace', methods=['GET', 'POST'])
def marketplace():
    conn = get_db_connection()
    
    # Nếu người dùng bấm nút Gửi bài từ Form
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        price = request.form.get('price', 0)
        post_type = request.form.get('post_type')
        user_id = 1  # Tạm định danh người dùng đăng bài là ID = 1 (nguyen_an)
        
        # Nếu không điền giá thì gán mặc định bằng 0
        if not price:
            price = 0

        # Chèn bài đăng mới vào Database
        conn.execute('''
            INSERT INTO MarketPosts (user_id, title, content, price, post_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, title, content, float(price), post_type))
        
        conn.commit()
        conn.close()
        
        # Đăng xong thì load lại trang chợ để hiển thị bài mới
        return redirect(url_for('marketplace'))

    # Phần GET: Lấy danh sách bài đăng kết hợp với thông tin người đăng bài
    query = '''
        SELECT MarketPosts.*, Users.username, Users.role
        FROM MarketPosts
        JOIN Users ON MarketPosts.user_id = Users.id
        ORDER BY MarketPosts.created_at DESC
    '''
    posts = conn.execute(query).fetchall()
    conn.close()

    return render_template('marketplace.html', posts=posts)
    app.run(debug=True, port=5000)


# =====================================
# GHI NHẬN CÁ THỂ CHẾT
# =====================================

@app.route('/record-death', methods=['POST'])
def record_death():

    # Lấy dữ liệu từ form
    pet_id = request.form.get('pet_id', type=int)
    group_id = request.form.get('group_id', type=int)
    quantity = request.form.get('quantity', type=int)

    event_date = request.form.get('event_date', '').strip()
    cause = request.form.get('cause', '').strip()
    notes = request.form.get('notes', '').strip()

    # Kiểm tra dữ liệu đầu vào
    if not pet_id or not group_id or not quantity or quantity < 1:
        flash('Thông tin số lượng hoặc nhóm không hợp lệ!', 'danger')
        return redirect(url_for('my_garden'))

    if not event_date:
        flash('Vui lòng nhập ngày ghi nhận!', 'danger')
        return redirect(url_for('my_garden'))

    conn = get_db_connection()

    try:
        # Bắt đầu transaction
        conn.execute('BEGIN IMMEDIATE')

        # Kiểm tra nhóm có thuộc quần thể này không
        group = conn.execute('''
            SELECT quantity
            FROM CareGroups
            WHERE id = ? AND pet_id = ?
        ''', (group_id, pet_id)).fetchone()

        if group is None:
            raise ValueError('Không tìm thấy nhóm cá thể!')

        if quantity > group['quantity']:
            raise ValueError('Số cá thể chết lớn hơn số lượng trong nhóm!')

        # Kiểm tra số lượng toàn quần thể
        pet = conn.execute('''
            SELECT population_count
            FROM UserPets
            WHERE id = ?
        ''', (pet_id,)).fetchone()

        if pet is None or quantity > pet['population_count']:
            raise ValueError('Số lượng quần thể không hợp lệ!')

        # 1. Giảm số lượng trong nhóm
        conn.execute('''
            UPDATE CareGroups
            SET quantity = quantity - ?
            WHERE id = ?
        ''', (quantity, group_id))

        # 2. Giảm tổng số lượng quần thể
        conn.execute('''
            UPDATE UserPets
            SET population_count = population_count - ?
            WHERE id = ?
        ''', (quantity, pet_id))

        # 3. Lưu lịch sử biến động
        conn.execute('''
            INSERT INTO PopulationEvents (
                pet_id,
                group_id,
                event_type,
                quantity,
                event_date,
                cause,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            pet_id,
            group_id,
            'death',
            quantity,
            event_date,
            cause or None,
            notes or None
        ))

        # Hoàn tất transaction
        conn.commit()

        flash('Đã cập nhật số lượng và lưu lịch sử thành công!', 'success')

    except ValueError as e:
        conn.rollback()
        flash(str(e), 'danger')

    except Exception as e:
        conn.rollback()
        print('Lỗi ghi nhận biến động:', e)
        flash('Đã xảy ra lỗi khi cập nhật số lượng!', 'danger')

    finally:
        conn.close()

    return redirect(url_for('my_garden'))


@app.route('/add-pet', methods=['GET', 'POST'])
def add_pet():
    conn = get_db_connection()

    try:
        species_list = conn.execute('''
            SELECT id, name, scientific_name
            FROM Species
            ORDER BY name ASC
        ''').fetchall()

        return render_template(
            'add_pet.html',
            species_list=species_list
        )

    except Exception as e:
        print('Lỗi tải trang thêm Pet:', e)
        flash('Không thể tải danh sách loài!', 'danger')
        return redirect(url_for('my_garden'))

    finally:
        conn.close()



if __name__ == '__main__':
    app.run(debug=True, port=5000)

