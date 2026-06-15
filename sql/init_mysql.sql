-- ============================================
-- Arena Clash 数据库初始化脚本
-- MySQL 8.0+
-- ============================================

-- 创建数据库和用户
CREATE DATABASE IF NOT EXISTS arena_clash CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE arena_clash;

-- ============================================
-- 1. 赛季表 (season)
-- ============================================
CREATE TABLE season (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    name        VARCHAR(50) NOT NULL,
    start_date  DATETIME NOT NULL,
    end_date    DATETIME NULL,
    status      VARCHAR(20) DEFAULT 'active',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 2. 段位表 (rank_tier)
-- ============================================
CREATE TABLE rank_tier (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    name        VARCHAR(50) NOT NULL UNIQUE,
    tier_level  INT NOT NULL UNIQUE,
    icon_url    VARCHAR(500),
    min_points  INT NOT NULL DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 3. 玩家表 (player)
-- ============================================
CREATE TABLE player (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    username        VARCHAR(50) UNIQUE NOT NULL,
    password_hash   VARCHAR(255) NOT NULL,
    nickname        VARCHAR(50) NOT NULL,
    avatar_url      VARCHAR(500),
    email           VARCHAR(100),
    elo_rating      INT NOT NULL DEFAULT 1500,
    level           INT NOT NULL DEFAULT 1,
    experience      INT NOT NULL DEFAULT 0,
    gold            INT NOT NULL DEFAULT 1000,
    total_matches   INT NOT NULL DEFAULT 0,
    wins            INT NOT NULL DEFAULT 0,
    losses          INT NOT NULL DEFAULT 0,
    status          VARCHAR(20) DEFAULT 'online',
    is_admin        TINYINT(1) NOT NULL DEFAULT 0,
    friend_count    INT NOT NULL DEFAULT 0,
    last_login      DATETIME NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 4. 英雄表 (hero)
-- ============================================
CREATE TABLE hero (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    name            VARCHAR(100) NOT NULL,
    title           VARCHAR(100),
    role            VARCHAR(30) NOT NULL,
    price_gold      INT NOT NULL DEFAULT 4500,
    price_rp        INT NOT NULL DEFAULT 0,
    difficulty      INT NOT NULL DEFAULT 1,
    is_active       TINYINT(1) NOT NULL DEFAULT 1,
    description     TEXT,
    is_free         TINYINT(1) DEFAULT 0,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 5. 对战记录表 (match_record)
-- ============================================
CREATE TABLE match_record (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    match_code      VARCHAR(20) UNIQUE NOT NULL,
    season_id       INT NOT NULL,
    map_name        VARCHAR(100) DEFAULT '召唤师峡谷',
    match_mode      VARCHAR(30) DEFAULT 'ranked',
    duration_sec    INT NULL,
    winner_side     INT NULL,
    status          VARCHAR(20) DEFAULT 'pending',
    started_at      DATETIME NULL,
    ended_at        DATETIME NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (season_id) REFERENCES season(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 6. 对战详情表 (match_detail)
-- ============================================
CREATE TABLE match_detail (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    match_id        INT NOT NULL,
    player_id       INT NOT NULL,
    hero_id         INT NOT NULL,
    team_side       INT NOT NULL,
    kills           INT NOT NULL DEFAULT 0,
    deaths          INT NOT NULL DEFAULT 0,
    assists         INT NOT NULL DEFAULT 0,
    damage_dealt    INT NOT NULL DEFAULT 0,
    damage_taken    INT NOT NULL DEFAULT 0,
    gold_earned     INT NOT NULL DEFAULT 0,
    exp_earned      INT NOT NULL DEFAULT 0,
    elo_change      INT NOT NULL DEFAULT 0,
    is_mvp          TINYINT(1) DEFAULT 0,
    kda             DECIMAL(5,2) GENERATED ALWAYS AS (
                        CASE WHEN deaths = 0 THEN (kills + assists) * 1.0
                             ELSE (kills + assists) / deaths END
                    ) STORED,
    extra_data      JSON DEFAULT '{}',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES match_record(id) ON DELETE CASCADE,
    FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE,
    FOREIGN KEY (hero_id) REFERENCES hero(id),
    UNIQUE (match_id, player_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 7. 玩家赛季段位表 (player_season_rank)
-- ============================================
CREATE TABLE player_season_rank (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    player_id       INT NOT NULL,
    season_id       INT NOT NULL,
    rank_tier_id    INT NOT NULL,
    rank_points     INT NOT NULL DEFAULT 0,
    peak_points     INT NOT NULL DEFAULT 0,
    matches_played  INT NOT NULL DEFAULT 0,
    wins            INT NOT NULL DEFAULT 0,
    losses          INT NOT NULL DEFAULT 0,
    win_rate        DECIMAL(5,2) GENERATED ALWAYS AS (
                        CASE WHEN matches_played = 0 THEN 0
                             ELSE (wins / matches_played) * 100 END
                    ) STORED,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE,
    FOREIGN KEY (season_id) REFERENCES season(id),
    FOREIGN KEY (rank_tier_id) REFERENCES rank_tier(id),
    UNIQUE (player_id, season_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 8. 虚拟商城商品表 (shop_item)
-- ============================================
CREATE TABLE shop_item (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    name            VARCHAR(100) NOT NULL,
    item_type       VARCHAR(30) NOT NULL,
    hero_id         INT NULL,
    price_gold      INT NOT NULL DEFAULT 0,
    price_rp        INT NOT NULL DEFAULT 0,
    stock           INT NOT NULL DEFAULT -1,
    is_limited      TINYINT(1) DEFAULT 0,
    is_on_sale      TINYINT(1) DEFAULT 1,
    start_time      DATETIME NULL,
    end_time        DATETIME NULL,
    description     TEXT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hero_id) REFERENCES hero(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 9. 购买记录表 (purchase_record)
-- ============================================
CREATE TABLE purchase_record (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    player_id       INT NOT NULL,
    item_id         INT NOT NULL,
    currency_type   VARCHAR(10) NOT NULL,
    price_paid      INT NOT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES shop_item(id) ON DELETE CASCADE,
    UNIQUE (player_id, item_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 10. 操作日志表（审计）(audit_log)
-- ============================================
CREATE TABLE audit_log (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    player_id       INT NULL,
    action          VARCHAR(50) NOT NULL,
    detail          JSON DEFAULT '{}',
    ip_address      VARCHAR(45),
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 11. 好友请求表 (friend_request)
-- ============================================
CREATE TABLE friend_request (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    requester_id    INT NOT NULL,
    addressee_id    INT NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    responded_at    DATETIME NULL,
    FOREIGN KEY (requester_id) REFERENCES player(id) ON DELETE CASCADE,
    FOREIGN KEY (addressee_id) REFERENCES player(id) ON DELETE CASCADE,
    UNIQUE (requester_id, addressee_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 12. 好友关系表 (friendship)
-- ============================================
CREATE TABLE friendship (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    player_id       INT NOT NULL,
    friend_id       INT NOT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (player_id) REFERENCES player(id) ON DELETE CASCADE,
    FOREIGN KEY (friend_id) REFERENCES player(id) ON DELETE CASCADE,
    UNIQUE (player_id, friend_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================
-- 索引策略
-- ============================================
CREATE INDEX idx_player_username ON player(username);
CREATE INDEX idx_player_elo ON player(elo_rating DESC);
CREATE INDEX idx_player_status ON player(status);

CREATE INDEX idx_match_season ON match_record(season_id, status);
CREATE INDEX idx_match_created ON match_record(created_at DESC);
CREATE INDEX idx_match_code ON match_record(match_code);

CREATE INDEX idx_detail_match ON match_detail(match_id);
CREATE INDEX idx_detail_player ON match_detail(player_id, created_at DESC);
CREATE INDEX idx_detail_hero ON match_detail(hero_id);

CREATE INDEX idx_psr_season ON player_season_rank(season_id, rank_points DESC);

CREATE INDEX idx_shop_type ON shop_item(item_type, is_on_sale);
CREATE INDEX idx_shop_limited ON shop_item(is_limited, stock);

CREATE INDEX idx_purchase_player ON purchase_record(player_id, created_at DESC);

CREATE INDEX idx_audit_action ON audit_log(action, created_at DESC);

CREATE INDEX idx_friend_request_addressee ON friend_request(addressee_id, status);
CREATE INDEX idx_friendship_player ON friendship(player_id);

-- ============================================
-- 触发器：updated_at 自动更新
-- ============================================
DELIMITER //
CREATE TRIGGER trg_player_updated BEFORE UPDATE ON player
FOR EACH ROW SET NEW.updated_at = CURRENT_TIMESTAMP//

CREATE TRIGGER trg_hero_updated BEFORE UPDATE ON hero
FOR EACH ROW SET NEW.updated_at = CURRENT_TIMESTAMP//

CREATE TRIGGER trg_match_updated BEFORE UPDATE ON match_record
FOR EACH ROW SET NEW.updated_at = CURRENT_TIMESTAMP//
DELIMITER ;

-- ============================================
-- 视图：审计操作统计
-- ============================================
CREATE VIEW v_audit_action_stats AS
SELECT action,
       COUNT(*) AS cnt,
       MAX(created_at) AS last_at,
       COUNT(*) AS last_7d
FROM audit_log
GROUP BY action;