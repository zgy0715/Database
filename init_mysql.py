"""
Arena Clash - MySQL 完整初始化脚本
包含：表结构、存储过程、完整测试数据（120玩家+200对战+社交+商城）
"""
import asyncio
import random
import aiomysql

PWD_HASH = '$2b$12$gqkJx8rZGADSNYWrJHBdduwkU89/V9l6ZLo2F5w2St96YGJUHdgVq'  # test1234

async def main():
    conn = await aiomysql.connect(
        host='localhost', port=3306,
        user='arena_admin', password='arena_pass_2026',
        db='arena_clash', charset='utf8mb4',
        autocommit=False
    )
    cur = await conn.cursor()

    # ========== 1. 建表 ==========
    print('[1/8] 创建表结构...')

    await cur.execute('DROP TABLE IF EXISTS friendship, friend_request, audit_log, purchase_record, shop_item, player_season_rank, match_detail, match_record, hero, player, rank_tier, season')

    await cur.execute('''CREATE TABLE season (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(50) NOT NULL,
        start_date DATETIME NOT NULL,
        end_date DATETIME NULL,
        status VARCHAR(20) DEFAULT 'active',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE rank_tier (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(50) NOT NULL UNIQUE,
        tier_level INT NOT NULL UNIQUE,
        icon_url VARCHAR(500),
        min_points INT NOT NULL DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE player (
        id INT PRIMARY KEY AUTO_INCREMENT,
        username VARCHAR(50) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        nickname VARCHAR(50) NOT NULL,
        avatar_url VARCHAR(500),
        email VARCHAR(100),
        elo_rating INT NOT NULL DEFAULT 1500,
        level INT NOT NULL DEFAULT 1,
        experience INT NOT NULL DEFAULT 0,
        gold INT NOT NULL DEFAULT 1000,
        total_matches INT NOT NULL DEFAULT 0,
        wins INT NOT NULL DEFAULT 0,
        losses INT NOT NULL DEFAULT 0,
        status VARCHAR(20) DEFAULT 'online',
        is_admin TINYINT(1) NOT NULL DEFAULT 0,
        friend_count INT NOT NULL DEFAULT 0,
        last_login DATETIME NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE hero (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(100) NOT NULL,
        title VARCHAR(100),
        role VARCHAR(30) NOT NULL,
        price_gold INT NOT NULL DEFAULT 4500,
        price_rp INT NOT NULL DEFAULT 0,
        difficulty INT NOT NULL DEFAULT 1,
        is_active TINYINT(1) NOT NULL DEFAULT 1,
        description TEXT,
        is_free TINYINT(1) DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE match_record (
        id INT PRIMARY KEY AUTO_INCREMENT,
        match_code VARCHAR(20) UNIQUE NOT NULL,
        season_id INT NOT NULL,
        map_name VARCHAR(100) DEFAULT '召唤师峡谷',
        match_mode VARCHAR(30) DEFAULT 'ranked',
        duration_sec INT NULL,
        winner_side INT NULL,
        status VARCHAR(20) DEFAULT 'pending',
        started_at DATETIME NULL,
        ended_at DATETIME NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (season_id) REFERENCES season(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE match_detail (
        id INT PRIMARY KEY AUTO_INCREMENT,
        match_id INT NOT NULL,
        player_id INT NOT NULL,
        hero_id INT NOT NULL,
        team_side INT NOT NULL,
        kills INT NOT NULL DEFAULT 0,
        deaths INT NOT NULL DEFAULT 0,
        assists INT NOT NULL DEFAULT 0,
        damage_dealt INT NOT NULL DEFAULT 0,
        damage_taken INT NOT NULL DEFAULT 0,
        gold_earned INT NOT NULL DEFAULT 0,
        exp_earned INT NOT NULL DEFAULT 0,
        elo_change INT NOT NULL DEFAULT 0,
        is_mvp TINYINT(1) DEFAULT 0,
        kda DECIMAL(5,2) GENERATED ALWAYS AS (
            CASE WHEN deaths = 0 THEN (kills + assists) * 1.0
                 ELSE (kills + assists) / deaths END
        ) STORED,
        extra_data JSON,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (match_id) REFERENCES match_record(id) ON DELETE CASCADE,
        FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE,
        FOREIGN KEY (hero_id) REFERENCES hero(id),
        UNIQUE (match_id, player_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE player_season_rank (
        id INT PRIMARY KEY AUTO_INCREMENT,
        player_id INT NOT NULL,
        season_id INT NOT NULL,
        rank_tier_id INT NOT NULL,
        rank_points INT NOT NULL DEFAULT 0,
        peak_points INT NOT NULL DEFAULT 0,
        matches_played INT NOT NULL DEFAULT 0,
        wins INT NOT NULL DEFAULT 0,
        losses INT NOT NULL DEFAULT 0,
        win_rate DECIMAL(5,2) GENERATED ALWAYS AS (
            CASE WHEN matches_played = 0 THEN 0
                 ELSE (wins / matches_played) * 100 END
        ) STORED,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE,
        FOREIGN KEY (season_id) REFERENCES season(id),
        FOREIGN KEY (rank_tier_id) REFERENCES rank_tier(id),
        UNIQUE (player_id, season_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE shop_item (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(100) NOT NULL,
        item_type VARCHAR(30) NOT NULL,
        hero_id INT NULL,
        price_gold INT NOT NULL DEFAULT 0,
        price_rp INT NOT NULL DEFAULT 0,
        stock INT NOT NULL DEFAULT -1,
        is_limited TINYINT(1) DEFAULT 0,
        is_on_sale TINYINT(1) DEFAULT 1,
        start_time DATETIME NULL,
        end_time DATETIME NULL,
        description TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (hero_id) REFERENCES hero(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE purchase_record (
        id INT PRIMARY KEY AUTO_INCREMENT,
        player_id INT NOT NULL,
        item_id INT NOT NULL,
        currency_type VARCHAR(10) NOT NULL,
        price_paid INT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE,
        FOREIGN KEY (item_id) REFERENCES shop_item(id) ON DELETE CASCADE,
        UNIQUE (player_id, item_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE audit_log (
        id INT PRIMARY KEY AUTO_INCREMENT,
        player_id INT NULL,
        action VARCHAR(50) NOT NULL,
        detail JSON,
        ip_address VARCHAR(45),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE friend_request (
        id INT PRIMARY KEY AUTO_INCREMENT,
        requester_id INT NOT NULL,
        addressee_id INT NOT NULL,
        status VARCHAR(20) NOT NULL DEFAULT 'pending',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        responded_at DATETIME NULL,
        FOREIGN KEY (requester_id) REFERENCES player(id) ON DELETE CASCADE,
        FOREIGN KEY (addressee_id) REFERENCES player(id) ON DELETE CASCADE,
        UNIQUE (requester_id, addressee_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    await cur.execute('''CREATE TABLE friendship (
        id INT PRIMARY KEY AUTO_INCREMENT,
        player_id INT NOT NULL,
        friend_id INT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE,
        FOREIGN KEY (friend_id) REFERENCES player(id) ON DELETE CASCADE,
        UNIQUE (player_id, friend_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

    # 索引
    for idx in [
        'CREATE INDEX idx_player_elo ON player(elo_rating DESC)',
        'CREATE INDEX idx_match_season ON match_record(season_id, status)',
        'CREATE INDEX idx_detail_match ON match_detail(match_id)',
        'CREATE INDEX idx_detail_player ON match_detail(player_id)',
        'CREATE INDEX idx_psr_season ON player_season_rank(season_id, rank_points DESC)',
        'CREATE INDEX idx_friendship_player ON friendship(player_id)',
    ]:
        await cur.execute(idx)

    await conn.commit()
    print('  表结构创建完成')

    # ========== 2. 基础数据 ==========
    print('[2/8] 插入段位数据...')

    await cur.executemany('INSERT INTO rank_tier(name, tier_level, min_points) VALUES (%s, %s, %s)', [
        ('青铜 I', 1, 0), ('青铜 II', 2, 100), ('青铜 III', 3, 200),
        ('白银 I', 4, 400), ('白银 II', 5, 600), ('白银 III', 6, 800),
        ('黄金 I', 7, 1100), ('黄金 II', 8, 1400), ('黄金 III', 9, 1700),
    ])

    print('[3/8] 插入英雄数据...')
    await cur.executemany('INSERT INTO hero(name, title, role, price_gold, difficulty, description) VALUES (%s, %s, %s, %s, %s, %s)', [
        ('暗影刺客', '暗夜猎手', 'assassin', 4500, 8, '高爆发近战刺客，擅长单点击杀'),
        ('炎爆法师', '烈焰之主', 'mage',     4800, 7, '远程AOE法师，掌控火焰之力'),
        ('钢铁卫士', '不灭守护', 'tank',      3150, 3, '前排坦克，吸收伤害保护队友'),
        ('疾风剑豪', '风暴之刃', 'fighter',   6300, 9, '高机动战士，操作上限极高'),
        ('星辰射手', '破晓之光', 'marksman',  4800, 6, '远程物理输出，持续伤害核心'),
        ('圣光使者', '黎明祝福', 'support',   1350, 2, '治疗辅助，为团队提供续航'),
        ('月影追踪', '暗夜猎手', 'assassin',  4800, 8, '灵活刺客，擅长游走抓人'),
        ('寒冰女巫', '霜之哀伤', 'mage',      6300, 7, '控制型法师，群体冰冻技能'),
        ('狂暴战士', '血之怒吼', 'fighter',   3150, 4, '重装战士，越战越勇'),
        ('幽灵守卫', '迷雾之盾', 'support',   4500, 3, '控制辅助，提供护盾与视野'),
    ])

    print('[4/8] 插入赛季数据...')
    await cur.execute("INSERT INTO season(name, start_date, status) VALUES ('S1 青铜时代', '2026-01-01 00:00:00', 'active')")

    # ========== 3. 玩家数据（120名）==========
    print('[5/8] 插入120名玩家...')

    nicknames = [
        '暗夜王者', '烈焰风暴', '铁壁守护', '剑影如风', '星辰之箭',
        '圣光普照', '月影无踪', '冰霜女王', '狂战之魂', '迷雾之灵',
        '雷霆一击', '风暴降临', '破晓之光', '暗影之刃', '烈焰之心',
        '钢铁意志', '疾风闪电', '星辰大海', '圣光守护', '月下独行',
        '冰封之心', '狂暴之怒', '幽灵漫步', '天外飞仙', '战神降临',
        '龙魂战士', '凤舞九天', '虎啸山林', '鹤立鸡群', '麒麟之怒',
        '玄武守护', '朱雀之翼', '青龙出海', '白虎啸天', '勾陈破阵',
        '腾蛇乘雾', '九天揽月', '五洋捉鳖', '乾坤无极', '太极生两仪',
        '两仪生四象', '四象生八卦', '八卦定吉凶', '吉凶生大业', '大道至简',
        '万法归宗', '天人合一', '道法自然', '无极之境', '太初有道',
        '破军星君', '贪狼星君', '七杀星君', '天机星君', '天梁星君',
        '紫微星君', '天府星君', '武曲星君', '廉贞星君', '巨门星君',
        '天同星君', '天相星君', '太阳星君', '太阴星君', '天梁星主',
        '文曲星君', '禄存星君', '左辅星君', '右弼星君', '文昌星君',
        '擎羊星君', '陀罗星君', '火星星君', '铃星星君', '地劫星君',
        '天空星君', '天魁星君', '天钺星君', '化禄星君', '化权星君',
        '化科星君', '化忌星君', '破军战神', '贪狼猎手', '七杀刺客',
        '天机谋士', '天梁守护', '紫微帝王', '天府贤者', '武曲将军',
        '廉贞烈女', '巨门辩士', '天同乐师', '天相宰相', '太阳勇士',
        '太阴法师', '文曲学士', '禄存商人', '左辅先锋', '右弼后卫',
        '文昌书生', '擎羊狂战', '陀罗暗影', '火星法师', '铃星射手',
        '地劫刺客', '天空行者', '天魁领袖', '天钺智者', '化禄财神',
        '化权霸主', '化科文豪', '化忌灾星', '苍穹之主', '深渊领主',
        '星河漫步', '云中仙客', '碧落黄泉', '红尘剑客', '紫电清霜',
        '金戈铁马', '玉树临风', '风华绝代', '绝世无双', '天下无双',
    ]

    for i in range(1, 121):
        elo = max(600, 2100 - (i - 1) * 12)
        level = max(1, 30 - (i - 1) // 4)
        exp = level * 1800 + random.randint(0, 500)
        gold = max(500, 10000 - (i - 1) * 75)
        matches = max(10, 200 - (i - 1) * 2)
        wins = matches // 2 + random.randint(-8, 8)
        wins = max(0, min(wins, matches))
        losses = matches - wins
        admin = 1 if i == 1 else 0
        status = random.choice(['online', 'offline', 'in_match']) if i > 1 else 'online'
        await cur.execute(
            'INSERT INTO player(username, password_hash, nickname, elo_rating, level, experience, gold, total_matches, wins, losses, is_admin, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
            (f'player{i}', PWD_HASH, nicknames[i-1], elo, level, exp, gold, matches, wins, losses, admin, status)
        )

    await conn.commit()
    print('  玩家数据插入完成')

    # ========== 4. 对战数据（200场）==========
    print('[6/8] 生成200场对战数据...')

    # 获取所有玩家ID
    await cur.execute('SELECT id FROM player')
    player_ids = [r[0] for r in await cur.fetchall()]

    # 获取所有英雄ID
    await cur.execute('SELECT id FROM hero')
    hero_ids = [r[0] for r in await cur.fetchall()]

    for m in range(1, 201):
        winner = random.choice([1, 2])
        duration = random.randint(600, 2700)
        day_offset = random.randint(0, 149)

        # 生成对战编码
        code = f"M-2026{random.randint(10,99):02d}{random.randint(10,28):02d}-{random.randint(1000,9999)}"

        # 随机选10个不同玩家
        match_players = random.sample(player_ids, 10)
        # 每个玩家随机选一个英雄
        match_heroes = [random.choice(hero_ids) for _ in range(10)]

        await cur.execute(
            '''INSERT INTO match_record(match_code, season_id, duration_sec, winner_side, status, started_at, ended_at)
               VALUES (%s, 1, %s, %s, 'completed',
                       DATE_SUB(NOW(), INTERVAL %s DAY),
                       DATE_ADD(DATE_SUB(NOW(), INTERVAL %s DAY), INTERVAL %s SECOND))''',
            (code, duration, winner, day_offset, day_offset, duration)
        )
        match_id = cur.lastrowid

        for k in range(10):
            pid = match_players[k]
            hid = match_heroes[k]
            team = 1 if k < 5 else 2
            k_val = random.randint(0, 20)
            d_val = random.randint(0, 15)
            a_val = random.randint(0, 25)
            dmg_dealt = random.randint(5000, 50000)
            dmg_taken = random.randint(5000, 35000)
            gold_earned = random.randint(100, 500)
            exp_earned = random.randint(50, 300)
            is_win = (team == winner)
            elo_chg = random.randint(15, 30) if is_win else -random.randint(15, 25)
            is_mvp = 1 if (k == 0 and team == winner) else 0

            await cur.execute(
                '''INSERT INTO match_detail(match_id, player_id, hero_id, team_side, kills, deaths, assists,
                       damage_dealt, damage_taken, gold_earned, exp_earned, elo_change, is_mvp, extra_data)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)''',
                (match_id, pid, hid, team, k_val, d_val, a_val,
                 dmg_dealt, dmg_taken, gold_earned, exp_earned, elo_chg, is_mvp,
                 '{"wards_placed": %d, "vision_score": %d}' % (random.randint(0, 20), random.randint(0, 50)))
            )

    await conn.commit()
    print('  对战数据生成完成')

    # ========== 5. 玩家赛季段位 ==========
    print('[7/8] 生成玩家赛季段位...')

    await cur.execute('''
        INSERT INTO player_season_rank(player_id, season_id, rank_tier_id, rank_points, peak_points, matches_played, wins, losses)
        SELECT p.id, 1,
            (SELECT id FROM rank_tier WHERE min_points <= p.elo_rating ORDER BY min_points DESC LIMIT 1),
            GREATEST(0, p.elo_rating - 1500 + FLOOR(RAND() * 200 - 100)),
            GREATEST(0, p.elo_rating - 1300),
            p.total_matches, p.wins, p.losses
        FROM player p
    ''')

    # ========== 6. 商城+社交数据 ==========
    print('[8/8] 插入商城和社交数据...')

    await cur.executemany('INSERT INTO shop_item(name, item_type, hero_id, price_gold, stock, is_limited, description) VALUES (%s, %s, %s, %s, %s, %s, %s)', [
        ('暴风大剑', 'hero',   None, 4500, -1,  0, '传说级武器，攻击力+50'),
        ('暗影皮肤', 'skin',   1,    9900, 100, 1, '暗影刺客限定皮肤，限时发售'),
        ('庆祝表情', 'emote',  None, 500,  -1,  0, '胜利庆祝专属表情'),
        ('金色边框', 'frame',  None, 3000, 50,  1, '尊贵金色头像边框，限量发售'),
    ])

    # 好友关系（扩展到更多玩家）
    await cur.executemany('INSERT INTO friendship(player_id, friend_id) VALUES (%s, %s)', [
        (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2),
        (4, 5), (5, 4), (6, 7), (7, 6), (8, 9), (9, 8),
        (10, 11), (11, 10), (12, 13), (13, 12), (14, 15), (15, 14),
        (16, 17), (17, 16), (18, 19), (19, 18), (20, 21), (21, 20),
        (22, 23), (23, 22), (24, 25), (25, 24), (26, 27), (27, 26),
        (28, 29), (29, 28), (30, 31), (31, 30), (32, 33), (33, 32),
        (34, 35), (35, 34), (36, 37), (37, 36), (38, 39), (39, 38),
        (40, 41), (41, 40), (1, 5), (5, 1), (3, 7), (7, 3),
        (10, 20), (20, 10), (15, 25), (25, 15), (30, 40), (40, 30),
        (50, 60), (60, 50), (70, 80), (80, 70), (90, 100), (100, 90),
        (110, 120), (120, 110), (1, 50), (50, 1), (2, 60), (60, 2),
    ])

    # 更新好友计数
    await cur.execute('''
        UPDATE player p SET friend_count = (
            SELECT COUNT(*) FROM friendship f WHERE f.player_id = p.id
        )
    ''')

    # 好友请求（扩展到更多玩家）
    await cur.executemany('INSERT INTO friend_request(requester_id, addressee_id, status) VALUES (%s, %s, %s)', [
        (4, 1, 'pending'), (5, 1, 'pending'), (6, 2, 'pending'),
        (7, 3, 'pending'), (16, 1, 'pending'), (17, 2, 'pending'),
        (18, 3, 'pending'), (19, 4, 'pending'), (20, 5, 'pending'),
        (21, 6, 'pending'), (22, 7, 'pending'), (45, 1, 'pending'),
        (55, 2, 'pending'), (65, 3, 'pending'), (75, 4, 'pending'),
        (85, 5, 'pending'), (95, 6, 'pending'), (105, 7, 'pending'),
        (115, 8, 'pending'), (8, 1, 'accepted'), (9, 2, 'accepted'),
        (11, 3, 'accepted'), (13, 4, 'accepted'), (15, 5, 'accepted'),
        (42, 1, 'rejected'), (52, 2, 'rejected'), (62, 3, 'rejected'),
    ])

    # 购买记录（扩展到更多玩家）
    await cur.executemany('INSERT INTO purchase_record(player_id, item_id, currency_type, price_paid) VALUES (%s, %s, %s, %s)', [
        (1, 1, 'gold', 4500), (2, 2, 'gold', 9900), (3, 3, 'gold', 500), (4, 4, 'gold', 3000),
        (5, 1, 'gold', 4500), (6, 3, 'gold', 500), (7, 1, 'gold', 4500), (8, 4, 'gold', 3000),
        (9, 2, 'gold', 9900), (10, 3, 'gold', 500), (11, 1, 'gold', 4500), (12, 4, 'gold', 3000),
        (15, 2, 'gold', 9900), (20, 1, 'gold', 4500), (25, 3, 'gold', 500), (30, 4, 'gold', 3000),
        (50, 1, 'gold', 4500), (60, 2, 'gold', 9900), (80, 3, 'gold', 500), (100, 4, 'gold', 3000),
    ])

    await conn.commit()

    # ========== 7. 存储过程 ==========
    print('创建存储过程...')

    # 先删除已有的存储过程
    for proc in ['fn_settle_match', 'fn_purchase_item', 'fn_accept_friend_request', 'fn_create_match_with_players']:
        await cur.execute(f'DROP PROCEDURE IF EXISTS {proc}')

    # fn_settle_match
    await cur.execute('''
        CREATE PROCEDURE fn_settle_match(IN p_match_id INT, IN p_winner INT)
        BEGIN
            DECLARE v_status VARCHAR(20);
            SELECT status INTO v_status FROM match_record WHERE id = p_match_id;
            IF v_status != 'in_progress' THEN
                SELECT 0 AS success, '对战状态不允许结算' AS message;
            ELSE
                UPDATE match_record SET status = 'completed', winner_side = p_winner,
                    ended_at = NOW(), duration_sec = TIMESTAMPDIFF(SECOND, started_at, NOW())
                WHERE id = p_match_id;
                UPDATE player p JOIN match_detail md ON md.player_id = p.id
                SET p.elo_rating = p.elo_rating + md.elo_change,
                    p.total_matches = p.total_matches + 1,
                    p.wins = p.wins + IF(md.team_side = p_winner, 1, 0),
                    p.losses = p.losses + IF(md.team_side != p_winner, 1, 0)
                WHERE md.match_id = p_match_id;
                SELECT 1 AS success, '结算成功' AS message;
            END IF;
        END
    ''')

    # fn_purchase_item
    await cur.execute('''
        CREATE PROCEDURE fn_purchase_item(IN p_player_id INT, IN p_item_id INT)
        BEGIN
            DECLARE v_gold INT; DECLARE v_price INT; DECLARE v_stock INT; DECLARE v_limited INT; DECLARE v_sale INT;
            SELECT gold INTO v_gold FROM player WHERE id = p_player_id;
            SELECT price_gold, stock, is_limited, is_on_sale INTO v_price, v_stock, v_limited, v_sale
            FROM shop_item WHERE id = p_item_id;
            IF v_sale = 0 THEN SELECT 0 AS success, '商品未上架' AS message;
            ELSEIF v_limited = 1 AND v_stock <= 0 THEN SELECT 0 AS success, '库存不足' AS message;
            ELSEIF v_gold < v_price THEN SELECT 0 AS success, '金币不足' AS message;
            ELSE
                UPDATE player SET gold = gold - v_price WHERE id = p_player_id;
                IF v_limited = 1 THEN UPDATE shop_item SET stock = stock - 1 WHERE id = p_item_id; END IF;
                INSERT INTO purchase_record(player_id, item_id, currency_type, price_paid)
                VALUES (p_player_id, p_item_id, 'gold', v_price);
                SELECT 1 AS success, '购买成功' AS message;
            END IF;
        END
    ''')

    # fn_accept_friend_request
    await cur.execute('''
        CREATE PROCEDURE fn_accept_friend_request(IN p_req_id INT)
        BEGIN
            DECLARE v_req INT; DECLARE v_add INT;
            SELECT requester_id, addressee_id INTO v_req, v_add FROM friend_request WHERE id = p_req_id AND status = 'pending';
            IF v_req IS NULL THEN SELECT 0 AS success, '请求不存在或已处理' AS message;
            ELSE
                UPDATE friend_request SET status = 'accepted', responded_at = NOW() WHERE id = p_req_id;
                INSERT INTO friendship(player_id, friend_id) VALUES (v_req, v_add), (v_add, v_req);
                UPDATE player SET friend_count = friend_count + 1 WHERE id IN (v_req, v_add);
                SELECT 1 AS success, '已添加好友' AS message;
            END IF;
        END
    ''')

    # fn_create_match_with_players
    await cur.execute('''
        CREATE PROCEDURE fn_create_match_with_players(
            IN p_season_id INT, IN p_map VARCHAR(100), IN p_mode VARCHAR(30), IN p_players JSON)
        BEGIN
            DECLARE v_match_id INT; DECLARE v_code VARCHAR(20); DECLARE v_i INT; DECLARE v_len INT;
            SET v_code = CONCAT('M-', DATE_FORMAT(NOW(), '%Y%m%d%H%i%s'), '-', FLOOR(RAND() * 9000 + 1000));
            INSERT INTO match_record(match_code, season_id, map_name, match_mode, status, started_at)
            VALUES (v_code, p_season_id, p_map, p_mode, 'in_progress', NOW());
            SET v_match_id = LAST_INSERT_ID();
            SET v_i = 0;
            SET v_len = JSON_LENGTH(p_players);
            WHILE v_i < v_len DO
                INSERT INTO match_detail(match_id, player_id, hero_id, team_side)
                VALUES (v_match_id,
                    JSON_UNQUOTE(JSON_EXTRACT(p_players, CONCAT('$[', v_i, '].player_id'))),
                    JSON_UNQUOTE(JSON_EXTRACT(p_players, CONCAT('$[', v_i, '].hero_id'))),
                    JSON_UNQUOTE(JSON_EXTRACT(p_players, CONCAT('$[', v_i, '].team_side'))));
                SET v_i = v_i + 1;
            END WHILE;
            SELECT v_match_id AS out_match_id, v_code AS out_match_code;
        END
    ''')

    await conn.commit()

    # ========== 验证 ==========
    print('\n========== 数据验证 ==========')
    for table in ['player', 'hero', 'match_record', 'match_detail', 'player_season_rank', 'shop_item', 'purchase_record', 'friendship', 'friend_request', 'rank_tier', 'season']:
        await cur.execute(f'SELECT COUNT(*) FROM {table}')
        cnt = (await cur.fetchone())[0]
        print(f'  {table}: {cnt} 条记录')

    await cur.close()
    conn.close()
    print('\nMySQL 数据库初始化完成！')

if __name__ == '__main__':
    asyncio.run(main())